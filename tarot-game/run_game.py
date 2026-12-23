"""Multi-threaded local HTTP server (with HTTP Range streaming + Local LLM & TTS APIs) for Hasti Tarot Game.

Serves tarot-studio/ on http://127.0.0.1:8765 and exposes 100% local offline API endpoints:
  - GET  /api/llm/status  -> checks local seq2seq / optional LLM translator readiness
  - POST /api/narrate     -> weaves a warm, human-like English tarot reading
  - GET  /api/tts/status  -> checks local Kokoro-82M storytelling voice personas
  - POST /api/tts         -> synthesizes emotional storytelling narration (audio/wav)
"""

import argparse
import http.server
import json
import mimetypes
import os
import pathlib
import re
import sys
import threading
import time
import urllib.parse
import webbrowser

GAME_DIR = pathlib.Path(__file__).resolve().parent
STUDIO_ROOT = GAME_DIR.parent
if str(GAME_DIR) not in sys.path:
    sys.path.insert(0, str(GAME_DIR))

import storyteller
import narrator_tts
import narrator_tts_fa
import translator_fa

# Lightweight thread-safe progress store for live UI progress bars
_PROGRESS_LOCK = threading.Lock()
_PROGRESS_JOBS = {}

# Model warm-up / cool-down serialization lock
_MODEL_ACTION_LOCK = threading.Lock()
_MODEL_BUSY = {"busy": False, "action": None, "model_id": None}


