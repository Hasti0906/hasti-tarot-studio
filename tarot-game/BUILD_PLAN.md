# Hasti Tarot Game — Master Build Plan (English-Complete-First)

*Updated:* `2026-12-20` — **Complete English end-to-end (Table → Human-Like Local LLM → Local Kokoro-82M TTS) first; once approved, expand cleanly into Persian (`فارسی`) text + Persian TTS!**  
*Constraint:* **100% Local & Offline (Zero Paid APIs)** · Running on Windows 11 + **NVIDIA RTX 4060 (8 GB VRAM)**

---

## Completed Full Bilingual Voice Product (Stage 0 → Phase 4 · Tagged `v0.6.0-bilingual-voice`)
- **Stage 0 (Done):** 78 mastered cards, bilingual guidebook PDF, mystical candlelit walnut-and-velvet table + animated candles/smoke + Hasti's sterling-silver Yin pendant tucked under the ruby pomegranate, 60-min Cozy Calm Jazz + 22-min Persian Ney, color/mood tokens, open Tarot & Persian TTS research.
- **Phase 1 (Done):** Unified `data/hasti_cards.json` (`78` cards, 5 sources merged losslessly), `data/spreads.json` (`11` bilingual spreads), `data/elemental_dignities.json` (`10` element pairs + macro patterns), verified `0` errors.
- **Phase 2A (Done):** Playable table app (`app/`), illustrated candlelit hand + 3D card flip, offline rule-based synthesis engine, Reading Journal, multi-threaded HTTP Range server (`run_game.py` / `launch_hasti_tarot.pyw`), Desktop shortcut + custom **Azar Sacred Fire** icon (`hasti_tarot.ico`).
- **Phase 2B (Done):** Lightweight fine-tuned Google Encoder–Decoder Seq2Seq Tarot Translator (`models/flan_t5_tarot_v1/`, fine-tuned on `5,949` Tarot pairs, Auto-GPU CUDA `bfloat16` `~2s` warm with automatic CPU fallback) + opt-in `Qwen2.5-7B` comparison switcher.
- **Phase 2C (Done):** Local Offline Emotional Storytelling English TTS (`tts_worker.py` + `narrator_tts.py` + `/api/tts`), reusing local `read-aloud` Kokoro-82M ONNX models (Auto-GPU CUDA `~1.6s` warm, CPU fallback), 4 blended storytelling personas, Tarot Emotion Director, 19 Pre-Islamic Persian IPA pronunciations, live gold progress bar + audio scrubber, and smooth automatic Cozy Jazz ducking.
- **Phase 3 (Done — `v0.5.0-bilingual`):** Full Bilingual **`EN | فارسی`** RTL App + Fine-Tuned Local Persian Tarot Translator:
  - Curated `400` gold `صمیمیِ ادبی` (TTS-ready) EN→FA Tarot pairs (`data/en_fa_finetune/`) and QLoRA-fine-tuned **`TranslateGemma-4B`** on RTX 4060 (`models/translategemma_hasti_fa_lora/`, `val_loss 5.31 → 0.36`, `3.25 GB` VRAM, automatic `IRIS-1.0` CPU fallback).
  - Non-destructively translated all remaining static fields across all `78` cards in `data/hasti_cards.json` (`2,005` unique strings) + upgraded `app/reading_engine.js` for warm Persian Instant Synthesis.
  - Built full RTL `EN | فارسی` UI (`app/i18n.js`, `style.css`, `index.html`, `app.js`) using Hasti's locked 5-font Persian palette (`B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`), all 6 RTL CSS rules, untouched Left → Right table card positions, Solar Hijri (Jalali) journal dates, Persian digits `۰–۹`, and per-`(model + lang)` caching.
- **Phase 4 (Done — `v0.6.0-bilingual-voice`):** Local Offline Persian (`فارسی`) Dual-Tier Emotional Storytelling TTS:
  - Audited all 78 cards & 11 spreads to build `data/persian_ancient_pronunciation.json` (`76` Pre-Islamic Iranian & Tarot homograph entries: *فَرنبَغ، گُشنَسپ، بُرزین‌مِهر، سِپَندارمَذ، دَریک، سَرو، مِهر، سیمُرغ، آناهیتا*).
  - Benchmarked `Ava-82M` (rejected for metallic timbre), `Mana-Persian-Piper`, and `F5-TTS-Persian` against English Kokoro-82M (`research/persian_tts_benchmark_report.md`).
  - Built isolated `tts_worker_fa.py` + `narrator_tts_fa.py` sharing one lightweight `Homo-GE2PE` (`85 MB`, `0.05 GB` VRAM) + Hasti Ancient Lexicon frontend, Persian Tarot text normalizer, and Persian Emotion Director:
    - **Default Fast Voice (`piper_mana_fast`):** `Mana-Persian-Piper` (`~2.6s` warm, `0.05 GB` VRAM).
    - **Optional High-Warmth Studio Voices (Lazy-Loaded on demand):** `F5-TTS-Persian` (`f5_arvand_calm` & `f5_poetic_story`, NO ByT5, `1.97 GB` VRAM — coexists alongside `Flan-T5` + `TranslateGemma-4B` on 8 GB RTX 4060, sentence-chunked with awkward-pause *مکث* capping!).
  - Wired bilingual `/api/tts` + live Persian narrator player in **فالِ کامل** & **جزئیاتِ کارت** with RTL gold progress bar, scrubber, per-`(target + lang + persona + text)` audio cache, and smooth Cozy Jazz ducking.

---

## Future Plans (Optional Post-Release Ideas)
- **Custom Zero-Shot Voice Cloning (Persian `F5-TTS`):** Allow Hasti to drop a 6–10 second personal or custom Persian storytelling reference clip into `models/tts_fa/custom_voices/` to clone a bespoke Hasti Tarot narrator voice.
- **Optional Disk Cleanup:** Rejected benchmark models (`HY-MT1.5-1.8B`, `Ava-82M`, `ByT5-IPA`) are logged in `DISK_INVENTORY.md` and can be removed whenever desired.
