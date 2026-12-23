"""Multi-Model Local Offline Tarot Translator Backend (Zero Paid APIs).

Supports switching cleanly between lightweight and heavy local models:
  1. 'flan_t5_cpu' (DEFAULT) — Custom fine-tuned google/flan-t5-base (250M Encoder-Decoder Seq2Seq)
     running strictly on QUIET CPU (4 threads, 0% GPU power, ~3-5s per spread!).
     Automatically chunks 5/7/10-card spreads into coherent 2-3 card narrative chapters.
  2. 'qwen25_7b_gpu' (OPTIONAL BENCHMARK) — Portable llama.cpp CUDA Qwen2.5-7B-Instruct on RTX 4060
     (never auto-started; only launched on explicit user selection for side-by-side comparison).
"""

import atexit
import csv
import gc
import json
import os
import pathlib
import random
import re
import subprocess
import threading
import time
import urllib.request

import translator_fa
import narrator_tts_fa

GAME_ROOT = pathlib.Path(__file__).resolve().parent
MODELS_ROOT = GAME_ROOT / "models"
HF_CACHE = MODELS_ROOT / "hf_cache"
FLAN_T5_DIR = MODELS_ROOT / "flan_t5_tarot_v1"
LLAMA_SERVER_EXE = MODELS_ROOT / "llama_bin" / "llama-server.exe"
GGUF_MODEL = MODELS_ROOT / "gguf" / "Qwen2.5-7B-Instruct-Q4_K_M.gguf"
DENDORY_CSV = GAME_ROOT / "data" / "external" / "dendory_tarot" / "tarot_readings.csv"

os.environ["HF_HOME"] = str(HF_CACHE)
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

LLM_PORT = 8766
LLM_BASE_URL = f"http://127.0.0.1:{LLM_PORT}"

_lock = threading.Lock()
_t5_lock = threading.Lock()
_llama_proc = None
_t5_model = None
_t5_tok = None
_t5_device = None
_cuda_info = None
_dendory_samples = None


def _detect_cuda():
    global _cuda_info
    if _cuda_info is not None:
        return _cuda_info
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            short = "RTX 4060 GPU" if "4060" in name else "CUDA GPU"
            _cuda_info = (True, short, name)
            return _cuda_info
    except Exception:
        pass
    _cuda_info = (False, "CPU", "CPU")
    return _cuda_info


def _clean_card_name(name):
    s = str(name or "").strip()
    if ":" in s:
        s = s.split(":")[-1].strip()
    return s