def _get_models_status():
    """Return unified Cold/Warm status for all local AI models (core + optional)."""
    llm_st = storyteller.get_llm_status()
    tts_st = narrator_tts.get_tts_status()
    fa_tr = llm_st.get("fa_translator") or {}
    fa_tts = tts_st.get("fa") or {}

    has_cuda = bool(llm_st.get("cuda_available"))
    gpu_badge = llm_st.get("device_badge") or ("CUDA GPU" if has_cuda else "CPU")

    models = [
        {
            "id": "flan_t5_cpu",
            "name_en": "Flan-T5 Tarot Storyteller",
            "name_fa": "راویِ اصلیِ تاروت (Flan-T5)",
            "role_en": "Core Storyteller (250M)",
            "role_fa": "روایت‌گرِ اصلیِ کارت‌ها",
            "available": bool(llm_st.get("flan_t5_ready")),
            "warm": bool(llm_st.get("flan_t5_warm")),
            "in_warm_all": True,
            "group": "core",
            "device_badge": gpu_badge if has_cuda else "CPU",
            "vram_est": "~0.5 GB" if has_cuda else "CPU RAM",
        },
        {
            "id": "translator_fa",
            "name_en": "TranslateGemma-4B Hasti LoRA" if fa_tr.get("backend") == "lora_gpu" else "IRIS-Translate-1.0",
            "name_fa": "مترجمِ فارسیِ هستی (TranslateGemma-4B)" if fa_tr.get("backend") == "lora_gpu" else "مترجمِ فارسی (IRIS-1.0)",
            "role_en": "Persian Literary Translator",
            "role_fa": "برگردانِ ادبیِ انگلیسی به فارسی",
            "available": bool(fa_tr.get("available")),
            "warm": bool(fa_tr.get("warm")),
            "in_warm_all": True,
            "group": "core",
            "device_badge": fa_tr.get("device_badge") or "CPU",
            "vram_est": "~3.25 GB" if fa_tr.get("backend") == "lora_gpu" else "CPU RAM",
        },
        {
            "id": "tts_en",
            "name_en": "Kokoro-82M Voice",
            "name_fa": "گویندهٔ انگلیسی (Kokoro-82M)",
            "role_en": "English Storytelling Voice",
            "role_fa": "صدای روایتِ انگلیسی",
            "available": bool(tts_st.get("available")),
            "warm": bool(tts_st.get("warm")),
            "in_warm_all": True,
            "group": "core",
            "device_badge": tts_st.get("device_badge") or "CPU",
            "vram_est": "~0.45 GB" if has_cuda else "CPU RAM",
        },
        {
            "id": "tts_fa_piper",
            "name_en": "Mana Piper + Homo-GE2PE",
            "name_fa": "گویندهٔ سریعِ فارسی (مانا · Piper)",
            "role_en": "Persian Fast Voice",
            "role_fa": "صدای سریع و سبکِ فارسی",
            "available": bool(fa_tts.get("available")),
            "warm": bool(fa_tts.get("warm")),
            "in_warm_all": True,
            "group": "core",
            "device_badge": fa_tts.get("device_badge") or "CPU",
            "vram_est": "~0.05 GB",
        },
        {
            "id": "tts_fa_f5",
            "name_en": "F5-TTS Persian Studio",
            "name_fa": "گویندهٔ استودیوییِ فارسی (F5-TTS)",
            "role_en": "Optional High-Warmth Persian Voice",
            "role_fa": "صدای گرم و سینماییِ فارسی (اختیاری)",
            "available": bool(fa_tts.get("available") and fa_tts.get("f5_available")),
            "warm": bool(fa_tts.get("f5_warm")),
            "in_warm_all": False,
            "group": "optional",
            "device_badge": gpu_badge if has_cuda else "CPU",
            "vram_est": "~2.0 GB",
        },
        {
            "id": "qwen25_7b_gpu",
            "name_en": "Qwen2.5-7B Instruct",
            "name_fa": "مدلِ سنگینِ Qwen2.5-7B (مقایسه)",
            "role_en": "Optional Heavy Compare Model · Outside Warm All",
            "role_fa": "مدلِ سنگینِ اختیاری · خارج از «گرم کردنِ همه»",
            "available": bool(llm_st.get("qwen7b_ready")),
            "warm": bool(llm_st.get("llama_running")),
            "in_warm_all": False,
            "group": "optional",
            "exclusive_heavy": True,
            "device_badge": gpu_badge if has_cuda else "CPU",
            "vram_est": "~5.0 GB",
        },
    ]

    core_avail = [m for m in models if m["in_warm_all"] and m["available"]]
    core_warm = [m for m in core_avail if m["warm"]]
    all_avail = [m for m in models if m["available"]]
    all_warm = [m for m in all_avail if m["warm"]]

    return {
        "ok": True,
        "cuda_available": has_cuda,
        "device_badge": gpu_badge,
        "busy": bool(_MODEL_BUSY["busy"]),
        "busy_action": _MODEL_BUSY["action"],
        "busy_model_id": _MODEL_BUSY["model_id"],
        "core_warm_count": len(core_warm),
        "core_total_count": len(core_avail),
        "warm_count": len(all_warm),
        "total_available": len(all_avail),
        "models": models,
    }


def _warm_single_model(model_id: str) -> None:
    if model_id == "flan_t5_cpu":
        storyteller.warm_flan_t5()
    elif model_id == "translator_fa":
        # Protect 8 GB VRAM if heavy Qwen2.5-7B is running
        if storyteller.get_llm_status().get("llama_running"):
            storyteller.stop_llama_server()
        translator_fa.warm_fa_translator()
    elif model_id == "tts_en":
        narrator_tts.warm_en_tts_worker()
    elif model_id == "tts_fa_piper":
        narrator_tts_fa.warm_fa_tts_worker()
    elif model_id == "tts_fa_f5":
        if storyteller.get_llm_status().get("llama_running"):
            storyteller.stop_llama_server()
        narrator_tts_fa.warm_f5_gpu()
    elif model_id == "qwen25_7b_gpu":
        storyteller.warm_qwen7b_gpu()
    else:
        raise ValueError(f"Unknown model_id: {model_id}")


