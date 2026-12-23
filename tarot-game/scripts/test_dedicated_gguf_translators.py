"""Quiet-CPU Side-by-Side Persian (فارسی) Taste Test:
  1. tencent/HY-MT1.5-1.8B (Q4_K_M GGUF, ~1.1 GB) — WMT25 dedicated translator
  2. google/TranslateGemma-4B-it (Q4_K_M GGUF, ~2.5 GB) — Gemma 3 dedicated translator

Runs BOTH models strictly on quiet CPU (-ngl 0, 0% GPU fan spin) via the already
installed llama-server.exe on the exact same 3 Hasti Tarot readings as IRIS/NLLB.
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import time
import urllib.request

GAME_DIR = pathlib.Path(__file__).resolve().parent.parent
LLAMA_SERVER = GAME_DIR / "models" / "llama_bin" / "llama-server.exe"
HY_MT_GGUF = GAME_DIR / "models" / "en_fa" / "hy_mt_1_8b" / "HY-MT1.5-1.8B-Q4_K_M.gguf"
TGEMMA_GGUF = GAME_DIR / "models" / "en_fa" / "translategemma_4b" / "translategemma-4b-it.Q4_K_M.gguf"
REPORT_PATH = GAME_DIR / "research" / "en_fa_dedicated_translators_taste_test.md"

PORT = 8775
BASE_URL = f"http://127.0.0.1:{PORT}"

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


def wait_health(proc: subprocess.Popen, timeout: float = 90.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"llama-server exited early with code {proc.returncode}")
        try:
            with urllib.request.urlopen(f"{BASE_URL}/health", timeout=1.5) as r:
                if 200 <= r.status < 300:
                    return
        except Exception:
            pass
        time.sleep(0.4)
    raise RuntimeError("Timed out waiting for llama-server /health")


def run_model(name: str, gguf_path: pathlib.Path, prompt_fn, params: dict) -> dict:
    cmd = [
        str(LLAMA_SERVER),
        "-m", str(gguf_path),
        "--host", "127.0.0.1",
        "--port", str(PORT),
        "-ngl", "0",          # Strictly quiet CPU (0% GPU!)
        "--threads", "6",
        "-c", "2048",
    ]
    t_boot = time.perf_counter()
    proc = subprocess.Popen(
        cmd,
        cwd=str(LLAMA_SERVER.parent),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        wait_health(proc, timeout=90.0)
        boot_sec = round(time.perf_counter() - t_boot, 2)
        outputs = []
        for s in SAMPLES:
            t0 = time.perf_counter()
            user_prompt = prompt_fn(s["en"])
            body = json.dumps({
                "model": name,
                "messages": [{"role": "user", "content": user_prompt}],
                "max_tokens": 380,
                "stream": False,
                **params,
            }).encode("utf-8")
            req = urllib.request.Request(
                f"{BASE_URL}/v1/chat/completions",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            txt = data["choices"][0]["message"]["content"].strip()
            txt = re.sub(r"\s+", " ", txt)
            dt = round(time.perf_counter() - t0, 2)
            outputs.append({"title": s["title"], "fa": txt, "sec": dt})
            print(f"[{name}] {s['title']} ({dt}s):\n{txt}\n")
        return {"name": name, "boot_sec": boot_sec, "outputs": outputs}
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        time.sleep(0.6)


def hy_mt_prompt(src: str) -> str:
    return (
        "Translate the following segment into Persian, without additional explanation.\n\n"
        f"{src}"
    )


def tgemma_prompt(src: str) -> str:
    return (
        "You are a professional English (en) to Persian (fa) translator. "
        "Your goal is to accurately convey the meaning and nuances of the original English text "
        "while adhering to Persian grammar, vocabulary, and cultural sensitivities. "
        "Produce only the Persian translation, without any additional explanations or commentary.\n\n"
        "Please translate the following English text into Persian:\n\n"
        f"{src}"
    )


def main() -> None:
    res_hy = run_model(
        "HY-MT1.5-1.8B-Q4_K_M",
        HY_MT_GGUF,
        hy_mt_prompt,
        {"temperature": 0.7, "top_k": 20, "top_p": 0.6, "repeat_penalty": 1.05},
    )
    res_tg = run_model(
        "TranslateGemma-4B-Q4_K_M",
        TGEMMA_GGUF,
        tgemma_prompt,
        {"temperature": 0.2, "top_p": 0.9, "repeat_penalty": 1.05},
    )

    lines = [
        "# Dedicated Translator Taste Test (Quiet CPU): HY-MT1.5-1.8B vs TranslateGemma-4B",
        "",
        "- **Device:** Quiet CPU (`-ngl 0`, 6 threads, `0%` GPU fan spin)",
        f"- **HY-MT1.5-1.8B (Q4_K_M):** boot `{res_hy['boot_sec']}s`",
        f"- **TranslateGemma-4B (Q4_K_M):** boot `{res_tg['boot_sec']}s`",
        "",
    ]
    for i, s in enumerate(SAMPLES):
        o_hy = res_hy["outputs"][i]
        o_tg = res_tg["outputs"][i]
        lines.extend([
            f"## {s['title']}",
            "",
            f"**English Source:**  \n{s['en']}",
            "",
            f"**1. `tencent/HY-MT1.5-1.8B` (`{o_hy['sec']}s` Quiet CPU):**",
            "",
            f"> {o_hy['fa']}",
            "",
            f"**2. `google/TranslateGemma-4B` (`{o_tg['sec']}s` Quiet CPU):**",
            "",
            f"> {o_tg['fa']}",
            "",
        ])

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved report -> {REPORT_PATH}")


if __name__ == "__main__":
    main()
