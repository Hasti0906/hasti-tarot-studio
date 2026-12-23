# Hasti Tarot — Phase 3 Master Plan (Complete Specifications & Locked Decisions)

> **Last Updated:** `2026-12-20` · **Selected Path:** **Path 1 — QLoRA Fine-Tune First, Then Static Cards & Full RTL UI**  
> **Single Source of Truth:** Consolidates *every* research finding, hardware benchmark, font choice, RTL design rule, and Phase 4 TTS requirement so nothing is ever lost or re-decided.

---

## 1. Locked Technical & Creative Decisions (Do Not Re-Open)

### A. Models & Auto-GPU Architecture (`RTX 4060 8 GB VRAM` + Automatic CPU Fallback)
- **Active English Storyteller (Done in `v0.4.3`):** `models/flan_t5_tarot_v1/` (`250M`, `bfloat16` on CUDA = `0.49 GB` VRAM, `~2.0s` warm; auto-falls back to 4-thread CPU).
- **Active English Emotional TTS (Done in `v0.4.3`):** Reused local `Kokoro-82M` ONNX (`CUDAExecutionProvider` = `~0.45 GB` VRAM, `~1.9s` warm for `31s` speech; auto-falls back to CPU).
- **Selected Persian EN→FA Translator (Locked in `Phase 3.0D`):** **`google/TranslateGemma-4B`** (`~2.7 GB` VRAM on RTX 4060 GPU = `1.63s` warm; auto-falls back to CPU if no GPU).
  - **QLoRA Training Base (Verified Ungated):** `smdesai/translategemma-4b-it-4bit` (`gated: False` safetensors) + `peft` + `bitsandbytes` (all caches strictly on `D:`).
  - **Inference Target:** Fine-tuned Hasti LoRA adapter (`models/translategemma_hasti_fa_lora/`, `~40 MB`) running on GPU (`~3.1 GB` VRAM with 4-bit base, or converted to GGUF LoRA on `llama-server`).
  - **VRAM Safety:** `Flan-T5 (0.49 GB) + Kokoro (0.45 GB) + TranslateGemma-4B (2.7–3.1 GB) = ~3.6–4.0 GB / 8.0 GB` (over `4 GB` VRAM free!). Optional `Qwen2.5-7B` (`5.0 GB`) shares GPU memory cleanly by unloading/evicting the `TranslateGemma` slot if explicitly selected.
- **Models Kept on Disk for Reference Only (Never Deleted Automatically):** `IRIS-1.0` (`241 MB`), `NLLB-600M` (`617 MB`), `HY-MT1.5-1.8B` (`1.08 GB` — rejected by Hasti, marked safe to delete anytime in `DISK_INVENTORY.md`), `Qwen2.5-7B` (`4.36 GB`).

### B. Persian Language, Tone & Phase 4 TTS Compatibility Contract
- **Locked Register — «صمیمیِ ادبی» (Warm Literary «تو»):**
  - Warm, personal second-person **«تو»** (*«تو را دعوت می‌کند…»، «به استقبال احساساتت بروی…»، «دلت را به روشنایی بسپار…»*) — **never** cold bureaucratic *«شما»* (*«مدیریت کنید»، «لطفاً»*).
  - **Clean Standard Persian Spelling (Zero Heavy *شکسته‌نویسی*!):** Avoids written contractions like *بهت، برات، می‌شه، یه، داره* so **Phase 4 Local Persian TTS** (`Ava-82M` / `F5-TTS Persian` + `persian-g2p-tiny`) achieves **`~95%+` accurate pronunciation & natural Ezafe melody**!
