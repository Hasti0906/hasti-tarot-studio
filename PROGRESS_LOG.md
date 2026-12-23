# Hasti Tarot (تاروت هستی) — Master Progress & Decision Log

> **Rule of the Studio:** Every milestone, creative decision, prompt, and visual symbol in **Hasti Tarot** must be documented with clear reasoning—preserving both the **traditional European Tarot root** and the **Pre-Islamic Persian symbolic bridge**.

---

## Project Identity
- **Project Folder:** `tarot-studio/` (subproject inside `ai-drama-studio`)
- **Deck Name:** **Hasti Tarot** (**تاروت هستی**)
- **Creator:** **Hasti Azarpour** (**هستی آذرپور**)
- **Signature Motif:** **آذر (Azar / Atar — Sacred Fire)** woven across authentic Pre-Islamic Iranian heritage (distinct from Islamic religious iconography).
- **Production Format:** Custom 78-card Tarot deck → audio-first Tarot reading videos (minimal cinematic motion / Ken Burns zooms / card flips in local FFmpeg, 0 video credits).

---

## Chronological Progress & Reasoning Log

### Milestone 1 — Feasibility & Tooling Strategy (2026-12-18)
- **Decision:** Pivot from credit-heavy AI drama animation to an **audio-first Tarot reading video pipeline** backed by a custom high-detail Tarot deck.
- **Reasoning:**
  - Every tarot card is a **reusable permanent asset** (unlike one-off video clips that burn Flow credits).
  - Tarot videos thrive on slow, detailed Ken Burns pans/zooms, subtle card flips, ambient soundscapes, and expressive narration (`gemini-3.8-flash-tts` / local Kokoro TTS / FFmpeg) at **0 video credits**.
  - **Quota Protection Plan:** Antigravity's built-in `image-generator` (Nano Banana) shares a ~5-hour rolling compute window (~10–12 images/window on Google AI Pro). To keep Antigravity free for Hasti's other projects, only initial style-lock tests run in Antigravity, while main card batching shifts to **Gemini Web App (`gemini.google.com`)** in Hasti's browser, with Antigravity serving as Art Director, Prompt Engineer, Consistency Auditor, Documentation Keeper, and FFmpeg Assembler.

### Milestone 2 — Subproject Setup & Reference Library (2026-12-18)
- **Completed:**
  1. Created clean subproject folder tree (`data/`, `research/`, `deck/`, `assets/`, `readings/`, `scripts/`).
  2. Downloaded & extracted Kaggle Rider-Waite-Smith dataset (`lsind18/tarot-json`) → `data/raw/tarot-images.json` (78 structured card entries) + `data/raw/cards/` (78 classic scans, `350×600`).
  3. Imported **Hunch Tarot** (78 high-res `1024×1536` reference images, personal study only) → `data/references/hunch-tarot/`.
  4. Imported **Court Games Tarot** (full 78-card illustrative PDF) → `data/references/court-games-tarot/court_games_tarot_full_deck.pdf`.
- **Reasoning:** Having structured meanings + three distinct visual tarot traditions (classic RWS, detailed modern Hunch, minimalist symbolic Court Games) gives an authoritative baseline for European tarot symbolism and composition before bridging each card into Iranian culture.
- **Data Audit Finding (Important):** While documenting Card VIII (*Strength*), we caught a known Kaggle dataset bug: `tarot-images.json` swapped the `Archetype`, `Mythical/Spiritual`, `Elemental`, and `Questions to Ask` fields between **VIII (Strength)** and **XI (Justice)** due to historical Marseille vs. Rider-Waite-Smith numbering differences. This correction is permanently logged in `deck/records/m08_strength.md` and `deck/deck_ledger.json`.

### Milestone 3 — Bilingual Pre-Islamic Iranian Symbolism Research (2026-12-18)
- **Completed:**
  - Researched across **English and Persian (فارسی)** sources covering 10,000+ years of non-Islamic Iranian heritage: Timereh petroglyphs, Susa I, Shahr-e Sukhteh, Jiroft, Elam, Marlik, Lorestan bronzes, Achaemenid (Persepolis), Parthian & Sasanian iconography, Zoroastrian/Avestan *Yazatas*, *Shahnameh*, seasonal festivals (*Nowruz, Yalda, Sadeh, Mehregan, Tirgan, Sepandarmazgan*), and rare regional folk motifs (*Shir-e Sangi, Chamcheh Khatoon, Pateh, Kilim geometry*).
  - Saved permanent English bible: `research/persian_preislamic_symbolism.md`
  - Saved permanent native Persian bible: `research/persian_preislamic_symbolism_fa.md`
  - Saved workspace language & creative memory in `../GEMINI.md`.
