"""Local Offline Fine-Tuned Persian (فارسی) Tarot Translator (Step 3.3).

Uses Hasti's custom QLoRA-fine-tuned TranslateGemma-4B (models/translategemma_hasti_fa_lora/
on top of 4-bit NF4 models/en_fa/translategemma_4b_base/) on RTX 4060 GPU (~3.25 GB VRAM)
with live token progress streaming, ZWNJ (نیم‌فاصله) & Tarot Glossary post-polish, and
graceful automatic CPU fallback (IRIS-1.0 INT8) on GPU-less machines.
"""

from __future__ import annotations

import gc
import json
import os
import pathlib
import re
import threading
import time
from typing import Callable, Optional

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

GAME_DIR = pathlib.Path(__file__).resolve().parent
BASE_DIR = GAME_DIR / "models" / "en_fa" / "translategemma_4b_base"
LORA_DIR = GAME_DIR / "models" / "translategemma_hasti_fa_lora"
IRIS_DIR = GAME_DIR / "models" / "en_fa" / "iris_1_0" / "en-fa"
GLOSSARY_PATH = GAME_DIR / "data" / "persian_tarot_glossary.json"

_LOCK = threading.Lock()
_MODEL = None
_TOK = None
_ACTIVE_BACKEND = None  # "lora_gpu" | "iris_cpu"
_IRIS = None

# Persian ZWNJ & orthography normalizers
_FA_C = r"[\u0622\u0627-\u0628\u067E\u062A-\u062C\u0686\u062D-\u0632\u0698\u0633-\u063A\u0641-\u0642\u06A9\u06AF\u0644-\u0648\u06CC]"
_RE_MI = re.compile(rf"(^|[\s«\"(\[])(ن?می)\s+(?!(?:را|و|یا|در|به|از|که|این|آن|با|برای|تا|هم|نیز|اگر|اما|ولی|چون|پس|است)\b)({_FA_C}{{2,}})")
_RE_HA = re.compile(rf"({_FA_C}{{2,}})\s+(ها|های|هایی|هایم|هایت|هایش|هایمان|هایتان|هایشان)(?=$|[\s،؛.؟!«»)\]])")
_RE_TAR = re.compile(rf"({_FA_C}{{2,}})\s+(تر|ترین)(?=$|[\s،؛.؟!«»)\]])")


def build_translategemma_prompt(en_text: str) -> str:
    """Exact official TranslateGemma-4B-it user prompt matching QLoRA training 1:1."""
    return (
        "<bos><start_of_turn>user\n"
        "You are a professional English (en) to Persian (fa) translator. "
        "Your goal is to accurately convey the meaning and nuances of the original English text "
        "while adhering to Persian grammar, vocabulary, and cultural sensitivities.\n"
        "Produce only the Persian translation, without any additional explanations or commentary. "
        "Please translate the following English text into Persian:\n\n\n"
        f"{en_text.strip()}<end_of_turn>\n"
        "<start_of_turn>model\n"
    )


def polish_persian_output(text: str) -> str:
    """Clean orthography, ZWNJ (نیم‌فاصله), duplicate words, and backup Tarot glossary slips."""
    s = (text or "").strip()
    # Strip any accidental prompt echo before actual translation
    for marker in ("لطفاً متن زیر را به فارسی ترجمه کنید:", "Please translate the following English text into Persian:"):
        if marker in s:
            s = s.split(marker)[-1].strip()

    # Normalize Arabic Yeh/Kaf to Persian ی / ک
    s = s.replace("\u064a", "\u06cc").replace("\u0643", "\u06a9")

    # Remove any consecutive duplicated Persian words (e.g., "است است")
    s = re.sub(r"\b(\S+)\s+\1\b", r"\1", s)

    # Fix stray hamza-ezafe directly on subject noun before possessive object (e.g. "شاهِ سکهٔ کارهایت")
    s = re.sub(r"(شاهِ سکه|ملکه سکه|پیکِ سکه|شهسوارِ سکه)ٔ\s+(کارهای|مسیر|زندگی)", r"\1 \2", s)

    # Backup Tarot terminology guard
    backup_fixes = [
        (r"دو\s+فنجان", "دوِ جام"),
        (r"دو\s+کاراکتر", "دوِ جام"),
        (r"فنجان\u200c?ها", "جام‌ها"),
        (r"\bفنجان\b", "جام"),
        (r"پنتاکل\u200c?ها", "سکه‌ها"),
        (r"\bپنتاکل\b", "سکه"),
        (r"چوب\u200c?دستی\u200c?ها", "عصاها"),
        (r"چوب\u200c?دستی", "عصا"),
        (r"کارت\s+«?\"?خورش»?'?\"?(?!\w)", "کارت خورشید"),
        (r"معکوس\s+شده", "وارونه"),
        (r"\bمعکوس\b", "وارونه"),
        (r"\bFarnbag\b", "آذر فرنبغ"),
        (r"\bGushnasp\b", "آذر گشنسب"),
        (r"\bBurzen-Mihr\b", "آذر برزین‌مهر"),
        (r"\bSimurgh\b", "سیمرغ"),
        (r"\bAnahita\b", "آناهیتا"),
        (r"\bAzar\b", "آذر"),
    ]
    for pat, rep in backup_fixes:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE)

    # Enforce Persian ZWNJ
    lines = []
    for raw_para in re.split(r"\n+", s):
        p = raw_para.strip()
        if not p:
            continue
        p = _RE_MI.sub("\\1\\2\u200c\\3", p)
        p = _RE_HA.sub("\\1\u200c\\2", p)
        p = _RE_TAR.sub("\\1\u200c\\2", p)
        p = re.sub(r"[ \t]+", " ", p).strip()
        lines.append(p)
    return "\n\n".join(lines).strip()


