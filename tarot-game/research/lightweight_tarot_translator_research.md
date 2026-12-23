# Research: Modern Lightweight Neural Translators for Structured Tarot-to-Prose (Zero Heavy LLM!)

*Subproject:* `tarot-studio/tarot-game/`  
*Core Question:* **If we treat Tarot reading as translating a structured sequence (`[Spread Positions + Drawn Cards + Orientations + Elemental Relations]`) into warm, natural human English (and later Persian), is a heavy 7B LLM our only choice?**  
*Short Answer:* **NO!** In NLP this exact task is called **Structured Data-to-Text Generation** — and modern `80M`–`1.7B` neural models (both true **Encoder–Decoder Seq2Seq** models and **Sub-2B CPU-Silent SLMs**) run **4× to 50× lighter**, stay cool & quiet on a laptop CPU, and produce genuinely human, non-robotic prose!

---

## 1. Two Lightweight Neural Architectures Compared

### Family A — True Encoder–Decoder Seq2Seq Translators (`80M`–`600M`)
*The authentic "Translator" architecture: a bidirectional **Encoder** reads ALL drawn cards & spread positions simultaneously (understanding card-to-card symmetry before writing a single word), while a separate **Decoder** translates that representation into prose.*

| Model | Size (Params / Disk) | Works Zero-Shot for Tarot? | Fine-Tuning Effort (on RTX 4060) | Strengths & Trade-Offs |
| :--- | :---: | :---: | :---: | :--- |
| **`T5Gemma / T5Gemma 2`** *(Google's modern Encoder–Decoder Gemma, e.g. `270M-270M`)* | `~540M` total (`~350–600 MB` quant) | Lightly (needs small fine-tune for warm tarot voice) | **~15 min** on our `5,769` `Dendory/tarot` + Hasti records | Modern Gemma fluency + true Seq2Seq faithfulness (low card hallucination) + strong multilingual base. |
| **`Flan-T5-Base`** / **`Flan-T5-Large`** | `250M` (`~250 MB`) / `780M` (`~780 MB`) | Weak zero-shot (terse); **great once fine-tuned!** | **~10 min** on RTX 4060 | Industry gold standard for low-latency structured Data-to-Text; ultra-predictable, tiny CPU footprint. |
| **`BART-Base`** / **`BART-Large`** | `140M` / `400M` | No (requires fine-tuning) | ~10 min | Older denoising Seq2Seq; largely surpassed by `Flan-T5` and `T5Gemma 2`. |
| **`NLLB-200-distilled-600M`** *(Meta)* | `600M` | **Language-to-language only** (EN ↔ FA!) | Not for Tarot synthesis | Best tiny non-LLM translator specifically for **English ↔ Persian** text translation later (Phase 3), not for card-to-story synthesis. |

**Honest Verdict on Pure Seq2Seq (`T5Gemma 2` / `Flan-T5`):**
- **Best factual grounding** (bidirectional encoder sees all cards together and rarely invents un-drawn cards).
- **Requires fine-tuning** on our `Dendory/tarot` (`5,769` readings) + Hasti Tarot deck to sound warmly human instead of terse. Once fine-tuned, it is an awesome dedicated **~250–500 MB CPU-silent Tarot Translator**!

---

### Family B — Modern Sub-2B Micro-SLMs (`270M`–`1.7B`, CPU-Silent via `llama.cpp`)
*Tiny modern models trained on 10T–36T tokens. In `Q4_K_M` GGUF running strictly on **CPU (`-ngl 0`, 4 threads)**, they leave the RTX 4060 completely asleep (zero GPU heat/fan spin!) while generating natural, non-robotic prose at ~25–80 tokens/sec.*

| Model (`Q4_K_M` GGUF) | Size on Disk | Laptop Energy / Fans (CPU Mode) | Zero-Shot English Warmth | Persian (`فارسی`) Readiness | Best Role |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Gemma-3-270M-IT`** | **~200 MB** | Ultra-low (instant) | Basic (needs fine-tune) | Limited | Ultra-tiny custom fine-tune experiment |
| **`SmolLM2-360M-Instruct`** | **~250 MB** | Ultra-low (instant) | Decent short prose | English-only | Featherweight CPU baseline |
| **`Qwen3-0.6B`** | **~400 MB** | Very low (`~50+ tok/s` CPU) | Good & concise | Basic–Moderate | Ultra-light bilingual micro-translator |
| **`Gemma-3-1B-IT`** | **~700 MB** | Low & quiet on CPU | **Surprisingly warm & literary!** | Basic–Moderate | **Top zero-shot ultra-light English reader!** |
| **`Llama-3.2-1B-Instruct`** | **~770 MB** | Low & quiet on CPU | Warm & natural | Has HF EN↔FA fine-tune (`Sheikhaei/llama-3.2-1b-english-persian-translator`) | Strong 1B English baseline |
| **`Qwen3-1.7B`** / **`Qwen2.5-1.5B`** | **~1.0–1.1 GB** | Low–Medium on CPU (no GPU needed!) | **Very natural & perceptive!** | **Best small Persian quality!** | **Top balanced zero-shot English + Persian contender (4× smaller than 7B!)** |

---

## 2. Recommended Multi-Model Testing Workbench (Test Before Committing!)

Instead of guessing which model is "just enough" without wasting energy, we can add a **Model Selector dropdown** right inside Hasti Tarot (`storyteller.py` + `app.js`) so you can test **3–4 lightweight options side-by-side on the exact same spread** and compare **human warmth vs. laptop quietness**:

1. **`Gemma-3-1B-IT` (~700 MB, CPU-Silent)** — Zero-shot English warmth champ at 6× smaller than 7B!
2. **`Qwen3-1.7B` or `Qwen3-0.6B` (~400 MB–1.1 GB, CPU-Silent)** — Strongest tiny bilingual (English + Persian) contender!
3. **Custom Fine-Tuned Seq2Seq Translator (`Flan-T5-Base 250M` or `T5Gemma 270M`)** — Trained locally on our `5,769` `Dendory/tarot` readings + Hasti Tarot voices (true non-LLM Seq2Seq translator!).
4. **`Qwen2.5-7B` (Already on `D:`, opt-in only)** — Kept strictly as an optional heavy benchmark to compare whether any smaller model already matches it well enough!

> **Key Architectural Rule Going Forward:**
> - **NEVER auto-run heavy GPU models on card reveal.**
> - Run lightweight models in **CPU-silent mode (`-ngl 0`)** or **on-demand auto-sleep** so your laptop stays cool, quiet, and cozy while Cozy Calm Jazz plays!
