# Hasti Tarot (تاروت هستی) — Clean Session Handoff Guide

> **For the next agent (Claude Sonnet / low-medium thinking):** Everything is already researched, locked, and structured. Read ONLY this file + `deck/records/m14_temperance.md` (as your dossier format template) to stay token-efficient and consistent.

## 1. Project & Creator Identity
- **Deck Name:** **Hasti Tarot** (**تاروت هستی**)
- **Creator:** **Hasti Azarpour** (**هستی آذرپور**) — native Persian speaker (see `../GEMINI.md` for language rule: write Persian cultural/mythological explanations & reading scripts directly in natural, native فارسی).
- **Core Motif:** **آذر (Azar — Sacred Fire)** woven across **100% authentic Pre-Islamic & Indigenous Iranian symbolism** (Achaemenid, Sasanian, Jiroft, Elam, Marlik, Zoroastrian *Yazatas*, *Shahnameh*, seasonal festivals). Strictly ZERO Islamic or Christian religious clichés.
- **Locked Visual Style (`v1`):** Museum-grade Sasanian illuminated manuscript & antique gold-foil engraving — deep lapis lazuli (`#0F1F44`), burnished gold (`#E5B95C`), sacred fire crimson/amber (`#D94E28`), Nishapur turquoise (`#2EA7B0`), warm ivory highlights. Identical stepped Persepolis merlon outer border, 4 turquoise 12-petal corner rosettes, Sasanian pearl inner arch, top Roman numeral medallion, bottom ivory *Pativ* ribbon title banner.
- **Image Generation Workflow (CRITICAL):** NEVER call `image-generator` in Antigravity! Hasti generates all cards in her browser at `gemini.google.com` (`Hasti Tarot Deck` chat, yielding `1664×2496` exact `2:3` images at 0 Antigravity quota) using `deck/frames/card_back_v1.png` + `deck/cards/c02_two_of_cups_v1.jpeg` as style anchors.

## 2. Exact Current Progress (2026-12-19)
- **Approved Assets (40 total):** Card Back · all 22 Major Arcana (`m00`–`m21`) · all 14 Cups (`c01`–`c14`) · Ace of Wands (`w01`) · Ace & Two of Pentacles (`p01`, `p02`).
- **Prompts Written & Waiting for Hasti's Upload (Pentacles Batch 2):**
  - `Three of Pentacles` (`deck/records/p03_three_of_pentacles.md` → `deck/cards/p03_three_of_pentacles_v1.jpeg`, medallion `III`)
  - `Four of Pentacles` (`deck/records/p04_four_of_pentacles.md` → `deck/cards/p04_four_of_pentacles_v1.jpeg`, medallion `IV`)

## 3. Remaining Roadmap (2 Cards per Batch)
- **Pentacles (current, chosen by Hasti):** `V`–`X`, then Page, Knight, Queen, King (`p05`–`p14`). Daric coin (12-petal Persepolis rosette) is the pentacle — never a pentagram.
- **Wands (paused after `w01`):** `w02`–`w14` — Cypress Staff of Kashmar + Azar flame.
- **Swords:** 14 cards after that (Akinakes / Arash's bow / Shahbaz feather).
- **Court Cards:** top medallion shows a miniature golden suit crest instead of a numeral/letter (Cups → Chalice; Pentacles → Daric; etc.).
- *(Afterwards: audio-first FFmpeg reading video pipeline.)*

> **Standing rules (Hasti, 2026-12-19):** Hasti approves every card with her own eyes. **Do NOT read/inspect generated card images or RWS scans.** When she says "next", simply check off her previous cards as Approved (records + ledger + log) while creating the next prompts. Prompts first, token-efficient.

## 4. Exact Per-Batch Studio Protocol (Follow Every Turn!)
When Hasti says `"next"` after saving her 2 newly generated cards into `tarot-studio/deck/cards/`:
1. **Check off the previous 2 cards as Approved** (no image inspection — Hasti self-QCs): update their `deck/records/*.md` status, `deck/deck_ledger.json` (`approved`, `approved_date`, `resolution`), and `PROGRESS_LOG.md`.
2. **Research the next 2 cards:** Read their metadata from `data/raw/tarot-images.json` (do NOT open the RWS scan images); use `research/persian_preislamic_symbolism_fa.md` for myths if needed. Template for minors: `deck/records/w01_ace_of_wands.md`.
3. **Document BEFORE giving prompts:**
   - Write full dual-layer dossiers in `deck/records/mXX_<name>.md` matching the exact structure of `deck/records/w01_ace_of_wands.md`:
     1. Production Metadata & Verbatim Copy-Paste Prompt
     2. Layer 1 — Traditional European Rider-Waite-Smith Meaning
     3. Layer 2 — European → Pre-Islamic Persian Bridge (Element-by-Element table with reasoning in native فارسی!)
     4. Hasti Tarot Reading Interpretation (both natural فارسی & English)
   - Register the 2 new cards in `deck/deck_ledger.json` and append a new milestone + tracker rows to `PROGRESS_LOG.md`.
4. **Deliver the 2 complete, un-truncated copy-paste prompts** cleanly in chat with exact target filenames (`mXX_<name>_v1.jpeg`).

## 5. Quota-Saving Tips for Long Deck Runs
- Do NOT re-read already-approved dossiers or already-approved card images.
- Keep batches strictly to **2 cards per turn** so prompts stay museum-grade and never truncate.
- Remind Hasti every ~5–6 cards to re-attach `card_back_v1.png` + `c02_two_of_cups_v1.jpeg` in her Gemini browser chat to prevent border drift.
