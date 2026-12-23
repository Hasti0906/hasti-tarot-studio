"""Persistent Local Offline Persian (فارسی) Storytelling TTS Worker for Hasti Tarot (Phase 4).

Runs inside the isolated D:/.../models/venv_fa_tts Python 3.11 environment so neither the
main workspace .venv (transformers 5.27) nor read-aloud/.venv (English Kokoro) is ever affected.

Architecture:
  - Shared Neural G2P Frontend: Homo-GE2PE (85 MB, Auto-GPU ~0.05 GB VRAM / CPU fallback)
    + Hasti Pre-Islamic Ancient Iranian & Tarot Homograph Lexicon (data/persian_ancient_pronunciation.json)
  - Default Fast Voice: MahtaFetrat/Mana-Persian-Piper (60.6 MB ONNX CPU, ~2.6s warm, 0.05 GB VRAM)
  - Optional High-Warmth Studio Voices (Lazy-Loaded ONLY when selected!):
    KiaBush/Persian-IPA-to-Speech-F5 (NO ByT5! 1.97 GB VRAM — coexists with TranslateGemma-4B!)
    with sentence-by-sentence synthesis + awkward-pause (مکث) capping + Emotion Director pacing.

Communicates over line-delimited JSON on stdin/stdout (identical protocol to tts_worker.py).
"""

from __future__ import annotations

import gc
import json
import os
import pathlib
import re
import sys
import time
from typing import Dict, List, Optional, Tuple

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

GAME_DIR = pathlib.Path(__file__).resolve().parent
MODELS_FA = GAME_DIR / "models" / "tts_fa"
LEXICON_PATH = GAME_DIR / "data" / "persian_ancient_pronunciation.json"
G2P_DIR = MODELS_FA / "ava_cache" / "homo-ge2pe" / "9587f1e7966e41eaa0c514453cff7fb89db3473e"
PIPER_ONNX = MODELS_FA / "mana_piper" / "fa_IR-mana-medium.onnx"
F5_DIR = MODELS_FA / "f5_persian_ipa"
TMP_DIR = GAME_DIR / "models" / "tts_tmp"

os.environ["HF_HOME"] = str(MODELS_FA / "hf_cache")

import numpy as np
import soundfile as sf
import torch

FA_PERSONAS: Dict[str, dict] = {
    "piper_mana_fast": {
        "engine": "piper",
        "label": "مانا · سریع و سبک (Piper)",
        "base_length_scale": 1.03,
        "base_noise_scale": 0.67,
        "base_noise_w": 0.82,
    },
    "f5_arvand_calm": {
        "engine": "f5",
        "label": "راویِ آرامِ شبانه (F5 · باکیفیت)",
        "ref_file": "اروند.wav",
        "base_speed": 1.06,
    },
    "f5_poetic_story": {
        "engine": "f5",
        "label": "راویِ شاعرانه (F5 · لحنِ قصه‌گو)",
        "ref_file": "پژمرده.wav",
        "base_speed": 1.05,
    },
}

MOOD_LABELS_FA: Dict[str, str] = {
    "fire": "آذرین و پرشور",
    "water": "احساسی و ژرف",
    "air": "شفاف و اندیشمند",
    "earth": "آرام و استوار",
    "shadow": "سایه‌روشن و درنگ‌برانگیز",
    "ceremonial": "آیینی و باوقار",
    "balanced": "گرم و متعادل",
}

MOOD_PROFILES_FA: Dict[str, dict] = {
    "fire":       {"len_delta": -0.03, "speed_delta": +0.02, "pause_scale": 0.94},
    "water":      {"len_delta": +0.03, "speed_delta": -0.02, "pause_scale": 1.08},
    "air":        {"len_delta":  0.00, "speed_delta":  0.00, "pause_scale": 1.02},
    "earth":      {"len_delta": +0.03, "speed_delta": -0.02, "pause_scale": 1.05},
    "shadow":     {"len_delta": +0.05, "speed_delta": -0.04, "pause_scale": 1.14},
    "ceremonial": {"len_delta": +0.04, "speed_delta": -0.03, "pause_scale": 1.10},
    "balanced":   {"len_delta":  0.00, "speed_delta":  0.00, "pause_scale": 1.00},
}

