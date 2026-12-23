"""Local Offline Persian (فارسی) Storytelling TTS Bridge for Hasti Tarot (Phase 4).

Manages a lazy persistent worker (tts_worker_fa.py) inside the isolated D:/.../models/venv_fa_tts
Python 3.11 environment:
  - Default Fast Voice: Mana-Persian-Piper + Homo-GE2PE (~2.6s warm, 0.05 GB VRAM)
  - Optional High-Warmth Studio Voices: F5-TTS-Persian + Homo-GE2PE (lazy-loaded on demand,
    1.97 GB VRAM — coexists with Flan-T5 + TranslateGemma-4B on RTX 4060!)
"""

from __future__ import annotations

import atexit
import json
import os
import pathlib
import subprocess
import threading
import uuid
from typing import Callable, Optional, Tuple

GAME_DIR = pathlib.Path(__file__).resolve().parent
WORKER_FA_SCRIPT = GAME_DIR / "tts_worker_fa.py"
VENV_FA_PYTHON = GAME_DIR / "models" / "venv_fa_tts" / "Scripts" / "python.exe"
MODELS_FA = GAME_DIR / "models" / "tts_fa"
PIPER_ONNX = MODELS_FA / "mana_piper" / "fa_IR-mana-medium.onnx"
G2P_MARKER = MODELS_FA / "ava_cache" / "homo-ge2pe" / "9587f1e7966e41eaa0c514453cff7fb89db3473e" / ".complete"
F5_CKPT = MODELS_FA / "f5_persian_ipa" / "model.safetensors"
TMP_DIR = GAME_DIR / "models" / "tts_tmp"

FA_PERSONA_LIST = [
    {
        "id": "piper_mana_fast",
        "engine": "piper",
        "label": "مانا · سریع و سبک (Piper · ۲.۶ ثانیه)",
        "desc": "صدای روشن و سریعِ مانا روی CPU (۰.۰۵ گیگ VRAM)",
    },
    {
        "id": "f5_arvand_calm",
        "engine": "f5",
        "label": "راویِ آرامِ شبانه (F5 · باکیفیت و انسانی)",
        "desc": "صدای گرم و سینماییِ F5-TTS (حدود ۱۳ ثانیه · ۱.۹۷ گیگ VRAM)",
    },
    {
        "id": "f5_poetic_story",
        "engine": "f5",
        "label": "راویِ شاعرانه (F5 · لحنِ قصه‌گو)",
        "desc": "روایتِ داستانیِ شاعرانه با F5-TTS (حدود ۱۳ ثانیه · ۱.۹۷ گیگ VRAM)",
    },
]

_LOCK = threading.Lock()
_PROC: Optional[subprocess.Popen] = None
_ACTIVE_DEVICE: str = "auto"
_F5_WARM: bool = False


def _detect_cuda_badge() -> Tuple[bool, str]:
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            return True, ("RTX 4060 GPU" if "4060" in name else "CUDA GPU")
    except Exception:
        pass
    return False, "CPU"


def is_fa_tts_available() -> bool:
    return (
        VENV_FA_PYTHON.exists()
        and WORKER_FA_SCRIPT.exists()
        and PIPER_ONNX.exists()
        and G2P_MARKER.exists()
    )


def get_fa_tts_status() -> dict:
    avail = is_fa_tts_available()
    has_f5 = F5_CKPT.exists()
    running = _PROC is not None and _PROC.poll() is None
    has_cuda, gpu_badge = _detect_cuda_badge()
    dev_badge = gpu_badge if (has_cuda and _ACTIVE_DEVICE != "cpu") else "CPU"
    personas = [p for p in FA_PERSONA_LIST if p["engine"] == "piper" or has_f5]
    return {
        "available": avail,
        "warm": running,
        "f5_available": has_f5,
        "f5_warm": bool(running and _F5_WARM),
        "device": _ACTIVE_DEVICE if _ACTIVE_DEVICE != "auto" else ("cuda" if has_cuda else "cpu"),
        "device_badge": dev_badge,
        "default_persona": "piper_mana_fast",
        "personas": personas,
        "missing_reason": None if avail else "Local Persian TTS worker/models not found on D: drive.",
    }


