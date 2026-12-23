# Hasti Tarot Game — Visual Style, Color Palette & Mood Data Card
## کارتِ راهنمای هویت بصری، رنگ‌ها و حال‌وهوای بازی تاروت هستی

*Machine-readable design tokens:* [`visual_style_and_mood.json`](visual_style_and_mood.json)  
*Palette source:* Measured directly from your approved deck anchors (`m01_the_magician_v1.jpeg`, `m08_strength_v1.png`, and `card_back_v1.png`).

---

## 1. Core Atmosphere & Mood (حال‌وهوای کلی)
- **Visual Metaphor:** A quiet, midnight candlelit Persian reading parlor — museum-grade Sasanian illuminated manuscript cards resting on deep **midnight lapis-lazuli velvet**, framed by burnished **antique gold** and touches of **Nishapur turquoise**, warmed by soft **Azar (آذر)** candlelight.
- **Audio Mood:** **Smooth, Warm, Comforting Long-Form Music (`20–60+ min` — no short loops!)** — selectable between **Cozy Calm Jazz (`60 min`)** and **Serene Persian Ney Meditation (`22 min`)**. Automatically ducks gently to `8%` volume when the English or Persian TTS voice reads aloud!
- **Cultural Rule:** 100% authentic Pre-Islamic Iranian visual language (Persepolis merlons, 12-petal lotuses, Sasanian pearls, *Pativ* ribbons, *Boteh*, *Simurgh*, *Azar* fire) — zero Islamic calligraphy or neon cyber-fantasy clichés.

---

## 2. Official Color Palette (پالت رنگی رسمی بازی)

### Deep Lapis & Velvet Surfaces (پس‌زمینه و میز)
| Token | Hex | Role |
| :--- | :---: | :--- |
| `abyss_obsidian` | `#081020` | Outer frame edge & deep shadows |
| `midnight_lapis` | `#0D182B` | Primary reading cloth & app canvas |
| `velvet_lapis` | `#151F32` | Elevated UI panels & drawers |
| `royal_dusk_indigo` | `#1C3752` | Active card slots & hover highlights |
| `twilight_slate` | `#253F5A` | Subtle borders & secondary surfaces |

### Burnished Antique Gold (طلایی کهن و قاب‌ها)
| Token | Hex | Role |
| :--- | :---: | :--- |
| `gold_highlight` | `#F4D891` | Main titles, active icons, candle gleam |
| `antique_gold_light` | `#D6B67C` | Primary trim lines & Major Arcana badge |
| `burnished_gold` | `#B28E54` | Secondary ornament & Pentacles accent |
| `bronze_gold` | `#896D44` | Muted dividers & inactive borders |
| `aged_umber_gold` | `#635036` | Deep engraved shadow accents |

### Mineral & Sacred Fire Accents (رنگ‌های تاکیدی)
| Token | Hex | Role |
| :--- | :---: | :--- |
| `nishapur_turquoise` | `#467F81` | **Cups (آب)** accent, Upright badge, Rosetta highlights |
| `azar_flame_amber` | `#D97A2B` | Interactive hover glow, candlelight halo |
| `azar_ember_orange` | `#D94E28` | **Wands (آذر)** accent, primary call-to-action spark |
| `pomegranate_crimson` | `#6E2525` | Reversed / Shadow subtle badge & crimson silk accents |

### Parchment & Typography Contrast (متن و خوانایی)
| Token | Hex | Role |
| :--- | :---: | :--- |
| `text_on_dark_primary` | `#F4E6C3` | Warm ivory reading text on lapis panels |
| `text_on_dark_muted` | `#B8A98B` | Captions, dates, secondary labels |
| `parchment_ivory` | `#FBF8F1` | Optional light/guidebook reading drawer |
| `text_on_light_primary` | `#182032` | Deep ink text on parchment cards |

---

## 3. Typography & Bilingual Layout Rules
- **English Headings & Serif:** `Adobe Garamond Pro` (fallback `Georgia, serif`) — refined uppercase titles with wide antique letter-spacing (`0.14em`).
- **Persian (`فارسی` — `dir="rtl"`):** `IRAN Sans` (fallback `B Nazanin, Tahoma`) with generous line-height (`1.85`) and native Persian numerals (`۰–۹`).
- **Poetic Accents (Optional):** `IranNastaliq` strictly for large ceremonial headers (e.g., *تاروتِ هستی*).

---

## 4. Tablecloth & Audio Assets Directory
- **Primary Mystical Candlelit Table:** `tarot-studio/tarot-game/assets/table/tarot_table_mystical_v2.jpg` *(live animated candlelight + smoke preview: `table_preview_animated.html`)*
- **Background Music (Full-Length, Non-Looping):**
  - `tarot-studio/tarot-game/assets/audio/cozy_calm_jazz_60min.mp3` (`60.5 min`)
  - `tarot-studio/tarot-game/assets/audio/persian_ney_meditation_22min.mp3` (`22.4 min`)
  - *(Curated Archive.org catalog in `assets/audio/AUDIO_GUIDE.md`)*
