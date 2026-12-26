<p align="center">
  <img src="tarot-game/assets/hasti_tarot_icon.png" alt="Hasti Tarot Studio Emblem" width="112" />
</p>

<h1 align="center">Hasti Tarot Studio · تاروت هستی</h1>

<p align="center">
  <strong>A 100% offline, bilingual (<code>EN | فارسی</code> RTL) creative-AI Tarot ecosystem</strong><br />
  78 Pre-Islamic Persian Tarot cards, computer-vision frame mastering, an illustrated PDF guidebook, an atmospheric candlelit reading app, custom fine-tuned language models, and dual-language emotional neural TTS—all running locally on a single <code>8 GB</code> laptop GPU.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Deck-78%20Pre--Islamic%20Persian%20Cards-D8A94B?style=flat-square" alt="78 Cards" />
  <img src="https://img.shields.io/badge/Bilingual-EN%20%7C%20%D9%81%D8%A7%D8%B1%D8%B3%DB%8C%20RTL-269EA8?style=flat-square" alt="Bilingual EN and Persian RTL" />
  <img src="https://img.shields.io/badge/ML-Flan--T5%20%2B%20TranslateGemma--4B%20QLoRA-F28C28?style=flat-square" alt="Custom ML Stack" />
  <img src="https://img.shields.io/badge/Voice-Kokoro%20%C2%B7%20Mana--Piper%20%C2%B7%20F5--TTS-6E56CF?style=flat-square" alt="Offline Bilingual TTS" />
  <img src="https://img.shields.io/badge/VRAM-3.64%20%2F%208.0%20GB%20Offline-2EA043?style=flat-square" alt="8 GB VRAM Budget" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/Code-MIT-3776AB?style=flat-square" alt="Code MIT License" /></a>
  <a href="ASSETS_LICENSE.md"><img src="https://img.shields.io/badge/Assets-CC%20BY--NC%204.0-C84222?style=flat-square" alt="Assets CC BY-NC 4.0" /></a>
</p>

<p align="center">
  <a href="#the-core-idea-tarot-as-translation">Philosophy</a> &middot;
  <a href="#featured-cards">Card Gallery</a> &middot;
  <a href="#the-four-pillars">The 4 Pillars</a> &middot;
  <a href="#offline-ai--voice-architecture">AI &amp; VRAM Architecture</a> &middot;
  <a href="#ml-benchmarks--evaluation">Benchmarks</a> &middot;
  <a href="#quick-start">Quick Start</a> &middot;
  <a href="#engineering-notebook--research">Research</a> &middot;
  <a href="#repository-map">Repo Map</a>
</p>

---

## At a Glance

| Dimension | Measured Result |
| :--- | :--- |
| **Original Deck & Lore** | **78** mastered cards, **78** dual-layer European ↔ Pre-Islamic Iranian dossiers, bilingual Symbolism Bible & compiled **PDF Guidebook** |
| **QLoRA Persian Fine-Tuning** | Held-out Tarot card terminology accuracy lifted from **`3/9` (33%) → `9/9` (100%)** · Validation loss **`5.3112 → 0.3593`** |
| **8 GB VRAM Coexistence** | `Flan-T5` (`0.49 GB`) + `TranslateGemma-4B` QLoRA (`3.25 GB`) + `Kokoro-82M` / `Homo-GE2PE` (`0.45 GB`) fit simultaneously offline with **`~3.8 GB` free** |
| **End-to-End Speed** | Full bilingual reading + neural voice drops from **`~66s` cold CPU → `~5.0s` warm on RTX 4060** (`~6×` faster overall), with automatic CPU fallbacks |

---

## Featured Cards

*Sasanian gold-foil illuminated engraving aesthetic — Deep Lapis (`#0F1F44`), Burnished Gold (`#D8A94B`), Sacred Fire Amber (`#F28C28`), and Nishapur Turquoise (`#269EA8`). Every card shares a computer-vision-aligned master border (`scripts/restore_card_frame.py`).*