SHADOW_CUES_FA = re.compile(
    r"(وارونه|سایه|هراس|ترس|تردید|رها\s*کن|صبر|سکوت|درنگ|زخم|هشدار|مراقب|"
    r"سنگین|مانع|تنش|اندوه|مکث|احتیاط|مبهم|آینه|توفان|بغض|خستگی|تأخیر)"
)

WARM_CUES_FA = re.compile(
    r"(روشنایی|امید|مهر|آذر|برکت|شادی|شادمانی|پیروزی|شکوفایی|آرامش|دلگرمی|"
    r"گرما|شجاعت|اعتماد|هدیه|هماهنگی|خورشید|نور|الهام|تازه|گشایش|پایداری|عشق)"
)

# Exact word-level overrides in Homo-GE2PE alphabet (/ = æ, A = ɒ, S = ʃ, Z = ʒ, C = tʃ, j = dʒ, q = ɣ/ɢ, y = j)
ANCIENT_GE2PE_BASE: Dict[str, str] = {
    "فرنبغ": "f/r/nb/q",
    "گشنسب": "goSn/sp",
    "گشنسپ": "goSn/sp",
    "برزین‌مهر": "borzinmehr",
    "برزینمهر": "borzinmehr",
    "آذر": "@Az/r",
    "آتشدان": "@At/SdAn",
    "سپنتا": "sep/ntA",
    "سپندارمذ": "sep/ndArm/z",
    "اشا": "@aSA",
    "اشه": "@aSe",
    "فروهر": "f/r/v/h/r",
    "فره": "f/rre",
    "اهورامزدا": "@ahurAm/zdA",
    "آناهیتا": "@AnAhitA",
    "میترا": "mitrA",
    "زروان": "zorvAn",
    "تیشتر": "tiSt/r",
    "چینود": "Cinv/d",
    "دئنا": "d/@enA",
    "فرشکرد": "f/r/Sk/rd",
    "رشن": "r/Sn",
    "سروش": "soruS",
    "بهرام": "b/hrAm",
    "اردویسور": "@ardvisur",
    "امرداد": "@amordAd",
    "موبد": "mub/d",
    "مغ": "moq",
    "سیمرغ": "simorq",
    "شاهنامه": "SAhnAme",
    "زال": "zAl",
    "رودابه": "rudAbe",
    "رستم": "rost/m",
    "سهراب": "sohrAb",
    "سیاوش": "siyAv/S",
    "جمشید": "j/mSid",
    "کیخسرو": "keyxosrow",
    "فریدون": "fereydun",
    "کاوه": "kAve",
    "آرش": "@Ar/S",
    "تهمینه": "t/hmine",
    "گردآفرید": "gord@Af/rid",
    "درفش": "der/fS",
    "پتیو": "p/tyu",
    "دریک": "d/rik",
    "آکیناکس": "@AkinAkes",
    "بته‌جقه": "botejeqe",
    "پردیس": "p/rdis",
    "تخت": "t/xt",
    "هگمتانه": "hegm/tAne",
    "دماوند": "d/mAv/nd",
    "البرز": "@alborz",
    "پاسارگاد": "pAsArgAd",
    "هخامنشی": "h/xAm/neSi",
    "ساسانی": "sAsAni",
    "اشکانی": "@aSkAni",
    "نوروز": "nowruz",
    "یلدا": "y/ldA",
    "گوکرن": "guk/rn",
    "فراخ‌کرت": "f/rAxk/rt",
    "مهر": "mehr",
    "سرو": "s/rv",
    "پیک": "peyk",
    "ده": "d/h",
    "تاروت": "tArut",
    "آرکانای": "@ArkAnAye",
    "ملکه": "m/leke",
}

_PUNCT_EDGE = "\"'()[]{}،؛:؟!,.«»…—"
_FA_TO_EN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

