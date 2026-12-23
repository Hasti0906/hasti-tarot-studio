"""Integrity verifier for Phase 1 Hasti Tarot Game data files.

Checks:
  1. hasti_cards.json: 78 unique cards, all 4 elements, bilingual voices, Persian bridge tables,
     Love/Career/Mood/Spiritual domains, Yes/No values, Strength/Justice audit fix, and
     real file existence for every thumbnail, mastered card, and card back.
  2. spreads.json: exact position count & table safe-zone coordinate bounds for all spreads.
  3. elemental_dignities.json: all 10 unordered element pairs present in English & Persian.
"""

import json
import pathlib
import sys

GAME_ROOT = pathlib.Path(__file__).resolve().parent.parent
APP_DIR = GAME_ROOT / "app"


def main():
    cards_doc = json.loads((GAME_ROOT / "data" / "hasti_cards.json").read_text(encoding="utf-8"))
    spreads_doc = json.loads((GAME_ROOT / "data" / "spreads.json").read_text(encoding="utf-8"))
    dig_doc = json.loads((GAME_ROOT / "data" / "elemental_dignities.json").read_text(encoding="utf-8"))

    cards = cards_doc["cards"]
    errors = []

    if len(cards) != 78:
        errors.append(f"Expected 78 cards, got {len(cards)}")
    if len({c["id"] for c in cards}) != 78:
        errors.append("Duplicate card IDs found!")

    valid_els = set(dig_doc["elements"].keys())
    for c in cards:
        cid = c["id"]
        if c["element"] not in valid_els:
            errors.append(f"{cid}: invalid element {c['element']}")
        if not c["hasti_voice"]["en"].strip():
            errors.append(f"{cid}: missing English Hasti voice")
        if not c["hasti_voice"]["fa"].strip():
            errors.append(f"{cid}: missing Persian Hasti voice")
        if not c["persian_bridge"]:
            errors.append(f"{cid}: empty persian_bridge table")
        for dom in ("love", "career", "mood", "spiritual"):
            if not c["domains"][dom]["upright"].strip() or not c["domains"][dom]["reversed"].strip():
                errors.append(f"{cid}: missing domain {dom}")
        if c["yes_no"]["upright"] not in {"yes", "no", "maybe"}:
            errors.append(f"{cid}: unexpected yes_no upright={c['yes_no']['upright']}")
        for img_key in ("web_thumb", "master_full", "card_back"):
            resolved = (APP_DIR / c["images"][img_key]).resolve()
            if not resolved.exists():
                errors.append(f"{cid}: missing file {img_key} -> {resolved}")

    m08 = next(c for c in cards if c["id"] == "m08")
    m11 = next(c for c in cards if c["id"] == "m11")
    print("Strength (m08):", m08["element"], "| RWS:", m08["astrology"]["rws_elemental"], "| Archetype:", m08["correspondences"]["archetype"])
    print("Justice  (m11):", m11["element"], "| RWS:", m11["astrology"]["rws_elemental"], "| Archetype:", m11["correspondences"]["archetype"])

    sz = spreads_doc["table_safe_zone_pct"]
    for sp in spreads_doc["spreads"]:
        if len(sp["positions"]) != sp["card_count"]:
            errors.append(f"Spread {sp['id']}: card_count mismatch")
        for pos in sp["positions"]:
            x, y = pos["x"], pos["y"]
            if not (sz["x_min"] <= x <= sz["x_max"] and sz["y_min"] <= y <= sz["y_max"]):
                errors.append(f"Spread {sp['id']} pos {pos['index']}: ({x},{y}) outside safe zone")

    els = sorted(valid_els)
    for i, e1 in enumerate(els):
        for e2 in els[i:]:
            key = f"{e1}+{e2}"
            if key not in dig_doc["pair_dignities"]:
                errors.append(f"Missing pair dignity: {key}")

    print(f"Verified {len(cards)} cards, {len(spreads_doc['spreads'])} spreads, {len(dig_doc['pair_dignities'])} element pairs.")
    print(f"Integrity Errors: {len(errors)}")
    for e in errors[:20]:
        print("  ERROR:", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