<p align="center">
  <table>
    <tr>
      <td align="center"><img src="guidebook/assets/card_back.jpg" width="148" alt="Hasti Tarot Card Back" /><br /><sub><strong>Card Back</strong><br /><em>Azar · Sacred Fire</em></sub></td>
      <td align="center"><img src="guidebook/assets/m08_strength.jpg" width="148" alt="VIII Strength" /><br /><sub><strong>VIII · Strength</strong><br /><em>Hero Anchor</em></sub></td>
      <td align="center"><img src="guidebook/assets/m19_the_sun.jpg" width="148" alt="XIX The Sun" /><br /><sub><strong>XIX · The Sun</strong><br /><em>Mithraic Radiance</em></sub></td>
      <td align="center"><img src="guidebook/assets/m17_the_star.jpg" width="148" alt="XVII The Star" /><br /><sub><strong>XVII · The Star</strong><br /><em>Tishtrya &amp; Hope</em></sub></td>
      <td align="center"><img src="guidebook/assets/m01_the_magician.jpg" width="148" alt="I The Magician" /><br /><sub><strong>I · The Magician</strong><br /><em>Craft &amp; Mastery</em></sub></td>
    </tr>
  </table>
</p>

> [!NOTE]
> All 78 mastered cards live in [`deck/cards_mastered/`](deck/cards_mastered/), paired with individual symbolic dossiers in [`deck/records/`](deck/records/) and the compiled illustrated guidebook in [`guidebook/hasti_tarot_guidebook_v1.pdf`](guidebook/hasti_tarot_guidebook_v1.pdf).

---

## The Core Idea: Tarot as Translation

> **Cards & meanings are the *vocabulary*. The spread & elemental dignities are the *grammar*. A Tarot reading is a *translation* into living language.**

I have enjoyed reading Tarot for friends and for myself for over ten years. Solo readings deserve the same warmth and ritual as sitting across a candlelit table—so I set out to build a deeply personal sanctuary filled with my own motifs: **Azar** (sacred fire, woven throughout the deck), my personal sterling-silver **Yin pendant** resting on the table beneath a ruby pomegranate, and **Pre-Islamic Iranian heritage** (*Shahnameh*, Achaemenid & Sasanian imagery, seasonal festivals) celebrating core Iranian storytelling and culture before religion.

Framing Tarot as a **language translation problem** turned a personal hobby into an end-to-end engineering playground:
1. Encode a 78-card dual-layer symbolic vocabulary and 11-spread grammar into a unified bilingual knowledge base.
2. Fine-tune a lightweight **Seq2Seq model (`flan-t5-base`)** to translate structured card + spread + dignity signals into grounded narrative readings.
3. **QLoRA fine-tune `TranslateGemma-4B`** so readings flow in warm, poetic literary Persian (**«صمیمیِ ادبی»**) rather than stiff machine translation.
4. Push **100% offline Persian & English emotional neural TTS**—complete with a 76-entry Ancient Iranian pronunciation dictionary (*فَرنبَغ، گُشنَسپ، بُرزین‌مِهر، دَریک*)—all coexisting smoothly on a single consumer laptop GPU.

---

## The Four Pillars

<p align="center">
  <img src="docs/diagrams/studio_ecosystem.svg" alt="Hasti Tarot Studio Four-Pillar Ecosystem: Deck & CV Mastering -> Illustrated Guidebook -> Interactive EN/FA App -> Offline AI & Voice" width="100%" />
</p>

### 1. Custom 78-Card Deck & Computer-Vision Mastering (`deck/`, `research/`, `scripts/`)
- **Cultural Symbolism Bible:** Bilingual Pre-Islamic Iranian symbolism research ([English](research/persian_preislamic_symbolism.md) · [فارسی](research/persian_preislamic_symbolism_fa.md)) and [`deck/DECK_BIBLE.md`](deck/DECK_BIBLE.md) locking palette, Sasanian pearl roundels, 12-petal Persepolis rosettes, and *Boteh Jegheh* cypress-flame flourishes.
- **78 Dual-Layer Dossiers & Machine Ledger:** Each card in [`deck/records/`](deck/records/) documents its traditional European Tarot meaning alongside its Pre-Islamic Persian symbolic bridge, synced into [`deck/deck_ledger.json`](deck/deck_ledger.json).
- **Python CV Border Restoration:** Statistical median master-frame extraction (`build_master_frame.py`), ECC homography alignment (`0.9296`+), and custom mask compositing (`restore_card_frame.py`, `apply_manual_mask.py`) unify every card under one razor-sharp frame.

### 2. Illustrated Guidebook (`guidebook/`)
- Programmatically compiled from the mastered deck assets and dossiers via [`scripts/build_guidebook_pdf.py`](scripts/build_guidebook_pdf.py) into both interactive HTML ([`hasti_tarot_guidebook_v1.html`](guidebook/hasti_tarot_guidebook_v1.html)) and a print-ready PDF ([`hasti_tarot_guidebook_v1.pdf`](guidebook/hasti_tarot_guidebook_v1.pdf)).

