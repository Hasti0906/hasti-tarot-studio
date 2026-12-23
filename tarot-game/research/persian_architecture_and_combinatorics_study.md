# Phase 3 & 4 Architecture & Combinatorial Feasibility Study (Planning Only)

> **Date:** `2026-12-20`  
> **Scope:** Pure research, feasibility, and math — answering Hasti's three core design questions before writing Phase 3 code:
> 1. Two-part translator (Translation + Storytelling/Informal Polish) vs. fine-tuning one model vs. alternatives.
> 2. Phase 4 Persian TTS (`Ava-82M` / `F5-TTS Persian`) constraints — especially formal vs. informal (*شکسته‌نویسی*) Persian.
> 3. Exact combinatorial database math for pre-generating readings offline (no live AI).

---

## 1. Two-Part Translator vs. Single Fine-Tuned Model

### Approach A — Two Models Chained (`Translator` → `Persian Style Polisher`)
- **Pipeline:** `English Reading` → `TranslateGemma-4B` (or `IRIS`) → small `250M` Persian T5/mT5 fine-tuned on `ParsMap` / `HarfoSokhan` (`رسمی → صمیمی / محاوره‌ای`).
- **Pros:** Clean modular separation; lets users switch tone (*ادبی و صمیمی* vs. *محاوره‌ایِ گفتاری*) independently using existing Persian datasets (`ParsMap` 50K, `HarfoSokhan` 6M).
- **Cons:**
  - **Error compounding:** Model 2 cannot fix broken meaning from Model 1 (if `IRIS` writes *«فراوانی مواد»* or drops a verb, Model 2 only makes the mistake colloquial).
  - Double model footprint & latency.
- **When it works:** Only when Step 1 is already semantically strong (`TranslateGemma-4B` + 78-Card Glossary), and Step 2 is a very light, safe register shifter.

### Approach B — Fine-Tune ONE Model (`QLoRA` on `TranslateGemma-4B`)
- **Pipeline:** `English Reading` → **`TranslateGemma-4B` + Hasti LoRA (`~40 MB`)** → Direct warm, natural Persian Tarot prose in **one single pass**.
- **Pros:** Zero error compounding; learns *both* all 78 Persian card names/Pre-Islamic symbols *and* Hasti's exact storytelling voice simultaneously; trains in ~15–20 minutes on the RTX 4060 using just `300–500` curated `EN → Hasti-Persian` pairs; can even hold 2 tiny LoRA adapters (`literary_fa` + `colloquial_fa`) or a style tag.
- **Cons:** Requires preparing ~300–500 gold reference pairs upfront (e.g., drafted offline and reviewed by Hasti).

### Approach C — Modular Pre-Written Persian + Optional Live AI (Hybrid)
See Section 3 below — combines `10/10` hand-curated Persian quality for instant readings with optional live AI when the seeker types a personal question.

---

## 2. Phase 4 Persian TTS Constraints (How Much Can It Take?)

1. **No Text-Length Bottleneck:** Just like English Kokoro-82M, Persian TTS (`Ava-82M` / `F5-TTS Persian`) synthesizes sentence-by-sentence (`~150–250` chars per beat) and stitches audio with natural breath pauses. Full multi-paragraph readings are completely feasible.
2. **The Hidden Trap — Formal/Literary vs. Heavy *شکسته‌نویسی* (Colloquial Spelling):**
   - Persian script omits short vowels and **Ezafe (*کسرهٔ اضافه*)**, so local Persian TTS depends heavily on a **G2P / diacritizer** (`persian-g2p-tiny`, `Homo-GE2PE`).
   - **Level 2 — صمیمیِ ادبی (*«تو» + املای استانداردِ روان*):** e.g., *«کارت قدرت تو را دعوت می‌کند با شجاعتی آرام به استقبال احساساتت بروی.»* → **~95%+ G2P accuracy**, poetic, warm, and very natural when spoken aloud!
   - **Level 3 — شکسته‌نویسیِ شدید (*محاوره‌ایِ مکتوب*):** e.g., *«داره بهت می‌گه بری سراغِ احساساتت، نمی‌دونی چی می‌شه»* → Standard Persian G2P models frequently mispronounce colloquial contractions (*برات، بهت، می‌خوام، یه، می‌شه*) unless the TTS engine itself was trained directly on conversational podcasts/speech (`F5-TTS Persian` handles spoken forms better than pure G2P-bound `Ava-82M`).
