"""Side-by-Side Persian (فارسی) Taste Test: IRIS-Translate-1.0 vs NLLB-200-distilled-600M (Quiet CPU).

Runs 3 representative Hasti Tarot English readings through BOTH local INT8 CTranslate2
models on 4 CPU threads (0% GPU) + ZWNJ (نیم‌فاصله) & Tarot Glossary post-polish,
printing exact timing and saving a clean Markdown report for Hasti's native evaluation.
"""

from __future__ import annotations

import json
import pathlib
import re
import time
from collections import Counter
from typing import List

import ctranslate2
import sentencepiece as spm


GAME_DIR = pathlib.Path(__file__).resolve().parent.parent
MODELS_DIR = GAME_DIR / "models" / "en_fa"
IRIS_DIR = MODELS_DIR / "iris_1_0" / "en-fa"
NLLB_DIR = MODELS_DIR / "nllb_600m_ct2_int8"
GLOSSARY_PATH = GAME_DIR / "data" / "persian_tarot_glossary.json"
REPORT_PATH = GAME_DIR / "research" / "en_fa_translator_taste_test.md"

# Official Persian ZWNJ (نیم‌فاصله) normalizer from IRIS-Translate-1.0 recipe
_FA_C = r"[\u0622\u0627-\u0628\u067E\u062A-\u062C\u0686\u062D-\u0632\u0698\u0633-\u063A\u0641-\u0642\u06A9\u06AF\u0644-\u0648\u06CC]"
_RE_MI = re.compile(rf"(^|[\s«\"(\[])(ن?می)\s+(?!(?:را|و|یا|در|به|از|که|این|آن|با|برای|تا|هم|نیز|اگر|اما|ولی|چون|پس|است)\b)({_FA_C}{{2,}})")
_RE_HA = re.compile(rf"({_FA_C}{{2,}})\s+(ها|های|هایی|هایم|هایت|هایش|هایمان|هایتان|هایشان)(?=$|[\s،؛.؟!«»)\]])")
_RE_TAR = re.compile(rf"({_FA_C}{{2,}})\s+(تر|ترین)(?=$|[\s،؛.؟!«»)\]])")
_D_TRANS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def fix_zwnj(s: str) -> str:
    s = _RE_MI.sub("\\1\\2\u200c\\3", s)
    s = _RE_HA.sub("\\1\u200c\\2", s)
    s = _RE_TAR.sub("\\1\u200c\\2", s)
    # Normalize Arabic Yeh/Kaf to standard Persian ی / ک
    s = s.replace("\u064a", "\u06cc").replace("\u0643", "\u06a9")
    return re.sub(r"\s+", " ", s).strip()


def apply_tarot_glossary_post(fa_text: str) -> str:
    """Fix common literal machine-translation slips into authentic Hasti Tarot Persian."""
    replacements = [
        (r"فنجان\u200c?ها", "جام‌ها"),
        (r"\bفنجان\b", "جام"),
        (r"پنتاکل\u200c?ها", "سکه‌ها"),
        (r"\bپنتاکل\b", "سکه"),
        (r"چوب\u200c?دستی\u200c?ها", "عصاها"),
        (r"چوب\u200c?دستی", "عصا"),
        (r"معکوس شده", "وارونه"),
        (r"\bمعکوس\b", "وارونه"),
        (r"\bبرعکس\b", "وارونه"),
        (r"آرکانای بزرگ", "آرکانای کبیر"),
        (r"آرکانای کوچک", "آرکانای صغیر"),
        (r"\bاستحکام\b", "قدرت"),
    ]
    out = fa_text
    for pat, rep in replacements:
        out = re.sub(pat, rep, out)
    return fix_zwnj(out)


def split_sentences(text: str) -> List[str]:
    paras = [p.strip() for p in text.strip().split("\n\n") if p.strip()]
    out = []
    for p_idx, para in enumerate(paras):
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", para) if s.strip()]
        for s_idx, s in enumerate(sents):
            out.append((s, s_idx == len(sents) - 1 and p_idx < len(paras) - 1))
    return out


class IrisEnFa:
    def __init__(self) -> None:
        self.tr = ctranslate2.Translator(
            str(IRIS_DIR), device="cpu", compute_type="int8", intra_threads=4
        )
        self.sp_en = spm.SentencePieceProcessor(model_file=str(IRIS_DIR / "en.spm.model"))
        self.sp_fa = spm.SentencePieceProcessor(model_file=str(IRIS_DIR / "fa.spm.model"))

    def translate_sentence(self, src: str) -> str:
        toks = self.sp_en.encode(src, out_type=str)
        res = self.tr.translate_batch(
            [toks],
            beam_size=4,
            num_hypotheses=4,
            return_scores=True,
            max_decoding_length=160,
        )[0]
        src_digits = Counter(re.findall(r"\d{2,}", src.translate(_D_TRANS)))
        best, best_sc = "", -1e9
        for rank, (hyp, sc) in enumerate(zip(res.hypotheses, res.scores)):
            cand = fix_zwnj(
                self.sp_fa.decode(
                    [t for t in hyp if t not in ("<s>", "</s>", "<blank>", "<pad>", "<unk>")]
                )
            )
            pen = (
                -3.0
                if src_digits and Counter(re.findall(r"\d{2,}", cand.translate(_D_TRANS))) != src_digits
                else 0.0
            )
            pen += -1.2 if re.search(r"\b[a-zA-Z]{3,}\b", cand) else 0.0
            score = float(sc) + pen - 0.03 * rank
            if score > best_sc:
                best_sc, best = score, cand
        return apply_tarot_glossary_post(best)

    def translate_text(self, text: str) -> str:
        items = split_sentences(text)
        parts = []
        buf = []
        for s, para_break in items:
            buf.append(self.translate_sentence(s))
            if para_break:
                parts.append(" ".join(buf))
                buf = []
        if buf:
            parts.append(" ".join(buf))
        return "\n\n".join(parts)


