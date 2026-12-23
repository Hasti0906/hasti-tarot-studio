"""Portable, 100% D:-drive local LLM setup for Hasti Tarot Game (Zero C: bloat, Zero APIs).

Downloads & extracts strictly inside tarot-studio/tarot-game/models/ (100% reversible!):
  1. Official ggml-org/llama.cpp Windows x64 CUDA 12.4 binary (llama-server.exe + cudart DLLs)
  2. Single-file bartowski/Qwen2.5-7B-Instruct-GGUF (Q4_K_M, ~4.68 GB — fits cleanly in RTX 4060 8 GB VRAM
     and excels at both warm natural English and native Persian prose!)
"""

import json
import pathlib
import sys
import time
import urllib.request
import zipfile

MODELS_ROOT = pathlib.Path(__file__).resolve().parent.parent / "models"
BIN_DIR = MODELS_ROOT / "llama_bin"
GGUF_DIR = MODELS_ROOT / "gguf"

GGUF_REPO = "bartowski/Qwen2.5-7B-Instruct-GGUF"
GGUF_FILE = "Qwen2.5-7B-Instruct-Q4_K_M.gguf"
GGUF_URL = f"https://huggingface.co/{GGUF_REPO}/resolve/main/{GGUF_FILE}"


def get_llama_cuda_urls():
    req = urllib.request.Request(
        "https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=10",
        headers={"User-Agent": "HastiTarot/1.0"},
    )
    releases = json.loads(urllib.request.urlopen(req, timeout=25).read().decode("utf-8"))
    for rel in releases:
        tag = rel.get("tag_name", "")
        bin_url, cudart_url = None, None
        for a in rel.get("assets", []):
            name = a["name"].lower()
            if "win" not in name or "x64" not in name or not name.endswith(".zip"):
                continue
            if "cuda-12.4" in name and name.startswith("llama-"):
                bin_url = (a["name"], a["size"], a["browser_download_url"])
            elif "cuda-12.4" in name and name.startswith("cudart-"):
                cudart_url = (a["name"], a["size"], a["browser_download_url"])
        if not bin_url:
            for a in rel.get("assets", []):
                name = a["name"].lower()
                if "win" in name and "x64" in name and "cuda-12" in name and name.endswith(".zip"):
                    if name.startswith("llama-") and not bin_url:
                        bin_url = (a["name"], a["size"], a["browser_download_url"])
                    elif name.startswith("cudart-") and not cudart_url:
                        cudart_url = (a["name"], a["size"], a["browser_download_url"])
        if bin_url and cudart_url:
            return tag, bin_url, cudart_url
    return "NONE", None, None


def open_with_retry(req, timeout=120, attempts=4):
    last_err = None
    for i in range(1, attempts + 1):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except Exception as e:
            last_err = e
            if i < attempts:
                print(f"    [retry {i}/{attempts}] transient error: {e}", flush=True)
                time.sleep(3 * i)
    raise last_err


def download_resumable(url, dest_path, label=""):
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    # Check total size via HEAD
    hreq = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "HastiTarot/1.0"})
    with open_with_retry(hreq, timeout=30) as hr:
        total_size = int(hr.headers.get("Content-Length", "0") or "0")

    existing = dest_path.stat().st_size if dest_path.exists() else 0
    if total_size > 0 and existing == total_size:
        print(f"  [ALREADY COMPLETE] {dest_path.name} ({total_size/(1024*1024):.1f} MB)")
        return

    for attempt in range(1, 5):
        existing = dest_path.stat().st_size if dest_path.exists() else 0
        if total_size > 0 and existing == total_size:
            break
        headers = {"User-Agent": "HastiTarot/1.0"}
        mode = "wb"
        if existing > 0 and total_size > 0 and existing < total_size:
            headers["Range"] = f"bytes={existing}-"
            mode = "ab"
            print(f"  [RESUMING] {label or dest_path.name} from {existing/(1024*1024):.1f} MB / {total_size/(1024*1024):.1f} MB", flush=True)
        else:
            existing = 0
            print(f"  [DOWNLOADING] {label or dest_path.name} ({total_size/(1024*1024):.1f} MB)...", flush=True)

        req = urllib.request.Request(url, headers=headers)
        try:
            with open_with_retry(req, timeout=120) as resp, open(dest_path, mode) as out:
                done = existing
                last_pct = int(done * 100 / total_size) if total_size else -1
                while True:
                    chunk = resp.read(1024 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
                    done += len(chunk)
                    if total_size > 0:
                        pct = int(done * 100 / total_size)
                        if pct >= last_pct + 10:
                            print(f"    ... {pct:3d}% ({done/(1024*1024):.1f} / {total_size/(1024*1024):.1f} MB)", flush=True)
                            last_pct = pct
            break
        except Exception as e:
            if attempt == 4:
                raise
            print(f"    [chunk retry {attempt}/4] {e}", flush=True)
            time.sleep(3 * attempt)
    print(f"  [DONE] {dest_path} ({dest_path.stat().st_size/(1024*1024):.1f} MB)", flush=True)


def main():
    check_only = "--check" in sys.argv
    tag, bin_info, cudart_info = get_llama_cuda_urls()
    print(f"Official llama.cpp latest release: {tag}")
    print(f"  Binary : {bin_info[0]} ({bin_info[1]/(1024*1024):.1f} MB)" if bin_info else "  Binary : NOT FOUND")
    print(f"  CUDA RT: {cudart_info[0]} ({cudart_info[1]/(1024*1024):.1f} MB)" if cudart_info else "  CUDA RT: NOT FOUND")

    hreq = urllib.request.Request(GGUF_URL, method="HEAD", headers={"User-Agent": "HastiTarot/1.0"})
    with open_with_retry(hreq, timeout=25) as hr:
        gguf_sz = int(hr.headers.get("Content-Length", "0") or "0")
    print(f"  Model  : {GGUF_FILE} ({gguf_sz/(1024*1024*1024):.2f} GB) -> {GGUF_URL}")

    if check_only:
        return

    if not bin_info or not cudart_info:
        raise RuntimeError("Could not locate llama.cpp Windows CUDA 12 zip assets.")

    BIN_DIR.mkdir(parents=True, exist_ok=True)
    GGUF_DIR.mkdir(parents=True, exist_ok=True)

    if not (BIN_DIR / "llama-server.exe").exists():
        tmp_bin = MODELS_ROOT / bin_info[0]
        tmp_cu = MODELS_ROOT / cudart_info[0]
        download_resumable(bin_info[2], tmp_bin, bin_info[0])
        download_resumable(cudart_info[2], tmp_cu, cudart_info[0])
        print("Extracting llama-server & CUDA runtime DLLs into models/llama_bin/...")
        with zipfile.ZipFile(tmp_bin, "r") as zf:
            zf.extractall(BIN_DIR)
        with zipfile.ZipFile(tmp_cu, "r") as zf:
            zf.extractall(BIN_DIR)
        tmp_bin.unlink(missing_ok=True)
        tmp_cu.unlink(missing_ok=True)
    else:
        print(f"  [ALREADY EXTRACTED] {BIN_DIR / 'llama-server.exe'}")

    download_resumable(GGUF_URL, GGUF_DIR / GGUF_FILE, GGUF_FILE)
    print("\nALL LOCAL LLM ASSETS READY ON D: DRIVE!")


if __name__ == "__main__":
    main()
