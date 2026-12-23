"""Persistent quiet CPU Kokoro-82M Storytelling TTS worker for Hasti Tarot.

Runs inside the existing read-aloud Python 3.11 environment (reusing kokoro-v1.0.onnx,
voices-v1.0.bin, and misaki G2P with zero duplicate model downloads) while forcing
CPUExecutionProvider so the laptop GPU stays cool and silent.

Communicates over line-delimited JSON on stdin/stdout.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

# Auto-prefer CUDA GPU when onnxruntime-gpu + CUDA are available; fall back cleanly to CPU
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import numpy as np
import soundfile as sf

try:
    import onnxruntime as ort
    ort.set_default_logger_severity(3)
    if "ONNX_PROVIDER" not in os.environ:
        avail_providers = ort.get_available_providers()
        if "CUDAExecutionProvider" in avail_providers:
            os.environ["ONNX_PROVIDER"] = "CUDAExecutionProvider"
        else:
            os.environ["ONNX_PROVIDER"] = "CPUExecutionProvider"
except Exception:
    os.environ.setdefault("ONNX_PROVIDER", "CPUExecutionProvider")

from kokoro_onnx import Kokoro


READ_ALOUD_MODELS = Path(r"C:\Users\msp\.gemini\config\skills\read-aloud\models")
MODEL_PATH = Path(os.environ.get("HASTI_KOKORO_MODEL", str(READ_ALOUD_MODELS / "kokoro-v1.0.onnx")))
VOICES_PATH = Path(os.environ.get("HASTI_KOKORO_VOICES", str(READ_ALOUD_MODELS / "voices-v1.0.bin")))

# Curated Hasti Tarot storytelling voice personas (style-vector blends)
PERSONAS: Dict[str, dict] = {
    "candlelit_mystic": {
        "label": "Candlelit Mystic (Warm British · Intimate)",
        "lang": "en-gb",
        "blend": [("bf_emma", 0.62), ("af_nicole", 0.38)],
        "soft_tint": "af_nicole",
        "warm_tint": "af_heart",
        "base_speed": 0.92,
    },
    "warm_confidante": {
        "label": "Warm Confidante (Affectionate · Human)",
        "lang": "en-us",
        "blend": [("af_bella", 0.55), ("af_heart", 0.45)],
        "soft_tint": "af_nicole",
        "warm_tint": "af_heart",
        "base_speed": 0.93,
    },
    "persian_sage": {
        "label": "Fireside Sage (Deep British Storyteller)",
        "lang": "en-gb",
        "blend": [("bm_george", 0.62), ("bm_fable", 0.38)],
        "soft_tint": "bm_fable",
        "warm_tint": "bm_george",
        "base_speed": 0.90,
    },
    "velvet_whisper": {
        "label": "Velvet Whisper (Soft Midnight Reflection)",
        "lang": "en-us",
        "blend": [("af_nicole", 0.68), ("bf_lily", 0.32)],
        "soft_tint": "af_nicole",
        "warm_tint": "bf_isabella",
        "base_speed": 0.88,
    },
}

# Spread-level macro emotional mood modifiers
MOOD_PROFILES: Dict[str, dict] = {
    "fire":       {"speed_delta": +0.02, "soft_bias": 0.00, "warm_bias": 0.10, "pause_scale": 0.96},
    "water":      {"speed_delta": -0.02, "soft_bias": 0.10, "warm_bias": 0.08, "pause_scale": 1.08},
    "air":        {"speed_delta": +0.00, "soft_bias": 0.04, "warm_bias": 0.00, "pause_scale": 1.04},
    "earth":      {"speed_delta": -0.03, "soft_bias": 0.05, "warm_bias": 0.06, "pause_scale": 1.05},
    "shadow":     {"speed_delta": -0.05, "soft_bias": 0.16, "warm_bias": 0.00, "pause_scale": 1.15},
    "ceremonial": {"speed_delta": -0.04, "soft_bias": 0.08, "warm_bias": 0.06, "pause_scale": 1.12},
    "balanced":   {"speed_delta":  0.00, "soft_bias": 0.04, "warm_bias": 0.04, "pause_scale": 1.00},
}

# Pre-Islamic Persian cultural pronunciation map (Misaki IPA overrides)
# Using standard IPA symbols present in Kokoro's phoneme vocabulary.
PERSIAN_IPA_MAP: List[Tuple[str, str]] = [
    (r"\bBurzen-Mihr\b", "bʊɹzɛn mɪə"),
    (r"\bPairidaeza\b", "paɪɹɪdeɪzɑ"),
    (r"\bAtashdan\b", "ɑtæʃdɑn"),
    (r"\bPersepolis\b", "pɚsɛpəlɪs"),
    (r"\bDamavand\b", "dæmɑvænd"),
    (r"\bAnahita\b", "ɑnɑhitɑ"),
    (r"\bGushnasp\b", "ɡʊʃnæsp"),
    (r"\bShahnameh\b", "ʃɑhnɑmɛ"),
    (r"\bFaravahar\b", "fæɹævæhɑɹ"),
    (r"\bSimurgh\b", "simʊɹɡ"),
    (r"\bFarnbag\b", "fɑɹnbɑɡ"),
    (r"\bNowruz\b", "noʊɹuz"),
    (r"\bMithra\b", "mɪθɹɑ"),
    (r"\bDaric\b", "dæɹɪk"),
    (r"\bBoteh\b", "boʊtɛ"),
    (r"\bHasti\b", "hæsti"),
    (r"\bAzar\b", "ɑzɑɹ"),
    (r"\bAsha\b", "ɑʃɑ"),
    (r"\bMehr\b", "mɛhɹ"),
]

# Emotional lexical cues for per-sentence storytelling inflection
SHADOW_CUES = re.compile(
    r"\b(reversed|shadow|caution|careful|hesitat\w*|fear\w*|grief|loss|burden|let go|release|"
    r"hidden|storm|delay\w*|doubt|wound\w*|block\w*|restless|silence|wait|pause|patient\w*|"
    r"protect\w*|gentle|tender|quiet\w*|struggle|tension|mirror|illusion|warning)\b",
    re.IGNORECASE,
)

WARM_CUES = re.compile(
    r"\b(joy|bloom\w*|light|warmth|courage|sacred fire|triumph|renew\w*|harmony|trust|"
    r"love|abundance|celebrat\w*|radiant|gift|bless\w*|spark|open\w*|clarity|hope|victory|"
    r"belonging|fulfillment|strength|grace|bright\w*)\b",
    re.IGNORECASE,
)


def clean_tarot_prose(text: str) -> str:
    """Clean Tarot narrative prose for natural spoken storytelling (zero math/LaTeX bloat)."""
    s = (text or "").replace("\r\n", "\n").replace("\r", "\n")

    # Strip decorative symbols & markdown formatting
    s = re.sub(r"[✦✧★☆◆◇•·►▸🔊❚■↻]+", " ", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"\1", s)
    s = s.replace("`", "")

    # Clean Minor Arcana redundant Roman numeral prefix: "X of Cups: Ten of Cups" -> "Ten of Cups"
    s = re.sub(
        r"\b(?:[IVX]{1,4})\s+of\s+(Cups|Wands|Swords|Pentacles)\s*:\s*",
        "",
        s,
        flags=re.IGNORECASE,
    )

    # Expand clean shorthand "(Rev)" -> "(reversed)"
    s = re.sub(r"\(\s*Rev\.?\s*\)", "(reversed)", s, flags=re.IGNORECASE)

    # Normalize curly quotes & typography while keeping expressive dashes/ellipses
    s = s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    s = s.replace("…", "...")
    s = re.sub(r"\s*↔\s*", " and ", s)
    s = re.sub(r"\s*→\s*", ", leading to ", s)

    # Collapse excessive whitespace inside lines, preserve paragraph breaks
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.split("\n")]
    out_paras: List[str] = []
    buf: List[str] = []
    for ln in lines:
        if not ln:
            if buf:
                out_paras.append(" ".join(buf))
                buf = []
        else:
            buf.append(ln)
    if buf:
        out_paras.append(" ".join(buf))

    return "\n\n".join(out_paras).strip()


def apply_persian_pronunciations(text: str, use_misaki: bool) -> str:
    """Inject Misaki inline IPA overrides (or phonetic spellings if Misaki unavailable)."""
    out = text
    if use_misaki:
        for pattern, ipa in PERSIAN_IPA_MAP:
            out = re.sub(
                pattern,
                lambda m, p=ipa: f"[{m.group(0)}](/{p}/)",
                out,
                flags=re.IGNORECASE,
            )
    else:
        fallback_map = [
            (r"\bBurzen-Mihr\b", "Boor-zen Meer"),
            (r"\bPairidaeza\b", "Pie-ree-day-zah"),
            (r"\bAtashdan\b", "Ah-tash-dahn"),
            (r"\bDamavand\b", "Dah-mah-vand"),
            (r"\bAnahita\b", "Ah-nah-hee-tah"),
            (r"\bSimurgh\b", "See-moorg"),
            (r"\bFarnbag\b", "Farn-bahg"),
            (r"\bGushnasp\b", "Goosh-nasp"),
            (r"\bBoteh\b", "Boh-teh"),
            (r"\bHasti\b", "Has-tee"),
            (r"\bAzar\b", "Ah-zar"),
            (r"\bAsha\b", "Ah-shah"),
        ]
        for pattern, repl in fallback_map:
            out = re.sub(pattern, repl, out, flags=re.IGNORECASE)
    return out


def split_story_beats(cleaned_text: str) -> List[dict]:
    """Break reading into expressive storytelling beats with sentence & clause pauses."""
    paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
    beats: List[dict] = []

    sent_splitter = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'(\[])")

    for p_idx, para in enumerate(paragraphs):
        sentences = [s.strip() for s in sent_splitter.split(para) if s.strip()]
        if not sentences:
            sentences = [para]

        for s_idx, sent in enumerate(sentences):
            is_para_end = s_idx == len(sentences) - 1
            # Further split long dramatic clauses on em-dash or ellipsis for audible breath
            sub_parts = re.split(r"(\s+—\s+|\.\.\.\s+)", sent)
            merged_subs: List[Tuple[str, str]] = []
            i = 0
            while i < len(sub_parts):
                chunk = sub_parts[i].strip()
                delim = sub_parts[i + 1] if i + 1 < len(sub_parts) else ""
                i += 2
                if not chunk:
                    continue
                if delim.strip() == "—":
                    merged_subs.append((chunk + ",", "dash"))
                elif "..." in delim:
                    merged_subs.append((chunk + ".", "ellipsis"))
                else:
                    merged_subs.append((chunk, "end"))

            if not merged_subs:
                merged_subs = [(sent, "end")]

            for sub_idx, (sub_text, break_kind) in enumerate(merged_subs):
                # Safety split if any single phrase exceeds ~260 chars
                if len(sub_text) > 260:
                    clauses = re.split(r"(?<=[,;:])\s+", sub_text)
                    cur = ""
                    for c in clauses:
                        if cur and len(cur) + len(c) + 1 > 240:
                            beats.append({
                                "text": cur.strip(),
                                "p_idx": p_idx,
                                "is_para_end": False,
                                "break_kind": "clause",
                            })
                            cur = c
                        else:
                            cur = f"{cur} {c}".strip() if cur else c
                    if cur:
                        beats.append({
                            "text": cur.strip(),
                            "p_idx": p_idx,
                            "is_para_end": is_para_end and (sub_idx == len(merged_subs) - 1),
                            "break_kind": break_kind,
                        })
                else:
                    beats.append({
                        "text": sub_text,
                        "p_idx": p_idx,
                        "is_para_end": is_para_end and (sub_idx == len(merged_subs) - 1),
                        "break_kind": break_kind,
                    })

    # Tag narrative arc role & emotional inflection on every beat
    total = len(beats)
    for idx, b in enumerate(beats):
        t = b["text"]
        is_q = t.rstrip('"\' )').endswith("?")
        shadow_hits = len(SHADOW_CUES.findall(t))
        warm_hits = len(WARM_CUES.findall(t))

        if idx == 0:
            emotion = "opening"
        elif idx == total - 1 and total > 1:
            emotion = "closing"
        elif is_q:
            emotion = "question"
        elif shadow_hits > warm_hits and shadow_hits >= 1:
            emotion = "shadow_tender"
        elif warm_hits > shadow_hits and warm_hits >= 1:
            emotion = "hope_warm"
        else:
            emotion = "narrative"

        b["emotion"] = emotion
        b["is_last"] = idx == total - 1

    return beats


class StorytellingKokoroEngine:
    def __init__(self) -> None:
        if not MODEL_PATH.exists() or not VOICES_PATH.exists():
            raise FileNotFoundError(
                f"Kokoro-82M files missing at {MODEL_PATH} / {VOICES_PATH}"
            )
        try:
            self.kokoro = Kokoro(str(MODEL_PATH), str(VOICES_PATH))
        except Exception:
            # Graceful fallback to CPUExecutionProvider if CUDA init ever fails
            os.environ["ONNX_PROVIDER"] = "CPUExecutionProvider"
            self.kokoro = Kokoro(str(MODEL_PATH), str(VOICES_PATH))
        provs = []
        try:
            provs = self.kokoro.sess.get_providers()
        except Exception:
            pass
        self.active_device = "cuda" if "CUDAExecutionProvider" in provs else "cpu"
        self._g2p_cache: Dict[str, object] = {}
        self._style_cache: Dict[str, np.ndarray] = {}

    def _get_style(self, voice_name: str) -> np.ndarray:
        if voice_name not in self._style_cache:
            self._style_cache[voice_name] = np.asarray(
                self.kokoro.get_voice_style(voice_name), dtype=np.float32
            )
        return self._style_cache[voice_name]

    def _get_g2p(self, lang: str):
        if lang in self._g2p_cache:
            return self._g2p_cache[lang]
        if lang not in ("en-us", "en-gb"):
            self._g2p_cache[lang] = None
            return None
        try:
            from misaki import en, espeak
            british = lang == "en-gb"
            fallback = espeak.EspeakFallback(british=british)
            g2p = en.G2P(trf=False, british=british, fallback=fallback)
            self._g2p_cache[lang] = g2p
            return g2p
        except Exception:
            self._g2p_cache[lang] = None
            return None

    def _phonemize_with_overrides(self, g2p, text: str) -> str:
        pattern = re.compile(r"\[([^\]]+)\]\((/[^/]+/)\)")
        parts: List[str] = []
        last = 0
        for m in pattern.finditer(text):
            before = text[last : m.start()]
            if before.strip():
                ph, _ = g2p(before)
                if ph.strip():
                    parts.append(ph.strip())
            override_ph = m.group(2).strip("/")
            if override_ph:
                parts.append(override_ph)
            last = m.end()
        tail = text[last:]
        if tail.strip():
            ph, _ = g2p(tail)
            if ph.strip():
                parts.append(ph.strip())
        joined = " ".join(parts)
        joined = re.sub(r"\s+([.,!?;:)\]])", r"\1", joined)
        joined = re.sub(r"([(\[])\s+", r"\1", joined)
        return joined.strip()

    def _build_persona_vector(self, persona_cfg: dict, soft_w: float, warm_w: float) -> np.ndarray:
        base = np.zeros_like(self._get_style("af_heart"), dtype=np.float32)
        total_w = 0.0
        for v_name, w in persona_cfg["blend"]:
            base = base + self._get_style(v_name) * float(w)
            total_w += float(w)
        if total_w > 0:
            base = base / total_w

        # Apply subtle emotional style-vector tinting
        soft_w = max(0.0, min(0.28, soft_w))
        warm_w = max(0.0, min(0.24, warm_w))
        vec = base
        if soft_w > 0.005:
            vec = (1.0 - soft_w) * vec + soft_w * self._get_style(persona_cfg["soft_tint"])
        if warm_w > 0.005:
            vec = (1.0 - warm_w) * vec + warm_w * self._get_style(persona_cfg["warm_tint"])
        return vec.astype(np.float32)

    @staticmethod
    def _smooth_edges(arr: np.ndarray, sr: int, fade_ms: float = 10.0) -> np.ndarray:
        n = len(arr)
        fade = min(int(sr * fade_ms / 1000.0), n // 4)
        if fade <= 1:
            return arr
        out = arr.copy()
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade, dtype=np.float32)))
        out[:fade] *= ramp
        out[-fade:] *= ramp[::-1]
        return out

    def synthesize(
        self,
        text: str,
        persona: str = "candlelit_mystic",
        mood: str = "balanced",
        speed_mult: float = 1.0,
        out_wav: str = "",
    ) -> dict:
        t0 = time.perf_counter()
        p_key = persona if persona in PERSONAS else "candlelit_mystic"
        m_key = mood if mood in MOOD_PROFILES else "balanced"
        p_cfg = PERSONAS[p_key]
        m_cfg = MOOD_PROFILES[m_key]

        cleaned = clean_tarot_prose(text)
        if not cleaned:
            raise ValueError("No speakable text remained after cleaning.")

        lang = p_cfg["lang"]
        g2p = self._get_g2p(lang)
        use_misaki = g2p is not None

        beats = split_story_beats(cleaned)
        segments: List[np.ndarray] = []
        sr = 24000
        emotion_counts: Dict[str, int] = {}

        # Small gentle lead-in breath so audio never clips on play
        segments.append(np.zeros(int(sr * 0.12), dtype=np.float32))

        emotion_labels = {
            "opening": "Opening",
            "shadow_tender": "Tender · Shadow",
            "hope_warm": "Warm · Hopeful",
            "question": "Reflective Question",
            "closing": "Closing Blessing",
            "narrative": "Storytelling",
        }
        total_beats = max(1, len(beats))
        sys.stdout.write(json.dumps({
            "progress": True,
            "pct": 18,
            "stage": f"Choreographing {total_beats} storytelling beats…",
            "detail": f"{m_key.capitalize()} mood",
        }, ensure_ascii=False) + "\n")
        sys.stdout.flush()

        for beat_idx, beat in enumerate(beats, 1):
            emo = beat["emotion"]
            emotion_counts[emo] = emotion_counts.get(emo, 0) + 1

            # Per-beat emotional prosody modulation
            emo_speed = 0.0
            soft_w = m_cfg["soft_bias"]
            warm_w = m_cfg["warm_bias"]
            base_pause = 0.36

            if emo == "opening":
                emo_speed = -0.03
                warm_w += 0.06
                base_pause = 0.48
            elif emo == "shadow_tender":
                emo_speed = -0.06
                soft_w += 0.16
                base_pause = 0.52
            elif emo == "hope_warm":
                emo_speed = +0.02
                warm_w += 0.14
                soft_w = max(0.0, soft_w - 0.04)
                base_pause = 0.38
            elif emo == "question":
                emo_speed = -0.04
                soft_w += 0.10
                base_pause = 0.62
            elif emo == "closing":
                emo_speed = -0.05
                soft_w += 0.08
                warm_w += 0.08
                base_pause = 0.40

            beat_speed = (p_cfg["base_speed"] + m_cfg["speed_delta"] + emo_speed) * float(speed_mult)
            beat_speed = max(0.76, min(1.08, beat_speed))

            voice_vec = self._build_persona_vector(p_cfg, soft_w=soft_w, warm_w=warm_w)
            phrase = apply_persian_pronunciations(beat["text"], use_misaki=use_misaki)

            if use_misaki:
                phonemes = self._phonemize_with_overrides(g2p, phrase)
                phonemes = self.kokoro.tokenizer.known(phonemes).strip()
                if not phonemes:
                    continue
                samples, sr = self.kokoro.create(
                    phonemes,
                    voice=voice_vec,
                    speed=beat_speed,
                    is_phonemes=True,
                    trim=True,
                )
            else:
                samples, sr = self.kokoro.create(
                    phrase,
                    voice=voice_vec,
                    speed=beat_speed,
                    lang=lang,
                    trim=True,
                )

            arr = np.asarray(samples, dtype=np.float32)
            if arr.ndim > 1:
                arr = arr.mean(axis=1)
            if len(arr) == 0:
                continue

            segments.append(self._smooth_edges(arr, sr, fade_ms=10.0))

            if not beat["is_last"]:
                bk = beat["break_kind"]
                if bk == "dash":
                    pause_sec = 0.24 * m_cfg["pause_scale"]
                elif bk == "ellipsis":
                    pause_sec = 0.36 * m_cfg["pause_scale"]
                elif bk == "clause":
                    pause_sec = 0.16 * m_cfg["pause_scale"]
                elif beat["is_para_end"]:
                    pause_sec = max(base_pause + 0.28, 0.72) * m_cfg["pause_scale"]
                else:
                    pause_sec = base_pause * m_cfg["pause_scale"]
                segments.append(np.zeros(int(sr * pause_sec), dtype=np.float32))

            beat_pct = 18 + int(76 * (beat_idx / total_beats))
            sys.stdout.write(json.dumps({
                "progress": True,
                "pct": min(94, beat_pct),
                "stage": f"Voicing beat {beat_idx} of {total_beats}…",
                "detail": emotion_labels.get(emo, "Storytelling"),
            }, ensure_ascii=False) + "\n")
            sys.stdout.flush()

        # Soft trailing silence so music swells back gently
        segments.append(np.zeros(int(sr * 0.25), dtype=np.float32))

        sys.stdout.write(json.dumps({
            "progress": True,
            "pct": 96,
            "stage": "Mastering candlelit audio…",
            "detail": "Warm leveling",
        }, ensure_ascii=False) + "\n")
        sys.stdout.flush()

        if len(segments) <= 2:
            raise ValueError("Synthesis produced no audio samples.")

        audio = np.concatenate(segments)

        # Warm gentle peak normalization (-1.5 dB ceiling)
        peak = float(np.max(np.abs(audio)))
        if peak > 0.01:
            target_peak = 0.85
            if peak > target_peak or peak < 0.45:
                audio = audio * (target_peak / peak)

        out_path = Path(out_wav)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out_path), audio, sr, subtype="PCM_16")

        gen_sec = round(time.perf_counter() - t0, 2)
        duration_sec = round(len(audio) / float(sr), 2)

        return {
            "ok": True,
            "wav": str(out_path),
            "persona": p_key,
            "persona_label": p_cfg["label"],
            "mood": m_key,
            "beats": len(beats),
            "emotions": emotion_counts,
            "duration_sec": duration_sec,
            "gen_sec": gen_sec,
            "sample_rate": sr,
            "device": self.active_device,
        }


def main() -> None:
    try:
        engine = StorytellingKokoroEngine()
        sys.stdout.write(json.dumps({
            "ready": True,
            "engine": "kokoro-82m-storyteller",
            "device": engine.active_device,
        }) + "\n")
        sys.stdout.flush()
    except Exception as exc:
        sys.stdout.write(json.dumps({"ready": False, "error": str(exc)}) + "\n")
        sys.stdout.flush()
        sys.exit(1)

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        if line == "__QUIT__":
            break
        try:
            req = json.loads(line)
            res = engine.synthesize(
                text=req.get("text", ""),
                persona=req.get("persona", "candlelit_mystic"),
                mood=req.get("mood", "balanced"),
                speed_mult=float(req.get("speed", 1.0)),
                out_wav=req["out_wav"],
            )
            sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
            sys.stdout.flush()
        except Exception as exc:
            sys.stdout.write(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