def _ensure_worker_locked() -> subprocess.Popen:
    global _PROC, _ACTIVE_DEVICE
    if _PROC is not None and _PROC.poll() is None:
        return _PROC

    if not is_fa_tts_available():
        raise RuntimeError("Local Persian TTS files were not found in models/tts_fa/.")

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["HF_HUB_OFFLINE"] = "1"
    env["HF_HOME"] = str(MODELS_FA / "hf_cache")
    env["OMP_NUM_THREADS"] = "4"

    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    proc = subprocess.Popen(
        [str(VENV_FA_PYTHON), str(WORKER_FA_SCRIPT)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        bufsize=1,
        env=env,
        creationflags=creationflags,
    )

    ready_line = ""
    assert proc.stdout is not None
    while True:
        line = proc.stdout.readline()
        if not line:
            break
        s = line.strip()
        if s.startswith("{") and s.endswith("}"):
            ready_line = s
            break

    if not ready_line:
        err = (proc.stderr.read() if proc.stderr else "").strip()
        proc.kill()
        raise RuntimeError(f"Persian TTS worker failed to start: {err[:350]}")

    info = json.loads(ready_line)
    if not info.get("ready"):
        proc.kill()
        raise RuntimeError(f"Persian TTS worker init error: {info.get('error', 'unknown')}")

    _ACTIVE_DEVICE = str(info.get("device") or "cpu")
    _PROC = proc
    return _PROC


def warm_fa_tts_worker() -> dict:
    """Pre-load the Persian Homo-GE2PE + Mana Piper worker."""
    with _LOCK:
        _ensure_worker_locked()
    return get_fa_tts_status()


def warm_f5_gpu() -> dict:
    """Pre-load optional F5-TTS-Persian into GPU VRAM inside the Persian TTS worker."""
    global _F5_WARM
    if not F5_CKPT.exists():
        raise RuntimeError("F5-TTS-Persian checkpoint not found on disk.")
    with _LOCK:
        proc = _ensure_worker_locked()
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write(json.dumps({"cmd": "warm_f5"}) + "\n")
        proc.stdin.flush()
        resp = None
        while True:
            line = proc.stdout.readline()
            if not line:
                break
            s = line.strip()
            if not (s.startswith("{") and s.endswith("}")):
                continue
            msg = json.loads(s)
            if msg.get("progress"):
                continue
            resp = msg
            break
        if resp is None or not resp.get("ok"):
            raise RuntimeError((resp or {}).get("error") or "Failed to warm up F5-TTS-Persian.")
        _F5_WARM = True
    return get_fa_tts_status()


def unload_f5_gpu() -> None:
    """Ask running Persian worker to release F5-TTS VRAM cleanly (e.g. before Qwen2.5-7B)."""
    global _F5_WARM
    with _LOCK:
        proc = _PROC
        if proc is not None and proc.poll() is None and proc.stdin and proc.stdout:
            try:
                proc.stdin.write(json.dumps({"cmd": "unload_f5"}) + "\n")
                proc.stdin.flush()
                while True:
                    line = proc.stdout.readline()
                    if not line:
                        break
                    s = line.strip()
                    if s.startswith("{") and s.endswith("}"):
                        break
            except Exception:
                pass
        _F5_WARM = False


def stop_fa_tts_worker() -> None:
    global _PROC, _F5_WARM
    with _LOCK:
        proc = _PROC
        _PROC = None
        _F5_WARM = False
        if proc is not None and proc.poll() is None:
            try:
                if proc.stdin:
                    proc.stdin.write(json.dumps({"cmd": "quit"}) + "\n")
                    proc.stdin.flush()
                proc.wait(timeout=3.0)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass


atexit.register(stop_fa_tts_worker)


def synthesize_persian_audio(
    payload: dict,
    progress_cb: Optional[Callable[[int, str, str], None]] = None,
) -> Tuple[bytes, dict]:
    """Synthesize Persian Tarot storytelling speech and return (wav_bytes, metadata)."""
    text = (payload.get("text") or "").strip()
    if not text:
        raise ValueError("متنی برای خوانش صوتی ارسال نشده است.")

    def emit(pct: int, stage: str, detail: str = "") -> None:
        if progress_cb:
            try:
                progress_cb(int(pct), str(stage), str(detail))
            except Exception:
                pass

    persona = (payload.get("persona") or "piper_mana_fast").strip()
    cards = payload.get("cards") or []
    is_f5 = persona.startswith("f5_")

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    tmp_wav = TMP_DIR / f"narration_fa_{uuid.uuid4().hex}.wav"

    try:
        with _LOCK:
            was_warm = _PROC is not None and _PROC.poll() is None
            if not was_warm:
                emit(6, "بیدار کردنِ موتورِ گویندهٔ فارسی…", "Homo-GE2PE + Piper · نخستین اجرا")
            else:
                emit(8, "آماده‌سازیِ لحنِ داستانی…" if not is_f5 else "آماده‌سازیِ راویِ باکیفیتِ F5…", "")

            proc = _ensure_worker_locked()
            req = {
                "text": text,
                "persona": persona,
                "cards": cards,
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
                s = resp_line.strip()
                if not (s.startswith("{") and s.endswith("}")):
                    # Ignore stray library stdout logs (e.g. f5-tts vocos/ref prints)
                    continue
                msg = json.loads(s)
                if msg.get("progress"):
                    emit(msg.get("pct", 50), msg.get("stage", "در حالِ روایت…"), msg.get("detail", ""))
                    continue
                meta = msg
                break

        if meta is None:
            stop_fa_tts_worker()
            raise RuntimeError("موتورِ گویندهٔ فارسی به‌طور غیرمنتظره متوقف شد.")

        if not meta.get("ok"):
            raise RuntimeError(meta.get("error") or "تولیدِ صدای فارسی ناموفق بود.")

        if is_f5:
            global _F5_WARM
            _F5_WARM = True

        emit(99, "آمادهٔ پخش…", f"{meta.get('duration_sec', 0)}s")
        wav_bytes = tmp_wav.read_bytes()
        return wav_bytes, meta
    finally:
        try:
            tmp_wav.unlink(missing_ok=True)
        except OSError:
            pass
