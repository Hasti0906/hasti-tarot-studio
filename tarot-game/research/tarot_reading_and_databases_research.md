# Hasti Tarot Game — Extended Research: Tarot Readings, Spreads & Open Databases

*Subproject:* `tarot-studio/tarot-game/`  
*Scope:* Hobby-friendly planning research covering (1) what local Tarot data we already have, (2) external open-source Tarot reading databases & APIs, (3) classic & pre-Islamic Persian Tarot spreads, and (4) rule-based reading mechanics that make digital readings feel cohesive and authentic.

---

## 1. Inventory: What We ALREADY Have Locally

Before downloading anything external, we already possess an unusually rich local foundation inside `tarot-studio/`:

| Local Asset | Path | What It Gives the Game |
| :--- | :--- | :--- |
| **78 Mastered Card Faces** | `../deck/cards_mastered/` | Full `1664×2496` mastered deck (`76` restored + `m06` & `m21` untouched). |
| **Approved Card Back** | `../deck/frames/card_back_v1.png` | Ready for face-down deck shuffling, fanning, and 3D card-flip reveals. |
| **78 Bilingual Hasti Records** | `../deck/records/*.md` | English & **فارسی** titles, keywords, Upright/Reversed meanings, element/astrology correspondences, Pre-Islamic Persian symbolic bridge tables, and bilingual reading voices (`### فارسی` + `### English`). |
| **Kaggle RWS JSON Dataset** | `../data/raw/tarot-images.json` | 78-card structured JSON with `fortune_telling`, `keywords`, `meanings.light/shadow`, `Archetype`, `Numerology`, `Elemental`, `Mythical/Spiritual`, and **`Questions to Ask`** (great for journaling/reflection prompts!). |
| **Reference Decks** | `../data/references/` | `hunch-tarot` & `court-games-tarot` reference material. |

