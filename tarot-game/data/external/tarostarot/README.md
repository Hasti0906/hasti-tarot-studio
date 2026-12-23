---
license: cc-by-4.0
language:
- en
pretty_name: Tarot card data (78 cards)
size_categories:
- n<1K
tags:
- tarot
- tarot-cards
- rider-waite-smith
- divination
- symbolism
configs:
- config_name: default
  data_files: tarot-cards.csv
---

# Tarot card data: all 78 cards

Structured data for the 78 tarot cards: names, numbers, suits, ranks, eight keywords each, upright and reversed meanings, yes or no answers, elements and astrology, plus an image of each card from the 1909 Rider-Waite-Smith deck (public domain). JSON and CSV, CC BY 4.0. From [Taro's Tarot](https://tarostarot.com/tarot-card-data).

- Always-current copies, field notes and an embeddable daily card: https://tarostarot.com/tarot-card-data
- Source repository: https://github.com/TaroSchenker/tarot-card-data
- Version: 1.0.2 (2026-11-20), the same data as tag [v1.0.2](https://github.com/TaroSchenker/tarot-card-data/releases/tag/v1.0.2) and the PyPI package `tarot-card-data` 1.0.2 (the npm package is still on 1.0.0)
- DOI (Zenodo, always the latest version): https://doi.org/10.5281/zenodo.24281832 (version 1.0.2: https://doi.org/10.5281/zenodo.24629864)
- Card images (78 WebP, 300 x 527 px, public domain): https://cdn.tarostarot.com/downloads/tarot-card-images-1909-v1.zip

## Files

| File | What it is |
| --- | --- |
| `tarot-cards.csv` | One row per card (keywords separated by `; `). The dataset viewer reads this file. |
| `tarot-cards.json` | The same data as `{ ..., "cards": [ ... ] }`, with licence details at the top. |

## Fields

| Field | Example | Notes |
| --- | --- | --- |
| `id` | `the-fool` | URL slug, unique |
| `name` | `The Fool` | |
| `number` | `0` | Major Arcana 0-21; minor cards 1-14 (ace 1, page 11, knight 12, queen 13, king 14) |
| `arcana` | `major` | `major` or `minor` |
| `suit` | empty | `wands`, `cups`, `swords`, `pentacles`; empty for the Major Arcana |
| `rank` | empty | `ace` ... `ten`, `page`, `knight`, `queen`, `king`; empty for the Major Arcana |
| `element` | `air` | `fire`, `water`, `air`, `earth` |
| `keywords` | `new beginnings; innocence; ...` | 8 per card |
| `upright` / `reversed` | one sentence each | The meaning in one line |
| `yes_no_upright` / `yes_no_reversed` | `yes` / `no` | `yes`, `no` or `maybe` |
| `yes_no_summary` | one line | Why, in under 100 characters |
| `planet`, `sign`, `decan`, `dates` | `Uranus`, `Aquarius` | Major Arcana and numbered minor cards (2-10) |
| `elemental_dignity` | `Air of Earth` | Court cards only |
| `image` | URL | The card image on cdn.tarostarot.com |
| `url` | URL | The card's full meaning page on tarostarot.com |

## Load it

```python
from datasets import load_dataset
cards = load_dataset("tarostarot/tarot-card-data", split="train")
print(cards[0]["name"], cards[0]["upright"])
```

## Licence

Card data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit it with a link:
Tarot card data by [Taro's Tarot](https://tarostarot.com/tarot-card-data) (CC BY 4.0)

Card images: public domain (Pamela Colman Smith's art for the 1909 Rider-Waite-Smith deck; scans by Holly Voley via Wikimedia Commons). Rider-Waite is a trademark of U.S. Games Systems, Inc.; the name is used only to say which deck the scans come from.