class NllbEnFa:
    def __init__(self) -> None:
        self.tr = ctranslate2.Translator(
            str(NLLB_DIR), device="cpu", compute_type="int8", intra_threads=4
        )
        self.sp = spm.SentencePieceProcessor(model_file=str(NLLB_DIR / "sentencepiece.bpe.model"))

    def translate_sentence(self, src: str) -> str:
        toks = ["eng_Latn"] + self.sp.encode(src, out_type=str) + ["</s>"]
        res = self.tr.translate_batch(
            [toks],
            target_prefix=[["pes_Arab"]],
            beam_size=4,
            max_decoding_length=180,
        )[0]
        hyp = [t for t in res.hypotheses[0] if t not in ("pes_Arab", "<s>", "</s>", "<pad>", "<unk>")]
        return apply_tarot_glossary_post(self.sp.decode(hyp))

    def translate_text(self, text: str) -> str:
        items = split_sentences(text)
        parts = []
        buf = []
        for s, para_break in items:
            buf.append(self.translate_sentence(s))
            if para_break:
                parts.append(" ".join(buf))
                buf = []
        if buf:
            parts.append(" ".join(buf))
        return "\n\n".join(parts)


SAMPLES = [
    {
        "title": "Sample 1 — Warm Love & Courage (Two of Cups · Strength · The Sun)",
        "en": (
            "The Two of Cups appears in your past, reminding you of a deep mutual bond built on trust and open-hearted affection. "
            "Right now, Strength invites you to meet your emotions with quiet courage and gentle patience rather than force. "
            "Ahead, The Sun promises warmth, clarity, and joyful renewal — let your heart step into the light without fear."
        ),
    },
    {
        "title": "Sample 2 — Shadow & Reversed Reflection (The Tower Reversed · Seven of Swords · The Hermit)",
        "en": (
            "With The Tower reversed, you have been quietly holding back a change you already know is necessary, hoping to avoid disruption. "
            "The Seven of Swords warns against hiding your true feelings from yourself or rushing into clever shortcuts. "
            "Pause and listen to The Hermit: a brief season of solitude and honest inner reflection will show you the wisest path forward."
        ),
    },
    {
        "title": "Sample 3 — Career & Sacred Fire (King of Pentacles · Three of Wands · Ace of Wands)",
        "en": (
            "The King of Pentacles grounds your work in steady craftsmanship, patience, and material abundance. "
            "Together with the Three of Wands, your earlier efforts are finally reaching distant horizons and opening new doors. "
            "Now the Ace of Wands sparks a fresh wave of creative fire — trust your vision and take the bold first step."
        ),
    },
]


def main() -> None:
    t0 = time.perf_counter()
    iris = IrisEnFa()
    iris_load = round(time.perf_counter() - t0, 2)

    t1 = time.perf_counter()
    nllb = NllbEnFa()
    nllb_load = round(time.perf_counter() - t1, 2)

    lines = [
        "# Persian (فارسی) Translator Taste Test — IRIS-Translate-1.0 vs NLLB-200-600M",
        "",
        f"- **Device:** Quiet CPU (4 threads, `0%` GPU, CTranslate2 INT8)",
        f"- **Model Load Times:** `IRIS-1.0`: `{iris_load}s` (`~130 MB` en-fa) · `NLLB-600M INT8`: `{nllb_load}s` (`~600 MB`)",
        "",
    ]

    for s in SAMPLES:
        ti = time.perf_counter()
        fa_iris = iris.translate_text(s["en"])
        dt_iris = round(time.perf_counter() - ti, 2)

        tn = time.perf_counter()
        fa_nllb = nllb.translate_text(s["en"])
        dt_nllb = round(time.perf_counter() - tn, 2)

        print("=" * 72)
        print(s["title"])
        print(f"IRIS-1.0 ({dt_iris}s):\n{fa_iris}\n")
        print(f"NLLB-600M ({dt_nllb}s):\n{fa_nllb}\n")

        lines.extend([
            f"## {s['title']}",
            "",
            f"**English Source:**  \n{s['en']}",
            "",
            f"**1. IRIS-Translate-1.0 (`{dt_iris}s` CPU · Apache-2.0):**",
            "",
            f"> {fa_iris}",
            "",
            f"**2. NLLB-200-distilled-600M INT8 (`{dt_nllb}s` CPU · CC-BY-NC):**",
            "",
            f"> {fa_nllb}",
            "",
        ])

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved report -> {REPORT_PATH}")


if __name__ == "__main__":
    main()