def _http_get_ok(url, timeout=1.5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return 200 <= r.status < 300
    except Exception:
        return False


def get_llm_status():
    """Return available local translator models and the default fast auto-GPU model."""
    has_t5 = (FLAN_T5_DIR / "model.safetensors").exists() or (FLAN_T5_DIR / "pytorch_model.bin").exists()
    has_qwen = LLAMA_SERVER_EXE.exists() and GGUF_MODEL.exists() and GGUF_MODEL.stat().st_size > 1_000_000_000
    has_cuda, gpu_badge, _ = _detect_cuda()
    t5_badge = gpu_badge if has_cuda else "CPU"
    qwen_badge = gpu_badge if has_cuda else "CPU"
    models = []
    if has_t5:
        models.append({
            "id": "flan_t5_cpu",
            "label": f"Flan-T5 Tarot Translator (250M · {t5_badge})",
            "kind": "seq2seq_gpu" if has_cuda else "seq2seq_cpu",
            "device": "cuda" if has_cuda else "cpu",
            "device_badge": t5_badge,
            "auto_run": True,
        })
    if has_qwen:
        models.append({
            "id": "qwen25_7b_gpu",
            "label": f"Qwen2.5-7B ({qwen_badge} · Compare Only)",
            "kind": "llm_gpu" if has_cuda else "llm_cpu",
            "device": "cuda" if has_cuda else "cpu",
            "device_badge": qwen_badge,
            "auto_run": False,
        })
    default_id = "flan_t5_cpu" if has_t5 else ("qwen25_7b_gpu" if has_qwen else None)
    fa_st = translator_fa.get_fa_translator_status()
    return {
        "ready_to_start": bool(models),
        "default_model": default_id,
        "models": models,
        "flan_t5_ready": has_t5,
        "flan_t5_warm": _t5_model is not None,
        "qwen7b_ready": has_qwen,
        "cuda_available": has_cuda,
        "device_badge": t5_badge,
        "llama_running": _http_get_ok(f"{LLM_BASE_URL}/health"),
        "fa_translator": fa_st,
    }


def is_flan_t5_warm():
    return _t5_model is not None


def warm_flan_t5():
    """Pre-load Flan-T5 Tarot Storyteller into GPU/CPU memory."""
    _ensure_flan_t5()
    return {"ok": True, "warm": _t5_model is not None, "device": _t5_device}


def unload_flan_t5():
    """Release Flan-T5 from GPU VRAM / RAM cleanly."""
    global _t5_model, _t5_tok, _t5_device
    with _t5_lock:
        if _t5_model is not None or _t5_tok is not None:
            try:
                del _t5_model
            except Exception:
                pass
            _t5_model = None
            _t5_tok = None
            _t5_device = None
            gc.collect()
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass
    return {"ok": True, "warm": False}


def warm_qwen7b_gpu():
    """Pre-load optional Qwen2.5-7B on GPU (frees TranslateGemma & F5-TTS first to protect 8 GB VRAM)."""
    if not _http_get_ok(f"{LLM_BASE_URL}/health"):
        translator_fa.unload_fa_translator()
        narrator_tts_fa.unload_f5_gpu()
    ensure_llama_server(wait_seconds=75)
    return {"ok": True, "warm": _http_get_ok(f"{LLM_BASE_URL}/health")}


# --- ENGINE 1: AUTO-GPU (CPU FALLBACK) SEQ2SEQ TAROT TRANSLATOR (google/flan-t5-base fine-tuned) ---
def _ensure_flan_t5():
    global _t5_model, _t5_tok, _t5_device
    if _t5_model is not None and _t5_tok is not None:
        return _t5_model, _t5_tok, _t5_device
    with _t5_lock:
        if _t5_model is not None and _t5_tok is not None:
            return _t5_model, _t5_tok, _t5_device
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        _t5_tok = AutoTokenizer.from_pretrained(str(FLAN_T5_DIR), local_files_only=True)
        has_cuda, _, _ = _detect_cuda()
        if has_cuda:
            try:
                _t5_model = AutoModelForSeq2SeqLM.from_pretrained(
                    str(FLAN_T5_DIR),
                    local_files_only=True,
                    use_kernels=False,
                    dtype=torch.bfloat16,
                ).to("cuda").eval()
                _t5_device = "cuda"
                return _t5_model, _t5_tok, _t5_device
            except Exception:
                # Graceful fallback to CPU if CUDA load fails
                pass

        torch.set_num_threads(4)
        _t5_model = AutoModelForSeq2SeqLM.from_pretrained(
            str(FLAN_T5_DIR), local_files_only=True, use_kernels=False
        ).to("cpu").eval()
        _t5_device = "cpu"
        return _t5_model, _t5_tok, _t5_device


def _format_seq2seq_prompt(spread_name, domain, question, cards_chunk, pairs_all):
    q_txt = question.strip() if question and question.strip() else "open guidance"
    parts = [
        f"translate tarot spread | spread: {spread_name} | focus: {domain} | question: {q_txt} | cards:"
    ]
    for i, c in enumerate(cards_chunk, 1):
        disp = _clean_card_name(c.get("card_name", ""))
        orient = "reversed" if c.get("is_reversed") else "upright"
        kws = (c.get("keywords") or [])[:3]
        pos_lbl = c.get("pos_label", f"Card {i}")
        parts.append(f"{i}. {pos_lbl}: {disp} ({orient}, {c.get('element', '')}; {', '.join(kws)})")

    if len(cards_chunk) >= 2 and pairs_all:
        chunk_names = {_clean_card_name(c.get("card_name", "")).lower() for c in cards_chunk}
        chem = []
        for p in pairs_all:
            a = _clean_card_name(p.get("cardA", "")).lower()
            b = _clean_card_name(p.get("cardB", "")).lower()
            if a in chunk_names and b in chunk_names:
                chem.append(f"{p.get('elA')}+{p.get('elB')} ({p.get('label')})")
        if chem:
            parts.append("chemistry: " + "; ".join(chem[:3]))
    return " ".join(parts)


def _generate_flan_t5_chunk(model, tok, prompt, max_new=200, token_cb=None):
    import torch
    from transformers.generation.streamers import BaseStreamer

    class _TokenProgressStreamer(BaseStreamer):
        def __init__(self):
            self.count = 0

        def put(self, value):
            # Ignore initial prompt/decoder_start token batch
            if self.count == 0 and getattr(value, "ndim", 0) > 1 and value.shape[-1] > 1:
                return
            self.count += 1
            if token_cb and (self.count == 1 or self.count % 4 == 0):
                token_cb(self.count)

        def end(self):
            if token_cb:
                token_cb(self.count)

    inp = tok(prompt, return_tensors="pt", truncation=True, max_length=224).to(model.device)
    streamer = _TokenProgressStreamer() if token_cb else None
    with torch.no_grad():
        gen = model.generate(
            **inp,
            max_new_tokens=max_new,
            min_new_tokens=55,
            do_sample=True,
            temperature=0.72,
            top_p=0.90,
            no_repeat_ngram_size=3,
            repetition_penalty=1.24,
            streamer=streamer,
        )
    if model.device.type == "cuda":
        torch.cuda.synchronize()
    txt = tok.decode(gen[0], skip_special_tokens=True).strip()
    txt = re.sub(r"\s+", " ", txt)
    return txt


def generate_with_flan_t5_cpu(payload, progress_cb=None):
    t0 = time.perf_counter()
    has_cuda, gpu_badge, _ = _detect_cuda()
    dev_label = gpu_badge if has_cuda else "CPU"

    def emit(pct, stage, detail=""):
        if progress_cb:
            try:
                progress_cb(int(pct), str(stage), str(detail))
            except Exception:
                pass

    if _t5_model is None:
        emit(8, "Loading Flan-T5 Tarot Translator…", f"{dev_label} · first run")
    else:
        emit(12, "Reading your spread…", dev_label)

    model, tok, active_dev = _ensure_flan_t5()
    active_badge = gpu_badge if active_dev == "cuda" else "CPU"

    spread_name = payload.get("spread_name", "Tarot Spread")
    question = (payload.get("question") or "").strip()
    domain = payload.get("domain", "general")
    cards = payload.get("cards") or []
    pairs = payload.get("pairs") or []

    # Chunk 5/7/10-card spreads cleanly into 2-3 card narrative chapters so every card gets translated!
    chunks = []
    if len(cards) <= 3:
        chunks = [cards]
    else:
        idx = 0
        while idx < len(cards):
            rem = len(cards) - idx
            step = 2 if rem == 4 else 3
            chunks.append(cards[idx : idx + step])
            idx += step

    total_chunks = max(1, len(chunks))
    paragraphs = []
    for ch_idx, ch in enumerate(chunks):
        max_new = 210 if total_chunks == 1 else 160
        est_tokens = 140 if total_chunks == 1 else 115
        ch_stage = (
            f"Translating chapter {ch_idx + 1} of {total_chunks}…"
            if total_chunks > 1
            else "Translating your spread…"
        )
        base_pct = 18 + int(78 * (ch_idx / total_chunks))
        emit(base_pct, ch_stage, active_badge)

        def on_tok(tok_n, _ci=ch_idx, _st=ch_stage, _est=est_tokens):
            frac = min(0.95, tok_n / float(_est))
            pct = 18 + int(78 * ((_ci + frac) / total_chunks))
            emit(min(96, pct), _st, f"{tok_n} tokens")

        prompt = _format_seq2seq_prompt(spread_name, domain, question, ch, pairs)
        para = _generate_flan_t5_chunk(model, tok, prompt, max_new=max_new, token_cb=on_tok)
        if para:
            paragraphs.append(para)

    emit(99, "Finalizing reading…", "")
    dt = round(time.perf_counter() - t0, 2)
    return {
        "ok": True,
        "narrative": "\n\n".join(paragraphs),
        "elapsed_sec": dt,
        "model": f"flan_t5_tarot_v1 (250M · {active_badge})",
        "model_id": "flan_t5_cpu",
        "device": active_dev,
    }


# --- ENGINE 2: OPTIONAL HEAVY GPU BENCHMARK (Qwen2.5-7B via llama.cpp CUDA) ---
def _load_dendory_style_samples():
    global _dendory_samples
    if _dendory_samples is not None:
        return _dendory_samples
    samples = []
    if DENDORY_CSV.exists():
        try:
            with open(DENDORY_CSV, encoding="utf-8", newline="") as f:
                rdr = csv.DictReader(f)
                for i, row in enumerate(rdr):
                    txt = (row.get(" Reading") or row.get("Reading") or "").strip()
                    if 220 <= len(txt) <= 750:
                        samples.append(txt)
                    if len(samples) >= 40 or i > 300:
                        break
        except Exception:
            pass
    _dendory_samples = samples
    return samples


def stop_llama_server():
    global _llama_proc
    with _lock:
        if _llama_proc is not None and _llama_proc.poll() is None:
            try:
                _llama_proc.terminate()
                _llama_proc.wait(timeout=5)
            except Exception:
                try:
                    _llama_proc.kill()
                except Exception:
                    pass
        _llama_proc = None


atexit.register(stop_llama_server)


def ensure_llama_server(wait_seconds=60):
    global _llama_proc
    if _http_get_ok(f"{LLM_BASE_URL}/health"):
        return True
    with _lock:
        if _http_get_ok(f"{LLM_BASE_URL}/health"):
            return True
        if not LLAMA_SERVER_EXE.exists() or not GGUF_MODEL.exists():
            raise RuntimeError("Qwen2.5-7B binary or GGUF model not found.")
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        has_cuda, _, _ = _detect_cuda()
        cmd = [
            str(LLAMA_SERVER_EXE),
            "-m", str(GGUF_MODEL),
            "--host", "127.0.0.1",
            "--port", str(LLM_PORT),
            "-ngl", "99" if has_cuda else "0",
            "-c", "4096",
            "--threads", "6",
        ]
        _llama_proc = subprocess.Popen(
            cmd,
            cwd=str(LLAMA_SERVER_EXE.parent),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creationflags,
        )
    deadline = time.time() + wait_seconds
    while time.time() < deadline:
        if _llama_proc is not None and _llama_proc.poll() is not None:
            raise RuntimeError("Local llama-server exited unexpectedly during startup.")
        if _http_get_ok(f"{LLM_BASE_URL}/health", timeout=1.5):
            return True
        time.sleep(0.5)
    raise RuntimeError("Timed out waiting for local llama-server to load onto GPU.")


def build_tarot_messages(payload):
    spread_name = payload.get("spread_name", "Tarot Spread")
    question = (payload.get("question") or "").strip()
    domain = payload.get("domain", "general")
    cards = payload.get("cards") or []
    pairs = payload.get("pairs") or []
    macro_notes = payload.get("macro_notes") or []

    samples = _load_dendory_style_samples()
    cadence_hint = ""
    if samples:
        ex = random.choice(samples)
        cadence_hint = f'\nStyle cadence reference (do NOT copy its cards — match only its warm human voice):\n"{ex[:400]}"\n'

    system_prompt = (
        "You are the warm, perceptive, grounded tarot reader of Hasti Tarot — a Pre-Islamic Persian "
        "(Azar Sacred Fire, Shahnameh, Achaemenid & Sasanian symbolism) 78-card tarot deck created by Hasti Azarpour.\n\n"
        "- Speak directly to the seeker ('you') like a real, compassionate, insightful human tarot reader across a candlelit velvet table.\n"
        "- Weave ALL drawn cards together into ONE flowing, unified story — NEVER output bullet lists, numbered headers, markdown asterisks (*), parenthetical tags like '(Hasti Tarot)', arrow symbols like '↔', or mechanical transitions.\n"
        "- Write clean, natural spoken prose (3 to 4 rich paragraphs, ~220-340 words) ready to be read aloud by a voice narrator."
        + cadence_hint
    )

    lines = [
        f"Spread: {spread_name}",
        f"Focus Lens: {domain}",
        f"Seeker's Question: {question if question else '(Open reading)'}",
        "",
        "DRAWN CARDS:",
    ]
    for c in cards:
        orient = "REVERSED" if c.get("is_reversed") else "Upright"
        lines.append(
            f"- Position {c.get('pos_index')}: {c.get('pos_label')}\n"
            f"  Card: {_clean_card_name(c.get('card_name'))} [{orient}] | Element: {c.get('element')}\n"
            f"  Keywords: {', '.join(c.get('keywords') or [])}\n"
            f"  Domain Guidance ({domain}): {c.get('domain_text')}\n"
            f"  Hasti Tarot Voice: {c.get('hasti_voice_en')}"
        )
    if pairs:
        lines.append("\nELEMENTAL DIGNITIES:")
        for p in pairs[:5]:
            lines.append(f"- {_clean_card_name(p.get('cardA'))} ({p.get('elA')}) and {_clean_card_name(p.get('cardB'))} ({p.get('elB')}): {p.get('label')} — {p.get('summary')}")
    if macro_notes:
        lines.append("\nSPREAD PATTERNS:")
        for m in macro_notes[:4]:
            lines.append(f"- {m.get('title')}: {m.get('text')}")
    lines.append("\nDeliver a cohesive, deeply human, spoken-style tarot reading in plain prose paragraphs.")
    return [{"role": "system", "content": system_prompt}, {"role": "user", "content": "\n".join(lines)}]


def generate_with_qwen7b_gpu(payload, progress_cb=None):
    t0 = time.perf_counter()

    def emit(pct, stage, detail=""):
        if progress_cb:
            try:
                progress_cb(int(pct), str(stage), str(detail))
            except Exception:
                pass

    if not _http_get_ok(f"{LLM_BASE_URL}/health"):
        # Free TranslateGemma + optional F5-TTS VRAM cleanly before loading heavy 7B GPU model
        translator_fa.unload_fa_translator()
        narrator_tts_fa.unload_f5_gpu()
        emit(8, "Waking Qwen2.5-7B on RTX 4060…", "Loading GPU server")
    else:
        emit(12, "Preparing reading prompt…", "RTX 4060 GPU")

    ensure_llama_server(wait_seconds=75)
    emit(18, "Weaving story with Qwen2.5-7B…", "RTX 4060 GPU")

    messages = build_tarot_messages(payload)
    body = json.dumps({
        "model": "qwen2.5-7b-instruct",
        "messages": messages,
        "temperature": 0.78,
        "top_p": 0.92,
        "max_tokens": 560,
        "repeat_penalty": 1.12,
        "stream": True,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{LLM_BASE_URL}/v1/chat/completions",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    pieces = []
    tok_count = 0
    with urllib.request.urlopen(req, timeout=120) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="ignore").strip()
            if not line.startswith("data:"):
                continue
            payload_str = line[5:].strip()
            if payload_str == "[DONE]":
                break
            try:
                chunk = json.loads(payload_str)
                delta = chunk["choices"][0].get("delta", {}).get("content")
                if delta:
                    pieces.append(delta)
                    tok_count += 1
                    if tok_count == 1 or tok_count % 6 == 0:
                        pct = 18 + int(78 * min(0.96, tok_count / 360.0))
                        emit(min(96, pct), "Weaving story with Qwen2.5-7B…", f"{tok_count} tokens")
            except Exception:
                pass

    text = "".join(pieces).strip()
    for bad, rep in [("**", ""), ("*", ""), ("###", ""), ("##", ""), ("(Hasti Tarot)", ""), ("↔", "and")]:
        text = text.replace(bad, rep)
    text = "\n\n".join(" ".join(p.split()) for p in text.splitlines() if p.strip())
    emit(99, "Finalizing reading…", "")
    dt = round(time.perf_counter() - t0, 2)
    return {
        "ok": True,
        "narrative": text,
        "elapsed_sec": dt,
        "model": "Qwen2.5-7B (RTX 4060 GPU)",
        "model_id": "qwen25_7b_gpu",
    }


def generate_human_reading(payload, progress_cb=None):
    """Route reading request to the chosen local model; translate to Persian when lang=='fa'."""
    model_id = payload.get("model_id") or get_llm_status().get("default_model")
    lang = str(payload.get("lang") or "en").strip().lower()

    if lang == "fa":
        # Stage 1 (0 -> 48%): Generate grounded English reading
        def stage1_cb(p, s, d=""):
            if progress_cb:
                mapped = min(48, int(p * 0.48))
                progress_cb(mapped, "مرحله ۱ از ۲ · خوانش کارت‌ها…", d)

        if model_id == "qwen25_7b_gpu":
            en_res = generate_with_qwen7b_gpu(payload, progress_cb=stage1_cb)
            # Evict heavy 7B server before loading 4-bit TranslateGemma LoRA on 8 GB GPU
            stop_llama_server()
        elif model_id == "flan_t5_cpu":
            en_res = generate_with_flan_t5_cpu(payload, progress_cb=stage1_cb)
        else:
            raise RuntimeError(f"Unknown or unavailable local model_id: {model_id}")

        # Stage 2 (50 -> 98%): Translate into warm literary Persian via Hasti LoRA
        fa_res = translator_fa.translate_en_to_fa(
            en_res["narrative"],
            progress_cb=progress_cb,
            pct_start=50,
            pct_end=98,
        )
        total_sec = round(float(en_res.get("elapsed_sec", 0)) + float(fa_res.get("elapsed_sec", 0)), 2)
        return {
            "ok": True,
            "lang": "fa",
            "narrative": fa_res["fa"],
            "narrative_en": en_res["narrative"],
            "elapsed_sec": total_sec,
            "model": f"{en_res['model']} + {fa_res['backend']}",
            "model_id": model_id,
            "device": en_res.get("device", "cuda"),
        }

    if model_id == "qwen25_7b_gpu":
        res = generate_with_qwen7b_gpu(payload, progress_cb=progress_cb)
        res["lang"] = "en"
        return res
    if model_id == "flan_t5_cpu":
        res = generate_with_flan_t5_cpu(payload, progress_cb=progress_cb)
        res["lang"] = "en"
        return res
    raise RuntimeError(f"Unknown or unavailable local model_id: {model_id}")