- **Reasoning:** Authentic Iranian symbolism predates Islam by millennia and carries extraordinarily deep visual and philosophical resonance for Tarot (e.g., *Rashnu's Scales*, *Chinvat Bridge*, *Daena*, *Mashya & Mashyana*, *Simurgh*, *Atar/Azar*). Providing cultural research natively in Persian preserves nuance lost in translation.

### Milestone 4 — Deck Naming, Visual Style Lock & First Approvals (2026-12-18)
- **Completed:**
  - Named deck **Hasti Tarot (تاروت هستی)** after creator **Hasti Azarpour (هستی آذرپور)**, making **آذر (Azar — Sacred Fire)** the deck's unifying elemental thread.
  - Documented deck rules in `deck/DECK_BIBLE.md` and `project.config.json`.
  - Generated **Card Back v1** (`deck/frames/card_back_v1.png`, `832×1248`) → **APPROVED by Hasti.**
  - Generated **VIII — Strength v1** (`deck/cards/m08_strength_v1.png`, `832×1248`) using `card_back_v1` as style reference → **Style & Visual Direction APPROVED by Hasti.**
- **Reasoning:** Generating the Card Back first established a symmetrical border & pigment architecture (stepped Achaemenid Persepolis merlons, 4 Nishapur turquoise 12-petal rosettes, Sasanian pearl arch, lapis/gold/crimson palette) that transferred seamlessly onto **VIII — Strength**, proving style consistency before scaling to the remaining 77 cards.

### Milestone 5 — Dual-Layer Card Documentation System Launched (2026-12-18)
- **Completed:**
  - Created `deck/records/` for per-card provenance dossiers and `deck/deck_ledger.json` for structured tracking.
  - Documented **Card Back** (`deck/records/00_card_back.md`) and **VIII — Strength** (`deck/records/m08_strength.md`) with exact generation prompts, Layer 1 European Tarot meanings, and Layer 2 European → Pre-Islamic Persian element-by-element bridge reasoning.
- **Reasoning:** Every visual symbol in *Hasti Tarot* must carry intentional meaning—both for deck integrity/guidebook publishing and so future Tarot reading videos can zoom in on specific card details while narrating *why* that symbol is there.

### Milestone 6 — Suit of Cups Language & Two of Cups Generated via Gemini Browser (2026-12-18)
- **Completed:**
  - Defined the Minor Arcana **Suit of Cups (جام‌ها)** visual specification in `deck/deck_ledger.json` (Marlik/Sasanian golden chalices, Anahita turquoise streams & lotuses, pomegranates, and warm Azar accents).
  - Created full dual-layer dossier `deck/records/c02_two_of_cups.md` bridging RWS `Two of Cups` (`c02.jpg`) into pre-Islamic Iran via **پیمانِ مهر (Covenant of Mehr)**, **Jiroft/Elamite intertwined serpents** (5,000-year-old Persian parallel to the Caduceus!), **Winged Solar Lion of Azar**, and **Pairidaeza** garden.
  - Hasti generated `deck/cards/c02_two_of_cups_v1.jpeg` in `gemini.google.com` using `card_back_v1.png` + `m08_strength_v1.png` as reference anchors — **0 Antigravity image quota spent!**
  - **Quality Audit Result:** **`1664 × 2496` (`2:3`, 2× sharper than Antigravity's `832 × 1248`)** — 10/10 border match, crisp `II` and `TWO OF CUPS` typography, clean hands/faces, and every bridged Persian symbol intact on the very first generation!
- **Reasoning:** This milestone officially proves the browser-first workflow is not only free of Antigravity quota cost, it actually produces **higher print-grade resolution (`1664 × 2496`)** ideal for both physical deck printing and deep Ken Burns video zooms!

### Milestone 7 — Two of Cups Approved & Major Arcana Production Begun (Batch 1: 0 & I) (2026-12-18)
- **Completed:**
  - Marked **II — Two of Cups (`c02_two_of_cups_v1.jpeg`, `1664×2496`)** officially **Approved** by Hasti!
  - Decision locked: Complete the **22 Major Arcana** first (paced cleanly at **2 ultra-detailed documented cards per batch**) before producing the first Tarot reading video.
  - Locked visual object specs for all 4 Minor Arcana suits in `deck/deck_ledger.json` so they appear accurately together on **I — The Magician**'s altar.
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for:
    - **0 — The Fool** (`deck/records/m00_the_fool.md`) — *Young Zal / Dawn Seeker on Mount Alborz with White Lotus, Simurgh Feather & White Four-Eyed Guardian Dog*.
    - **I — The Magician** (`deck/records/m01_the_magician.md`) — *Ancient Persian Magus (Maguš — literal etymological root of "Magician"!) bridging Minoo & Getig with all 4 Persian suit tools & flaming Azar ∞*.
- **Reasoning:** Pacing at 2 cards per turn prevents truncation, guarantees museum-grade prompt depth, and keeps every single card fully researched, bridged, and logged in `deck/records/` before generation.

### Milestone 8 — Batch 1 (0 & I) Approved + Batch 2 (II & III) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m00_the_fool_v1.jpeg` (`1664×2496`, 10/10 border, Young Zal, white lotus, kilim/Simurgh feathers, four-eyed white dog, Damavand) and `m01_the_magician_v1.jpeg` (`1664×2496`, 10/10 border, Persian Magus, flaming Azar `∞`, Ouroboros belt, all 4 Persian suit tools crisp on altar).
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 2**:
    - **II — The High Priestess** (`deck/records/m02_the_high_priestess.md`) — *Goddess Anahita enthroned between Obsidian & Ivory Persepolis pillars, pomegranate veil over Lake Vourukasha, lunar crown beneath 8-pointed star*.
    - **III — The Empress** (`deck/records/m03_the_empress.md`) — *Goddess Spenta Armaiti in a pomegranate-embroidered silk gown inside a lush Pairidaeza garden with 12-star crown, golden Azar lotus scepter, Venus heart-shield, wheat, and waterfall*.
- **Progress Count:** **4 cards + Card Back approved** (`3 of 22 Major Arcana` done: `0, I, VIII`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 9 — Batch 2 (II & III) Approved + Batch 3 (IV & V) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m02_the_high_priestess_v1.jpeg` (`1664×2496`, 10/10 border, Anahita, obsidian/ivory Persepolis bull columns + twin Azar torches, pomegranate veil, lunar crescent + 8-pointed star, lotus water reflection) and `m03_the_empress_v1.jpeg` (`1664×2496`, 10/10 border, Spenta Armaiti, pomegranate gown, golden Azar lotus scepter, turquoise Venus heart-shield, wheat, dove, waterfall).
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 3**:
    - **IV — The Emperor** (`deck/records/m04_the_emperor.md`) — *Just Shahanshah (Cyrus / Key Khosrow) on the 4-Ram Persepolis throne of Khvarenah, Sasanian crown & armor, twin Azar braziers, Zagros cliffs & Shahbaz falcon*.
    - **V — The Hierophant** (`deck/records/m05_the_hierophant.md`) — *Elder Zoroastrian Mobed inside a Chahar-Tagh fire temple beneath the Faravahar, three-tiered Asha staff & Barsom, glowing Atashdan, crossed gold/silver keys & tulip/lotus initiates*.
- **Progress Count:** **6 cards + Card Back approved** (`5 of 22 Major Arcana` done: `0, I, II, III, VIII`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 10 — Batch 3 (IV & V) Approved + Batch 4 (VI & VII) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m04_the_emperor_v1.jpeg` (`1664×2496`, 10/10 border, 4 Rams of Khvarenah, Sasanian crown, scale armor, winged solar ring staff, twin Azar braziers, Shahbaz) and `m05_the_hierophant_v1.jpeg` (`1664×2496`, 10/10 border, golden Faravahar, Elder Mobed, three-tiered staff & Barsom, roaring Atashdan, crossed gold/silver keys, tulip/lotus students).
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 4**:
    - **VI — The Lovers** (`deck/records/m06_the_lovers.md`) — *Mashya & Mashyana emerging from twin Rhubarb (Rivas) stalks beneath winged Mithra, flanked by a pomegranate tree with Jiroft serpent and a Persian Cypress blazing with 12 Azar flames*.
    - **VII — The Chariot** (`deck/records/m07_the_chariot.md`) — *Mithra's Solar Chariot under a starry Derafsh Kaviani canopy, steering opposing Tishtrya (White) & Apaosha (Black) stallions with an Azar flame lance and no reins*.
- **Progress Count:** **8 cards + Card Back approved** (`7 of 22 Major Arcana` done: `0, I, II, III, IV, V, VIII`; `1 of 56 Minor Arcana` done: `Two of Cups`). Once Batch 4 finishes, **0 through VIII (9 straight Major Arcana)** will be complete!

### Milestone 11 — Batch 4 (VI & VII) Approved (0–VIII Complete!) + Batch 5 (IX & X) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m06_the_lovers_v1.jpeg` (`1664×2496`, 10/10 border, winged Mithra, Mashya & Mashyana in ivory silk amidst blooming Rivas, pomegranate tree with Jiroft serpent, blazing Azar Cypress, Damavand) and `m07_the_chariot_v1.jpeg` (`1664×2496`, 10/10 border, Solar Charioteer under starry Derafsh Kaviani canopy, Azar flame lance, Winged Solar Disc, Black Apaosha & White Tishtrya stallions, glowing wheel embers, Persepolis citadel).
  - **Milestone Achieved:** Cards **0 through VIII (all 9 opening Major Arcana)** are 100% approved!
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 5**:
    - **IX — The Hermit** (`deck/records/m09_the_hermit.md`) — *Elder Sage Zal / Key Khosrow on snowy Damavand holding a pierced bronze lantern with star-shaped Azar flame, cypress staff & silent Simurgh*.
    - **X — Wheel of Fortune** (`deck/records/m10_wheel_of_fortune.md`) — *Zurvan & Garduneh-ye Mehr bearing Iran's 4 seasonal festivals, crowned by a Persepolis Shirdal, flanked by descending Jiroft serpent & ascending Ram of Khvarenah, with 4 winged Persepolis guardians in clouds*.
- **Progress Count:** **10 cards + Card Back approved** (`9 of 22 Major Arcana` done: `0–VIII`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 12 — Batch 5 (IX & X) Approved (Halfway! 11/22 Major Arcana) + Batch 6 (XI & XII) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m09_the_hermit_v1.jpeg` (`1664×2496`, 10/10 border, Elder Sage Zal, bronze lantern with star-shaped Azar flame, cypress staff with Simurgh finial, starry constellations & gliding Simurgh) and `m10_wheel_of_fortune_v1.jpeg` (`1664×2496`, 10/10 border, Garduneh-ye Mehr wheel, Azar hub, blue Shirdal with sword, Jiroft serpent, ascending Ram of Khvarenah, and all 4 winged Persepolis guardians with scrolls including bearded Lamassu bull!).
  - **Halfway Milestone:** **11 of 22 Major Arcana (`0` through `X`)** + Card Back + Two of Cups are **100% approved**!
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 6**:
    - **XI — Justice** (`deck/records/m11_justice.md`) — *Unblindfolded Yazata Rashnu holding the upright blade of Asha and perfectly balanced Golden Scales (Trazu) before a Mehregan veil and steady vertical Azar flame*.
    - **XII — The Hanged Man** (`deck/records/m12_the_hanged_man.md`) — *Serene figure suspended voluntarily from a living Persian Cypress bough, golden Khvarenah/Azar halo around his inverted head, above a mirror-like turquoise pool reflecting the night sky upside down*.
- **Progress Count:** **12 cards + Card Back approved** (`11 of 22 Major Arcana` done: `0–X`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 13 — Batch 6 (XI & XII) Approved + Batch 7 (XIII & XIV) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m11_justice_v1.jpeg` (`1664×2496`, 10/10 border, unblindfolded Rashnu, upright Asha blade, balanced Golden Scales weighing Azar flame, Mehregan veil, vertical Azar fire brazier) and `m12_the_hanged_man_v1.jpeg` (`1664×2496`, 10/10 border, serene figure suspended from living Cypress, radiant Khvarenah/Azar halo, and a stunning turquoise lotus pool reflecting his face right-side up beside the crescent moon!).
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 7**:
    - **XIII — Death** (`deck/records/m13_death.md`) — *Serene gold-masked obsidian Herald riding a pale stallion across Chinvat Bridge with the White Persepolis Lotus banner, Four-Eyed Guardian Dog, sprouting Yalda pomegranates & Mithraic sunrise between twin stone towers*.
    - **XIV — Temperance** (`deck/records/m14_temperance.md`) — *Crimson-gold winged Yazata at Lake Vourukasha weaving turquoise Anahita water and liquid golden Azar/Gaokerena elixir between two Marlik chalices*.
- **Progress Count:** **14 cards + Card Back approved** (`13 of 22 Major Arcana` done: `0–XII`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 14 — Batch 7 (XIII & XIV) Approved + Batch 8 (XV & XVI) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m13_death_v1.jpeg` (`1664×2496`, 10/10 border, gold-masked obsidian Herald on pale stallion crossing Chinvat Bridge, white-lotus banner, Four-Eyed Guardian Dog, discarded crown, sprouting pomegranates, Yalda dawn between twin stone towers) and `m14_temperance_v1.jpeg` (`1664×2496`, 10/10 border, crimson-gold winged Yazata, braided turquoise/gold stream between Marlik chalices, one foot in water & one on shore, Susan irises, Gaokerena sapling, Alborz peaks & sun crown).
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 8**:
    - **XV — The Devil** (`deck/records/m15_the_devil.md`) — *Zahhak the serpent-shouldered tyrant bound in the black cave of Damavand, with two clothed captives in loose chains, a dying Azar torch, an eclipsed false-Farr sun, and distant dawn on the peak (no horned devil, no pentagram, no nudity)*.
    - **XVI — The Tower** (`deck/records/m16_the_tower.md`) — *Azar/Verethragna lightning toppling Zahhak's citadel, false crown blasted off, golden Varagna falcon of Khvarenah escaping, two courtiers falling, and Kaveh raising the jewelled Derafsh Kaviani below*.
- **Progress Count:** **16 cards + Card Back approved** (`15 of 22 Major Arcana` done: `0–XIV`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 15 — Batch 8 (XV & XVI) Approved + Batch 9 (XVII & XVIII) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m15_the_devil_v1.jpeg` (`1664×2496`, 10/10 border, Zahhak with twin shoulder serpents shackled on basalt in the Damavand cave, eclipsed false-Farr sun, two clothed captives in loose chains, ox-headed mace, tarnished gold; no horns/pentagram/nudity) and `m16_the_tower_v1.jpeg` (`1664×2496`, 10/10 border, lightning-struck citadel, flaming false crown blasted off, golden Khvarenah falcon, two falling courtiers, Kaveh with the jewelled Derafsh Kaviani and hammer).
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 9**:
    - **XVII — The Star** (`deck/records/m17_the_star.md`) — *Eight-pointed Tishtrya (Sirius) star with seven Haptoiring stars over a clothed Water-Spirit pouring from two Marlik ewers into Lake Vourukasha, with Tishtrya's white horse drinking, an almond tree and chukar partridge*.
    - **XVIII — The Moon** (`deck/records/m18_the_moon.md`) — *Silver moon cradled by the Susa ibex's horns, twin Azar-flame towers, Four-Eyed Dog and wolf, a mirror pool reflecting Daena with a Jiroft scorpion, and a misty path to Alborz*.
- **Progress Count:** **18 cards + Card Back approved** (`17 of 22 Major Arcana` done: `0–XVI`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 16 — Batch 9 (XVII & XVIII) Approved + Batch 10 (XIX & XX) Designed (2026-12-18)
- **Completed:**
  - Visually QC-audited and officially **Approved** both `m17_the_star_v1.jpeg` (`1664×2496`, 10/10 border, eight-pointed Tishtrya star + seven small stars, clothed Water-Spirit pouring from two Marlik ewers, five rivulets, white star-maned horse, almond tree with chukar partridge, lotuses) and `m18_the_moon_v1.jpeg` (`1664×2496`, 10/10 border, silver moon in constellation-line crescent horns, twin Azar-flame towers, Four-Eyed Dog and wolf, mirror pool with Daena's reflection and golden scorpion, winding path to Alborz).
  - Created full dual-layer dossiers + copy-paste Gemini browser prompts for **Major Arcana Batch 10**:
    - **XIX — The Sun** (`deck/records/m19_the_sun.md`) — *Mithra's face-bearing golden sun at the Nowruz dawn over a clothed child on a white horse with a crimson banner, before the Persepolis Lion-and-Bull relief and Iranian spring flowers (sunflowers replaced as New-World plants)*.
    - **XX — Judgement** (`deck/records/m20_judgement.md`) — *Winged Sraosha blowing a golden Karna horn with an Azar-flame banner (no cross), the crowing Rooster of Sraosha, white-robed souls rising from rock-cut Naqsh-e Rostam-style tombs, and the river of gold of Frashokereti*.
- **Progress Count:** **20 cards + Card Back approved** (`19 of 22 Major Arcana` done: `0–XVIII`; `1 of 56 Minor Arcana` done: `Two of Cups`).

### Milestone 17 — Batch 11 (XXI — The World, Major Arcana Finale) Designed; Batch 10 QC Deferred (2026-12-18)
- **Hasti's Direction:** *Prompt creation takes priority over QC; hold off auditing past cards.* Batch 10 (`m19`, `m20`) therefore remains **Prompt Ready / QC pending** until Hasti asks for the audit.
- **Completed:**
  - Created full dual-layer dossier + copy-paste Gemini browser prompt for **Major Arcana Batch 11**:
    - **XXI — The World** (`deck/records/m21_the_world.md`) — *Clothed dancing Soul of the World holding Azar flame and Anahita water drop inside a Sasanian pearl-and-cypress/pomegranate/lotus roundel, jeweled Simurgh spreading wings above, Chahar Bagh Pairidaeza garden below, and four Persepolis guardians (winged sage, Shahbaz, bull, lion) in the corners*.
- **Progress Count:** **All 22 Major Arcana now have prompts.** Approved: `19 of 22` (`0–XVIII`) + `Two of Cups` + Card Back. Pending QC: `XIX`, `XX`. Pending generation: `XXI`.

### Milestone 18 — ALL 22 MAJOR ARCANA COMPLETE! + Minor Arcana Begun: Suit of Cups Batch 1 (`Ace` & `Three`) (2026-12-18)
- **Major Milestone Achieved:** Checked off `m19_the_sun_v1.jpeg`, `m20_judgement_v1.jpeg`, and `m21_the_world_v1.jpeg` as **Approved** (Hasti self-QC). **All 22 Major Arcana (`0`–`XXI`) + Card Back + `Two of Cups` (24 assets total) are now 100% complete!**
- **New Studio Token-Saving Rule (Hasti's Direction):** Going forward, **Hasti handles visual QC directly**—Antigravity does **not** read generated images or RWS scans, focusing 100% on dual-layer documentation, ledger updates, and ultra-detailed Gemini prompts to preserve maximum quota.
- **Completed (Suit of Cups Batch 1):**
  - **Ace of Cups (`c01`)** (`deck/records/c01_ace_of_cups.md`) — *Celestial Minoo hand cradling an overflowing Marlik chalice with 5 turquoise Anahita streams into Lake Vourukasha, blessed by Anahita's white dove bearing a 12-petal golden Azar disc*.
  - **Three of Cups (`c03`)** (`deck/records/c03_three_of_cups.md`) — *Three joyful Persian maidens in crimson, ivory, and turquoise raising 3 Marlik chalices amidst a lush Mehregan harvest of pomegranates, Shiraz grapes & wheat warmed by an Azar festival brazier*.
- **Progress Count:** **24 approved assets** (`22/22 Major Arcana` done, `1/14 Cups` done, `Card Back` done).

### Milestone 19 — Cups Batch 1 (`Ace`, `Three`) Approved + Cups Batch 2 (`Four` & `Five`) Designed (2026-12-18)
- **Completed:**
  - Marked `c01_ace_of_cups_v1.jpeg` and `c03_three_of_cups_v1.jpeg` **Approved** (Hasti self-QC).
  - Created full dual-layer dossiers + Gemini prompts for **Suit of Cups Batch 2**:
    - **IV — Four of Cups** (`deck/records/c04_four_of_cups.md`) — *Brooding beneath the Cypress over 3 Marlik chalices while a celestial Minoo hand offers a 4th Azar-sparked chalice*.
    - **V — Five of Cups** (`deck/records/c05_five_of_cups.md`) — *Indigo-cloaked Siyavash mourner gazing at 3 spilled chalices while 2 upright chalices, red Siyavashan tulips, and a stone bridge to an Azar-lit sanctuary wait behind*.
- **Progress Count:** **26 approved assets** (`22/22 Major Arcana`, `3/14 Cups` done: `Ace, II, III`, `Card Back`).

### Milestone 20 — Cups Batch 2 (`Four`, `Five`) Approved + Cups Batch 3 (`Six` & `Seven`) Designed (2026-12-18)
- **Completed:**
  - Marked `c04_four_of_cups_v1.jpeg` and `c05_five_of_cups_v1.jpeg` **Approved** (Hasti self-QC).
  - Created full dual-layer dossiers + Gemini prompts for **Suit of Cups Batch 3**:
    - **VI — Six of Cups** (`deck/records/c06_six_of_cups.md`) — *Ancestral Persian courtyard of childhood innocence & generous sharing with 6 Marlik chalices overflowing with white star-lotuses*.
    - **VII — Seven of Cups** (`deck/records/c07_seven_of_cups.md`) — *Silhouetted seeker gazing at 7 floating Marlik chalices holding 7 Persian dreams/mirages (Persepolis palace, veiled Daena, Jiroft serpent, golden face, turquoise/Darics, Azar cypress wreath, winged Azhdaha dragon)*.
- **Progress Count:** **28 approved assets** (`22/22 Major Arcana`, `5/14 Cups` done: `A–V`, `Card Back`).

### Milestone 21 — Cups Batch 3 (`Six`, `Seven`) Approved + Cups Batch 4 (`Eight` & `Nine`) Designed (2026-12-18)
- **Completed:**
  - Marked `c06_six_of_cups_v1.jpeg` and `c07_seven_of_cups_v1.jpeg` **Approved** (Hasti self-QC — halfway through Suit of Cups!).
  - Created full dual-layer dossiers + Gemini prompts for **Suit of Cups Batch 4**:
    - **VIII — Eight of Cups** (`deck/records/c08_eight_of_cups.md`) — *Crimson-cloaked pilgrim leaving 8 stacked Marlik chalices beneath a lunar eclipse to climb Alborz toward a guiding Azar star*.
    - **IX — Nine of Cups** (`deck/records/c09_nine_of_cups.md`) — *The Wish Card: joyous Persian host before an arc of 9 gleaming Marlik chalices lit by twin Azar banquet lamps under Ashi's stars*.
- **Progress Count:** **30 approved assets** (`22/22 Major Arcana`, `7/14 Cups` done: `A–VII`, `Card Back`).

### Milestone 22 — Cups Batch 4 (`Eight`, `Nine`) Approved + Cups Batch 5 (`Ten` & `Page`) Designed (2026-12-18)
- **Completed:**
  - Marked `c08_eight_of_cups_v1.jpeg` and `c09_nine_of_cups_v1.jpeg` **Approved** (Hasti self-QC).
  - Locked **Court Card Top Medallion Convention:** Miniature engraved golden suit crest in the top medallion (Golden Chalice for Cups Court Cards) to distinguish Court Cards cleanly from numbered cards.
  - Created full dual-layer dossiers + Gemini prompts for **Suit of Cups Batch 5**:
    - **X — Ten of Cups** (`deck/records/c10_ten_of_cups.md`) — *Tirgan rainbow arching 10 Marlik chalices over an embracing Persian family, dancing children & Azar-lit garden home*.
    - **Page of Cups** (`deck/records/c11_page_of_cups.md`) — *Youth in white-lotus turquoise silk greeting a glistening Nowruz Goldfish (Mahi-ye Qermez) peeking out of his Marlik chalice by curling waves*.
- **Progress Count:** **32 approved assets** (`22/22 Major Arcana`, `9/14 Cups` done: `A–IX`, `Card Back`). Only 5 Cups left (`X`, `Page`, `Knight`, `Queen`, `King`)!

### Milestone 23 — Cups Batch 5 (`Ten`, `Page`) Approved + Cups Batch 6 (`Knight` & `Queen`) Designed (2026-12-18)
- **Completed:**
  - Marked `c10_ten_of_cups_v1.jpeg` and `c11_page_of_cups_v1.jpeg` **Approved** (Hasti self-QC).
  - Created full dual-layer dossiers + Gemini prompts for **Suit of Cups Batch 6**:
    - **Knight of Cups** (`deck/records/c12_knight_of_cups.md`) — *Chivalrous Persian rider in falcon-winged Sasanian helm & goldfish surcoat atop a white stallion offering an Azar-warmed Marlik chalice*.
    - **Queen of Cups** (`deck/records/c13_queen_of_cups.md`) — *Compassionate Queen on a carved water-throne beside Lake Vourukasha contemplating the lidded, seven-ringed Jam-e Jam glowing with inner Azar light*.
- **Progress Count:** **34 approved assets** (`22/22 Major Arcana`, `11/14 Cups` done: `A–Page`, `Card Back`). Only **1 Cups card (`King of Cups`)** left after this batch before starting our next suit!

### Milestone 24 — Cups Batch 6 (`Knight`, `Queen`) Approved + Cups Finale (`King`) & Suit of Wands Launch (`Ace of Wands`)! (2026-12-18)
- **Completed:**
  - Marked `c12_knight_of_cups_v1.jpeg` and `c13_queen_of_cups_v1.jpeg` **Approved** (Hasti self-QC).
  - Created full dual-layer dossiers + Gemini prompts for:
    - **King of Cups (`c14`)** (`deck/records/c14_king_of_cups.md`) — *Suit of Cups Finale! Composed Persian King enthroned calmly amidst rolling turquoise waves holding a level Marlik chalice & Azar-ember scepter beside a leaping fish and red-sailed ship*.
    - **Ace of Wands (`w01`)** (`deck/records/w01_ace_of_wands.md`) — *Suit of Wands (آتش و سرو / Azar Sacred Fire) Launch! Celestial Minoo hand gripping the living sprouting Cypress Staff of Kashmar crowned with a pure roaring Azar Sacred Flame over a sunlit Iranian valley & hilltop citadel*.
- **Progress Count:** **36 approved assets** (`22/22 Major Arcana`, `13/14 Cups`, `Card Back`). After this pair, **100% of Cups (`14/14`)** will be complete and **Wands** officially underway!

### Milestone 25 — Cups Finale & Ace of Wands Checked Off + Suit of Pentacles Launched (`Ace` & `Two`) (2026-12-19)
- **Hasti's Direction (standing rule):** Hasti self-approves all cards visually; Antigravity never reads generated images. Previous cards are simply **checked off as Approved** whenever the next prompt batch is created. Hasti chose to **start the Suit of Pentacles** next (Wands `II`–`King` remain pending for later).
- **Completed:**
  - Checked off `c14_king_of_cups_v1.jpeg` (**Cups complete, 14/14**) and `w01_ace_of_wands_v1.jpeg` as **Approved**.
  - Locked **Suit of Pentacles convention:** the pentacle is the **golden Achaemenid Daric** engraved with a **12-petal Persepolis rosette** — never a pentagram/five-pointed star.
  - Created full dual-layer dossiers + Gemini prompts for **Pentacles Batch 1**:
    - **Ace of Pentacles (`p01`)** (`deck/records/p01_ace_of_pentacles.md`) — *Hand of Minoo offering a golden 12-petal Daric before a jasmine-lotus-pomegranate garden gate leading into a Chahar Bagh Pairidaeza and twin Alborz peaks*.
    - **Two of Pentacles (`p02`)** (`deck/records/p02_two_of_pentacles.md`) — *Silk-Road Sogdian-Sasanian merchant balancing two Darics with a turquoise-gold infinity ribbon before two striped-sail ships on the Persian Sea waves*.
- **Progress Count:** **38 approved assets** (`22/22 Major Arcana`, `14/14 Cups`, `1/14 Wands`, `Card Back`). Prompts ready: `p01`, `p02`.

### Milestone 26 — Pentacles Batch 1 (`Ace`, `Two`) Approved + Pentacles Batch 2 (`Three` & `Four`) Designed (2026-12-19)
- **Completed:**
  - Marked `p01_ace_of_pentacles_v1.jpeg` and `p02_two_of_pentacles_v1.jpeg` **Approved** (Hasti self-QC).
  - Created full dual-layer dossiers + Gemini prompts for **Pentacles Batch 2**:
    - **III — Three of Pentacles (`p03`)** (`deck/records/p03_three_of_pentacles.md`) — *Young Parsa stonemason carving a lotus-rosette relief in an Achaemenid columned hall beneath three Daric medallions, with the royal architect and treasury scribe studying the plan*.
    - **IV — Four of Pentacles (`p04`)** (`deck/records/p04_four_of_pentacles.md`) — *Guarded ganjvar treasurer on a stone block with Darics on cap, chest and under both boots before the seven-colored ramparts of Ecbatana (Hagmatana)*.
- **Progress Count:** **40 approved assets** (`22/22 Major Arcana`, `14/14 Cups`, `1/14 Wands`, `2/14 Pentacles`, `Card Back`). Prompts ready: `p03`, `p04`.

### Milestone 27 — FULL 78-CARD HASTI TAROT DECK COMPLETE! (79/79 Assets Approved) (2026-12-19)
- **Historic Milestone:** Hasti completed generating all remaining Minor Arcana cards (**Wands `II`–`King`**, **Swords `Ace`–`King`**, and **Pentacles `III`–`King`**) via her two-chat Gemini Gem + Image Artist pipeline!
- **Automated Sync & Audit (`scripts/sync_deck_ledger.py` — filename-only check, 0 images opened):**
  - Renamed all **37** new `card_record_*.md` files in `deck/records/` into canonical `<prefix><num>_<slug>.md` format (`w02`–`w14`, `s01`–`s14`, `p05`–`p14`).
  - Verified **78 / 78 card image files** in `deck/cards/` + **`card_back_v1.png`** in `deck/frames/`: **0 missing, 0 duplicates, 0 zero-byte files, 0 filename typos.**
  - Verified **79 / 79 Markdown dossiers** in `deck/records/` (`00_card_back.md` + all 78 cards) and flipped all pending statuses to **Approved (`2026-12-19`)**.
  - Synced and sorted all **79 / 79 approved assets** canonically into `deck/deck_ledger.json` (`card_back`, `m00`–`m21`, `c01`–`c14`, `w01`–`w14`, `s01`–`s14`, `p01`–`p14`).
- **Next Phase:** Ready to build the **0-credit FFmpeg audio-first Tarot Reading Video Pipeline** (reading table backdrop, card-flip/Ken Burns reveals, narration via `gemini-3.8-flash-tts` / Kokoro / voice, ambient music & Foley, or a printable Hasti Tarot guidebook!).

### Card Asset Revision — Nine of Pentacles (`p09`) Updated (2026-12-21)
- **Update Note:** `remove the extra hand`
- **Changes Applied (100% Reversible):**
  - Archived previous raw, mastered, and thumbnail versions under `_archive/` (`*_before_hand_fix.*`).
  - Installed Hasti's edited artwork into `deck/cards/p09_nine_of_pentacles_v1.jpeg`, re-applied the canonical `#FF2020` Master Frame mask (`hasti_master_mask_v1.png`, ECC `0.9296`, `dx=-0.6`, `dy=+0.6`, sharpness `893 → 2694`) into `deck/cards_mastered/p09_nine_of_pentacles_v1.jpeg`, regenerated the `540×810` app/guidebook thumbnail `guidebook/assets/p09_nine_of_pentacles.jpg`, and refreshed `guidebook/hasti_tarot_guidebook_v1.pdf`.

---

## Deck Completion Tracker — 100% COMPLETE

| Section | Count | Status | Image Files | Dossiers |
| :--- | :--- | :--- | :--- | :--- |
| **Card Back** (*Azar & Sasanian Roundel*) | **1 / 1** | **Approved** | `deck/frames/card_back_v1.png` | `deck/records/00_card_back.md` |
| **Major Arcana (`0`–`XXI`)** | **22 / 22** | **100% Approved** | `deck/cards/m00`–`m21` | `deck/records/m00`–`m21` |
| **Suit of Cups (`جام‌ها`, `A`–`King`)** | **14 / 14** | **100% Approved** | `deck/cards/c01`–`c14` | `deck/records/c01`–`c14` |
| **Suit of Wands (`آتش و سرو`, `A`–`King`)** | **14 / 14** | **100% Approved** | `deck/cards/w01`–`w14` | `deck/records/w01`–`w14` |
| **Suit of Swords (`شمشیر و تیر`, `A`–`King`)** | **14 / 14** | **100% Approved** | `deck/cards/s01`–`s14` | `deck/records/s01`–`s14` |
| **Suit of Pentacles (`دریک و نیلوفر`, `A`–`King`)** | **14 / 14** | **100% Approved** | `deck/cards/p01`–`p14` | `deck/records/p01`–`p14` |
| **TOTAL HASTI TAROT DECK** | **79 / 79** | **100% COMPLETE** | **78 faces + 1 back** | **79 dossiers + JSON ledger** |
