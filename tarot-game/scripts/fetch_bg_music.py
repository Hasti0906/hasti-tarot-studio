"""Inspect and download long-form (15-60+ min), smooth, comforting real music tracks
from Internet Archive (archive.org) into tarot-studio/tarot-game/assets/audio/.
"""

import json
import pathlib
import sys
import urllib.parse
import urllib.request

AUDIO_DIR = pathlib.Path(__file__).resolve().parent.parent / "assets" / "audio"

ITEMS = [
    ("cozy-jazz-relaxing-background-music-calm-jazz-thats-good-to-listen-to-when-you-d", "Cozy Jazz Relaxing Background"),
    ("the-ultimate-relaxing-instrumental-lounge-music-mix", "Ultimate Relaxing Instrumental Lounge Mix"),
    ("smooth-jazz-grooves-vol.-1-relaxing-chill-jazz-music", "Smooth Jazz Grooves Vol. 1"),
    ("vagif-mustafa-zadeh-jazz-compositions-1974", "Vagif Mustafa Zadeh — Mugham Piano Jazz (1974)"),
    ("dudukmeditationarmenianflutepart2", "Middle Eastern Flute / Ney Meditation"),
    ("santur-faramarz-payvar", "Persian Santur — Faramarz Payvar"),
]


def get_meta(item_id):
    url = f"https://archive.org/metadata/{item_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "HastiTarotHobby/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def list_mp3s(meta):
    files = []
    for f in meta.get("files", []):
        name = f.get("name", "")
        if not name.lower().endswith(".mp3"):
            continue
        size_mb = int(f.get("size", 0) or 0) / (1024 * 1024)
        length = f.get("length", "?")
        files.append((name, size_mb, str(length)))
    return files


def download_file(item_id, filename, dest_name):
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    enc = urllib.parse.quote(filename)
    url = f"https://archive.org/download/{item_id}/{enc}"
    dest = AUDIO_DIR / dest_name
    req = urllib.request.Request(url, headers={"User-Agent": "HastiTarotHobby/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as out:
        total = 0
        while True:
            chunk = r.read(256 * 1024)
            if not chunk:
                break
            out.write(chunk)
            total += len(chunk)
    print(f"Downloaded -> {dest} ({total / (1024*1024):.2f} MB)")


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "download":
        download_file(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else pathlib.Path(sys.argv[3]).name)
        return

    for item_id, label in ITEMS:
        try:
            meta = get_meta(item_id)
            mp3s = list_mp3s(meta)
            print(f"\n[{label}] ({item_id}) -> {len(mp3s)} mp3(s)")
            for name, mb, length in mp3s[:6]:
                print(f"   - {name} | {mb:.1f} MB | len={length}")
        except Exception as e:
            print(f"\n[{label}] ERROR: {e}")


if __name__ == "__main__":
    main()