**What's currently MISSING locally (and easy to add from open databases):**
- Explicit **`yes_or_no`** (`Yes` / `No` / `Maybe`) ratings per card (for 1-card Yes/No pulls).
- Dedicated **`love_meaning`** and **`career_meaning`** short interpretations per card (so Love or Career spreads can automatically tailor the card's message!).
- A clean **Spreads JSON database** (positions, coordinates on the table, rotation angles like the Celtic Cross crossing card, and bilingual position prompts).

---

## 2. External Open-Source Tarot Databases & APIs (Verified)

### Recommended External Datasets to Download / Merge (Optional)

| Dataset / Project | Host | Formats | What It Adds Beyond Our Local Data | Hobby Fit |
| :--- | :--- | :--- | :--- | :---: |
| **`Tarotoo/tarotoo-tarot-card-meanings`** *(GitHub: `Tarotoo-com/tarotoo-tarot-dataset`)* | GitHub, Hugging Face, Kaggle | `cards.json`, `cards.jsonl`, `cards.csv` | **Best addition!** All 78 RWS cards with explicit **`love_meaning`**, **`career_meaning`**, **`yes_or_no`** (`Yes`/`No`/`Maybe`), `mood`, `element`, `zodiac`, and `planet`. | **Top Pick** |
| **`tarostarot/tarot-card-data`** | Hugging Face | JSON / Parquet | Concise `yes/no/maybe` values **with short rationales** explaining *why* a card leans Yes, No, or Maybe. | Great for Yes/No mode |
| **`Complete Tarot Card Meanings - All 78 Cards`** *(Deckaura)* | Kaggle | JSON / CSV | Tabular 78-card dataset with upright/reversed, Love, Career, and Yes/No indicators built for apps & widgets. | Strong alternative to Tarotoo |
| **`ekelen/tarot-api`** *(Live REST: `tarotapi.dev`)* | GitHub / Web API | JSON (`card_data.json`) | Classic A.E. Waite *Pictorial Key to the Tarot* (1910) descriptions & upright/reversed meanings; zero-auth public API. | Nice classic reference |
| **`Dendory/tarot`** | Hugging Face | Dataset / Parquet | Thousands of synthetic multi-card spread readings (question + 3-card draw + full narrative synthesis). | Useful only if studying phrasing / AI readings |
| **`dariusk/corpora`** (`tarot_interpretations.json`) & **`metabismuth/tarot-json`** | GitHub | JSON | Same Mark McElroy base data we already have in `data/raw/tarot-images.json`. | Already owned |

### Key Finding on Card-Combination & Spread Databases
- **Pre-compiled Spreads JSON:** Almost no open dataset ships complete visual spread layouts (x/y coordinates + prompts) — developers define a clean `spreads.json` themselves (super easy and lets us include **bilingual English + فارسی position meanings** and custom **Pre-Islamic Persian spreads**!).
- **Card Combinations (`78 × 78` pairs):** Because 78 cards yield `3,003` unique pairs (`12,012` with reversals), open JSON pair dictionaries practically do not exist. Instead, real tarot apps handle card-to-card interaction through **deterministic synthesis rules** (Section 4 below) — and optionally an AI/LLM storyteller if desired later.

---

## 3. Essential Tarot Readings & Spreads Catalog

Organized in tiers so a hobby game can start small and clean, then unlock deeper spreads whenever you like:

### Tier 1 — Core Everyday Readings *(Must-Have Foundation)*
1. **Single-Card Pull (*کارتِ روز / بله یا خیر*)** — `1 Card`
   - Modes: *Card of the Day* (daily theme/advice) or *Yes / No Oracle* (uses card Yes/No/Maybe value + upright/reversed nuance).
2. **Classic 3-Card Spread (*چیدمان سه‌کارتی*)** — `3 Cards` (horizontal row)
   - One layout with selectable reading lenses:
     - **Timeline:** Past · Present · Future (*گذشته · حال · آینده*)
     - **Guidance:** Situation · Obstacle · Advice (*موقعیت · مانع · راهنمایی*)
     - **Holistic:** Mind · Body · Spirit (*ذهن · تن · روان*)
     - **Connection:** You · Them · The Bond (*تو · طرف مقابل · پیوند میان شما*)
3. **Signature Hasti Tarot Spread — The Three Sacred Fires (*آتش‌های سه‌گانه‌ی ایران باستان*)** — `3 Cards` *(Unique to your deck!)*
   - Inspired by the three great Zoroastrian royal fires of ancient Iran:
     - **1. آذر فرنبغ (Adur Farnbag — خرد و رسالت):** Inner truth, wisdom, and spiritual alignment.
     - **2. آذر گشنسپ (Adur Gushnasp — اراده و شجاعت):** Willpower, protection, and decisive action.
     - **3. آذر برزین‌مهر (Adur Burzen-Mihr — دل، مهر و فراوانی):** Heart, relationships, and earthly harvest.

### Tier 2 — Focused Question Spreads *(High Playability)*
4. **Crossroads / Decision Spread (*دوراهی انتخاب*)** — `5 Cards`
   - `1.` Current Dilemma · `2.` Path A (Process/Result) · `3.` Path B (Process/Result) · `4.` Hidden Factor · `5.` Guiding Advice.
5. **Relationship Mirror (*آینه‌ی پیوند*)** — `5 Cards`
   - `1.` What You Bring · `2.` What They Bring · `3.` Core of the Bond · `4.` Challenge / Friction · `5.` Direction Forward.
6. **Shadow Work / Inner Altar (*کار با سایه و آتشدانِ درون*)** — `4 or 5 Cards`
   - `1.` What Is Hidden · `2.` Fear Driving Me · `3.` Pattern to Release · `4.` Unclaimed Strength · `5.` How to Heal / Integrate.

### Tier 3 — Deep Classic Rituals *(Optional Later Expansion)*
7. **The Horseshoe (*نعل اسب*) / Rostam's Seven Trials (*هفت‌خوانِ رستم*)** — `7 Cards` (U-arc)
   - `1.` Past Foundation · `2.` Present · `3.` Hidden Influence · `4.` Obstacle · `5.` External Environment · `6.` Advice · `7.` Likely Outcome.
8. **The Celtic Cross (*صلیب سلتیک*)** — `10 Cards` (6-card cross with card #2 rotated `90°` + 4-card vertical staff)
   - The classic comprehensive life-event spread: Present, Crossing Challenge, Conscious Goal, Subconscious Root, Recent Past, Near Future, Self, Environment, Hopes & Fears, Final Outcome.

---

## 4. Real Tarot Reading Mechanics (Making the Game Feel Truly Smart)

What separates a *boring random card picker* from a *genuinely magical Tarot reading experience* are **four simple, 100% deterministic rule layers** (zero AI API costs required!):

### A. Elemental Dignities (Card-to-Card Chemistry)
Every card belongs to an element (`Wands = Fire / آتش`, `Cups = Water / آب`, `Swords = Air / هوا`, `Pentacles = Earth / خاک`, plus Major Arcana correspondences). Comparing adjacent cards instantly generates interaction insights:
- **Same Element (Reinforcing / هم‌عنصر):** Amplifies that energy (e.g., Fire + Fire = intense momentum or burnout risk).
- **Friendly Pairs (همراه و تقویت‌کننده):**
  - **Fire + Air** (*آتش و هوا*): Ideas fuel action; clarity ignites passion.
  - **Water + Earth** (*آب و خاک*): Emotion nourishes stability; grounding calms the heart.
- **Challenging / Tension Pairs (تنش و چالش):**
  - **Fire + Water** (*آتش و آب*): Steam/friction — emotions colliding with drive.
  - **Air + Earth** (*هوا و خاک*): Overthinking struggling to take practical shape.
  - **Fire + Earth** / **Air + Water**: Friction requiring conscious balance.

### B. Macro Spread Pattern Scanner (The "10-Second Reader's Glance")
Automatically scan the drawn cards as a group and display a short **Spread Energy Summary (*چشم‌انداز کلیِ فال*)**:
- **Suit Dominance:** Majority Cups → emotional/heart-centered reading; Swords → mental clarity/conflict; Wands → action/creativity; Pentacles → work/money/grounding.
- **Missing Element Alert:** E.g., zero Water (Cups) in a Love spread highlights a need for emotional openness.
- **Major vs. Minor Balance:** `≥ 50%` Major Arcana → big turning point / fateful lesson; mostly Minor Arcana → everyday choices within your direct control.
- **Repeating Numbers & Court Clusters:** Multiple Aces = major fresh start; multiple 2s = crossroads; multiple 5s = friction/change; multiple 10s = cycle closing; multiple Court Cards = key people influencing the situation.

### C. Reversal Philosophy Toggle
Let the player pick their preferred reading style before shuffling:
- **Upright Only** (gentle, beginner-friendly)
- **Classic Reversals (~30% chance)** (flipped `180°` visually, showing Shadow / Blocked / Internalized energy)
- **Elemental Dignity Mode** (all cards upright, using neighboring element friction instead of flips)

### D. Tactile Hobby-Game Ritual UX (Light, Fun, Zero Bloat)
1. **Set Intention / Question** *(optional text box + preset topic tags: General, Love, Career, Decision)*.
2. **Pick a Spread** *(visual mini-diagram preview of each layout)*.
3. **Interactive Shuffle & Intuitive Draw:** Visual riffle/shuffle button → fanned arc of face-down `card_back_v1.png` cards so you pick your own cards by hand (or click *Quick Draw*).
4. **3D Card Flip + Bilingual Inspector:** Click each card to flip it with smooth animation; toggle **English / فارسی / Both**; click any card to expand its full Pre-Islamic Persian symbolic bridge!
5. **Auto-Generated "Overall Energy" Panel** (Elemental Dignities + Suit/Number patterns) + **Local Reading Journal** (`localStorage` / JSON export) so you can revisit past readings anytime.

---

## 5. Recommended Hobby Game Stack (Simple & Zero Maintenance)

Since this is a personal hobby project:
- **Pure Local Static Web App (HTML + CSS + Vanilla JS)** — opens straight in your browser (or via a 1-line local server), **zero backend, zero API keys, zero subscription costs, works 100% offline forever!**
- **Single Unified Data File (`tarot-game/data/hasti_cards.json`):** Compiled once by a Python script from our 78 `deck/records/*.md` + `tarot-images.json` (+ optionally merged `Tarotoo` Love/Career/Yes-No fields!), paired with `tarot-game/data/spreads.json`.
- **Reuses Existing Compressed Thumbnails** (`guidebook/assets/*.jpg` or dedicated `tarot-game/assets/`) so all 78 cards load instantaneously.