def _cool_single_model(model_id: str) -> None:
    if model_id == "flan_t5_cpu":
        storyteller.unload_flan_t5()
    elif model_id == "translator_fa":
        translator_fa.unload_fa_translator()
    elif model_id == "tts_en":
        narrator_tts.stop_en_tts_worker()
    elif model_id == "tts_fa_piper":
        narrator_tts_fa.stop_fa_tts_worker()
    elif model_id == "tts_fa_f5":
        narrator_tts_fa.unload_f5_gpu()
    elif model_id == "qwen25_7b_gpu":
        storyteller.stop_llama_server()
    else:
        raise ValueError(f"Unknown model_id: {model_id}")


def _run_model_action(payload: dict) -> dict:
    action = str(payload.get("action") or "").strip().lower()
    model_id = str(payload.get("model_id") or "").strip()
    job_id = str(payload.get("job_id") or "").strip()
    is_fa = str(payload.get("lang") or "en").strip().lower() == "fa"

    if action not in ("warm", "cool", "warm_all", "cool_all"):
        raise ValueError(f"Unsupported action: {action}")
    if action in ("warm", "cool") and not model_id:
        raise ValueError("model_id is required for warm/cool action.")

    t0 = time.perf_counter()
    with _MODEL_ACTION_LOCK:
        _MODEL_BUSY["busy"] = True
        _MODEL_BUSY["action"] = action
        _MODEL_BUSY["model_id"] = model_id or action
        try:
            if action == "warm":
                if job_id:
                    _set_job_progress(job_id, 18, "در حالِ گرم کردنِ مدل…" if is_fa else "Warming up model…", model_id)
                _warm_single_model(model_id)
                if job_id:
                    _set_job_progress(job_id, 100, "مدل آماده شد" if is_fa else "Model warm", model_id, done=True)
            elif action == "cool":
                if job_id:
                    _set_job_progress(job_id, 30, "در حالِ خنک کردنِ مدل…" if is_fa else "Cooling down model…", model_id)
                _cool_single_model(model_id)
                if job_id:
                    _set_job_progress(job_id, 100, "مدل خاموش شد" if is_fa else "Model cooled", model_id, done=True)
            elif action == "warm_all":
                # Keep Qwen2.5-7B outside Warm All; stop it first if it was warm so core GPU models fit safely
                st = _get_models_status()
                if any(m["id"] == "qwen25_7b_gpu" and m["warm"] for m in st["models"]):
                    storyteller.stop_llama_server()
                targets = [m for m in st["models"] if m["in_warm_all"] and m["available"] and not m["warm"]]
                total = max(1, len(targets))
                for idx, m in enumerate(targets):
                    pct = int(10 + (82 * idx / total))
                    label = m["name_fa"] if is_fa else m["name_en"]
                    if job_id:
                        _set_job_progress(
                            job_id,
                            pct,
                            f"گرم کردن ({idx + 1}/{total}): {label}" if is_fa else f"Warming ({idx + 1}/{total}): {label}",
                            m["device_badge"],
                        )
                    _warm_single_model(m["id"])
                if job_id:
                    _set_job_progress(
                        job_id,
                        100,
                        "همهٔ مدل‌های اصلی گرم شدند" if is_fa else "All core models are warm",
                        "",
                        done=True,
                    )
            elif action == "cool_all":
                if job_id:
                    _set_job_progress(job_id, 25, "در حالِ خنک کردنِ همهٔ مدل‌ها…" if is_fa else "Cooling down all models…", "")
                for mid in ("qwen25_7b_gpu", "tts_fa_f5", "tts_fa_piper", "tts_en", "translator_fa", "flan_t5_cpu"):
                    try:
                        _cool_single_model(mid)
                    except Exception:
                        pass
                if job_id:
                    _set_job_progress(
                        job_id,
                        100,
                        "همهٔ مدل‌ها خنک شدند" if is_fa else "All models cooled down",
                        "",
                        done=True,
                    )
        finally:
            _MODEL_BUSY["busy"] = False
            _MODEL_BUSY["action"] = None
            _MODEL_BUSY["model_id"] = None

    return {
        "ok": True,
        "action": action,
        "model_id": model_id or None,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "status": _get_models_status(),
    }


