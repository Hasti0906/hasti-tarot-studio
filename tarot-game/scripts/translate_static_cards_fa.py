"""Step 3.4 — Non-destructive Static Persian (فارسی) Translation of data/hasti_cards.json.

Uses Hasti's QLoRA-fine-tuned TranslateGemma-4B (models/translategemma_hasti_fa_lora/)
on RTX 4060 GPU with length-sorted batching + resumable JSON cache to add *_fa fields
to all 78 cards without altering or deleting any existing English or Persian fields:
  - keywords.upright_fa / keywords.reversed_fa
  - meanings.upright_summary_fa / meanings.reversed_summary_fa
  - meanings.upright_list_fa / meanings.reversed_list_fa (top 5 items shown in Inspector)
  - domains.{love,career,mood,spiritual}.{upright_fa,reversed_fa}
  - yes_no.tarostarot.summary_fa
  - questions_to_ask_fa (top 3 reflection questions)
  - astrology.zodiac_fa / astrology.planet_fa (authentic Persian solar/astronomical names)
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import time

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

GAME_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GAME_DIR))

import torch
from peft import PeftModel
from transformers import AutoTokenizer, BitsAndBytesConfig, Gemma3ForConditionalGeneration

import translator_fa

CARDS_PATH = GAME_DIR / "data" / "hasti_cards.json"
CACHE_PATH = GAME_DIR / "data" / "static_cards_fa_cache.json"

ZODIAC_FA = {
    "Aries": "فروردین (بره)",
    "Taurus": "اردیبهشت (گاو)",
    "Gemini": "خرداد (دوپیکر)",
    "Cancer": "تیر (خرچنگ)",
    "Leo": "مرداد (شیر)",
    "Virgo": "شهریور (خوشه)",
    "Libra": "مهر (ترازو)",
    "Scorpio": "آبان (کژدم)",
    "Sagittarius": "آذر (کمان)",
    "Capricorn": "دی (بزغاله)",
    "Aquarius": "بهمن (آبریز)",
    "Pisces": "اسفند (ماهی)",
    "Aries, Leo, Sagittarius": "نشان‌های آتش (فروردین، مرداد، آذر)",
    "Cancer, Scorpio, Pisces": "نشان‌های آب (تیر، آبان، اسفند)",
    "Gemini, Libra, Aquarius": "نشان‌های هوا (خرداد، مهر، بهمن)",
    "Taurus, Virgo, Capricorn": "نشان‌های خاک (اردیبهشت، شهریور، دی)",
}

PLANET_FA = {
    "Sun": "خورشید",
    "Moon": "ماه",
    "Mercury": "تیر (عطارد)",
    "Venus": "ناهید (زهره)",
    "Mars": "بهرام (مریخ)",
    "Jupiter": "هرمز (مشتری)",
    "Saturn": "کیوان (زحل)",
    "Uranus": "اورانوس",
    "Neptune": "نپتون",
    "Pluto": "پلوتو",
}


def clean_item(text: str) -> str:
    s = translator_fa.polish_persian_output(text)
    s = re.sub(r"\s*\n+\s*", " ", s).strip()
    return s


def split_keywords_fa(fa_joined: str, expected_n: int) -> list[str]:
    raw = clean_item(fa_joined).rstrip(".،؛")
    parts = [p.strip(" .،؛-—•«»\"'") for p in re.split(r"[،,;؛/]+", raw) if p.strip(" .،؛-—•«»\"'")]
    if not parts:
        return [raw] if raw else []
    return parts[: max(expected_n, 1)]


def collect_unique_strings(cards: list[dict]) -> list[str]:
    needed: set[str] = set()
    for c in cards:
        kw_u = ", ".join((c.get("keywords", {}).get("upright") or [])[:6]).strip()
        kw_r = ", ".join((c.get("keywords", {}).get("reversed") or [])[:6]).strip()
        if kw_u:
            needed.add(kw_u)
        if kw_r:
            needed.add(kw_r)

        m = c.get("meanings") or {}
        for k in ("upright_summary", "reversed_summary"):
            if (m.get(k) or "").strip():
                needed.add(m[k].strip())
        for k in ("upright_list", "reversed_list"):
            for item in (m.get(k) or [])[:5]:
                if item and item.strip():
                    needed.add(item.strip())

        doms = c.get("domains") or {}
        for dname in ("love", "career", "mood", "spiritual"):
            dobj = doms.get(dname) or {}
            for orient in ("upright", "reversed"):
                val = (dobj.get(orient) or "").strip()
                if val:
                    needed.add(val)

        yn_ts = (c.get("yes_no") or {}).get("tarostarot")
        if isinstance(yn_ts, dict) and (yn_ts.get("summary") or "").strip():
            needed.add(yn_ts["summary"].strip())

        for q in (c.get("questions_to_ask") or [])[:3]:
            if q and q.strip():
                needed.add(q.strip())

    return sorted(needed, key=lambda x: (len(x), x))


def translate_missing_on_gpu(missing: list[str], cache: dict[str, str], batch_size: int = 12) -> None:
    if not missing:
        print("All strings already in cache — skipping GPU translation.")
        return

    print(f"Loading TranslateGemma-4B Hasti LoRA on GPU for {len(missing)} unique strings (batch_size={batch_size})...")
    t_load = time.perf_counter()
    tok = AutoTokenizer.from_pretrained(str(translator_fa.LORA_DIR), local_files_only=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    bnb_cfg = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
    base = Gemma3ForConditionalGeneration.from_pretrained(
        str(translator_fa.BASE_DIR),
        local_files_only=True,
        quantization_config=bnb_cfg,
        device_map={"": 0},
        dtype=torch.bfloat16,
        use_kernels=False,
    )
    model = PeftModel.from_pretrained(base, str(translator_fa.LORA_DIR), is_trainable=False).eval()

    eot_id = tok.convert_tokens_to_ids("<end_of_turn>")
    eos_ids = [tok.eos_token_id]
    if isinstance(eot_id, int) and eot_id >= 0 and eot_id not in eos_ids:
        eos_ids.append(eot_id)

    print(f"Model ready in {time.perf_counter() - t_load:.1f}s.")
    t_start = time.perf_counter()
    total_batches = (len(missing) + batch_size - 1) // batch_size

    for b_idx in range(total_batches):
        chunk = missing[b_idx * batch_size : (b_idx + 1) * batch_size]
        prompts = [translator_fa.build_translategemma_prompt(s) for s in chunk]
        enc = tok(prompts, return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
        max_words = max(len(s.split()) for s in chunk)
        max_new = min(140, max(44, int(max_words * 3.2)))

        with torch.no_grad():
            gen = model.generate(
                **enc,
                max_new_tokens=max_new,
                do_sample=False,
                eos_token_id=eos_ids,
                pad_token_id=tok.pad_token_id,
            )
        torch.cuda.synchronize()
        in_len = enc["input_ids"].shape[1]
        for i, src in enumerate(chunk):
            raw = tok.decode(gen[i][in_len:], skip_special_tokens=True).strip()
            cache[src] = clean_item(raw)

        if (b_idx + 1) % 10 == 0 or (b_idx + 1) == total_batches:
            CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
            done = min(len(missing), (b_idx + 1) * batch_size)
            elapsed = time.perf_counter() - t_start
            rate = done / max(0.1, elapsed)
            eta = (len(missing) - done) / max(0.1, rate)
            print(f"  Batch {b_idx + 1}/{total_batches} ({done}/{len(missing)}) | {elapsed:.1f}s elapsed | ETA {eta:.0f}s", flush=True)


def apply_translations_to_cards(doc: dict, cache: dict[str, str]) -> dict:
    for c in doc["cards"]:
        # Keywords
        kw = c["keywords"]
        up_list = (kw.get("upright") or [])[:6]
        rv_list = (kw.get("reversed") or [])[:6]
        kw["upright_fa"] = split_keywords_fa(cache.get(", ".join(up_list).strip(), ""), len(up_list))
        kw["reversed_fa"] = split_keywords_fa(cache.get(", ".join(rv_list).strip(), ""), len(rv_list))

        # Meanings summaries & top-5 bullet lists
        m = c["meanings"]
        if (m.get("upright_summary") or "").strip():
            m["upright_summary_fa"] = cache[m["upright_summary"].strip()]
        if (m.get("reversed_summary") or "").strip():
            m["reversed_summary_fa"] = cache[m["reversed_summary"].strip()]
        m["upright_list_fa"] = [cache[x.strip()] for x in (m.get("upright_list") or [])[:5] if x and x.strip()]
        m["reversed_list_fa"] = [cache[x.strip()] for x in (m.get("reversed_list") or [])[:5] if x and x.strip()]

        # Domains
        for dname in ("love", "career", "mood", "spiritual"):
            dobj = c["domains"][dname]
            dobj["upright_fa"] = cache[dobj["upright"].strip()]
            dobj["reversed_fa"] = cache[dobj["reversed"].strip()]

        # Yes / No tarostarot summary
        yn_ts = (c.get("yes_no") or {}).get("tarostarot")
        if isinstance(yn_ts, dict) and (yn_ts.get("summary") or "").strip():
            yn_ts["summary_fa"] = cache[yn_ts["summary"].strip()]

        # Reflection questions
        c["questions_to_ask_fa"] = [
            cache[q.strip()] for q in (c.get("questions_to_ask") or [])[:3] if q and q.strip()
        ]

        # Astrology Persian labels
        astro = c.get("astrology") or {}
        if astro.get("zodiac"):
            astro["zodiac_fa"] = ZODIAC_FA.get(astro["zodiac"], astro["zodiac"])
        if astro.get("planet"):
            astro["planet_fa"] = PLANET_FA.get(astro["planet"], astro["planet"])

    doc["persian_static_fields_version"] = "1.0.0"
    return doc


def qa_check(doc: dict) -> None:
    arabic_hits = 0
    missing_hits = 0
    for c in doc["cards"]:
        cid = c["id"]
        checks = [
            c["keywords"].get("upright_fa"),
            c["keywords"].get("reversed_fa"),
            c["meanings"].get("upright_summary_fa"),
            c["meanings"].get("reversed_summary_fa"),
            c["meanings"].get("upright_list_fa"),
            c["meanings"].get("reversed_list_fa"),
            c.get("questions_to_ask_fa"),
        ]
        for dname in ("love", "career", "mood", "spiritual"):
            checks.append(c["domains"][dname].get("upright_fa"))
            checks.append(c["domains"][dname].get("reversed_fa"))
        for val in checks:
            if not val:
                missing_hits += 1
                print(f"  MISSING in {cid}")
            else:
                blob = " ".join(val) if isinstance(val, list) else str(val)
                if "\u064a" in blob or "\u0643" in blob:
                    arabic_hits += 1
    print(f"QA_SUMMARY: cards={len(doc['cards'])} missing_fields={missing_hits} arabic_yeh_kaf_hits={arabic_hits}")
    for sample_id in ("m00", "c02", "p14"):
        sc = next(x for x in doc["cards"] if x["id"] == sample_id)
        print(f"\n--- SAMPLE {sample_id} ({sc['name_fa']}) ---")
        print("  kw_up_fa:", sc["keywords"]["upright_fa"])
        print("  love_up_fa:", sc["domains"]["love"]["upright_fa"])
        print("  q0_fa:", sc["questions_to_ask_fa"][0] if sc["questions_to_ask_fa"] else "")
    if missing_hits or arabic_hits:
        sys.exit(1)


def main() -> None:
    doc = json.loads(CARDS_PATH.read_text(encoding="utf-8"))
    cache = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}

    all_strings = collect_unique_strings(doc["cards"])
    missing = [s for s in all_strings if s not in cache or not cache[s].strip()]
    print(f"Total unique strings across 78 cards: {len(all_strings)} | Cached: {len(all_strings) - len(missing)} | To translate: {len(missing)}")

    translate_missing_on_gpu(missing, cache, batch_size=12)
    apply_translations_to_cards(doc, cache)
    CARDS_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved updated bilingual {CARDS_PATH}")
    qa_check(doc)


if __name__ == "__main__":
    main()