def _has_cuda() -> bool:
    try:
        import torch
        return bool(torch.cuda.is_available())
    except Exception:
        return False


def get_fa_translator_status() -> dict:
    has_lora = (BASE_DIR / "config.json").exists() and (LORA_DIR / "adapter_model.safetensors").exists()
    has_iris = (IRIS_DIR / "model.bin").exists()
    cuda_ok = _has_cuda()
    if has_lora and cuda_ok:
        return {
            "available": True,
            "backend": "lora_gpu",
            "label": "TranslateGemma-4B Hasti LoRA (RTX 4060 GPU)",
            "device_badge": "RTX 4060 GPU",
            "warm": _MODEL is not None,
        }
    if has_iris:
        return {
            "available": True,
            "backend": "iris_cpu",
            "label": "IRIS-Translate-1.0 (CPU Fallback)",
            "device_badge": "CPU",
            "warm": _IRIS is not None,
        }
    return {
        "available": False,
        "backend": None,
        "label": "Persian Translator Unavailable",
        "device_badge": "CPU",
        "warm": False,
    }


def warm_fa_translator() -> dict:
    """Pre-load the active Persian translator (TranslateGemma-4B Hasti LoRA GPU or IRIS-1.0 CPU)."""
    status = get_fa_translator_status()
    if not status["available"]:
        raise RuntimeError("No local Persian translator model found on disk.")
    with _LOCK:
        if status["backend"] == "lora_gpu":
            _ensure_lora_gpu_locked()
        else:
            _ensure_iris_cpu_locked()
    return get_fa_translator_status()


def unload_fa_translator() -> None:
    """Release TranslateGemma VRAM (or IRIS CPU) cleanly."""
    global _MODEL, _TOK, _ACTIVE_BACKEND, _IRIS
    with _LOCK:
        changed = False
        if _MODEL is not None:
            try:
                del _MODEL
            except Exception:
                pass
            _MODEL = None
            _TOK = None
            changed = True
        if _IRIS is not None:
            try:
                del _IRIS
            except Exception:
                pass
            _IRIS = None
            changed = True
        _ACTIVE_BACKEND = None
        if changed:
            gc.collect()
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass


def _ensure_lora_gpu_locked():
    global _MODEL, _TOK, _ACTIVE_BACKEND
    if _MODEL is not None and _TOK is not None and _ACTIVE_BACKEND == "lora_gpu":
        return _MODEL, _TOK

    import torch
    from peft import PeftModel
    from transformers import AutoTokenizer, BitsAndBytesConfig, Gemma3ForConditionalGeneration

    _TOK = AutoTokenizer.from_pretrained(str(LORA_DIR), local_files_only=True)
    bnb_cfg = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
    base = Gemma3ForConditionalGeneration.from_pretrained(
        str(BASE_DIR),
        local_files_only=True,
        quantization_config=bnb_cfg,
        device_map={"": 0},
        dtype=torch.bfloat16,
        use_kernels=False,
    )
    _MODEL = PeftModel.from_pretrained(base, str(LORA_DIR), is_trainable=False).eval()
    _ACTIVE_BACKEND = "lora_gpu"
    return _MODEL, _TOK


def _ensure_iris_cpu_locked():
    global _IRIS, _ACTIVE_BACKEND
    if _IRIS is not None:
        return _IRIS
    import ctranslate2
    import sentencepiece as spm

    tr = ctranslate2.Translator(str(IRIS_DIR), device="cpu", compute_type="int8", intra_threads=4)
    sp_en = spm.SentencePieceProcessor(model_file=str(IRIS_DIR / "en.spm.model"))
    sp_fa = spm.SentencePieceProcessor(model_file=str(IRIS_DIR / "fa.spm.model"))
    _IRIS = (tr, sp_en, sp_fa)
    if _ACTIVE_BACKEND is None:
        _ACTIVE_BACKEND = "iris_cpu"
    return _IRIS


