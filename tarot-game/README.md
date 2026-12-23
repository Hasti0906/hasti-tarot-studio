# Hasti Tarot Game (`tarot-game/`)

Interactive, **100% local & offline** Tarot reading experience powered by the **78 mastered Pre-Islamic Persian Hasti Tarot cards** (`../deck/cards_mastered/`), approved Card Back (`../deck/frames/card_back_v1.png`), and bilingual dossiers (`../deck/records/`).

---

## Quick Launch
- **Desktop App Mode:** Double-click **Hasti Tarot** on your Desktop (runs `launch_hasti_tarot.pyw` windowlessly in Chrome/Edge `--app` mode and stops all local servers cleanly on close).
- **Terminal / Browser Mode:**
  ```powershell
  & "d:\My Projects\ai-drama-studio\.venv\Scripts\python.exe" run_game.py
  ```
  Opens `http://127.0.0.1:8765/tarot-game/app/`.

---

## Completed Bilingual Voice Version (`v0.6.0-bilingual-voice` · Stage 0 → Phase 4)
- **Interactive Candlelit Reading Table (`app/`):** Midnight velvet & Persian walnut table, live candle flicker, drifting incense smoke, draggable sterling-silver Yin pendant under the ruby pomegranate, fanned deck draw, illustrated candlelit right hand + 3D card flip (`rotateY(180deg)`), live **`EN | فارسی`** RTL toggle (with locked 5-font Persian palette: `B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`), and Solar Hijri / Gregorian Local Reading Journal.
- **Unified Bilingual Tarot Knowledge Engine (`data/`):**
  - `data/hasti_cards.json` (`78` cards merged losslessly from 5 sources + full `*_fa` Persian fields & 78 native Persian essays)
  - `data/spreads.json` (`11` bilingual spreads including *The Three Sacred Fires*)
  - `data/elemental_dignities.json` (`10` bilingual element pairs + spread pattern scanner)
- **Local Auto-GPU Seq2Seq & Persian Tarot Translators (`storyteller.py` + `translator_fa.py`):**
  - Default English: custom fine-tuned Google `flan-t5-base` (`250M`, `models/flan_t5_tarot_v1/`) — Auto-GPU `bfloat16` (`~2s` warm on RTX 4060, automatic CPU fallback).
  - Default Persian (`فارسی`): Hasti's QLoRA-fine-tuned **`TranslateGemma-4B`** (`models/translategemma_hasti_fa_lora/`, `3.25 GB` VRAM on RTX 4060, automatic `IRIS-1.0` CPU fallback) delivering warm literary Persian (**«صمیمیِ ادبی»**) with live 2-stage progress bars and per-`(model + lang)` caching.
  - Optional comparison model switcher (`Qwen2.5-7B-Instruct` opt-in on RTX 4060).
- **Emotional Storytelling Local Bilingual TTS (`tts_worker.py` + `tts_worker_fa.py` + `narrator_tts.py` + `narrator_tts_fa.py`):**
  - **English (`EN`):** Reuses local **Kokoro-82M** ONNX models read-only (`~1.6s` warm, `0.45 GB` VRAM, 4 blended storytelling personas, 19 Pre-Islamic Persian IPA overrides).
  - **Persian (`فارسی`):** Isolated `models/venv_fa_tts/` worker sharing `Homo-GE2PE` (`85 MB`, `0.05 GB` VRAM) + 76-entry **Ancient Iranian Pronunciation Dictionary** (*فَرنبَغ، گُشنَسپ، بُرزین‌مِهر، دَریک*) + Persian Emotion Director:
    - **Default Fast Voice:** `Mana-Persian-Piper` (`~2.6s` warm, `0.05 GB` VRAM).
    - **Optional High-Warmth Studio Voices (Lazy-Loaded):** `F5-TTS-Persian` (`راویِ آرامِ شبانه` & `راویِ شاعرانه`, `1.97 GB` VRAM — coexists alongside `Flan-T5` + `TranslateGemma-4B` on RTX 4060, sentence-chunked with *مکث* capping).
  - Live gold progress bars, playback scrubber, per-`(target + lang + persona + text)` audio cache, and **smooth automatic Cozy Jazz ducking**.

---

## Research & Documentation
- Build Roadmap: [`BUILD_PLAN.md`](BUILD_PLAN.md)
- Change Log & Rollback Guide: [`CHANGELOG.md`](CHANGELOG.md)
- Large Assets & Disk Inventory: [`DISK_INVENTORY.md`](DISK_INVENTORY.md)
- Research Reports (`research/`):
  1. [`tarot_reading_and_databases_research.md`](research/tarot_reading_and_databases_research.md)
  2. [`lightweight_tarot_translator_research.md`](research/lightweight_tarot_translator_research.md)
  3. [`storytelling_emotional_tts_research.md`](research/storytelling_emotional_tts_research.md)
  4. [`persian_offline_tts_research.md`](research/persian_offline_tts_research.md)

---

## Reproducing Git-Ignored Large Assets (Fresh Clone)
Large binary models and 60-minute MP3 tracks are excluded via `.gitignore` so this repo pushes cleanly to GitHub:
1. **Background Music (`assets/audio/`):** `python scripts/fetch_bg_music.py`
2. **Seq2Seq Dataset & Translator (`models/flan_t5_tarot_v1/`):** `python scripts/prepare_seq2seq_dataset.py` then `python scripts/train_seq2seq_translator.py`
3. **Optional 7B Comparison Benchmark (`models/gguf/`):** `python scripts/setup_local_llm.py`

---

## Future Plans
- **Custom Zero-Shot Persian Voice Cloning (`F5-TTS`):** Drop in a custom 6–10 second Persian storytelling voice sample when ready.
