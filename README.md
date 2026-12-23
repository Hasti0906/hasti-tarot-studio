# Tarot Studio (Subproject)

Custom AI Tarot Deck + Audio-First Tarot Reading Video Pipeline inside `ai-drama-studio`.

## Reference Library (`data/`)

1. **Kaggle Rider-Waite-Smith Dataset** (`data/raw/`) — [lsind18/tarot-json](https://www.kaggle.com/datasets/lsind18/tarot-json)
   - `data/raw/tarot-images.json` — Complete metadata for all **78 cards** (`fortune_telling`, `keywords`, `meanings.light/shadow`, `Archetype`, `Numerology`, `Elemental`, `Hebrew Alphabet`, `Mythical/Spiritual`, `Questions to Ask`)
   - `data/raw/cards/` — All **78 classic scans** (`350×600`, 7:12 ratio)
2. **Hunch Tarot Reference Deck** (`data/references/hunch-tarot/`)
   - 78 high-res (`1024×1536`, 2:3 ratio) illustrated study/composition reference cards + `README.txt` *(personal reference only; non-commercial)*
3. **Court Games Tarot Reference Deck** (`data/references/court-games-tarot/court_games_tarot_full_deck.pdf`)
   - Full 78-card minimalist illustrative tarot deck (11-page PDF) — strong layout & clean iconography reference

## Project Documentation & Ledger

- `PROGRESS_LOG.md` — Chronological milestone log with reasoning behind every technical and creative decision.
- `deck/DECK_BIBLE.md` — Core identity of **Hasti Tarot (تاروت هستی)** by Hasti Azarpour, palette, and border rules.
- `deck/deck_ledger.json` — Machine-readable ledger of all approved cards, versions, prompts, paths, and dual-layer symbolic tags.
- `deck/records/` — Individual card dossiers (`00_card_back.md`, `m08_strength.md`, etc.) recording exact prompts, Layer 1 European Tarot meanings, and Layer 2 European → Pre-Islamic Persian symbolic bridge reasoning.

## Research Library (`research/`)

- `research/persian_preislamic_symbolism.md` — English edition of the pre-Islamic & non-Islamic Iranian Symbolism Bible + full 78-card Tarot mapping.
- `research/persian_preislamic_symbolism_fa.md` — نسخه کامل فارسی کتابچه نمادشناسی ایران باستان و فرهنگ غیرِاسلامی + نگاشت ۷۸ کارت تاروت.

## Folder Structure

- `data/raw/` — Downloaded Kaggle tarot dataset (JSON + 78 reference card scans)
- `data/references/` — Additional reference decks (`hunch-tarot/`, `court-games-tarot/`)
- `research/` — Cultural symbolism & deck lore bibles
- `deck/frames/` — Locked card back & shared ornate card border template
- `deck/cards/` — Custom high-detail generated tarot card artwork
- `assets/backgrounds/` — Reading table / cloth / candlelit backdrop images
- `assets/music/` & `assets/sfx/` — Ambient music & card-shuffle/flip Foley
- `readings/` — Per-video scripts, TTS audio, and rendered FFmpeg videos
- `scripts/` — Deck compositing, card-pulling, and FFmpeg video assembly scripts
