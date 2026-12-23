# External Tarot Datasets Catalog (`tarot-game/data/external/`)

*Downloaded:* `2026-12-19` via `tarot-studio/tarot-game/scripts/fetch_external_datasets.py`  
*Purpose:* Local offline data library for the **Hasti Tarot Game** (card meanings across Love/Career/Spiritual/Mood/Yes-No + multi-card human-like reading examples for future local model building).

| # | Folder | Upstream Source | Rows | Files Saved | Key Fields / Value Added |
| :-: | :--- | :--- | :---: | :--- | :--- |
| **1** | `tarotoo/` | Hugging Face `Tarotoo/tarotoo-tarot-card-meanings` | **78** | `cards.json` (112 KB), `cards.jsonl`, `cards.csv`, `README.md` | `yes_no`, `yes_no_reversed`, `love`, `love_reversed`, `career`, `career_reversed`, `mood`, `mood_reversed`, `spiritual`, `spiritual_reversed`, `element`, `planet`, `zodiac`, `number_numerology` |
| **2** | `tarostarot/` | Hugging Face `tarostarot/tarot-card-data` | **78** | `tarot-cards.json` (84 KB), `tarot-cards.csv`, `README.md` | `keywords`, `upright`, `reversed`, `yes_no` (with rationale), `element`, `astrology` |
| **3** | `dendory_tarot/` | Hugging Face `Dendory/tarot` | **5,769** | `tarot_readings.csv` (3.02 MB), `README.md` | Complete 3-card narrative readings (`Card 1`, `Card 2`, `Card 3`, `Reading`) — ready for studying narrative flow or fine-tuning a local reader LLM later |
| **4** | `waite_tarotapi/` | GitHub `ekelen/tarot-api` (`card_data.json`) | **78** | `card_data.json` (80 KB) | Classic 1910 A.E. Waite *Pictorial Key to the Tarot* (`meaning_up`, `meaning_rev`, `desc`) |

## Note on Persian (`فارسی`) Tarot Datasets
Live search across GitHub, Hugging Face, and Kaggle confirmed that **no structured open-source Persian (`فارسی`) tarot reading dataset currently exists**. Our own `78` bilingual Hasti Tarot records in `tarot-studio/deck/records/` are already one of the richest structured Persian + Pre-Islamic Iranian tarot datasets anywhere — and can later be combined with `Dendory/tarot` + `Tarotoo` to build our own custom local bilingual Tarot storyteller dataset!