def _set_job_progress(job_id, pct, stage, detail="", done=False):
    if not job_id:
        return
    now = time.time()
    with _PROGRESS_LOCK:
        prev = _PROGRESS_JOBS.get(job_id)
        started = prev["started_at"] if prev else now
        _PROGRESS_JOBS[job_id] = {
            "job_id": job_id,
            "pct": max(0, min(100, int(pct))),
            "stage": str(stage),
            "detail": str(detail or ""),
            "elapsed": round(now - started, 1),
            "done": bool(done),
            "started_at": started,
            "updated_at": now,
        }
        # Prune stale entries older than 3 minutes
        cutoff = now - 180
        stale = [k for k, v in _PROGRESS_JOBS.items() if v["updated_at"] < cutoff]
        for k in stale:
            _PROGRESS_JOBS.pop(k, None)


def _get_job_progress(job_id):
    with _PROGRESS_LOCK:
        entry = _PROGRESS_JOBS.get(job_id)
        if not entry:
            return {"found": False, "pct": 0, "stage": "", "detail": "", "elapsed": 0, "done": False}
        now = time.time()
        return {
            "found": True,
            "pct": entry["pct"],
            "stage": entry["stage"],
            "detail": entry["detail"],
            "elapsed": round((entry["updated_at"] if entry["done"] else now) - entry["started_at"], 1),
            "done": entry["done"],
        }


