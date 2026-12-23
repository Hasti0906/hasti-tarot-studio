"""Local Offline Emotional Storytelling TTS Bridge for Hasti Tarot (Phase 2C).

Manages a lazy, quiet-CPU Kokoro-82M worker process reusing the existing
read-aloud installation (0 MB extra downloads, 0% GPU fan spin) and returns
in-memory WAV audio bytes to run_game.py's /api/tts endpoint.
"""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import threading
import uuid
from typing import Callable, Dict, Optional, Tuple

import narrator_tts_fa


GAME_DIR = pathlib.Path(__file__).resolve().parent
WORKER_SCRIPT = GAME_DIR / "tts_worker.py"
TMP_DIR = GAME_DIR / "models" / "tts_tmp"

READ_ALOUD_DIR = pathlib.Path(r"C:\Users\msp\.gemini\config\skills\read-aloud")
READ_ALOUD_PYTHON = READ_ALOUD_DIR / ".venv" / "Scripts" / "python.exe"
KOKORO_MODEL = READ_ALOUD_DIR / "models" / "kokoro-v1.0.onnx"
KOKORO_VOICES = READ_ALOUD_DIR / "models" / "voices-v1.0.bin"

PERSONA_LIST = [
    {
        "id": "candlelit_mystic",
        "label": "Candlelit Mystic (Warm British · Intimate)",
        "desc": "62% Emma + 38% Nicole — gentle British storybook cadence with soft candlelit warmth",
    },
    {
        "id": "warm_confidante",
        "label": "Warm Confidante (Affectionate · Human)",
        "desc": "55% Bella + 45% Heart — expressive, empathetic close-friend tone",
    },
    {
        "id": "persian_sage",
        "label": "Fireside Sage (Deep British Storyteller)",
        "desc": "62% George + 38% Fable — rich, poetic fireside male narration",
    },
    {
        "id": "velvet_whisper",
        "label": "Velvet Whisper (Soft Midnight Reflection)",
        "desc": "68% Nicole + 32% Lily — hushed, calm late-night intimacy",
    },
]

_LOCK = threading.Lock()
_PROC: Optional[subprocess.Popen] = None
_ACTIVE_DEVICE: str = "auto"


def _detect_cuda_badge() -> Tuple[bool, str]:
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            return True, ("RTX 4060 GPU" if "4060" in name else "CUDA GPU")
    except Exception:
        pass
    return False, "CPU"


def is_tts_available() -> bool:
    return (
        READ_ALOUD_PYTHON.exists()
        and KOKORO_MODEL.exists()
        and KOKORO_VOICES.exists()
        and WORKER_SCRIPT.exists()
    )


def get_tts_status() -> dict:
    avail = is_tts_available()
    running = _PROC is not None and _PROC.poll() is None
    has_cuda, gpu_badge = _detect_cuda_badge()
    if _ACTIVE_DEVICE == "cpu":
        dev_badge = "CPU"
    elif _ACTIVE_DEVICE == "cuda":
        dev_badge = gpu_badge
    else:
        dev_badge = gpu_badge if has_cuda else "CPU"
    return {
        "available": avail,
        "warm": running,
        "device": _ACTIVE_DEVICE if _ACTIVE_DEVICE != "auto" else ("cuda" if has_cuda else "cpu"),
        "device_badge": dev_badge,
        "engine": f"Kokoro-82M Emotional Storyteller ({dev_badge} · Reused Local Model)",
        "default_persona": "candlelit_mystic",
        "personas": PERSONA_LIST,
        "missing_reason": None if avail else "Local read-aloud Kokoro-82M files not found.",
        "fa": narrator_tts_fa.get_fa_tts_status(),
    }


