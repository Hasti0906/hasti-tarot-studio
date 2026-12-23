"""Windowless Desktop-App Launcher for Hasti Tarot Game.

Double-clicking the 'Hasti Tarot' Desktop shortcut runs this with pythonw.exe (zero console window):
  1. Starts the multi-threaded HTTP Range server on 127.0.0.1:8765 (so MP3 streaming NEVER blocks card images!).
  2. Launches Hasti Tarot in native desktop app-window mode (Chrome/Edge --app) with zero browser chrome.
  3. Automatically exits the server cleanly when the desktop window is closed.
"""

import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser

# Allow importing shared ThreadingHTTPServer + RangeRequestHandler from run_game.py
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run_game import make_server
import storyteller
import narrator_tts
import translator_fa

PORT = 8765
BASE_URL = f"http://127.0.0.1:{PORT}/tarot-game/app/"

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def find_app_browser():
    for path in BROWSER_CANDIDATES:
        if os.path.exists(path):
            return path
    return None


def main():
    httpd = None
    if not port_in_use(PORT):
        httpd = make_server(PORT, quiet=True)
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        time.sleep(0.25)

    url = f"{BASE_URL}?v={int(time.time())}"
    browser = find_app_browser()
    if browser:
        profile_dir = pathlib.Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir())) / "HastiTarotAppProfile"
        profile_dir.mkdir(parents=True, exist_ok=True)
        cmd = [
            browser,
            f"--app={url}",
            f"--user-data-dir={profile_dir}",
            "--window-size=1440,860",
            "--disk-cache-size=1",
        ]
        try:
            subprocess.run(cmd)
        finally:
            storyteller.stop_llama_server()
            narrator_tts.stop_tts_worker()
            translator_fa.unload_fa_translator()
            if httpd:
                httpd.shutdown()
                httpd.server_close()
    else:
        webbrowser.open(url)
        if httpd:
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                httpd.shutdown()


if __name__ == "__main__":
    main()