class RangeRequestHandler(http.server.SimpleHTTPRequestHandler):
    """SimpleHTTPRequestHandler with HTTP 206 Partial Content + local /api/* endpoints."""

    def __init__(self, *args, quiet=False, **kwargs):
        self._quiet = quiet
        super().__init__(*args, directory=str(STUDIO_ROOT), **kwargs)

    def log_message(self, format, *args):
        if self._quiet:
            return
        if args and len(args) >= 2 and str(args[1]).startswith(("4", "5")):
            super().log_message(format, *args)

    def end_headers(self):
        # Prevent aggressive browser caching of local UI assets during updates
        clean_path = self.path.split("?", 1)[0].lower()
        if clean_path.endswith(("/", ".html", ".css", ".js")):
            self.send_header("Cache-Control", "no-store, must-revalidate")
        super().end_headers()

    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        route = parsed.path
        if route == "/api/llm/status":
            self._send_json(storyteller.get_llm_status(), 200)
            return
        if route == "/api/tts/status":
            self._send_json(narrator_tts.get_tts_status(), 200)
            return
        if route == "/api/models/status":
            self._send_json(_get_models_status(), 200)
            return
        if route == "/api/progress":
            qs = urllib.parse.parse_qs(parsed.query)
            job_id = (qs.get("job") or [""])[0]
            self._send_json(_get_job_progress(job_id), 200)
            return
        super().do_GET()

    def do_POST(self):
        route = self.path.split("?")[0]
        if route == "/api/narrate":
            job_id = ""
            try:
                clen = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(clen) if clen > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8"))
                job_id = str(payload.get("job_id") or "").strip()
                is_fa = str(payload.get("lang") or "en").strip().lower() == "fa"
                if job_id:
                    _set_job_progress(job_id, 4, "در حال آماده‌سازی چیدمان…" if is_fa else "Preparing your spread…", "")
                cb = (lambda p, s, d="": _set_job_progress(job_id, p, s, d)) if job_id else None
                result = storyteller.generate_human_reading(payload, progress_cb=cb)
                if job_id:
                    _set_job_progress(job_id, 100, "فال آماده شد" if is_fa else "Reading complete", "", done=True)
                self._send_json(result, 200)
            except Exception as e:
                if job_id:
                    _set_job_progress(job_id, 100, "Interrupted", str(e), done=True)
                self._send_json({"ok": False, "error": str(e)}, 500)
            return
        if route == "/api/tts":
            job_id = ""
            try:
                clen = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(clen) if clen > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8"))
                job_id = str(payload.get("job_id") or "").strip()
                is_fa = str(payload.get("lang") or "en").strip().lower() == "fa"
                if job_id:
                    _set_job_progress(
                        job_id,
                        4,
                        "آماده‌سازیِ صدای راوی…" if is_fa else "Preparing storytelling voice…",
                        "",
                    )
                cb = (lambda p, s, d="": _set_job_progress(job_id, p, s, d)) if job_id else None
                wav_bytes, meta = narrator_tts.synthesize_tarot_audio(payload, progress_cb=cb)
                if job_id:
                    _set_job_progress(
                        job_id,
                        100,
                        "صدای فال آماده شد" if is_fa else "Voice ready",
                        f"{meta.get('duration_sec', 0)}s",
                        done=True,
                    )
                self.send_response(200)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("Content-Length", str(len(wav_bytes)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-TTS-Duration", str(meta.get("duration_sec", 0)))
                self.send_header("X-TTS-Gen-Sec", str(meta.get("gen_sec", 0)))
                self.send_header("X-TTS-Mood", str(meta.get("mood", "balanced")))
                self.send_header("X-TTS-Persona", str(meta.get("persona", "")))
                self.end_headers()
                self.wfile.write(wav_bytes)
            except Exception as e:
                if job_id:
                    _set_job_progress(job_id, 100, "Interrupted", str(e), done=True)
                self._send_json({"ok": False, "error": str(e)}, 500)
            return
        if route == "/api/models/action":
            job_id = ""
            try:
                clen = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(clen) if clen > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8"))
                job_id = str(payload.get("job_id") or "").strip()
                res = _run_model_action(payload)
                self._send_json(res, 200)
            except Exception as e:
                if job_id:
                    _set_job_progress(job_id, 100, "Interrupted", str(e), done=True)
                self._send_json({"ok": False, "error": str(e), "status": _get_models_status()}, 500)
            return
        self._send_json({"ok": False, "error": f"Unknown API endpoint: {route}"}, 404)

    def send_head(self):
        range_hdr = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not range_hdr or os.path.isdir(path) or not os.path.isfile(path):
            return super().send_head()

        file_size = os.path.getsize(path)
        m = re.match(r"bytes=(\d*)-(\d*)", range_hdr.strip())
        if not m:
            return super().send_head()

        start = int(m.group(1)) if m.group(1) else 0
        end = int(m.group(2)) if m.group(2) else file_size - 1
        end = min(end, file_size - 1)
        if start > end or start >= file_size:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{file_size}")
            self.end_headers()
            return None

        ctype = self.guess_type(path) or mimetypes.guess_type(path)[0] or "application/octet-stream"
        f = open(path, "rb")
        f.seek(start)
        length = end - start + 1
        self.send_response(206)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self._range_remaining = length
        return f

    def copyfile(self, source, outputfile):
        rem = getattr(self, "_range_remaining", None)
        if rem is None:
            return super().copyfile(source, outputfile)
        self._range_remaining = None
        buf_size = 64 * 1024
        while rem > 0:
            chunk = source.read(min(buf_size, rem))
            if not chunk:
                break
            try:
                outputfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                break
            rem -= len(chunk)


class ReusableThreadingHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def make_server(port=8765, quiet=False):
    def handler(*args, **kwargs):
        return RangeRequestHandler(*args, quiet=quiet, **kwargs)
    return ReusableThreadingHTTPServer(("127.0.0.1", port), handler)


def main():
    parser = argparse.ArgumentParser(description="Launch Hasti Tarot Game locally")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    with make_server(args.port, quiet=False) as httpd:
        url = f"http://127.0.0.1:{args.port}/tarot-game/app/"
        print(f"Hasti Tarot Game running at: {url}")
        print(f"Serving root: {STUDIO_ROOT}")
        print("Press Ctrl+C to stop.")
        if not args.no_browser:
            threading.Timer(0.5, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping local LLM & HTTP servers cleanly...")
        finally:
            storyteller.stop_llama_server()
            narrator_tts.stop_tts_worker()
            translator_fa.unload_fa_translator()


if __name__ == "__main__":
    main()