_ONES_FA = ["صفر", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه"]
_TEENS_FA = ["ده", "یازده", "دوازده", "سیزده", "چهارده", "پانزده", "شانزده", "هفده", "هجده", "نوزده"]
_TENS_FA = ["", "", "بیست", "سی", "چهل", "پنجاه", "شصت", "هفتاد", "هشتاد", "نود"]
_HUNDREDS_FA = ["", "صد", "دویست", "سیصد", "چهارصد", "پانصد", "ششصد", "هفتصد", "هشتصد", "نهصد"]


_EN_TO_FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def _fa_num(n: int) -> str:
    return str(n).translate(_EN_TO_FA_DIGITS)


def int_to_persian_words(n: int) -> str:
    if n < 0:
        return "منفی " + int_to_persian_words(-n)
    if n < 10:
        return _ONES_FA[n]
    if n < 20:
        return _TEENS_FA[n - 10]
    if n < 100:
        t, o = divmod(n, 10)
        return _TENS_FA[t] if o == 0 else f"{_TENS_FA[t]} و {_ONES_FA[o]}"
    if n < 1000:
        h, rem = divmod(n, 100)
        return _HUNDREDS_FA[h] if rem == 0 else f"{_HUNDREDS_FA[h]} و {int_to_persian_words(rem)}"
    return str(n)


def clean_persian_tarot_prose(text: str) -> str:
    """Clean Persian Tarot text for natural spoken narration (markdown, symbols, numbers, slashes)."""
    s = (text or "").replace("\r\n", "\n").replace("\r", "\n")

    # Normalize Arabic Yeh/Kaf -> Persian ی / ک
    s = s.replace("\u064a", "\u06cc").replace("\u0643", "\u06a9")

    # Strip decorative UI glyphs & markdown formatting
    s = re.sub(r"[✦✧★☆◆◇•·►▸🔊❚■↻🎙️]+", " ", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"\1", s)
    s = s.replace("`", "")

    # Natural phrasing for card title slashes ("ابله / جست‌وجوگر سپیده‌دم") and "(وارونه)"
    s = re.sub(r"\s*/\s*", "، یا ", s)
    s = re.sub(r"\(\s*وارونه\s*\)", "، به صورتِ وارونه،", s)
    s = re.sub(r"\(\s*صاف\s*\)", "", s)
    s = re.sub(r"\(\s*تاروتِ?\s*هستی\s*\)", "", s)

    # Convert arrows / quote marks cleanly
    s = re.sub(r"\s*↔\s*", " و ", s)
    s = re.sub(r"\s*[→←]\s*", "، به سویِ ", s)
    s = s.replace("«", " ").replace("»", " ").replace("“", " ").replace("”", " ")
    s = s.replace("—", "، ").replace("–", "، ").replace("…", "...")

    # Convert small numbers (0-999) to natural Persian words
    def _num_sub(m: re.Match) -> str:
        raw = m.group(0).translate(_FA_TO_EN_DIGITS)
        try:
            val = int(raw)
            if 0 <= val <= 999:
                return int_to_persian_words(val)
        except Exception:
            pass
        return raw

    s = re.sub(r"[۰-۹0-9]{1,3}", _num_sub, s)

    # Strip leftover parenthetical English glosses like "(Leap of Faith)"
    s = re.sub(r"\([A-Za-z0-9\s\-_/:,'\"!?]+\)", "", s)

    # Collapse whitespace while preserving paragraph boundaries
    paras = []
    for raw_p in re.split(r"\n\s*\n+", s):
        p = re.sub(r"[ \t\n]+", " ", raw_p).strip()
        p = re.sub(r"\s+([،؛؟!.])", r"\1", p)
        p = re.sub(r"([،؛])\s*([،؛])+", r"\1", p)
        if p:
            paras.append(p)
    return "\n\n".join(paras)


def detect_spread_mood(cards: list) -> str:
    if not cards:
        return "balanced"
    n = len(cards)
    rev_count = sum(1 for c in cards if c.get("is_reversed"))
    major_count = sum(1 for c in cards if "major" in str(c.get("suit", "")).lower())
    if rev_count / n >= 0.45:
        return "shadow"
    if major_count / n >= 0.60 and n >= 2:
        return "ceremonial"
    counts = {"Fire": 0, "Water": 0, "Air": 0, "Earth": 0}
    for c in cards:
        el = str(c.get("element", "")).strip()
        if el in counts:
            counts[el] += 1
    top_el, top_n = max(counts.items(), key=lambda kv: kv[1])
    if top_n / n >= 0.50:
        return top_el.lower()
    return "balanced"


def split_into_beats(cleaned_text: str) -> List[dict]:
    """Split Persian prose into emotional storytelling beats with pause durations."""
    beats: List[dict] = []
    paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
    for p_idx, para in enumerate(paragraphs):
        raw_sents = [s.strip() for s in re.split(r"(?<=[.!؟؛])\s+", para) if s.strip()]
        for s_idx, sent in enumerate(raw_sents):
            # Split extra-long sentences (>190 chars) cleanly at a Persian comma
            sub_pieces = [sent]
            if len(sent) > 190 and "،" in sent:
                mid = len(sent) // 2
                commas = [m.end() for m in re.finditer(r"،\s*", sent)]
                best = min(commas, key=lambda pos: abs(pos - mid))
                if 40 < best < len(sent) - 30:
                    sub_pieces = [sent[:best].strip(), sent[best:].strip()]

            for sub_i, piece in enumerate(sub_pieces):
                is_para_end = (s_idx == len(raw_sents) - 1) and (sub_i == len(sub_pieces) - 1)
                if piece.endswith(("؟", "?")):
                    kind = "question"
                    pause_ms = 360
                elif SHADOW_CUES_FA.search(piece):
                    kind = "shadow_tender"
                    pause_ms = 320
                elif WARM_CUES_FA.search(piece):
                    kind = "hope_warm"
                    pause_ms = 260
                else:
                    kind = "neutral"
                    pause_ms = 260
                if is_para_end and p_idx < len(paragraphs) - 1:
                    pause_ms = max(pause_ms, 460)
                beats.append({"text": piece, "kind": kind, "pause_ms": pause_ms})

    if beats:
        if beats[0]["kind"] == "neutral":
            beats[0]["kind"] = "opening"
        if len(beats) > 1 and beats[-1]["kind"] == "neutral":
            beats[-1]["kind"] = "closing"
        beats[-1]["pause_ms"] = 120
    return beats


def _ipa_to_ge2pe_hint(ipa: str) -> str:
    s = ipa.replace("ː", "").replace("tʃ", "C").replace("dʒ", "j").replace("eɪ", "ey").replace("oʊ", "ow")
    s = s.replace("æ", "/").replace("ɒ", "A").replace("ʃ", "S").replace("ʒ", "Z").replace("ɡ", "g")
    s = s.replace("ɣ", "q").replace("ɢ", "q").replace("ɾ", "r").replace("ʔ", "@").replace("j", "y")
    return s


def build_ge2pe_overrides() -> Dict[str, str]:
    ov = dict(ANCIENT_GE2PE_BASE)
    if LEXICON_PATH.exists():
        try:
            doc = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
            for e in doc.get("entries", []):
                w = re.sub(r"[\u064B-\u0652\u0670]", "", str(e.get("word") or "")).strip()
                if w and " " not in w and w not in ov and e.get("ipa"):
                    ov[w] = _ipa_to_ge2pe_hint(e["ipa"])
        except Exception:
            pass
    return ov


def cap_long_silences(wav: np.ndarray, sr: int, max_pause_sec: float = 0.24, thresh: float = 0.015) -> np.ndarray:
    """Shorten excessive awkward pauses (مکث) inside F5 output while preserving natural breaths."""
    win = int(sr * 0.02)
    hop = int(sr * 0.01)
    if len(wav) <= win:
        return wav
    rms = np.array([
        np.sqrt(np.mean(wav[i : i + win] ** 2) + 1e-12)
        for i in range(0, len(wav) - win, hop)
    ])
    is_sil = rms < thresh
    max_sil_frames = int(max_pause_sec / 0.01)
    keep = np.ones(len(wav), dtype=bool)
    i = 0
    while i < len(is_sil):
        if is_sil[i]:
            j = i
            while j < len(is_sil) and is_sil[j]:
                j += 1
            if (j - i) > max_sil_frames:
                half = max_sil_frames // 2
                cut_s = (i + half) * hop
                cut_e = min(len(wav), (j - half) * hop)
                if cut_e > cut_s:
                    keep[cut_s:cut_e] = False
            i = j
        else:
            i += 1
    return wav[keep]


class PersianTarotTTSWorker:
    def __init__(self) -> None:
        self.has_cuda = bool(torch.cuda.is_available())
        self.g2p_device = "cuda" if self.has_cuda else "cpu"
        self.overrides = build_ge2pe_overrides()

        # Load lightweight Homo-GE2PE (85 MB) + Mana-Persian-Piper (60.6 MB ONNX CPU) eagerly
        from transformers import AutoTokenizer, T5ForConditionalGeneration
        from piper.voice import PiperVoice

        self.g2p_tok = AutoTokenizer.from_pretrained(str(G2P_DIR), local_files_only=True)
        self.g2p_mod = T5ForConditionalGeneration.from_pretrained(str(G2P_DIR), local_files_only=True).to(self.g2p_device).eval()

        self.piper = PiperVoice.load(str(PIPER_ONNX))
        self.piper_sr = int(self.piper.config.sample_rate)

        # Lazy F5-TTS (loaded ONLY when user explicitly chooses an F5 voice!)
        self.f5 = None
        self.f5_vocab: Optional[set] = None
        self.f5_refs: Dict[str, Tuple[pathlib.Path, str]] = {}
        self._load_f5_ref_metadata()

    def _load_f5_ref_metadata(self) -> None:
        meta_p = F5_DIR / "examples" / "metadata.json"
        if meta_p.exists():
            try:
                meta = json.loads(meta_p.read_text(encoding="utf-8"))
                for s in meta.get("samples", []):
                    wf = F5_DIR / "examples" / s["file"]
                    if wf.exists() and s.get("ipa"):
                        self.f5_refs[s["file"]] = (wf, s["ipa"])
            except Exception:
                pass

    def _ensure_f5(self) -> None:
        if self.f5 is not None:
            return
        from f5_tts.api import F5TTS
        from persian_ipa_to_speech_f5 import PersianIPAToSpeechF5

        self.f5_vocab = PersianIPAToSpeechF5._read_vocabulary(F5_DIR / "vocab.txt")
        backend = F5TTS(
            model="F5TTS_v1_Base",
            ckpt_file=str(F5_DIR / "model.safetensors"),
            vocab_file=str(F5_DIR / "vocab.txt"),
            device="cuda" if self.has_cuda else "cpu",
            hf_cache_dir=str(MODELS_FA / "hf_cache"),
        )
        self.f5 = PersianIPAToSpeechF5(_backend=backend, _vocabulary=self.f5_vocab)

    def unload_f5(self) -> None:
        if self.f5 is not None:
            try:
                del self.f5
            except Exception:
                pass
            self.f5 = None
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

    def sentence_to_ge2pe_tokens(self, sentence: str) -> List[Tuple[str, str]]:
        # Keep explicit Kasra/harakat stripped for Homo-GE2PE (it predicts Ezafe from context)
        clean = re.sub(r"[\u064B-\u0652\u0670]", "", sentence.strip())
        if not clean:
            return []
        inp = self.g2p_tok([clean], padding=True, add_special_tokens=False, return_tensors="pt").to(self.g2p_device)
        with torch.inference_mode():
            out = self.g2p_mod.generate(**inp, num_beams=1, max_length=384)
        raw_g2p = self.g2p_tok.batch_decode(out, skip_special_tokens=True)[0].strip()

        src_toks = clean.split()
        g2p_toks = raw_g2p.split()

        if len(src_toks) == len(g2p_toks):
            pairs: List[Tuple[str, str]] = []
            for sw, gw in zip(src_toks, g2p_toks):
                core = sw.strip(_PUNCT_EDGE)
                ezafe = ""
                if gw.endswith("ye1"):
                    ezafe = "ye1"
                elif gw.endswith("e1"):
                    ezafe = "e1"
                elif gw.endswith("1"):
                    ezafe = "1"
                if core in self.overrides:
                    base = self.overrides[core]
                    lead_p = sw[: len(sw) - len(sw.lstrip(_PUNCT_EDGE))]
                    trail_p = sw[len(sw.rstrip(_PUNCT_EDGE)) :]
                    if ezafe and not trail_p:
                        if base.endswith(("e", "A", "u", "i")):
                            base = base + ("ye1" if not base.endswith("ye") else "1")
                        else:
                            base = base + ("e1" if not base.endswith("e") else "1")
                    gw = f"{lead_p}{base}{trail_p}"
                pairs.append((sw, gw))
            return pairs

        # Safe fallback when ZWNJ compounds (like برزین‌مهر / بته‌جقه) split token count
        joined = " ".join(g2p_toks)
        fallback_subs = [
            (r"\bb/r/zin\s+mehr\b|\bberezin\s+mehr\b|\bb/rzin\s+mehr\b", "borzinmehr"),
            (r"\bf/rn/b/q\b|\bf/r/nb/q\b|\bfern/b/q\b", "f/r/nb/q"),
            (r"\bgoSnesp\b|\bgoSn/sb\b", "goSn/sp"),
            (r"\bd/r\s*yek\b", "d/rik"),
            (r"\bbote\s+jeqe\b|\bbote\s+joqe\b", "botejeqe"),
        ]
        for pat, rep in fallback_subs:
            joined = re.sub(pat, rep, joined)
        return [(g, g) for g in joined.split()]

    @staticmethod
    def ge2pe_to_piper_phonemes(pairs: List[Tuple[str, str]]) -> List[str]:
        out_chars: List[str] = []
        for idx, (sw, gw) in enumerate(pairs):
            trail_p = ""
            m_p = re.search(r"([،؛؟!.,…]+)$", sw)
            if m_p:
                trail_p = m_p.group(1).replace("،", ",").replace("؛", ";").replace("؟", "?")

            core = re.sub(r"[،؛؟!.,…«»\"'()—]+", "", gw)
            has_ezafe_conn = core.endswith("1")
            core = core.replace("1", "")
            if core.startswith(("@", "?")):
                core = core[1:]
            core = (
                core.replace("sh", "ʃ")
                .replace("zh", "ʒ")
                .replace("ch", "C")
                .replace("kh", "x")
                .replace("gh", "q")
            )

            syms: List[str] = []
            for ch in core:
                if ch == "/":
                    syms.append("a")
                elif ch in ("A", "a"):
                    syms.append("ɑ")
                elif ch == "u":
                    syms.extend(["u", "ː"])
                elif ch in ("S", "$", "ʃ"):
                    syms.append("ʃ")
                elif ch in ("Z", "ʒ"):
                    syms.append("ʒ")
                elif ch in ("C", "c"):
                    syms.extend(["t", "ʃ"])
                elif ch == "j":
                    syms.extend(["d", "ʒ"])
                elif ch == "g":
                    syms.append("ɡ")
                elif ch == "q":
                    syms.extend(["q", "1"])
                elif ch == "y":
                    syms.append("j")
                elif ch in ("@", "?"):
                    syms.append("ʔ")
                elif ch in "bcdefhiklmnoprstvwxz":
                    syms.append(ch)

            vowels = {"a", "ɑ", "e", "o", "i", "u"}
            v_indices = [k for k, s in enumerate(syms) if s in vowels]
            if len(v_indices) >= 2 and has_ezafe_conn:
                syms.insert(v_indices[-2], "ˈ")
            elif v_indices:
                syms.insert(v_indices[-1], "ˈ")

            out_chars.extend(syms)
            if trail_p:
                out_chars.extend(list(trail_p))
            if idx < len(pairs) - 1:
                out_chars.append(" ")
        return out_chars

    @staticmethod
    def ge2pe_to_f5_ipa(pairs: List[Tuple[str, str]], vocab_set: set) -> str:
        words: List[str] = []
        for sw, gw in pairs:
            trail_p = ""
            m_p = re.search(r"([،؛؟!.,…]+)$", sw)
            if m_p:
                trail_p = m_p.group(1).replace("،", ",").replace("؛", ";").replace("؟", "?")

            core = re.sub(r"[،؛؟!.,…«»\"'()—]+", "", gw).replace("1", "")
            core = (
                core.replace("sh", "ʃ")
                .replace("zh", "ʒ")
                .replace("ch", "C")
                .replace("kh", "x")
                .replace("gh", "q")
            )
            buf = []
            for ch in core:
                if ch == "/":
                    buf.append("æ")
                elif ch in ("A", "a"):
                    buf.append("ɒː")
                elif ch == "i":
                    buf.append("iː")
                elif ch == "u":
                    buf.append("uː")
                elif ch in ("S", "$", "ʃ"):
                    buf.append("ʃ")
                elif ch in ("Z", "ʒ"):
                    buf.append("ʒ")
                elif ch in ("C", "c"):
                    buf.append("tʃ")
                elif ch == "j":
                    buf.append("dʒ")
                elif ch == "g":
                    buf.append("ɡ")
                elif ch == "q":
                    buf.append("ɣ")
                elif ch == "r":
                    buf.append("ɾ")
                elif ch == "y":
                    buf.append("j")
                elif ch in ("@", "?"):
                    buf.append("ʔ")
                else:
                    buf.append(ch)
            w = "".join(buf) + trail_p
            w = "".join(c for c in w if c in vocab_set)
            if w:
                words.append(w)
        return " ".join(words)

    def synthesize(self, req: dict, emit_progress) -> dict:
        t0 = time.perf_counter()
        raw_text = req.get("text") or ""
        persona_id = req.get("persona") or "piper_mana_fast"
        if persona_id not in FA_PERSONAS:
            persona_id = "piper_mana_fast"
        p_cfg = FA_PERSONAS[persona_id]
        out_path = pathlib.Path(req["out_wav"])
        cards = req.get("cards") or []

        cleaned = clean_persian_tarot_prose(raw_text)
        if not cleaned:
            raise ValueError("متنی برای خوانش صوتی وجود ندارد.")

        mood = detect_spread_mood(cards)
        mood_prof = MOOD_PROFILES_FA.get(mood, MOOD_PROFILES_FA["balanced"])
        mood_fa = MOOD_LABELS_FA.get(mood, "متعادل")
        beats = split_into_beats(cleaned)
        total_b = max(1, len(beats))

        if p_cfg["engine"] == "piper":
            from piper.voice import SynthesisConfig

            emit_progress(10, "در حالِ بافتنِ صدای مانا…", f"حال‌وهوای {mood_fa}")
            sr = self.piper_sr
            chunks: List[np.ndarray] = []

            for i, b in enumerate(beats):
                pct = 14 + int(80 * (i / total_b))
                emit_progress(pct, f"روایتِ جملهٔ {_fa_num(i + 1)} از {_fa_num(total_b)}…", f"مانا · {mood_fa}")
                pairs = self.sentence_to_ge2pe_tokens(b["text"])
                ph = self.ge2pe_to_piper_phonemes(pairs)
                if not ph:
                    continue
                ids = self.piper.phonemes_to_ids(ph)

                l_scale = p_cfg["base_length_scale"] + mood_prof["len_delta"]
                n_scale = p_cfg["base_noise_scale"]
                if b["kind"] in ("shadow_tender", "closing"):
                    l_scale += 0.04
                    n_scale = 0.64
                elif b["kind"] == "question":
                    l_scale += 0.03
                    n_scale = 0.72
                elif b["kind"] == "hope_warm":
                    l_scale -= 0.02
                    n_scale = 0.70

                syn = SynthesisConfig(
                    length_scale=max(0.92, min(1.16, l_scale)),
                    noise_scale=n_scale,
                    noise_w_scale=p_cfg["base_noise_w"],
                )
                audio = self.piper.phoneme_ids_to_audio(ids, syn_config=syn).astype(np.float32)
                if len(audio) > 0:
                    chunks.append(audio)
                    p_ms = int(b["pause_ms"] * mood_prof["pause_scale"])
                    if p_ms > 0:
                        chunks.append(np.zeros(int(sr * p_ms / 1000.0), dtype=np.float32))

            full = np.concatenate(chunks) if chunks else np.zeros(int(sr * 0.2), dtype=np.float32)
            # Gentle peak normalization (-1.5 dBFS)
            pk = float(np.max(np.abs(full))) + 1e-9
            full = np.clip(full * (0.85 / pk), -1.0, 1.0).astype(np.float32)
        else:
            # High-Warmth Studio F5-TTS-Persian (Lazy-Loaded on demand)
            if self.f5 is None:
                emit_progress(8, "بارگذاریِ راویِ باکیفیتِ F5 روی کارت گرافیک…", "فقط در نخستین اجرا")
            else:
                emit_progress(10, "در حالِ بافتنِ صدایِ داستانیِ F5…", f"حال‌وهوای {mood_fa}")
            self._ensure_f5()

            ref_name = p_cfg.get("ref_file", "اروند.wav")
            ref_wav, ref_ipa = self.f5_refs.get(ref_name) or next(iter(self.f5_refs.values()))

            sr = 24000
            chunks = []
            TMP_DIR.mkdir(parents=True, exist_ok=True)
            tmp_sent = TMP_DIR / f"_f5_beat_{os.getpid()}.wav"

            for i, b in enumerate(beats):
                pct = 15 + int(80 * (i / total_b))
                emit_progress(pct, f"روایتِ داستانیِ جملهٔ {_fa_num(i + 1)} از {_fa_num(total_b)}…", f"F5 · {mood_fa}")
                pairs = self.sentence_to_ge2pe_tokens(b["text"])
                s_ipa = self.ge2pe_to_f5_ipa(pairs, self.f5_vocab)
                if not s_ipa.strip():
                    continue

                spd = p_cfg["base_speed"] + mood_prof["speed_delta"]
                if b["kind"] in ("shadow_tender", "closing"):
                    spd -= 0.04
                elif b["kind"] == "hope_warm":
                    spd += 0.02
                spd = max(0.95, min(1.12, spd))

                self.f5.synthesize(
                    s_ipa,
                    reference_audio=str(ref_wav),
                    reference_ipa=ref_ipa,
                    output=str(tmp_sent),
                    speed=spd,
                    remove_silence=False,
                    verbose=False,
                )
                w, sr = sf.read(str(tmp_sent))
                if w.ndim > 1:
                    w = w.mean(axis=1)
                nz = np.where(np.abs(w) > 0.012)[0]
                if len(nz) > 0:
                    w = w[max(0, nz[0] - int(sr * 0.03)) : min(len(w), nz[-1] + int(sr * 0.05))]
                w = cap_long_silences(w, sr, max_pause_sec=0.24, thresh=0.015)
                chunks.append(w.astype(np.float32))
                p_ms = int(b["pause_ms"] * mood_prof["pause_scale"])
                if p_ms > 0:
                    chunks.append(np.zeros(int(sr * p_ms / 1000.0), dtype=np.float32))

            try:
                if tmp_sent.exists():
                    tmp_sent.unlink()
            except Exception:
                pass
            full = np.concatenate(chunks) if chunks else np.zeros(int(sr * 0.2), dtype=np.float32)
            pk = float(np.max(np.abs(full))) + 1e-9
            full = np.clip(full * (0.86 / pk), -1.0, 1.0).astype(np.float32)

        emit_progress(97, "نهایی‌سازیِ صدا…", "")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out_path), full, sr, subtype="PCM_16")
        dur = round(len(full) / float(sr), 2)
        gen_sec = round(time.perf_counter() - t0, 2)
        return {
            "ok": True,
            "wav": str(out_path),
            "duration_sec": dur,
            "gen_sec": gen_sec,
            "mood": mood,
            "mood_fa": mood_fa,
            "persona": persona_id,
            "engine": p_cfg["engine"],
        }


