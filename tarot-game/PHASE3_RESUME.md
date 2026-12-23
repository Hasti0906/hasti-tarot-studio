# Phase 3 (Persian / فارسی Translation) — Resume Checkpoint

> **Purpose:** Persistent progress ledger so Hasti can pause/resume Phase 3 at any moment (even in a fresh conversation when token quota resets) with **zero lost context**.

- **Last Updated:** `2026-12-20`
- **Git Baseline:** `040a225` (`v0.4.2`, English game 100% complete: table, quiet CPU `flan_t5_tarot_v1`, emotional Kokoro-82M TTS, live progress bars, per-spread model/audio caches).
- **Locked Architecture Decision:**
  1. **Dynamic Readings:** Generate in English (`flan_t5_tarot_v1` / optional `qwen25_7b_gpu`) → Translate output locally to Persian (`فارسی`) using a **dedicated non-LLM EN→FA neural translator** + our **Pre-Islamic Persian Tarot Glossary Guard** (`data/persian_tarot_glossary.json`) so card titles & Iranian symbols are never mangled (*«ده جام»* never *«ده فنجان»*).
  2. **Static UI & Cards:** Translate UI labels + 78 cards' static meanings/keywords/`hasti_voice.fa` once offline into natural Persian (building on our already-native Persian `name_fa`, `spreads.json`, `elemental_dignities.json`, and 78 `persian_bridge` essays).
  3. **Hardware / Disk Rules:** Store all model weights/caches strictly on `D:\My Projects\ai-drama-studio\tarot-studio\tarot-game\models\` (keep `C:` clean), prefer quiet CPU inference (`0%` GPU fan), record every new model in `DISK_INVENTORY.md`, and commit every completed step to local Git.

---

## Step-by-Step Checklist (Updated with QLoRA Fine-Tuning First!)

- [x] **Step 3.0A–E — Benchmarks, Font Palette & GPU Verification Complete:**
  - Locked Winner: **`google/TranslateGemma-4B`** (`1.6s` warm on RTX 4060 GPU; ungated 4-bit safetensors base verified at `smdesai/translategemma-4b-it-4bit`).
  - Locked Persian Font Palette (`design/font_preview_fa.html` saved permanently): Display `B Titr` · Heading `B Mehr` · Story `B Koodak` · Handwritten `Far.Khodkar` · UI `Vazirmatn RD FD`.
- [x] **Step 3.1 — Curate Hasti Persian Tarot Fine-Tuning Dataset (`data/en_fa_finetune/`):**
  - Built `400` gold `EN → فارسی (صمیمیِ ادبی · TTS-Ready)` pairs (`360` train + `40` val) covering `78/78` cards (upright + reversed, exact Persian Ezafe grammar), `32` Pre-Islamic Iranian heritage pairs, `16` flagship 3-card readings, and `196` composed multi-card spreads (`0` Arabic `ي/ك`, `0` forbidden slips, `0` slang TTS traps). Sample preview saved in `research/step3_1_dataset_samples.md`.
- [x] **Step 3.2 — QLoRA Fine-Tune `TranslateGemma-4B` on RTX 4060 (`models/translategemma_hasti_fa_lora/`):**
  - Trained 4-bit NF4 QLoRA (`r=16, alpha=32`) on `Infomaniak-AI/vllm-translategemma-4b-it` (`22.3 min`, peak `6.2 GB` VRAM; inference `3.25 GB` VRAM).
  - Validation loss dropped **`5.3112 → 0.3593`** (best Epoch 2 saved automatically!). Held-out card accuracy jumped `3/9 → 9/9` (`100%`) with warm literary **«تو»** (`صمیمیِ ادبی`, TTS-ready). Full Before/After saved in `research/translategemma_lora_eval.md`.
- [x] **Step 3.3 — Wire Fine-Tuned `translator_fa.py` into Backend (`storyteller.py` + `run_game.py`):**
  - Wired 4-bit NF4 `TranslateGemma-4B + Hasti LoRA` (`translator_fa.py`) into `storyteller.py` (`lang: "fa"` 2-stage live progress `0–48%` → `50–98%`), `run_game.py`, and `launch_hasti_tarot.pyw`, with automatic `IRIS-1.0` CPU fallback and VRAM eviction guard for optional `Qwen2.5-7B`. Verified live over HTTP (`POST /api/narrate` + `GET /api/progress` + `GET /api/llm/status`).
- [x] **Step 3.4 — Static Persian Card Data (`data/hasti_cards.json` + `app/reading_engine.js`):**
  - Built & ran `scripts/translate_static_cards_fa.py` using Hasti's fine-tuned `TranslateGemma-4B Hasti LoRA` (`2,005` unique strings across all `78` cards, non-destructively adding `*_fa` keywords, summaries, traditional bullet notes, Love/Career/Mood/Spiritual domains, Yes/No summaries, reflection questions, and Persian astrology labels; `0` integrity errors, `0` Arabic `ي/ك`). Upgraded `app/reading_engine.js` for warm Persian Instant Synthesis (`صمیمیِ ادبی`).
- [x] **Step 3.5 — Full RTL `English | فارسی` App (`app/i18n.js`, `style.css`, `index.html`, `app.js`):**
  - Top-bar `EN | فارسی` toggle (`localStorage` persisted), locked 5-font Persian palette (`B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`), all 6 RTL CSS fixes (zero cursive `letter-spacing`, zero faux italic, `line-height: 1.95`, CSS Logical Properties, strictly LTR `#tableStage`/table cards/audio controls), Jalali Solar Hijri journal dates, Persian digits `۰–۹`, per-`(model + lang)` AI cache (with automatic EN pre-cache on FA generation), Phase 4 Persian TTS notice, end-to-end verified, and tagged `v0.5.0-bilingual`!
- [ ] **Next After Phase 3 Approval → Phase 4:** Local Offline Persian TTS (`xmanii/Ava-82M` / `F5-TTS Persian + persian-g2p-tiny`) + Ancient-Iranian Diacritics/IPA Pronunciation Dictionary (`فَرنبَغ`, `گُشنَسپ`, `بُرزین‌مهر`, `سِپندارمَذ`, `اَشا`, `پَتیو`, `دَریک`, `آناهیتا`, `سیمرغ`).

---

## One-Line Resume Prompt (For a Fresh Chat If Tokens Run Out)
> `Read d:\My Projects\ai-drama-studio\tarot-studio\tarot-game\PHASE3_RESUME.md and resume from the first unchecked step.`
