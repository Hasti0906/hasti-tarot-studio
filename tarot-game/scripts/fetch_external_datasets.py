"""Fetch open-source Tarot reading datasets into tarot-studio/tarot-game/data/external/.

Targets:
  1. Tarotoo (Tarotoo-com/tarotoo-tarot-dataset / HF Tarotoo/tarotoo-tarot-card-meanings)
     -> Love, Career, Yes/No, Zodiac, Planet, Element for all 78 cards
  2. Tarostarot (HF tarostarot/tarot-card-data)
     -> Structured card metadata + Yes/No/Maybe rationales
  3. Dendory/tarot (HF Dendory/tarot)
     -> Multi-card tarot reading narratives (for future human-like reading synthesis / fine-tuning)
"""

import json
import pathlib
import urllib.error
import urllib.request

OUT_ROOT = pathlib.Path(__file__).resolve().parent.parent / "data" / "external"


def fetch_url(url, dest_path, timeout=45):
    req = urllib.request.Request(url, headers={"User-Agent": "HastiTarotResearch/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_bytes(data)
    return len(data)


def fetch_hf_repo_files(repo_id, out_dir, max_file_mb=25):
    """List files in a Hugging Face dataset repo via HF API and download small data files."""
    api_url = f"https://huggingface.co/api/datasets/{repo_id}"
    req = urllib.request.Request(api_url, headers={"User-Agent": "HastiTarotResearch/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        meta = json.loads(resp.read().decode("utf-8"))

    siblings = meta.get("siblings", [])
    downloaded = []
    for s in siblings:
        rfn = s.get("rfilename", "")
        low = rfn.lower()
        if not any(low.endswith(ext) for ext in (".json", ".jsonl", ".csv", ".parquet", ".md")):
            continue
        if low.startswith("."):
            continue
        raw_url = f"https://huggingface.co/datasets/{repo_id}/resolve/main/{rfn}"
        dest = out_dir / rfn
        try:
            # Quick HEAD check for size
            hreq = urllib.request.Request(raw_url, method="HEAD", headers={"User-Agent": "HastiTarotResearch/1.0"})
            with urllib.request.urlopen(hreq, timeout=20) as hresp:
                clen = int(hresp.headers.get("Content-Length", "0") or "0")
            if clen > max_file_mb * 1024 * 1024:
                print(f"  [SKIP >{max_file_mb}MB] {repo_id}/{rfn} ({clen/(1024*1024):.1f} MB)")
                continue
            nbytes = fetch_url(raw_url, dest)
            downloaded.append((rfn, nbytes))
            print(f"  [OK] {repo_id}/{rfn} -> {nbytes:,} bytes")
        except Exception as e:
            print(f"  [WARN] {repo_id}/{rfn}: {e}")
    return downloaded


def fetch_github_tarotoo(out_dir):
    """Fallback/direct fetch of Tarotoo GitHub repo files."""
    base = "https://raw.githubusercontent.com/Tarotoo-com/tarotoo-tarot-dataset/main"
    got = []
    for fn in ["cards.json", "cards.jsonl", "cards.csv", "data/cards.json", "README.md"]:
        url = f"{base}/{fn}"
        try:
            nbytes = fetch_url(url, out_dir / pathlib.Path(fn).name)
            got.append((fn, nbytes))
            print(f"  [OK] GitHub Tarotoo/{fn} -> {nbytes:,} bytes")
        except urllib.error.HTTPError:
            pass
        except Exception as e:
            print(f"  [WARN] GitHub Tarotoo/{fn}: {e}")
    return got


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    summary = {}

    print("=== 1. Tarotoo (Hugging Face + GitHub) ===")
    tarotoo_dir = OUT_ROOT / "tarotoo"
    got = []
    try:
        got = fetch_hf_repo_files("Tarotoo/tarotoo-tarot-card-meanings", tarotoo_dir)
    except Exception as e:
        print(f"  [INFO] HF Tarotoo error: {e}")
    if not got:
        got = fetch_github_tarotoo(tarotoo_dir)
    summary["tarotoo"] = got

    print("\n=== 2. Tarostarot (Hugging Face) ===")
    ts_dir = OUT_ROOT / "tarostarot"
    try:
        summary["tarostarot"] = fetch_hf_repo_files("tarostarot/tarot-card-data", ts_dir)
    except Exception as e:
        print(f"  [WARN] HF tarostarot error: {e}")
        summary["tarostarot"] = []

    print("\n=== 3. Dendory/tarot (Hugging Face — Human-like Multi-Card Readings) ===")
    den_dir = OUT_ROOT / "dendory_tarot"
    try:
        summary["dendory_tarot"] = fetch_hf_repo_files("Dendory/tarot", den_dir, max_file_mb=30)
    except Exception as e:
        print(f"  [WARN] HF Dendory/tarot error: {e}")
        summary["dendory_tarot"] = []

    print("\n=== 4. ekelen/tarot-api card_data.json (Classic Waite 1910 Reference) ===")
    waite_dir = OUT_ROOT / "waite_tarotapi"
    try:
        nbytes = fetch_url(
            "https://raw.githubusercontent.com/ekelen/tarot-api/master/static/card_data.json",
            waite_dir / "card_data.json",
        )
        print(f"  [OK] ekelen/tarot-api card_data.json -> {nbytes:,} bytes")
        summary["waite_tarotapi"] = [("card_data.json", nbytes)]
    except Exception as e:
        print(f"  [WARN] waite_tarotapi error: {e}")
        summary["waite_tarotapi"] = []

    manifest = OUT_ROOT / "_manifest.json"
    manifest.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nSaved download manifest -> {manifest}")


if __name__ == "__main__":
    main()