def main() -> None:
    try:
        worker = PersianTarotTTSWorker()
        sys.stdout.write(
            json.dumps(
                {
                    "ready": True,
                    "device": "cuda" if worker.has_cuda else "cpu",
                    "piper_sr": worker.piper_sr,
                    "f5_available": (F5_DIR / "model.safetensors").exists(),
                    "overrides": len(worker.overrides),
                },
                ensure_ascii=False,
            )
            + "\n"
        )
        sys.stdout.flush()
    except Exception as e:
        sys.stdout.write(json.dumps({"ready": False, "error": str(e)}, ensure_ascii=False) + "\n")
        sys.stdout.flush()
        sys.exit(1)

    def emit_progress(pct: int, stage: str, detail: str = "") -> None:
        sys.stdout.write(
            json.dumps({"progress": True, "pct": int(pct), "stage": stage, "detail": detail}, ensure_ascii=False)
            + "\n"
        )
        sys.stdout.flush()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            cmd = req.get("cmd")
            if cmd == "ping":
                sys.stdout.write(json.dumps({"ok": True, "pong": True}) + "\n")
                sys.stdout.flush()
                continue
            if cmd == "warm_f5":
                worker._ensure_f5()
                sys.stdout.write(json.dumps({"ok": True, "f5_warm": True}) + "\n")
                sys.stdout.flush()
                continue
            if cmd == "unload_f5":
                worker.unload_f5()
                sys.stdout.write(json.dumps({"ok": True, "unloaded": True}) + "\n")
                sys.stdout.flush()
                continue
            if cmd == "quit":
                worker.unload_f5()
                break
            res = worker.synthesize(req, emit_progress)
            sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
            sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