- **Strict Iranian Orthography (Distinct From Arabic):**
  - Strict Persian **ی (`U+06CC`)** and **ک (`U+06A9`)** (zero Arabic `ي` / `ك`).
  - Strict Persian digits **`۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹`** (`U+06F0–U+06F9`) in UI & text (zero Arabic-Indic `٤ ٥ ٦`).
  - Strict **ZWNJ (`نیم‌فاصله` `\u200c`)** in all prefixes/suffixes (*می‌شود، کارت‌ها، خوانش‌ها، شجاعت‌تر*).
  - **Selective Diacritics (*اعراب‌گذاریِ گزینشی*) & Post-Translation Pronunciation Guard for Rare Ancient Iranian Names:** Rare Avestan/Middle-Persian names that even native Persian readers cannot sight-read without vowels (e.g., **`فَرنبَغ`**, **`گُشنَسپ`**, **`بُرزین‌مِهر`**, **`اَشا`**, **`دَریک`**, **`سِپَندارمَذ`**, **`چینوَد`**, **`تیشتَر`**, **`فَراخ‌کَرت`**, **`دَئنا`**, **`فَرَشکَرد`**, **`گوکَرن`**, **`آکیناکِس`**, **`هِگمَتانه`**, **`رَشن`**, **`زُروان`**, **`مَشی و مَشیانه`**, **`مُغ`**) are automatically vowelized by a post-translation dictionary (`data/persian_ancient_pronunciation.json`) for **both** effortless human readability in Phase 3 AND exact G2P/IPA pronunciation in **Phase 4 Persian TTS**!
  - Pre-Islamic Persian cultural fidelity (zero Islamic/Arabic religious iconography; exact heritage terms from `data/persian_tarot_glossary.json`).
  - Exact Tarot terminology: *جام / جام‌ها* (never *فنجان*), *عصا / عصاها* (never *واند / چوبدستی*), *شمشیر / شمشیرها*, *سکه / سکه‌ها* (never *پنتاکل*), *راست / وارونه* (never *معکوس*), *آرکانای کبیر / صغیر*, *کارت [نام فارسی]*.

### C. Locked Visual Style, Colors, Spreads & 5-Font Persian Palette
- **Colors:** 100% unchanged (`--lapis-deep`, `--lapis`, `--gold`, `--gold-lt`, `--gold-hi`, `--azar-orange`, `--turquoise`, `--ivory`, `--muted`).
- **Spread Card Positions on Table:** **DO NOT MIRROR!** Keep exact Left → Right card coordinates across English & Persian; translate **only** the position labels and card captions!
- **Locked 5-Font Persian Palette** *(tested & approved via `design/font_preview_fa.html`, permanently preserved in Git)*:
  - `--font-display`: `"B Titr", "Mikhak-FD Bold", "Vazirmatn RD ExtraBold", sans-serif` *(App brand, modal titles, card inspector title)*
  - `--font-heading`: `"B Mehr", "B Tasnim", "Vazirmatn RD SemiBold", sans-serif` *(Spread names, section labels, table card captions, primary gold CTA)*
  - `--font-story`: `"B Koodak", "Vazirmatn RD FD", "IRANSansWeb", sans-serif` *(AI Personal Reading prose, Instant Synthesis, Card Reading Voice, Journal reading text)*
  - `--font-hand`: `"Far.Khodkar", "Dast Nevis", "B Kamran", sans-serif` *(Quoted user question `«...»`, reflection questions, shuffle whisper, brand subtitle)*
  - `--font-ui`: `"Vazirmatn RD FD", "IRANSansWeb", "IRANSans", sans-serif` *(Buttons, chips, dropdowns, inputs, progress bars, elemental pills, meta labels — native Farsi digits!)*
  - `--font-bridge`: `"IRANSansWeb", "IRANSans", "Vazirmatn RD FD", sans-serif` *(Pre-Islamic symbolic bridge table)*
- **6 Mandatory RTL CSS Rules (From `research/persian_ui_rtl_design_guide.md`):**
  1. Force `letter-spacing: 0` on all Persian elements (`html[lang="fa"]`) so cursive letters never tear apart.
  2. Replace faux `font-style: italic` in Persian with `--font-hand` or warm `--gold-hi` color.
  3. Boost Persian prose `line-height` to `1.9–1.95` and balance optical sizing (`B Koodak` / `Far.Khodkar` `+0.5px` to `+2px`).
  4. Replace physical `border-left` / `padding-left` / `text-align: left` with CSS Logical Properties (`border-inline-start`, `padding-inline-start`, `text-align: start`).
  5. Keep **Tabletop photo, candles, pomegranate/Yin pendant, illustrated hand, card artwork, Music Audio Pill, and TTS Playback Scrubber** strictly **`dir="ltr"`**.
  6. Use **Solar Hijri / Jalali dates** in Journal (`new Date(ts).toLocaleString("fa-IR")`), flip directional arrows (`→` ↔ `←`), and isolate Latin/clock tokens inside `<bdi dir="ltr">`.
- **Caching Rule (From `v0.4.2`):** Cache generated readings by `(modelId + lang)` and TTS audio by `(target + persona + lang + text)` so switching between `EN | فارسی`, switching models, or switching voices on the same spread restores cached results instantaneously (`0s`).

