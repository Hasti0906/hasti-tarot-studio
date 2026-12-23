# Hasti Tarot — Phase 4 Master Plan: Local Offline Persian (`فارسی`) Storytelling TTS

> **Last Updated:** `2026-12-20` · **Baseline:** `v0.5.0-bilingual` (`7bb28d2`)  
> **Hardware:** Windows 11 · **NVIDIA RTX 4060 Laptop GPU (`8 GB VRAM`)** · Auto-GPU with automatic CPU fallback  
> **Constraint:** **100% Local & Offline (Zero Paid APIs)** · All model weights strictly on `D:\My Projects\ai-drama-studio\tarot-studio\tarot-game\models\tts_fa\` · Zero changes to `read-aloud` or English `Kokoro-82M` TTS.

---

## 1. Every Known Risk & Problem Accounted For (Lessons From Phases 2 & 3)

Before downloading or coding a single line, this plan explicitly solves **all 8 failure modes** we identified during earlier research and Phase 3:

| # | Risk / Problem We Discussed | Why It Breaks Persian TTS | Exact Engineering Solution in Phase 4 |
| :-: | :--- | :--- | :--- |
| **1** | **The «فرنبغ» Problem (Rare Ancient Iranian / Avestan / Shahnameh Names)** | Even native Persian speakers cannot sight-read unvowelized ancient names (`فرنبغ، گشنسب، برزین‌مهر، سپندارمذ، اشا، پتیو، دریک، چینوَد، تیشتر، فروهر، زروان`). Every general Persian TTS/G2P model will misread them! | Build **`data/persian_ancient_pronunciation.json`** covering **every** ancient Iranian term & card title across all 78 cards + 11 spreads, storing **both** vowelized Persian (`اعراب‌گذاری`: *آذرِ فَرنبَغ، آذرِ گُشنَسپ، آذرِ بُرزین‌مِهر، سِپَندارمَذ، اَشا، پَتیو، دَریک*) **and** exact Unicode **IPA** overrides (`/fæɾænbæɣ/`, `/ɡoʃnæsp/`, `/boɾzinmehɾ/`, etc.). |
| **2** | **Homographs (`هم‌نویسه‌ها`) & Missing Ezafe (`کسره‌ی اضافه`)** | Unvowelized words like **مِهر** (*Mithra/love*) vs. **مُهر** (*seal*), **سَرو** (*cypress*) vs. **سِرو**, **شیر** (*lion*), **دَور / دور**, **مَلِک / مُلک** and missing Ezafe (`-e`) make Persian TTS sound robotic or wrong. | Use a **context-aware neural Persian G2P frontend** (`Homo-GE2PE` / `persian-text-to-ipa-byt5` / `ava_tts` G2P) + a **Tarot Homograph Disambiguation Guard** (e.g., always reading *مِهر*, *سَرو*, *فَرّ*, *آذر*, *مُغ* with their exact Pre-Islamic Tarot vowels!). |
| **3** | **Sloppy Text, Markdown, Symbols, Digits & Card Slashes** | Card dossiers & spreads contain `**bold**`, `*italic*`, `✦`, `↔`, `→`, `·`, slashes (`ابله / جست‌وجوگر سپیده‌دم`), `(وارونه)`, and digits (`۷۸`, `۳`) that cause glitches or skipped words. | Build **`clean_persian_tarot_prose()`**: strips markdown/symbols, converts digits (`۰–۹` / `0–9`) into spoken Persian words (`۳` → `سه`), softens slashes (`ابله، یا جست‌وجوگر سپیده‌دم`), reads `(وارونه)` naturally, and enforces clean Persian `ی/ک` + ZWNJ (`نیم‌فاصله`). |
| **4** | **Flat "Newsreader" Tone vs. Emotional Storytelling** | Hasti wants **warm human storytelling with emotion**, pauses, and tender shifts between shadow/reversed cards and hopeful cards — not flat robotic reading. | Build the **Persian Tarot Emotion Director** (mirroring Phase 2C): spread mood profiles (`آتش، آب، هوا، خاک، سایه، آیینی، متعادل`), Persian lexical emotion cues (`SHADOW_CUES_FA` vs. `WARM_CUES_FA`), beat-by-beat pacing (`0.88x–1.02x`), expressive breath pauses (`—`, `...`, `؟`, `«»`, paragraphs), and persona/reference-style switching. |
| **5** | **8 GB RTX 4060 VRAM Budget (`TranslateGemma` Coexistence!)** | In Persian mode, `Flan-T5` (`0.49 GB`) + `TranslateGemma-4B Hasti LoRA` (`3.25 GB`) already occupy **`~3.74 GB`**, leaving **`~4.2 GB` free**. A heavy `4–6 GB` diffusion TTS model would OOM unless managed! | **Two-tier VRAM awareness:** (a) Lightweight **`xmanii/Ava-82M`** (`~0.4–0.9 GB` VRAM, or CPU!) coexists seamlessly with `Flan-T5` + `TranslateGemma` (`~4.5 GB / 8.0 GB`, zero unloading, `~2–4s` warm!). (b) Heavy voice-cloning models (`F5-TTS-Persian` / `Chatterbox-Persian`, `~4–5.5 GB`) cleanly call `translator_fa.unload_fa_translator()` before synthesis if selected — zero OOM crashes! |
| **6** | **Python Dependency Conflicts (Protecting Working App & `read-aloud`)** | `ava_tts`, `f5-tts`, `chatterbox-tts`, or older Persian G2P libs can conflict with Python 3.13 / `transformers 5.27` or break the `read-aloud` Python 3.11 env. | Run Persian TTS inside an **isolated persistent worker (`tts_worker_fa.py`)** using a dedicated `models/venv_fa_tts/` on `D:` if needed (exact same stdin/stdout JSON protocol as `tts_worker.py`). Never touch `read-aloud/.venv` or break our main `.venv`. |
| **7** | **Seamless UI, Live Progress, Scrubber, Caching & Jazz Ducking** | Switching languages, personas, or models must never wipe cached clips or freeze the UI while synthesizing. | Extend `/api/tts` & `/api/tts/status` with `lang: "en" | "fa"`. Stream beat-by-beat Persian progress via `/api/progress`, return `24 kHz` WAV bytes, key `state.ttsCache` by `(target + lang + persona + text)`, keep gold scrubber `dir="ltr"`, and reuse smooth cosine Cozy Jazz ducking (`100% → 22%`). |
| **8** | **Disk Hygiene & Reversibility** | Keep `C:` clean and Git lightweight; never delete existing models without asking. | Store all downloaded TTS/G2P weights under `models/tts_fa/` (git-ignored, logged in `DISK_INVENTORY.md`), keep `models/tts_tmp/` auto-cleaned, commit every step cleanly, and tag **`v0.6.0-bilingual-voice`**. |

---

## 2. Candidate Local Offline Persian TTS Engines (For Step 4.1 Real Audio Taste Test)

Rather than guessing on paper, **Step 4.1** will synthesize the **exact same Hasti Tarot Persian reading** (containing warm «تو» prose, a question, a reversed shadow line, and ancient names like *آذرِ فَرنبَغ، آذرِ گُشنَسپ، سیمُرغ، آناهیتا*) on your RTX 4060 and save real listenable `.wav` clips in `research/tts_fa_samples/` so **Hasti judges with her own ears**:

| Candidate | Architecture & Size | VRAM on RTX 4060 | Coexists with `TranslateGemma`? | Voice Cloning / Personas | Key Strength & Tradeoff |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **1. `xmanii/Ava-82M`** *(Persian Kokoro-82M)* | Kokoro-82M fine-tuned on Mana-TTS (`~350 MB`) | **`~0.5–0.9 GB`** *(also runs on CPU!)* | **Yes (4.5 / 8 GB)** — instant `~2–4s`! | Fixed warm Mana-TTS voice (can modulate speed, warmth pauses, pitch/EQ subtly) | **Fastest, lightest, zero VRAM swapping**, sibling architecture to our English Kokoro-82M. |
| **2. `KiaBush/Persian-IPA-to-Speech-F5`** + **`persian-text-to-ipa-byt5`** | F5-TTS v1 Base Flow-Matching conditioned on **raw Unicode IPA** (`~1.5 GB`) | `~4.0–5.0 GB` *(auto-evicts `TranslateGemma` first)* | Needs clean VRAM handoff | **Yes! Zero-shot voice cloning** from any 5–10s Persian storytelling clip (even Hasti's own voice or multiple personas!) | **Highest human realism & emotional storytelling**, AND takes raw Unicode IPA so `فَرنبَغ` is **100% exact**! Slower (~8–15s per reading). |
| **3. `Thomcles/Chatterbox-TTS-Persian-Farsi`** *(Optional 3rd benchmark)* | Chatterbox autoregressive TTS (`~2.0 GB`) | `~4.5–5.5 GB` | Needs clean VRAM handoff | **Yes + explicit Emotion / Exaggeration slider** | Great expressive emotion, but works on raw Persian text (more prone to `فرنبغ` mispronunciation unless pre-diacritized). |
| **Backup CPU Fallback: `MahtaFetrat/Mana-Persian-Piper`** | Piper VITS ONNX (`~70 MB`) | **`0 GB` (CPU real-time)** | **Yes (CPU)** | Fixed single voice | Ultra-lightweight CPU-only fallback if a PC has no CUDA GPU (just like `IRIS-1.0` for translation). |

---

## 3. Step-by-Step Phase 4 Execution Plan

### Step 4.1 — Audit Rare Ancient Iranian Words & Build `data/persian_ancient_pronunciation.json`
- Write `scripts/audit_persian_pronunciation.py` to scan **all 78 cards** (`name_fa`, `archetype_fa`, `hasti_voice.fa`, `persian_bridge`, `*_fa` domains) + `spreads.json` + `elemental_dignities.json` + `persian_tarot_glossary.json`.
- Extract every Pre-Islamic / Avestan / Middle-Persian / Shahnameh term and high-risk homograph (`مِهر/مُهر`, `سَرو`, `مُغ`, `فَرّ`, `فَرنبَغ`, `گُشنَسپ`, `بُرزین‌مِهر`, `سِپَندارمَذ`, `اَشا`, `پَتیو`, `دَریک`, `چینوَد`, `تیشتَر`, `فَرَوَهر`, `زُروان`, `بُته‌جِقه`, `تختِ جمشید`, `پَردیس`, `دماوَند`, `آناهیتا`, `سیمُرغ`, etc.).
- Create **`data/persian_ancient_pronunciation.json`** with **three fields per entry**:
  1. `word`: plain unvowelized Persian spelling (plus inflected variants)
  2. `diacritized`: vowelized Persian (*فَرنبَغ*)
  3. `ipa`: exact Unicode IPA (`/fæɾænbæɣ/`)
  4. `note_fa`: short Persian meaning/pronunciation guide so Hasti can inspect & approve every single entry!

### Step 4.2 — Local Audio Taste Test on RTX 4060 (`Ava-82M` vs. `F5-TTS-Persian` [+ optional `Chatterbox`])
- Verify live Hugging Face repo files, licenses, and Python requirements without touching our main `.venv` or `read-aloud`.
- Download the 2 primary candidates (`xmanii/Ava-82M` + `KiaBush/Persian-IPA-to-Speech-F5` & `persian-text-to-ipa-byt5`) into `models/tts_fa/` (logged in `DISK_INVENTORY.md`).
- Generate side-by-side `.wav` samples in `research/tts_fa_samples/` on **2 real Hasti Tarot Persian readings** (including `آذرِ فَرنبَغ`, reversed shadow tone, warm hope tone, and a closing reflection question) + measure exact **Cold/Warm latency & VRAM**.
- **Step 4.2 (Real Listening & Resource Benchmark):** Benchmark **`xmanii/Ava-82M`**, **`KiaBush/Persian-IPA-to-Speech-F5`**, **`Thomcles/Chatterbox-TTS-Persian-Farsi`**, and **`MahtaFetrat/Mana-Persian-Piper`** (CPU baseline) side-by-side against our existing **English Kokoro-82M** on the exact same Hasti Tarot reading (measuring Cold/Warm latency, RTF, peak VRAM, disk size, and audio quality on `آذرِ فَرنبَغ` and emotional Tarot prose). Save listenable `.wav` clips in `research/tts_fa_samples/`.
- **Future Plan (Post-Phase 4):** Custom zero-shot voice cloning (e.g., cloning Hasti's own voice or a custom 6–10s Persian storytelling narrator clip) — explicitly deferred until after the core built-in Persian TTS model is selected and integrated.

### Step 4.3 — Build Persian Tarot Text Normalizer, Pronunciation Guard & Emotion Director (`tts_worker_fa.py` + `narrator_tts_fa.py`)
- Implement `clean_persian_tarot_prose()` (markdown/symbol cleanup, Persian number-to-words, slash handling, ZWNJ hygiene).
- Wire `data/persian_ancient_pronunciation.json` + Tarot Homograph Guard directly into the G2P/IPA stage.
- Implement the **Persian Tarot Emotion Director** (spread mood + per-sentence shadow/warmth/question/closing cadence & breath pauses).
- Build persistent worker `tts_worker_fa.py` + lazy bridge `narrator_tts_fa.py` (Auto-GPU with automatic CPU fallback, live beat-by-beat progress streaming, VRAM handoff safety, and automatic temp-file cleanup).

### Step 4.4 — Wire Bilingual `/api/tts` Backend & Full Persian Narrator UI
- Update `narrator_tts.py` & `run_game.py` so `/api/tts/status` reports **both** English (`en`) and Persian (`fa`) narrator readiness/personas/hardware badges, and `POST /api/tts` routes cleanly by `lang: "en" | "fa"`.
- Update `launch_hasti_tarot.pyw` & `run_game.py` shutdown cleanup to stop `tts_worker_fa.py` cleanly.
- Update `app/app.js` & `app/i18n.js`:
  - Replace the temporary `.tts-phase4-note` pill in Persian mode with the **full live Persian narrator player** (`🔊 شنیدنِ فال` / `🔊 شنیدن` in both **فالِ کامل** and **جزئیاتِ کارت**), Persian voice/mode selector, illuminated RTL gold progress bar, `dir="ltr"` playback scrubber, per-`(target + lang + persona + text)` cache, and smooth automatic Cozy Jazz ducking!

### Step 4.5 — Full Verification, Pronunciation Audit & Release (`v0.6.0-bilingual-voice`)
- Run automated pronunciation verification confirming all ancient Iranian terms (`فَرنبَغ`, `گُشنَسپ`, `بُرزین‌مِهر`, `سِپَندارمَذ`, `آذر`, `سیمُرغ`, `آناهیتا`, etc.) resolve cleanly to exact IPA/diacritics.
- Run live HTTP E2E tests covering:
  - `GET /api/tts/status` (`en` + `fa` both available)
  - `POST /api/tts` with `lang: "en"` (confirming zero regression!) AND `lang: "fa"` (confirming valid 24 kHz WAV, live `/api/progress` beats, clean VRAM under 8 GB alongside `Flan-T5` + `TranslateGemma`).
- Update `BUILD_PLAN.md`, `CHANGELOG.md`, `DISK_INVENTORY.md`, and `README.md`, commit cleanly, and tag **`v0.6.0-bilingual-voice`**.