### 3. Interactive Bilingual (`EN | فارسی` RTL) Reading Table (`tarot-game/app/`, `tarot-game/data/`)
- **Atmospheric Sanctuary:** Midnight velvet & Persian walnut table with live candle flicker, drifting incense smoke, draggable sterling-silver Yin pendant, fanned deck draw, illustrated candlelit Persian hand + 3D card flip (`rotateY(180deg)`), and automatic Cozy Jazz audio ducking during narration.
- **True Bilingual RTL Craft:** Instant **`EN | فارسی`** toggle backed by a curated 5-font Persian typography palette (`B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`) and a local **Solar Hijri / Gregorian Reading Journal**.
- **Unified Knowledge Engine:** Losslessly merges 5 external datasets with all 78 Hasti Tarot cards (`hasti_cards.json`), 11 bilingual spreads (including *The Three Sacred Fires*), and 10 bilingual elemental dignity rules (`elemental_dignities.json`, `reading_engine.js`).

### 4. 100% Offline Local AI & Dual-Language Voice Stack (`tarot-game/`)
- **English Storyteller (`storyteller.py`):** Custom fine-tuned Google `flan-t5-base` (`250M`, Auto-GPU `bfloat16` or CPU fallback) plus an optional `Qwen2.5-7B-Instruct` comparison switcher.
- **Literary Persian Translator (`translator_fa.py`):** QLoRA-fine-tuned `TranslateGemma-4B` delivering warm literary Persian with live 2-stage progress bars, per-`(model + lang)` caching, and automatic `IRIS-1.0` CPU fallback.
- **Emotional Bilingual Neural TTS (`tts_worker.py`, `tts_worker_fa.py`):**
  - **English (`EN`):** Local `Kokoro-82M` ONNX (`~1.1–1.6s` warm, 4 blended storytelling personas, 19 Pre-Islamic Persian IPA overrides).
  - **Persian (`فارسی`):** Isolated worker combining `Homo-GE2PE` (`85 MB`, replacing a `1.14 GB` ByT5 frontend) + a **76-entry Ancient Iranian Pronunciation Dictionary** (`persian_ancient_pronunciation.json`) + Persian Emotion Director + dual selectable voices: ultra-fast **`Mana-Persian-Piper`** (`0.76s` warm on CPU) and high-warmth studio **`F5-TTS-Persian`** (`1.97 GB` VRAM).

---

## Offline AI & Voice Architecture

<p align="center">
  <img src="docs/diagrams/ai_vram_pipeline.svg" alt="Tarot as Translation Offline AI and 8 GB VRAM Pipeline: Reading Engine -> Flan-T5 Storyteller -> TranslateGemma-4B Hasti QLoRA -> Bilingual Emotional TTS" width="100%" />
</p>

> [!TIP]
> **Graceful Hardware Scaling:** Every model auto-detects CUDA and seamlessly falls back to CPU (`Flan-T5` CPU, `IRIS-1.0` CPU, `Mana-Persian-Piper` CPU) so the app stays responsive on consumer laptops without cloud APIs or paid tokens.

---

## ML Benchmarks & Evaluation

### 1. QLoRA Fine-Tuning: Base `TranslateGemma-4B` vs. Hasti LoRA (Held-Out Spread)

Trained on a curated `360` train / `40` held-out validation dataset (`22.3 min`, `6.20 GB` training peak VRAM on RTX 4060; best checkpoint saved at Epoch 2 with validation loss dropping **`5.3112 → 0.3593`**):

