# Hasti Tarot Game — Change Log & Reversibility Ledger

> **Policy:** Every phase is additive and reversible. Original card artwork (`../deck/cards/`), card dossiers (`../deck/records/`), raw downloaded datasets (`data/external/`), and the global `read-aloud` skill (`C:\Users\msp\.gemini\config\skills\read-aloud\`) are never modified in place.

---

## [Disk Cleanup — Tier A Unused Models & Caches] (`2026-12-23`)
- Reclaimed **`9.96 GB`** on `D:` drive (`18.80 GB` → `28.76 GB` free) by removing confirmed Tier A unused/rejected benchmark models and caches (`_pip_cache`, `hf_cache`, raw `translategemma_4b` GGUF, `persian_text_to_ipa_byt5`, `hy_mt_1_8b`, `nllb_600m_ct2_int8`, `ava_82m`, `ava_cache/huggingface`, `research/tts_fa_samples`, `static_cards_fa_cache.json`, `cards_mastered_test*`).
- Kept `Qwen2.5-7B-Instruct` + `llama_bin` intact as requested; verified all active engines (`Flan-T5`, `Qwen2.5-7B`, `TranslateGemma Hasti LoRA`, `IRIS-1.0`, `Kokoro-82M`, `Mana-Piper`, `F5-TTS`) and database integrity (`0` errors).

---

## [Asset Update — `p09` Nine of Pentacles] (`2026-12-21`)
- **Note:** `remove the extra hand`
- Replaced `p09_nine_of_pentacles_v1.jpeg` with Hasti's edited artwork (archiving previous versions cleanly under `_archive/`), re-applied the canonical `#FF2020` Master Frame mask (`hasti_master_mask_v1.png`, ECC `0.9296`, sharpness `893 → 2694`), updated `../deck/cards_mastered/p09_nine_of_pentacles_v1.jpeg`, regenerated the app & guidebook thumbnail `../guidebook/assets/p09_nine_of_pentacles.jpg`, rebuilt `../guidebook/hasti_tarot_guidebook_v1.pdf`, and verified `0` database integrity errors.

---

## [v0.6.0-bilingual-voice] — Phase 4 Complete: Local Offline Persian (`فارسی`) Dual-Tier Storytelling TTS (`2026-12-20`)
**Goal:** Bring full 100% local offline Persian storytelling narration to Hasti Tarot with zero metallic vocoder artifacts, exact Pre-Islamic Iranian pronunciation (*فَرنبَغ، گُشنَسپ، بُرزین‌مِهر، دَریک*), and both a featherweight instant voice and a high-warmth studio storytelling voice coexisting on RTX 4060.

### Added
- `data/persian_ancient_pronunciation.json` & `scripts/audit_persian_pronunciation.py` — 76-entry Pre-Islamic Iranian, Avestan, Shahnameh & Tarot homograph pronunciation dictionary (diacritized Persian + exact Unicode IPA).
- `scripts/benchmark_persian_tts.py` & `research/persian_tts_benchmark_report.md` — 4-model isolated benchmark (`English Kokoro-82M` vs. `Ava-82M`, `F5-TTS-Persian`, and `Mana-Persian-Piper`).
- `tts_worker_fa.py` — Isolated Python 3.11 (`models/venv_fa_tts/`) persistent Persian TTS worker featuring:
  - Shared `Homo-GE2PE` (`85 MB`, `0.05 GB` VRAM Auto-GPU / CPU fallback) + Hasti Ancient Lexicon guard (eliminating the `1.14 GB` ByT5 frontend!).
  - `clean_persian_tarot_prose()` normalizer (numbers → Persian words, card slash phrasing, ZWNJ & Persian `ی/ک` enforcement).
  - Persian Tarot Emotion Director (spread mood profiles + per-sentence shadow/warmth/question/closing cadence & breath pauses).
  - **Default Fast Voice (`piper_mana_fast`):** `Mana-Persian-Piper` (`~2.6s` warm, `0.05 GB` VRAM).
  - **Optional Studio Voices (Lazy-Loaded):** `F5-TTS-Persian` (`f5_arvand_calm` & `f5_poetic_story`, `1.97 GB` VRAM — coexists alongside `Flan-T5` + `TranslateGemma-4B` on 8 GB RTX 4060, sentence-chunked with awkward-pause *مکث* capping).
- `narrator_tts_fa.py` — Lazy process bridge with live beat-by-beat progress streaming, `unload_f5_gpu()` VRAM coordination, and clean temp-WAV deletion.

### Modified
- `narrator_tts.py`, `storyteller.py`, `run_game.py` — Added bilingual `lang: "en" | "fa"` routing on `/api/tts` and `/api/tts/status`, Persian progress stages, and VRAM safety with optional `Qwen2.5-7B`.
- `app/i18n.js` & `app/app.js` — Replaced the Phase 4 placeholder with the live Persian narrator player in **فالِ کامل** and **جزئیاتِ کارت**, independent EN/FA voice selection, `✓` cached-voice badges, RTL gold progress bar, scrubber, and smooth Cozy Jazz ducking.
- `BUILD_PLAN.md`, `DISK_INVENTORY.md`, `PHASE4_TTS_PLAN.md`, `README.md` — Updated for `v0.6.0-bilingual-voice` release (marking custom voice cloning as a Future Plan).

---

## [v0.5.0-bilingual] — Phase 3 Complete: Bilingual EN | فارسی RTL App & Fine-Tuned Persian Tarot Translator (`2026-12-20`)
**Goal:** Ship the complete, 100% offline bilingual **English | فارسی** Hasti Tarot experience powered by Hasti's QLoRA-fine-tuned `TranslateGemma-4B` Persian Tarot translator, fully translated 78-card static database, locked 5-font Persian typography, and full RTL layout polish.

### Added (Steps 3.4–3.5)
- `scripts/translate_static_cards_fa.py` — GPU-batched, resumable non-destructive translator adding `*_fa` static fields across all `78` cards in `data/hasti_cards.json` (`2,005` unique strings: keywords, summaries, traditional notes, Love/Career/Mood/Spiritual domains, Yes/No nuance, reflection questions, and Persian solar/astronomical labels; `0` integrity errors, `0` Arabic `ي/ك`).
- `app/i18n.js` — Complete bilingual `EN` / `فارسی` (`صمیمیِ ادبی`) UI localization dictionary, Persian digit formatter (`۰–۹`), Solar Hijri (Jalali) journal date formatter (`fa-IR`), and card/element/suit/domain helpers.

### Modified (Steps 3.4–3.5)
- `data/hasti_cards.json` — Non-destructively enriched with complete `*_fa` static fields for all `78` cards.
- `app/reading_engine.js` — Upgraded `getDomainInsight`, `computeElementalPairs`, `computeMacroPatterns`, and `synthesizeReading` for warm native Persian Instant Synthesis while preserving English fields for Stage 1 neural narration.
- `app/style.css` — Added Hasti's locked 5-font Persian palette under `html[lang="fa"]` (`B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`, `IRANSansWeb`), zero cursive `letter-spacing`, zero faux italics, `line-height: 1.95` on Persian prose, CSS Logical Properties, strictly LTR `#tableStage`/`.audio-pill`/`.tts-scrubber`, and RTL progress gradient.
- `app/index.html` & `app/app.js` — Added live top-bar **`EN | فارسی`** toggle (`localStorage` persisted), per-`(modelId + lang)` AI cache (with bonus EN pre-cache when generating FA), untouched Left → Right table card coordinates, Jalali journal dates, and a calm Phase 4 Persian TTS notice in Persian mode (keeping English Kokoro-82M TTS 100% intact in English mode).
- `BUILD_PLAN.md`, `PHASE3_RESUME.md`, `README.md`, `.gitignore` — Updated for `v0.5.0-bilingual` release.

---

## [Phase 3.3] — Local Offline Persian Translator Backend Integration (`2026-12-20`)
### Added
- `translator_fa.py` — 100% local offline EN→FA Tarot translator loading Hasti's QLoRA-fine-tuned `TranslateGemma-4B` (`models/translategemma_hasti_fa_lora/` on 4-bit NF4 `translategemma_4b_base/`) on RTX 4060 GPU (`3.25 GB` VRAM) with live `BaseStreamer` token progress, Persian orthography/ZWNJ/Tarot glossary polish, `unload_fa_translator()` VRAM release, and automatic `IRIS-1.0` CPU fallback.

### Modified
- `storyteller.py`, `run_game.py`, `launch_hasti_tarot.pyw` — Added `lang: "fa"` 2-stage reading flow (`0–48%` Flan-T5 → `50–98%` TranslateGemma Hasti LoRA), exposed `fa_translator` readiness on `/api/llm/status`, added Persian progress labels, VRAM safety with optional `Qwen2.5-7B`, and clean GPU release on shutdown.

---

## [Phase 3.1–3.2] — Gold Persian Tarot Dataset & TranslateGemma-4B QLoRA Fine-Tuning (`2026-12-20`)
### Added
- `PHASE3_MASTER_PLAN.md` — Complete single-source-of-truth Phase 3 specification (models, GPU budget, TTS-ready `صمیمیِ ادبی` contract, locked 5-font palette, unchanged Left → Right table positions, all 6 RTL rules, and Phase 4 ancient-Iranian diacritics note).
- `scripts/build_en_fa_finetune_dataset.py` & `data/en_fa_finetune/` — `400` gold `EN → فارسی` pairs (`360` train / `40` val) covering `78/78` cards upright & reversed + `32` Pre-Islamic Iranian heritage pairs (`0` QA errors).
- `scripts/train_translategemma_fa_lora.py` & `research/translategemma_lora_eval.md` — QLoRA fine-tuning of `TranslateGemma-4B` on RTX 4060 (`val_loss 5.3112 → 0.3593` at best Epoch 2, saved to `models/translategemma_hasti_fa_lora/`, `3.25 GB` inference VRAM, `9/9` held-out card accuracy).

---

## [v0.4.3] — Auto-GPU Acceleration (RTX 4060 CUDA Default · CPU Fallback) (`2026-12-20`)
**Goal:** Move both `flan_t5_tarot_v1` and `Kokoro-82M` onto CUDA GPU by default (falling back cleanly to CPU only when no CUDA GPU is available), cutting warm English reading + voice latency from `~16s` down to `~3.4s`.

### Modified
- `storyteller.py` — Auto-detects CUDA (`torch.cuda.is_available()`) and runs `flan_t5_tarot_v1` in `bfloat16` on GPU (`~0.49 GB` VRAM, `~2.3s` warm) with automatic CPU fallback; also falls back `-ngl 0` for `llama-server` if no CUDA GPU exists.
- `tts_worker.py` & `narrator_tts.py` — Removed forced CPU lock; auto-selects `CUDAExecutionProvider` (`~0.45 GB` VRAM, `~1.1s` warm) with automatic `CPUExecutionProvider` fallback and reports the live hardware badge via `/api/tts/status`.
- `app/app.js` — Displays the live active hardware badge (`RTX 4060 GPU` or `CPU`) dynamically in progress bars and narrator status.

---

## [Phase 3.0 — Research & Benchmarks] — Persian (`فارسی`) Translator Evaluation (`2026-12-20`)
### Added
- `PHASE3_RESUME.md` — Persistent Phase 3 checklist and resume tracker.
- `data/persian_tarot_glossary.json` — Locked Pre-Islamic Persian Tarot glossary (`90` card title aliases, suits, orientations, elements, and Iranian heritage terms).
- `scripts/test_en_fa_translators.py` & `scripts/test_dedicated_gguf_translators.py` — Quiet-CPU benchmark scripts for all 4 local offline non-chatbot translators.
- `research/persian_translator_full_comparison.md` (plus individual logs `en_fa_translator_taste_test.md` & `en_fa_dedicated_translators_taste_test.md`) — Unified side-by-side comparison of English source, Reference Persian, `TranslateGemma-4B`, `HY-MT1.5-1.8B`, `IRIS-Translate-1.0`, and `NLLB-200-600M INT8`.
- `scripts/benchmark_full_pipeline_latency.py`, `research/pipeline_latency_report.md`, & `research/pipeline_latency_results.json` — Real Cold/Warm wall-clock latency benchmark across `flan_t5_cpu`, `IRIS-1.0`, `NLLB-600M`, `TranslateGemma-4B` (CPU + GPU), and `Kokoro-82M` TTS.
- `research/persian_formality_style_transfer_research.md` & `research/persian_architecture_and_combinatorics_study.md` — Persian formality style-transfer research, Phase 4 TTS constraints, and combinatorial pre-generation feasibility study.
- `research/persian_ui_rtl_design_guide.md` — Persian (`fa-IR`) RTL UI/UX, typography, Persian-vs-Arabic localization rules, and exact line-by-line audit of 6 RTL traps in `app/style.css` & `app/index.html`.

### Updated
- `DISK_INVENTORY.md` — Logged all 4 downloaded EN→FA benchmark models on `D:` (`iris_1_0`, `nllb_600m_ct2_int8`, `hy_mt_1_8b`, `translategemma_4b`).

---

## [v0.4.2] — Per-Spread Model & Voice Multi-Cache Fix (`2026-12-20`)
**Goal:** Stop re-generating readings and re-synthesizing voice audio when switching back and forth between models or voice personas on the same spread.

### Fixed (`app/app.js`)
- Added per-spread `state.aiCache[modelId]`: switching between `Flan-T5` and `Qwen2.5-7B` now restores any previously generated reading instantaneously (`0s`), with a `✓` marker in the model dropdown; only **`↻ Translate Again`** forces a fresh regeneration.
- Added per-spread `state.ttsCache` (`Map` keyed by `target + persona + text`): switching models, voice personas, or inspecting different cards now pauses without deleting cached audio blobs, enabling instant (`0s`) replay when switching back; all audio blobs are cleanly revoked only when starting a **New Reading**.

---

## [v0.4.1] — Live Illuminated Progress Bars & Audio Scrubber (`2026-12-20`)
**Goal:** Give real-time, authentic visual feedback during both Tarot translation (Flan-T5 / Qwen2.5-7B) and emotional Kokoro TTS synthesis, styled in the deck's Persian gold-and-lapis aesthetic.

### Modified
- `tts_worker.py` & `narrator_tts.py` — Stream real beat-by-beat progress events (`pct`, beat index, emotional mood) from Kokoro-82M synthesis.
- `storyteller.py` — Added `BaseStreamer` live token progress for `flan_t5_cpu` (including multi-chapter spreads) and SSE streaming token progress for optional `qwen25_7b_gpu`.
- `run_game.py` — Added thread-safe in-memory progress registry and `GET /api/progress?job=<id>`.
- `app/style.css` & `app/app.js` — Added Persian candlelit gold-and-Azar-flame progress bars (`.tarot-progress`) with live percentage/stage/elapsed readout, smooth in-place DOM updates (zero panel flicker), and an interactive gold audio playback scrubber (`0:00 / 0:22`) for both Full Reading and Card Details narration.

---

## [v0.4.0] — Phase 2C: English Local Offline Emotional Storytelling TTS (`2026-12-20`)
**Goal:** Give Tarot predictions warm, human-like emotional storytelling speech on quiet laptop CPU with zero extra model downloads and smooth Cozy Jazz ducking.

### Added
- `tts_worker.py` — Persistent quiet-CPU (`CPUExecutionProvider`, 4 threads) Kokoro-82M worker running inside the existing `read-aloud/.venv` (reusing `kokoro-v1.0.onnx`, `voices-v1.0.bin`, and `misaki` G2P read-only, skipping all math/LaTeX rules). Implements:
  - **4 blended storytelling voice personas** via `(510, 1, 256)` style-vector interpolation (*Candlelit Mystic*, *Warm Confidante*, *Fireside Sage*, *Velvet Whisper*).
  - **Tarot Emotion Director:** spread-level mood profiles (`fire`, `water`, `air`, `earth`, `shadow`, `ceremonial`, `balanced`) + sentence-level micro-pacing, breath pauses (`—`, `...`, `?`, paragraphs), and live style-vector softening/warmth tinting (`opening`, `shadow_tender`, `hope_warm`, `question`, `closing`).
  - **19 Pre-Islamic Persian Misaki IPA overrides** (*Azar, Asha, Atashdan, Simurgh, Anahita, Persepolis, Pairidaeza, Damavand, Daric, Hasti…*), verified `0` mismatches.
- `narrator_tts.py` — Lazy worker bridge (`get_tts_status`, `synthesize_tarot_audio`, `stop_tts_worker`) returning in-memory `24 kHz PCM_16` WAV bytes and auto-deleting temp WAVs in `models/tts_tmp/`.
- `research/storytelling_emotional_tts_research.md` — Audit of `read-aloud` setup + storytelling prosody techniques + comparison vs. Chatterbox 0.5B, Orpheus-TTS, Dia 1.6B, and Phase 4 Persian engines.

### Modified
- `run_game.py` — Added `GET /api/tts/status`, `POST /api/tts`, and clean `narrator_tts.stop_tts_worker()` on server shutdown.
- `launch_hasti_tarot.pyw` — Added clean `narrator_tts.stop_tts_worker()` on desktop app window close.
- `app/app.js` — Added **🔊 Listen to Reading** player bar, Voice Persona selector, **🔊 Listen** button in Card Details, audio blob caching, and smooth cosine **automatic Cozy Jazz ducking** (`100% → 22%` over `600 ms` on play; swells back over `1200 ms` on pause/end).
- `app/style.css` — Added `.tts-bar`, `.tts-play-btn`, `.tts-stop-btn`, `.persona-select`, `.tts-meta`, and `.sec-head-row` styles.
- `BUILD_PLAN.md` — Marked Phase 2B & Phase 2C complete; updated Approval Gate for Phase 3 (Persian).

---

## [v0.3.0] — Phase 2B: Lightweight Fine-Tuned Seq2Seq Tarot Translator (`2026-12-20`)
**Goal:** Replace heavy GPU-fan-spinning 7B inference with a quiet, fast, custom fine-tuned Encoder–Decoder Tarot Translator while keeping the 7B model strictly opt-in for side-by-side comparison.

### Added
- `research/lightweight_tarot_translator_research.md` — Research comparing Seq2Seq encoder-decoder translators (`flan-t5-base`, `T5Gemma`, `NLLB`) vs. tiny SLMs and free online hosting options.
- `scripts/prepare_seq2seq_dataset.py` — Built `5,949` train / `288` val Tarot translation pairs (`data/seq2seq/train.jsonl`, `val.jsonl`) from `Dendory/tarot` (`5,769` readings) + `hasti_cards.json` (`0` skipped).
- `scripts/train_seq2seq_translator.py` — Fine-tuned Apache-2.0 `google/flan-t5-base` (`250M`) on RTX 4060 (`8.55 min`, val loss `2.2966 → 1.2798`) into `models/flan_t5_tarot_v1/`.
- `scripts/setup_local_llm.py` & `scripts/test_storyteller.py` — Setup & verification scripts for optional local `llama.cpp` CUDA + `Qwen2.5-7B-Instruct-Q4_K_M.gguf` benchmark.
- `storyteller.py` — Unified local translator backend defaulting to quiet 4-thread CPU `flan_t5_cpu` (`~4–5s`, `0%` GPU) with opt-in `qwen25_7b_gpu` selector.
- `DISK_INVENTORY.md` — Tracks all large model weights/media on `D:` drive (zero auto-deletions).

### Modified
- `run_game.py` & `launch_hasti_tarot.pyw` — Added `GET /api/llm/status`, `POST /api/narrate`, and clean `storyteller.stop_llama_server()`.
- `app/app.js` & `app/style.css` — Added **Personal Reading** translator box, quiet auto-run for CPU default, and live **Model Choice Switcher**.

---

## [v0.2.0] — Phase 2A: English Playable Interactive Tarot Table (`2026-12-20`)
### Added
- `app/index.html`, `app/style.css`, `app/reading_engine.js`, `app/app.js` — Interactive candlelit Persian reading table, fanned deck draw, illustrated candlelit right hand + 3D card flip (`rotateY(180deg)`), draggable sterling-silver Yin pendant under ruby pomegranate, Cozy Calm Jazz / Persian Ney crossfade, offline Elemental Dignities & Spread Pattern Scanner synthesis, Card Inspector with Pre-Islamic Persian Symbolic Bridge, and Local Reading Journal.
- `run_game.py` — Multi-threaded `ThreadingHTTPServer` with HTTP `206 Partial Content` Range streaming so 55 MB MP3 streaming never blocks card images.
- `launch_hasti_tarot.pyw` — Windowless Chrome/Edge `--app` desktop launcher with isolated persistent journal profile.
- `assets/hand/persian_hand_flip.png` + `scripts/extract_hand_png.py`.
- `assets/hasti_tarot_icon.png` & `assets/hasti_tarot.ico` (Azar Sacred Fire icon) + Desktop shortcut (`Hasti Tarot.lnk`).

---

## [v0.1.0] — Stage 0 & Phase 1: Research, Visual/Audio Kit & Unified Database (`2026-12-19`)
### Added
- `research/tarot_reading_and_databases_research.md` & `research/persian_offline_tts_research.md`.
- `scripts/fetch_external_datasets.py` + `data/external/` (`tarotoo`, `tarostarot`, `dendory_tarot`, `waite_tarotapi`).
- `scripts/fetch_bg_music.py` + `assets/audio/` (`cozy_calm_jazz_60min.mp3`, `persian_ney_meditation_22min.mp3`).
- `assets/table/` (`tarot_table_mystical_v2.jpg`, `personal_yin_pendant_v1.png`, `pomegranate_overlay.png`, `table_preview_animated.html`) + `scripts/extract_pendant_png.py`.
- `design/visual_style_and_mood.json` & `design/visual_style_and_mood.md`.
- `scripts/build_game_database.py` & `scripts/verify_game_database.py` → `data/hasti_cards.json` (`78` cards, `0` errors), `data/spreads.json` (`11` bilingual spreads), `data/elemental_dignities.json` (`10` element pairs + macro rules).

---

## Reversibility & Git Rollback Quick Reference
- **View commit history:** `git log --oneline`
- **Inspect changes before committing:** `git status` and `git diff`
- **Undo uncommitted edits to any file:** `git checkout -- <file>`
- **Revert to a previous snapshot safely:** `git checkout <commit-hash>` (or `git revert <commit-hash>`)
- **Connect to your remote Git later:**
  ```powershell
  git remote add origin <your-repo-url>
  git push -u origin main
  ```
