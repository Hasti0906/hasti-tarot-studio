# Emotional Storytelling TTS Research — Hasti Tarot (Phase 2C)

> **Date:** 2026-12-20  
> **Goal:** Turn local offline Tarot readings from flat "text reading" into warm, expressive, candlelit **storytelling with emotion**, while staying **100% offline, quiet on laptop CPU, zero extra model bloat, and compatible with free online hosting**.

---

## 1. What We Gathered From Your Existing `read-aloud` TTS Setup

We inspected `C:\Users\msp\.gemini\config\skills\read-aloud\` and confirmed you already have a complete, working local Kokoro-82M engine installed on disk:

| Asset | Location | Size / Details | Reuse Plan for Hasti Tarot |
|---|---|---|---|
| **Kokoro-82M ONNX Model** | `read-aloud/models/kokoro-v1.0.onnx` | `325.5 MB` (Apache-2.0, 24 kHz neural TTS) | **Reuse directly** — zero duplicate download! |
| **Voice Bank** | `read-aloud/models/voices-v1.0.bin` | `28.2 MB` (`54` total voices, **`28` English** `(510, 1, 256)` style vectors) | **Reuse directly** + unlock **style-vector blending**! |
| **Python Runtime** | `read-aloud/.venv` (Python `3.11.9`) | Already has `kokoro_onnx`, `misaki` (G2P + IPA overrides), `onnxruntime`, `soundfile`, `numpy` | **Reuse cleanly** via a quiet warm CPU worker process (no risk to main Python 3.13 `.venv`). |
| **Math/LaTeX Cleaner** | `read-aloud/scripts/text_cleaner.py` (`36 KB`) | Designed for equations, Greek letters, markdown tables, code blocks | **Skip completely** — replace with a clean Tarot Storytelling cleaner + Pre-Islamic Persian pronunciation map. |
| **Execution Device** | `speak.py` defaulted to CUDA GPU | Wakes RTX 4060 fan unnecessarily for an 82M model | **Force `CPUExecutionProvider` (4 threads)** — silent laptop, ~1.5–3s for a full reading! |

---

## 2. Why Flat TTS Feels Robotic — And How Storytelling Adds Real Emotion

Standard TTS reads every sentence with the **same speed, same vocal weight, and mechanical 0.1s pauses** — like a news anchor reading a grocery list. Human Tarot storytellers naturally shift **four vocal dimensions** as a reading unfolds:

1. **Vocal Texture (Timbre & Intimacy):** Warm and open on welcoming lines; softer and closer to a whisper when touching tender feelings or shadow/reversed cards.
2. **Pacing Arc (Speed Modulation):** Unhurried when opening the circle, flowing smoothly through the middle cards, slowing gently on warnings, reversals, or key realizations, and lingering on the closing reflection.
3. **Dramatic Silence (Breath Pauses):** Pausing *after* a question so it lands, taking a breath at em-dashes (`—`) and ellipses (`...`), and leaving a full beat (`0.7–0.9s`) between paragraphs.
4. **Cultural Fluency:** Pronouncing Pre-Islamic Persian names (*Azar, Asha, Simurgh, Anahita, Persepolis, Pairidaeza, Daric, Damavand*) smoothly instead of mangling them.

---

## 3. Five Practical Storytelling & Emotion Techniques for Kokoro-82M (Zero Extra Downloads!)

Even though Kokoro-82M is ultra-lightweight (`82M` params), `kokoro_onnx` exposes two superpowers that most basic setups never use:

### Technique A — Style-Vector Voice Blending (Custom Tarot Personas)
In `voices-v1.0.bin`, every voice is a `(510, 1, 256)` float32 style embedding, and `kokoro.create(..., voice=ndarray)` accepts **any mathematical blend** of voices:
$$v_{\text{persona}} = \alpha \cdot v_A + (1 - \alpha) \cdot v_B$$

Using your 28 installed English voices, we can craft **4 signature Hasti Tarot storyteller voices** that don't exist in any default list:
- **Candlelit Mystic (Default):** `62% bf_emma + 38% af_nicole` — warm British storytelling cadence softened with Nicole's intimate, close-mic breathiness.
- **Warm Confidante:** `55% af_bella + 45% af_heart` — deeply empathetic, affectionate, human-friend tone (great for Love & Healing readings).
- **Persian Fireside Sage:** `62% bm_george + 38% bm_fable` — rich, grounded, poetic male storyteller (great for Shahnameh/Major Arcana readings).
- **Velvet Whisper:** `68% af_nicole + 32% bf_lily` — soft midnight ASMR-adjacent reflection for quiet late-night readings.

### Technique B — Sentence-Level Emotional Prosody & Dynamic Blending ("Emotion Director")
Instead of sending the whole reading as one flat paragraph, our **Tarot Emotion Director** inspects:
1. **Macro Mood of the Spread** (dominant element + reversed card ratio + domain):
   - **Fire / Courage / Passionate:** Slightly warmer & more buoyant (`base speed 0.94`).
   - **Water / Love / Emotional:** Tender & intimate (`base speed 0.90`, subtle extra softness).
   - **Air / Clarity / Decision:** Crisp & thoughtful (`base speed 0.92`, extra question pauses).
   - **Earth / Grounding / Career:** Calm, unhurried, reassuring (`base speed 0.89`).
   - **Shadow / High Reversals:** Gentle, compassionate, slower (`base speed 0.87`, softer timbre).
2. **Micro-Emotion of Every Individual Sentence:**
   - **Opening sentence:** Welcoming, slightly slower (`-3%`), `0.50s` breath after.
   - **Shadow / Caution / Reversed beat** (detects cues like *reversed, shadow, fear, hesitate, caution, burden, grief, let go, hidden, storm, silence*): drops speed by `-6%`, dynamically blends **+18% `af_nicole`** (audible softening/intimacy!), and adds a reflective `0.55s` pause.
   - **Warmth / Hope / Breakthrough beat** (detects cues like *bloom, joy, warmth, heart, light, courage, sacred fire, renewal, harmony, trust*): lifts speed slightly (`+2%`), dynamically blends **+15% `af_heart`** (warmer smile in the voice!).
   - **Reflective Question (`?`):** Gently slows `-4%` and holds `0.62s` of silence afterward so the question hangs in the candlelit room.
   - **Closing Blessing (final sentence):** Unhurried (`-5%`) so the voice lands softly and lets Cozy Calm Jazz swell back up.

### Technique C — Punctuation Breath Choreography
- Ellipses (`...`) and em-dashes (`—`) split into intentional micro-beats (`0.22–0.32s` breath pause) instead of being rushed over.
- Paragraph breaks hold `0.68–0.85s` so the listener digests each card's message before moving to the next.

### Technique D — Pre-Islamic Persian Phonetic Polish (Misaki IPA Overrides)
Because your `read-aloud/.venv` already has `misaki` G2P installed, we pass native IPA overrides `[word](/phoneme/)` for Iranian heritage terms that appear in Hasti Tarot readings and Card Details:
- `Azar → /ɑːˈzɑːr/` · `Asha → /ˈɑːʃɑː/` · `Atashdan → /ɑːtæʃˈdɑːn/` · `Boteh → /boʊˈtɛ/`
- `Simurgh → /siːˈmʊrɡ/` · `Anahita → /ɑːnɑːˈhiːtɑː/` · `Persepolis → /pərˈsɛpəlɪs/`
- `Pairidaeza → /paɪriːˈdeɪzɑː/` · `Daric → /ˈdærɪk/` · `Damavand → /dæmɑːˈvænd/`
- `Farnbag → /fɑːrnˈbɑːɡ/` · `Gushnasp → /ɡʊʃˈnæsp/` · `Burzen-Mihr → /bʊrˈzɛn miːr/`
- `Hasti → /hæsˈtiː/` · `Nowruz → /noʊˈruːz/` · `Mithra → /ˈmɪθrɑː/`

### Technique E — Cozy Candlelit Audio Mastering & Music Ducking
- **Click-free micro-fades (`12 ms`)** on every sentence boundary + gentle warm normalization (`-1.5 dB` ceiling) so transitions between dynamically blended sentences sound completely seamless.
- **Automatic Cozy Jazz Ducking in the Web App:** When the narrator starts speaking, `cozy_calm_jazz_60min.mp3` smoothly glides down to `~22%` of your volume slider over `600 ms`, stays as a cozy velvet bed underneath the voice, and gently swells back up over `1200 ms` when the reading finishes or pauses!

---

## 4. Beyond Kokoro-82M: Next-Gen Local Emotional TTS Landscape (2025–2026)

If you ever want an **optional "Studio Voice / Voice Cloning" upgrade** later (just like we kept Qwen-7B as an optional comparison model), here is how the best open-source emotional TTS engines compare honestly on your RTX 4060 laptop and on free online hosting:

| Engine | Size & License | Emotional Superpower | Laptop Energy & Speed | Free Online Hosting? | Verdict for Hasti Tarot |
|---|---|---|---|---|---|
| **Kokoro-82M + Emotion Director** *(Installed!)* | `82M` (`325 MB` ONNX), Apache-2.0 | Style-vector blending + sentence-level mood/pace/pause choreography | **Silent CPU**, ~1.5–3s/reading, `0%` GPU | **Yes!** Free HF Spaces CPU & even in-browser WebGPU/WASM (`kokoro-js`) | **Best Default Now (Phase 2C)** — zero extra downloads, ultra-quiet, great storytelling warmth. |
| **Chatterbox / Chatterbox-Turbo** *(Resemble AI)* | `350M–500M` (`~1.5 GB`), MIT | Dedicated **`exaggeration` emotion slider** (`0.25` calm → `0.85` dramatic) + **5-second zero-shot voice cloning** (could speak in *your own* voice!) + `[chuckle]`/`[sigh]` tags in Turbo | Prefers GPU (`~2–4s` on RTX 4060); slow on CPU (`~15–30s`) | Tight on free CPU; great on ZeroGPU HF Spaces | **Best Future Optional "Studio / Clone Hasti's Voice" Upgrade** if you want deeper acting/cloning later. |
| **Orpheus-TTS** *(Canopy Labs)* | `150M / 400M / 3B`, Apache-2.0 | Native inline emotion tags: `<sigh>`, `<laugh>`, `<gasp>`, `<whisper>` | `3B` needs GPU (heavy, warm fan); `150M/400M` lighter but less stable | Needs GPU for best `3B` tier | Interesting for theatrical dialogue, heavier than needed for cozy Tarot narration. |
| **Dia 1.6B** *(Nari Labs)* | `1.6B` (`~6 GB`), Apache-2.0 | Multi-speaker podcast banter + nonverbal cues | GPU-only (`~6 GB VRAM`, fan spins) | No free CPU | Overkill for single-narrator Tarot readings. |
| **Ava-82M / F5-TTS Persian** *(Phase 4)* | `82M` (Kokoro arch!) / `~330M` | Native Persian (`فارسی`) prosody + `persian-g2p-tiny` diacritics | **Silent CPU** (`Ava-82M` uses the exact same Kokoro architecture!) | Yes (`Ava-82M`) | **Planned for Phase 4 (Persian TTS)** once you approve the complete English game! |

---

## 5. Architecture We Are Building Right Now (Phase 2C)

1. **`tarot-game/tts_worker.py`** — Runs inside `C:\Users\msp\.gemini\config\skills\read-aloud\.venv\Scripts\python.exe` with `ONNX_PROVIDER=CPUExecutionProvider` (4 quiet CPU threads). Loads `kokoro-v1.0.onnx` + `voices-v1.0.bin` + `misaki` G2P once and stays warm in RAM (`~350 MB`), communicating over clean line-delimited JSON stdin/stdout.
2. **`tarot-game/narrator_tts.py`** — Clean bridge called by `run_game.py`: manages the lazy warm worker (only starts on first click, cleanly shuts down on exit!), exposes **4 blended storytelling voice personas**, and builds the **Emotion Director** sentence-by-sentence script from the spread's element, reversals, and prose.
3. **`run_game.py` Endpoints:**
   - `GET /api/tts/status` — reports availability, voice personas, and emotion mode.
   - `POST /api/tts` — accepts `{ text, persona, mood, speed }` and returns lossless `24 kHz PCM_16` WAV audio bytes directly (`audio/wav`) + timing/mood headers.
4. **In-Game Narrator Player (`app/app.js` + `app/style.css`):**
   - Sleek **Voice Narrator bar** inside the **Personal Reading** box (and a quick **🔊 Listen** button inside **Card Details** too!) with persona selector, Play / Pause / Stop, subtle glowing candle-pulse while synthesizing, and **smooth automatic Cozy Jazz ducking**.