| English Source *(Held-Out Spread #1)* | Raw Base `TranslateGemma-4B` | Fine-Tuned **Hasti LoRA** *(Best Epoch 2)* |
| :--- | :--- | :--- |
| *"The Two of Cups appears in your past… Strength invites you to meet your emotions with quiet courage… Ahead, The Sun promises warmth, clarity, and joyful renewal."* | Hallucinated *"دو کاراکتر"* (Two Characters) & *"خورش"* (Stew!), stiff formal *«شما»* phrasing | **«دوِ جام»**, **«قدرت»**, **«خورشید»** — 100% accurate Tarot terms in warm literary Persian (*«بگذار دلت بدونِ هراس قدم در نور بگذارد»*) |

- **Held-Out Tarot Terminology Accuracy:** **`3/9` (33%) → `9/9` (100%)** *(also fixed «سیزده شمشیر» → «هفتِ شمشیر» and English leakage «Pentacles / یک Wand» → «شاهِ سکه / تکِ عصا»)*. Full side-by-side held-out transcripts: [`tarot-game/research/translategemma_lora_eval.md`](tarot-game/research/translategemma_lora_eval.md).

### 2. Measured Latency & 8 GB VRAM Budget (RTX 4060 Laptop GPU vs. CPU)

Real wall-clock benchmarks on a 3-card spread (*The Three Sacred Fires*, 68 words → ~27s audio):

| Pipeline Stage & Model | Quiet CPU *(Cold / Warm)* | RTX 4060 GPU *(Cold / Warm)* | Warm Speedup | Peak VRAM |
| :--- | :---: | :---: | :---: | :---: |
| **Storyteller:** `flan_t5_tarot_v1` (`bfloat16`) | `18.8s` / `6.7s` | **`5.85s` / `2.32s`** | **`~3×`** | `0.49 GB` |
| **EN→FA Translator:** `TranslateGemma-4B` | `27.2s` / `14.9s` | **`4.00s` / `1.63s`** | **`~9×`** | `2.70–3.25 GB` |
| **English TTS:** `Kokoro-82M` (`ONNX`) | `19.8s` / `9.3s` | **`5.12s` / `1.11s`** | **`~8.4×`** | `0.45 GB` |
| **Persian Fast TTS:** `Mana-Persian-Piper` | **`4.04s` / `0.76s`** | CPU ONNX (`RTF 0.027`) | Instant | `0.00 GB` |
| **Persian Studio TTS:** `F5-TTS-Persian` | — | **`17.6s` / `10.9s`** *(lazy)* | Studio warmth | `1.97–3.07 GB` |
| **All Core Models Combined** | `~66s` / `~31s` | **`~15s` / `~5.0s`** | **`~6×` overall** | **`~3.64–4.2 GB / 8 GB`** |

Full benchmark methodology & raw JSON traces: [`pipeline_latency_report.md`](tarot-game/research/pipeline_latency_report.md) · [`persian_tts_benchmark_report.md`](tarot-game/research/persian_tts_benchmark_report.md).

---

## Quick Start

### 1. Run the Interactive App (`tarot-game/`)

```powershell
git clone https://github.com/Hasti0906/hasti-tarot-studio.git
cd hasti-tarot-studio/tarot-game

# Launch local server and open http://127.0.0.1:8765/tarot-game/app/
python run_game.py

# Or launch windowlessly in desktop app mode (Chrome/Edge --app):
pythonw launch_hasti_tarot.pyw
```

### 2. Reproducing Large Local Models & Audio Assets

Large model weights and 60-minute ambient audio tracks are excluded via `.gitignore` to keep the repository lightweight. See [`tarot-game/README.md`](tarot-game/README.md) and [`tarot-game/DISK_INVENTORY.md`](tarot-game/DISK_INVENTORY.md) for full details, or reproduce them via the included scripts:

```powershell
# Ambient background tracks
python tarot-game/scripts/fetch_bg_music.py

# Seq2Seq dataset & custom Flan-T5 Tarot storyteller
python tarot-game/scripts/prepare_seq2seq_dataset.py
python tarot-game/scripts/train_seq2seq_translator.py

# Custom EN->FA dataset & TranslateGemma-4B QLoRA adapter
python tarot-game/scripts/build_en_fa_finetune_dataset.py
python tarot-game/scripts/train_translategemma_fa_lora.py

# Optional 7B local comparison model
python tarot-game/scripts/setup_local_llm.py
```

---

## Engineering Notebook & Research

Every architectural choice in this studio is backed by written research notes, taste tests, and reproducible benchmarks—browse the full curated index in **[`docs/RESEARCH_INDEX.md`](docs/RESEARCH_INDEX.md)** or jump directly to highlights:

- **Cultural Symbolism & Deck Lore:** [Pre-Islamic Iranian Symbolism Bible (EN)](research/persian_preislamic_symbolism.md) · [نسخه کامل فارسی](research/persian_preislamic_symbolism_fa.md) · [`DECK_BIBLE.md`](deck/DECK_BIBLE.md) · [`PROGRESS_LOG.md`](PROGRESS_LOG.md)
- **ML Translation & QLoRA:** [`translategemma_lora_eval.md`](tarot-game/research/translategemma_lora_eval.md) · [`persian_translator_full_comparison.md`](tarot-game/research/persian_translator_full_comparison.md) · [`persian_formality_style_transfer_research.md`](tarot-game/research/persian_formality_style_transfer_research.md)
- **Offline Persian TTS & Phonetics:** [`persian_tts_benchmark_report.md`](tarot-game/research/persian_tts_benchmark_report.md) · [`persian_offline_tts_research.md`](tarot-game/research/persian_offline_tts_research.md) · [`storytelling_emotional_tts_research.md`](tarot-game/research/storytelling_emotional_tts_research.md)
- **Systems & UX Architecture:** [`pipeline_latency_report.md`](tarot-game/research/pipeline_latency_report.md) · [`persian_ui_rtl_design_guide.md`](tarot-game/research/persian_ui_rtl_design_guide.md) · [`CHANGELOG.md`](tarot-game/CHANGELOG.md)

---

## Repository Map

<details>
<summary><strong>Expand Guided Directory Structure</strong></summary>

```text
hasti-tarot-studio/
├── README.md                              # Flagship project overview
├── LICENSE                                # MIT License (source code & scripts)
├── ASSETS_LICENSE.md                      # CC BY-NC 4.0 assets, AI disclosure & third-party notices
├── PROGRESS_LOG.md                        # Chronological creative & engineering milestone log
├── docs/
│   ├── RESEARCH_INDEX.md                  # Curated guide to all 17+ research & benchmark reports
│   └── diagrams/
│       ├── studio_ecosystem.svg           # Four-pillar ecosystem diagram
│       └── ai_vram_pipeline.svg           # Offline AI & 8 GB VRAM pipeline diagram
├── research/
│   ├── persian_preislamic_symbolism.md    # Pre-Islamic Iranian Symbolism Bible (English)
│   └── persian_preislamic_symbolism_fa.md # Pre-Islamic Iranian Symbolism Bible (Persian)
├── deck/
│   ├── DECK_BIBLE.md                      # Visual style lock & Sasanian border specification
│   ├── deck_ledger.json                   # Machine-readable ledger of all 78 approved cards
│   ├── frames/                            # Card back, median master frame & alignment masks
│   ├── cards_mastered/                    # All 78 frame-mastered Hasti Tarot cards
│   └── records/                           # 78+ individual dual-layer symbolic card dossiers
├── guidebook/
│   ├── hasti_tarot_guidebook_v1.html      # Compiled illustrated HTML guidebook
│   ├── hasti_tarot_guidebook_v1.pdf       # Print-ready PDF guidebook
│   └── assets/                            # Web/print-optimized thumbnails for all 78 cards + back
├── scripts/
│   ├── build_master_frame.py              # Statistical median master-frame builder
│   ├── restore_card_frame.py              # ECC alignment & border restoration pipeline
│   ├── apply_manual_mask.py               # Precision frame mask compositing
│   ├── build_guidebook_pdf.py             # HTML -> PDF illustrated guidebook compiler
│   └── sync_deck_ledger.py                # Deck ledger synchronization utility
├── tarot-game/
│   ├── README.md                          # Detailed interactive app & local ML setup guide
│   ├── CHANGELOG.md                       # Reversibility ledger & version history (v0.6.0)
│   ├── run_game.py / launch_hasti_tarot.pyw
│   ├── storyteller.py / translator_fa.py  # Local Flan-T5, Qwen2.5 & TranslateGemma QLoRA engines
│   ├── narrator_tts*.py / tts_worker*.py  # English Kokoro-82M & Persian Piper/F5-TTS workers
│   ├── app/                               # Candlelit EN/FA RTL canvas, reading engine & i18n
│   ├── data/                              # 78-card bilingual DB, 11 spreads, dignities, 76-entry lexicon, EN->FA JSONL
│   ├── scripts/                           # Dataset prep, QLoRA/Seq2Seq training & benchmark suites
│   └── research/                          # 15+ evaluation, latency, TTS & RTL design reports
└── data/                                  # Raw & third-party study references (Kaggle RWS, Hunch, Court Games)
```

</details>

---

## Licensing & AI Transparency

- **Source Code & Scripts:** Released under the **[MIT License](LICENSE)**.
- **Original Writing, Cultural Mapping, Guidebook & AI-Assisted Deck Curation:** Released under **CC BY-NC 4.0** with transparent Google AI (Gemini) artwork disclosure and third-party dataset attributions—see **[`ASSETS_LICENSE.md`](ASSETS_LICENSE.md)** for full details.