### D. Disk, Hygiene & Reversibility Rules
- Store ALL downloaded weights, LoRA checkpoints, and pip/HF caches strictly on `D:\My Projects\ai-drama-studio\tarot-studio\tarot-game\models\` (`C:` stays clean).
- Log every new model/folder in `DISK_INVENTORY.md`.
- Commit every completed step cleanly to local Git (`main` branch) and update `CHANGELOG.md` + `PHASE3_RESUME.md`.

---

## 2. Detailed 5-Step Execution Plan (Path 1 — Fine-Tune First)

### Step 3.1 — Curate Gold `EN → Hasti-Persian (صمیمیِ ادبی)` Fine-Tuning Dataset
- **Deliverables:** `scripts/build_en_fa_finetune_dataset.py` → `data/en_fa_finetune/train.jsonl` (`~380–420` pairs) & `val.jsonl` (`~40` pairs) + preview report for Hasti.
- **Composition (Zero Machine-Translation Noise):**
  1. **All 78 Cards (Upright & Reversed = `156` pairs):** Authentic Tarot reading sentences covering every single card from `hasti_cards.json` mapped to its exact `name_fa` and warm «تو» phrasing.
  2. **Pre-Islamic Heritage & Hasti Deck Pairs (`~60` pairs):** Explicit training on *آذر، اشا، آتشدان، سیمرغ، آناهیتا، تخت جمشید، پردیس، دماوند، دریک، بته‌جقه، نوروز، میترا، آذر فرنبغ، آذر گشنسب، آذر برزین‌مهر، شاهنامه، فروهر*.
  3. **Full Multi-Card 3-Card Reading Paragraphs (`~180–200` pairs):** Realistic `flan_t5_tarot_v1`-style multi-sentence readings (Love, Career, Shadow/Reversed, Spiritual, Elemental Dignities, Advice, Reflections) translated into warm, TTS-ready **«صمیمیِ ادبی»** Persian.
- **Verification:** `100%` of 78 `name_fa` covered, `0` Arabic `ي/ك`, `0` forbidden slips (*فنجان، پنتاکل، واند، معکوس، مدیریت کنید، شما*), strict ZWNJ check, plus Hasti reviews sample pairs before training!

### Step 3.2 — QLoRA Fine-Tune `TranslateGemma-4B` on RTX 4060 (`8 GB VRAM`)
- **Deliverables:** `scripts/train_translategemma_fa_lora.py` → `models/translategemma_hasti_fa_lora/` (`~40 MB` adapter) + side-by-side before/after benchmark (`research/translategemma_lora_eval.md`).
- **Technical Specs:** Install `peft` + `bitsandbytes` (caches on `D:`), load `smdesai/translategemma-4b-it-4bit` (`bf16` compute, `r=16`, `alpha=32`, attention+MLP target modules, gradient checkpointing, `3` epochs, `lr=1.5e-4`).
- **Verification:** Val loss drop + live side-by-side comparison on our exact 3 test readings showing raw `TranslateGemma-4B` vs. **Fine-Tuned Hasti `TranslateGemma-4B`** (confirming `دو جام` instead of `دو فنجان`, `خورشید` instead of `خورش`, warm `تو` tone, and TTS-ready clean spelling!).

### Step 3.3 — Wire Fine-Tuned Persian Translator into Game Backend
- **Deliverables:** `translator_fa.py`, updated `storyteller.py` & `run_game.py`.
- **Features:** Auto-GPU (`RTX 4060`) with automatic CPU fallback, backup 78-Card Glossary Guard + `fix_zwnj()` + prompt-echo guard, live progress bar updates (`/api/progress`), VRAM coordination with optional `Qwen2.5-7B`, and `/api/narrate` `lang: "en" | "fa"` support.

### Step 3.4 — Static Persian Card Data (`hasti_cards.json` + `reading_engine.js`)
- **Deliverables:** `scripts/translate_static_cards_fa.py` → non-destructive `*_fa` fields added to all 78 cards in `data/hasti_cards.json` (`keywords.upright_fa/reversed_fa`, `domains_fa`, `meanings.*_fa`, `hasti_voice.fa`, `questions_to_ask_fa`) using our **newly fine-tuned Hasti LoRA model**, verified `0` errors via `verify_game_database.py` + Persian Instant Synthesis in `app/reading_engine.js`.

### Step 3.5 — Full Bilingual RTL UI (`EN | فارسی`) + Locked 5-Font Palette
- **Deliverables:** `app/i18n.js`, updated `app/index.html`, `app/style.css`, `app/app.js`.
- **Features:** Top-bar `EN | فارسی` toggle (`localStorage` persisted), locked 5-font palette (`B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`), all 6 RTL CSS fixes, **unchanged Left → Right table card positions**, Solar Hijri Journal dates, Persian digits `۰–۹`, per-`(modelId + lang)` reading cache, graceful Phase 4 Persian TTS notice when in `fa` mode, live end-to-end verification, and Git tag **`v0.5.0-bilingual`**.