def translate_en_to_fa(
    en_text: str,
    progress_cb: Optional[Callable[[int, str, str], None]] = None,
    pct_start: int = 50,
    pct_end: int = 97,
) -> dict:
    """Translate English Tarot prose into warm literary Persian (صمیمیِ ادبی)."""
    t0 = time.perf_counter()
    cleaned_en = (en_text or "").strip()
    if not cleaned_en:
        return {"ok": True, "fa": "", "elapsed_sec": 0.0, "backend": "empty"}

    def emit(pct: int, stage: str, detail: str = "") -> None:
        if progress_cb:
            try:
                progress_cb(int(pct), str(stage), str(detail))
            except Exception:
                pass

    status = get_fa_translator_status()
    if not status["available"]:
        raise RuntimeError("No local Persian translator model found on disk.")

    paragraphs = [p.strip() for p in re.split(r"\n+", cleaned_en) if p.strip()]
    total_p = max(1, len(paragraphs))

    with _LOCK:
        if status["backend"] == "lora_gpu":
            import torch
            from transformers.generation.streamers import BaseStreamer

            if _MODEL is None:
                emit(pct_start, "بارگذاری مترجم فارسی تاروت هستی…", "TranslateGemma-4B Hasti LoRA · GPU")
            else:
                emit(pct_start, "در حال برگردانِ فال به فارسی…", "TranslateGemma-4B Hasti LoRA")

            model, tok = _ensure_lora_gpu_locked()
            eot_id = tok.convert_tokens_to_ids("<end_of_turn>")
            eos_ids = [tok.eos_token_id]
            if isinstance(eot_id, int) and eot_id >= 0 and eot_id not in eos_ids:
                eos_ids.append(eot_id)

            out_paras = []
            span = max(1, pct_end - pct_start)
            for p_idx, para in enumerate(paragraphs):
                est_tokens = max(45, int(len(para.split()) * 2.2))

                class _FaStreamer(BaseStreamer):
                    def __init__(self, idx_p: int, est_t: int):
                        self.count = 0
                        self.idx_p = idx_p
                        self.est_t = est_t

                    def put(self, value):
                        if self.count == 0 and getattr(value, "ndim", 0) > 1 and value.shape[-1] > 1:
                            return
                        self.count += 1
                        if self.count == 1 or self.count % 5 == 0:
                            frac = (self.idx_p + min(0.95, self.count / float(self.est_t))) / total_p
                            pct = pct_start + int(span * frac)
                            emit(min(pct_end, pct), "در حال برگردانِ فال به فارسی…", f"{self.count} tokens")

                    def end(self):
                        pass

                prefix = build_translategemma_prompt(para)
                inp = tok(prefix, return_tensors="pt", add_special_tokens=False).to("cuda")
                max_new = min(380, max(96, int(len(para.split()) * 3.4)))
                streamer = _FaStreamer(p_idx, est_tokens) if progress_cb else None

                with torch.no_grad():
                    gen = model.generate(
                        **inp,
                        max_new_tokens=max_new,
                        do_sample=False,
                        eos_token_id=eos_ids,
                        pad_token_id=tok.pad_token_id or tok.eos_token_id,
                        streamer=streamer,
                    )
                torch.cuda.synchronize()
                raw_fa = tok.decode(gen[0][inp["input_ids"].shape[1] :], skip_special_tokens=True).strip()
                out_paras.append(polish_persian_output(raw_fa))

            fa_final = "\n\n".join(p for p in out_paras if p)
            return {
                "ok": True,
                "fa": fa_final,
                "elapsed_sec": round(time.perf_counter() - t0, 2),
                "backend": "TranslateGemma-4B Hasti LoRA (RTX 4060 GPU)",
            }

        # Graceful CPU fallback via IRIS-Translate-1.0 INT8
        emit(pct_start, "در حال برگردانِ فال به فارسی…", "IRIS-1.0 · CPU Fallback")
        tr, sp_en, sp_fa = _ensure_iris_cpu_locked()
        out_paras = []
        for p_idx, para in enumerate(paragraphs):
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", para) if s.strip()]
            fa_sents = []
            for s in sents:
                toks = sp_en.encode(s, out_type=str)
                res = tr.translate_batch([toks], beam_size=4, max_decoding_length=160)[0]
                raw = sp_fa.decode([t for t in res.hypotheses[0] if t not in ("<s>", "</s>", "<blank>", "<pad>", "<unk>")])
                fa_sents.append(polish_persian_output(raw))
            out_paras.append(" ".join(fa_sents))
            pct = pct_start + int((pct_end - pct_start) * ((p_idx + 1) / total_p))
            emit(min(pct_end, pct), "در حال برگردانِ فال به فارسی…", "CPU Fallback")

        return {
            "ok": True,
            "fa": "\n\n".join(p for p in out_paras if p),
            "elapsed_sec": round(time.perf_counter() - t0, 2),
            "backend": "IRIS-Translate-1.0 (CPU Fallback)",
        }
