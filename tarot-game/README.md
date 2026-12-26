# Hasti Tarot Game (`tarot-game/`)

> Part of **[Hasti Tarot Studio](../README.md)** · Interactive, **100% local & offline** bilingual (`EN | فارسی` RTL) Tarot reading application powered by the **78 mastered Pre-Islamic Persian Hasti Tarot cards** (`../deck/cards_mastered/`), approved Card Back (`../deck/frames/card_back_v1.png`), and bilingual dossiers (`../deck/records/`).

---

## Quick Launch

- **Terminal / Browser Mode:**
  ```powershell
  # From the tarot-game/ directory (using your Python 3.11+ virtual environment)
  python run_game.py
  ```
  Starts the local server and opens `http://127.0.0.1:8765/tarot-game/app/`.

- **Desktop App Mode (Windows):**
  ```powershell
  pythonw launch_hasti_tarot.pyw
  ```
  Launches windowlessly in Chrome/Edge `--app` mode (or pin as a Desktop shortcut with `assets/hasti_tarot.ico`) and cleanly stops all local model workers on close.

---

## Completed Bilingual Voice Release (`v0.6.0-bilingual-voice` · Stage 0 – Phase 4)

- **Interactive Candlelit Reading Table (`app/`):**
  - Midnight velvet & Persian walnut table, live candle flicker, drifting incense smoke, draggable sterling-silver Yin pendant under the ruby pomegranate, fanned deck draw, and illustrated candlelit right hand + 3D card flip (`rotateY(180deg)`).
  - Live **`EN | فارسی`** RTL toggle with a curated 5-font Persian palette (`B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`) and Solar Hijri / Gregorian local reading journal.
- **Unified Bilingual Tarot Knowledge Engine (`data/`):**
  - `data/hasti_cards.json` — 78 cards merged losslessly from 5 sources with complete `*_fa` Persian fields and 78 native Persian essays.
  - `data/spreads.json` — 11 bilingual spreads (including *The Three Sacred Fires*).
  - `data/elemental_dignities.json` — 10 bilingual elemental dignity pairs + spread pattern scanner (`app/reading_engine.js`).
- **Local Auto-GPU Seq2Seq & Literary Persian Translators (`storyteller.py` + `translator_fa.py`):**
  - **English Default:** Custom fine-tuned Google `flan-t5-base` (`250M`, `models/flan_t5_tarot_v1/`) — Auto-GPU `bfloat16` (`~2.3s` warm on RTX 4060, automatic CPU fallback).
  - **Persian (`فارسی`) Default:** QLoRA-fine-tuned **`TranslateGemma-4B`** (`models/translategemma_hasti_fa_lora/`, `3.25 GB` VRAM on RTX 4060, automatic `IRIS-1.0` CPU fallback) delivering warm literary Persian (**«صمیمیِ ادبی»**) with live 2-stage progress bars and per-`(model + lang)` caching.
  - **Optional Comparison Switcher:** Opt-in `Qwen2.5-7B-Instruct` mode sharing the single `llama-server` VRAM slot safely on 8 GB GPUs.
- **Emotional Storytelling Local Bilingual TTS (`tts_worker.py` + `tts_worker_fa.py` + `narrator_tts*.py`):**
  - **English (`EN`):** Reuses local **Kokoro-82M** ONNX models (`~1.1–1.6s` warm, `0.45 GB` VRAM, 4 blended storytelling personas, 19 Pre-Islamic Persian IPA overrides).
  - **Persian (`فارسی`):** Isolated Python 3.11 worker (`models/venv_fa_tts/`) sharing `Homo-GE2PE` (`85 MB`, `0.05 GB` VRAM) + 76-entry **Ancient Iranian Pronunciation Dictionary** (`data/persian_ancient_pronunciation.json`: *فَرنبَغ، گُشنَسپ، بُرزین‌مِهر، دَریک*) + Persian Emotion Director:
    - **Default Fast Voice:** `Mana-Persian-Piper` (`~0.76s` warm on CPU ONNX, `0 GB` VRAM).
    - **Optional High-Warmth Studio Voices (Lazy-Loaded):** `F5-TTS-Persian` (*راویِ آرامِ شبانه* & *راویِ شاعرانه*, `1.97 GB` VRAM — coexists alongside `Flan-T5` + `TranslateGemma-4B` on RTX 4060, sentence-chunked with *مکث* capping).
  - Live gold progress bars, playback scrubber, per-`(target + lang + persona + text)` audio cache, and **smooth automatic Cozy Jazz ducking**.

---

## Reproducing Git-Ignored Large Assets (Fresh Clone)

Large binary model weights and 60-minute ambient tracks are excluded via `.gitignore` so the repository stays lean and fast to clone:

1. **Ambient Background Music (`assets/audio/`):**
   ```powershell
   python scripts/fetch_bg_music.py
   ```
2. **Seq2Seq Dataset & English Storyteller (`models/flan_t5_tarot_v1/`):**
   ```powershell
   python scripts/prepare_seq2seq_dataset.py
   python scripts/train_seq2seq_translator.py
   ```
3. **EN→FA Literary Dataset & TranslateGemma QLoRA (`models/translategemma_hasti_fa_lora/`):**
   ```powershell
   python scripts/build_en_fa_finetune_dataset.py
   python scripts/train_translategemma_fa_lora.py
   ```
4. **Optional 7B Comparison Model (`models/gguf/`):**
   ```powershell
   python scripts/setup_local_llm.py
   ```

---

## Documentation & Research

- **Back to Flagship Overview:** [`../README.md`](../README.md)
- **Full Research & Benchmark Index:** [`../docs/RESEARCH_INDEX.md`](../docs/RESEARCH_INDEX.md)
- **Build Roadmap:** [`BUILD_PLAN.md`](BUILD_PLAN.md)
- **Change Log & Reversibility Ledger:** [`CHANGELOG.md`](CHANGELOG.md)
- **Large Assets & Disk Inventory:** [`DISK_INVENTORY.md`](DISK_INVENTORY.md)

---

## Roadmap Ideas

- **Custom Zero-Shot Persian Voice Cloning (`F5-TTS`):** Drop in a custom 6–10 second Persian storytelling voice sample for personalized narration.
- **Beat-1 Streaming TTS:** Stream the first narrated beat in `~2–3s` while subsequent beats synthesize silently in the background.