3. **Design Recommendation:** Make **Level 2 (صمیمیِ ادبی)** our primary Persian voice for both text and TTS, and only unlock Level 3 (*محاوره‌ای*) after live audio testing on `Ava-82M` / `F5-TTS Persian`.

---

## 3. Combinatorial Math — Pre-Generating All Readings in a Database (Zero Live AI)

With `78` cards × `2` orientations (Upright / Reversed) = **`156` distinct card states** (drawn without replacement):

| Spread | Formula (with Reversals) | Total Unique Draws | Text DB Size (`~1.2–1.5 KB`/ea) | Pre-Gen Time (`2s`/ea on GPU) | Pre-Gen Audio (`~250 KB`/ea) | Feasible? |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1-Card** (*Card of the Day*) | $156$ | **`156`** | **`0.18 MB`** | `~5 min` | `~39 MB` | **YES — Trivial!** |
| **2-Card** | $156 \times 154$ | **`24,024`** | `~29 MB` *(~7 MB zip)* | `~13 hours` | `~6 GB` | Text yes; audio heavy |
| **3-Card** (*Past/Present/Future*) | $156 \times 154 \times 152$ | **`3,651,648`** | **`~5.5 GB`** *(per spread!)* | **`~84.5 days`** (24/7) | **`~913 GB`** | **NO (Combinatorial Explosion)** |
| **3-Card** *(Upright-only)* | $78 \times 77 \times 76$ | `456,456` | `~680 MB` | `~10.5 days` | `~114 GB` | Impractical |
| **5-Card** (*Crossroads*) | $156 \times 154 \times \dots \times 148$ | **`81.1 BILLION`** | `~120 TB` | `~5,140 years` | Impossible | **NO** |
| **10-Card** (*Celtic Cross*) | $156 \times 154 \times \dots \times 138$ | **`5.5 × 10²¹`** | Impossible | Impossible | Impossible | **NO** |

### Why Pre-Generating Whole Spreads Fails — And How a **Modular Pre-Generated Database** Succeeds!

Instead of pre-storing every *combination* of cards ($O(N^k)$ exponential explosion), store **reusable studio-quality building blocks** ($O(N)$ linear!):

| Modular Block | Exact Count | Size on Disk | Quality |
| :--- | :---: | :---: | :--- |
| **1-Card Complete Readings** (`78 × 2`) | `156` | `~0.2 MB` | `10/10` hand-curated |
| **Card × Position Role** (`156 × 8` roles: *Past, Present, Future, Advice, Obstacle, Outcome, Self, Partner*) | `1,248` | `~1.5 MB` | `10/10` hand-curated |
| **Card × Focus Domain** (`156 × 4`: *Love, Career, Spiritual, General*) | `624` | `~0.8 MB` | `10/10` hand-curated |
| **Poetic Elemental & Orientation Bridges** (*Fire↔Water*, *Reversed tension*, *Major dominance*) | `~60` | `~0.08 MB` | `10/10` hand-curated |
| **TOTAL Entire Modular Database** | **`~2,088` blocks** | **`~2.6 MB`!** | **Instant (`0.0s`), 0% CPU, Free Static Hosting!** |

### Problems / Limitations of Pure Pre-Generated (No Live AI)
1. **No True Custom-Question Awareness:** Cannot weave a seeker's specific typed question (*"Should I accept the job abroad?"*) into the prose. *(Note: our current `flan_t5_tarot_v1` does receive the typed question, though lightly compared to a larger model.)*
2. **No Card-to-Card Imagery Fusion:** Card 1 (*The Tower*) and Card 2 (*The Star*) connect via shared **Elemental/Role bridges**, not custom prose literally describing *"the Star healing the exact lightning of the Tower"* — unless a live AI weaves them.
3. **Slight Repetition Over Many Readings:** If a user draws *Strength* in *Present* twice in a month, they'll read the same polished paragraph (solvable by storing `2–3` hand-picked variants per card, still `< 6 MB`!).

### The Best Overall Strategy (Hybrid)
- **Tier 1 — Pre-Crafted Modular Persian Database (`~2.6 MB`, `0s` latency, `10/10` Persian, works on free static hosting!):** Upgrade the app's Instant Reading so every 1-card draw and every multi-card spread already reads in gorgeous, warm, human-quality Persian — even with **zero AI model loaded**!
- **Tier 2 — Optional Live AI Weaver (Local or HF Space):** Uses `Flan-T5` + **`TranslateGemma-4B` (with Glossary + optional Hasti LoRA)** whenever the seeker types a specific personal question or wants a freshly woven, one-of-a-kind story!