def _ensure_worker_locked() -> subprocess.Popen:
    global _PROC, _ACTIVE_DEVICE
    if _PROC is not None and _PROC.poll() is None:
        return _PROC

    if not is_tts_available():
        raise RuntimeError(
            "Local Kokoro-82M TTS files were not found in C:\\Users\\msp\\.gemini\\config\\skills\\read-aloud."
        )

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.pop("ONNX_PROVIDER", None)  # Let tts_worker auto-select CUDA GPU with CPU fallback
    env["OMP_NUM_THREADS"] = "4"
    env["PYTHONUTF8"] = "1"
    env["HASTI_KOKORO_MODEL"] = str(KOKORO_MODEL)
    env["HASTI_KOKORO_VOICES"] = str(KOKORO_VOICES)

    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    proc = subprocess.Popen(
        [str(READ_ALOUD_PYTHON), str(WORKER_SCRIPT)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        bufsize=1,
        env=env,
        creationflags=creationflags,
    )

    ready_line = proc.stdout.readline() if proc.stdout else ""
    if not ready_line:
        err = (proc.stderr.read() if proc.stderr else "").strip()
        proc.kill()
        raise RuntimeError(f"Kokoro TTS worker failed to start: {err[:300]}")

    info = json.loads(ready_line)
    if not info.get("ready"):
        proc.kill()
        raise RuntimeError(f"Kokoro TTS worker init error: {info.get('error', 'unknown')}")

    _ACTIVE_DEVICE = str(info.get("device") or "cpu")
    _PROC = proc
    return _PROC


def warm_en_tts_worker() -> dict:
    """Pre-load the English Kokoro-82M voice worker."""
    with _LOCK:
        _ensure_worker_locked()
    return get_tts_status()


def stop_en_tts_worker() -> None:
    """Stop only the English Kokoro-82M voice worker (leaves Persian TTS untouched)."""
    global _PROC
    with _LOCK:
        proc = _PROC
        _PROC = None
        if proc is not None and proc.poll() is None:
            try:
                if proc.stdin:
                    proc.stdin.write("__QUIT__\n")
                    proc.stdin.flush()
                proc.wait(timeout=2.5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass


def stop_tts_worker() -> None:
    narrator_tts_fa.stop_fa_tts_worker()
    stop_en_tts_worker()


def infer_spread_mood(payload: dict) -> str:
    """Infer emotional storytelling mood from the spread's dominant element & reversals."""
    explicit = (payload.get("mood") or "").strip().lower()
    if explicit in ("fire", "water", "air", "earth", "shadow", "ceremonial", "balanced"):
        return explicit

    cards = payload.get("cards") or []
    if not cards:
        return "balanced"

    total = len(cards)
    rev_count = sum(1 for c in cards if c.get("is_reversed"))
    major_count = sum(1 for c in cards if str(c.get("suit", "")).lower().startswith("major"))

    if rev_count >= max(1, (total + 1) // 2) and total >= 2:
        return "shadow"
    if major_count >= max(2, (total + 1) // 2):
        return "ceremonial"

    counts: Dict[str, int] = {"fire": 0, "water": 0, "air": 0, "earth": 0}
    for c in cards:
        el = str(c.get("element", "")).strip().lower()
        if el in counts:
            counts[el] += 1

    top_el, top_n = max(counts.items(), key=lambda kv: kv[1])
    if top_n > 0:
        return top_el
    return "balanced"


def synthesize_tarot_audio(
    payload: dict,
    progress_cb: Optional[Callable[[int, str, str], None]] = None,
) -> Tuple[bytes, dict]:
    """Synthesize expressive Tarot storytelling speech (EN Kokoro or FA Piper/F5)."""
    lang = str(payload.get("lang") or "en").strip().lower()
    if lang == "fa":
        return narrator_tts_fa.synthesize_persian_audio(payload, progress_cb=progress_cb)

    text = (payload.get("text") or "").strip()
    if not text:
        raise ValueError("No text provided for narration.")

    def emit(pct: int, stage: str, detail: str = "") -> None:
        if progress_cb:
            try:
                progress_cb(int(pct), str(stage), str(detail))
            except Exception:
                pass

    persona = (payload.get("persona") or "candlelit_mystic").strip()
    mood = infer_spread_mood(payload)
    speed = float(payload.get("speed") or 1.0)
    speed = max(0.80, min(1.15, speed))

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    tmp_wav = TMP_DIR / f"narration_{uuid.uuid4().hex}.wav"

    try:
        with _LOCK:
            was_warm = _PROC is not None and _PROC.poll() is None
            _, dev_badge = _detect_cuda_badge()
            if not was_warm:
                emit(6, "Awakening Kokoro-82M voice engine…", f"{dev_badge} · first run")
            else:
                emit(10, "Preparing storytelling cadence…", f"{mood.capitalize()} mood")

            proc = _ensure_worker_locked()
            if not was_warm:
                emit(15, "Preparing storytelling cadence…", f"{mood.capitalize()} mood")

            req = {
                "text": text,
                "persona": persona,
                "mood": mood,
                "speed": speed,
                "out_wav": str(tmp_wav),
            }
            assert proc.stdin is not None and proc.stdout is not None
            proc.stdin.write(json.dumps(req, ensure_ascii=False) + "\n")
            proc.stdin.flush()

            meta = None
            while True:
                resp_line = proc.stdout.readline()
                if not resp_line:
                    break
                msg = json.loads(resp_line)
                if msg.get("progress"):
                    emit(msg.get("pct", 50), msg.get("stage", "Voicing…"), msg.get("detail", ""))
                    continue
                meta = msg
                break

        if meta is None:
            stop_tts_worker()
            raise RuntimeError("TTS worker exited unexpectedly during synthesis.")

        if not meta.get("ok"):
            raise RuntimeError(meta.get("error") or "TTS synthesis failed.")

        emit(99, "Ready to speak…", f"{meta.get('duration_sec', 0)}s")
        wav_bytes = tmp_wav.read_bytes()
        return wav_bytes, meta
    finally:
        try:
            tmp_wav.unlink(missing_ok=True)
        except OSError:
            pass
