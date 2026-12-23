"""Prepare high-purity structured (Tarot Spread Language -> Warm Human Reading) JSONL
for fine-tuning Google's google/flan-t5-base Encoder-Decoder Seq2Seq translator.

Sources (100% read-only, nothing modified):
  - tarot-studio/tarot-game/data/external/dendory_tarot/tarot_readings.csv (5,769 3-card readings)
  - tarot-studio/tarot-game/data/hasti_cards.json (78 Hasti Tarot cards + elements + voices)
  - tarot-studio/tarot-game/data/elemental_dignities.json (elemental pair chemistry)
"""

import csv
import json
import pathlib
import random
import re

GAME_ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS_JSON = GAME_ROOT / "data" / "hasti_cards.json"
DIG_JSON = GAME_ROOT / "data" / "elemental_dignities.json"
DENDORY_CSV = GAME_ROOT / "data" / "external" / "dendory_tarot" / "tarot_readings.csv"
OUT_DIR = GAME_ROOT / "data" / "seq2seq"

ALIASES = {
    "fortitude": "strength",
    "judgment": "judgement",
    "last judgment": "judgement",
    "wheel": "wheel of fortune",
    "five of coins": "five of pentacles",
    "ace of coins": "ace of pentacles",
}


def clean_display_name(card):
    """Turn stem like 'c10_ten_of_cups' or 'm08_strength' into clean natural English 'Ten of Cups' / 'Strength'."""
    raw = re.sub(r"^[a-z]\d+_", "", card["stem"]).replace("_", " ").strip()
    words = raw.split()
    minor_words = {"of"}
    titled = [w if (i > 0 and w in minor_words) else w.capitalize() for i, w in enumerate(words)]
    return " ".join(titled)


def norm_card(name):
    s = name.lower().strip()
    # Strip prefixes like "X of Cups: " or "VIII: "
    if ":" in s:
        s = s.split(":")[-1].strip()
    s = re.sub(r"^the\s+", "", s)
    s = s.replace("coins", "pentacles").replace("disks", "pentacles").replace("rods", "wands").replace("staves", "wands")
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return ALIASES.get(s, s)


def clean_prose(text):
    t = text.replace("**", "").replace("*", "").replace("(Hasti Tarot)", "").strip()
    t = re.sub(r"\s+", " ", t).strip()
    return t


def format_seq2seq_input(spread_name, focus, question, card_entries, dignities):
    """Canonical structured 'Tarot Source Language' prompt shared identically between training & inference."""
    q_txt = question.strip() if question and question.strip() else "open guidance"
    parts = [
        f"translate tarot spread | spread: {spread_name} | focus: {focus} | question: {q_txt} | cards:"
    ]
    for i, ce in enumerate(card_entries, 1):
        c = ce["card"]
        disp = clean_display_name(c)
        orient = "reversed" if ce.get("is_reversed") else "upright"
        kws = (c["keywords"]["reversed"] if ce.get("is_reversed") else c["keywords"]["upright"])[:3]
        pos_lbl = ce.get("pos_label", f"Card {i}")
        parts.append(f"{i}. {pos_lbl}: {disp} ({orient}, {c['element']}; {', '.join(kws)})")

    if len(card_entries) >= 2:
        chem = []
        for i in range(len(card_entries) - 1):
            e1 = card_entries[i]["card"]["element"]
            e2 = card_entries[i + 1]["card"]["element"]
            key = "+".join(sorted([e1, e2]))
            info = dignities["pair_dignities"].get(key)
            if info:
                chem.append(f"{e1}+{e2} ({info['label_en']})")
        if chem:
            parts.append("chemistry: " + "; ".join(chem[:4]))
    return " ".join(parts)


def main():
    cards_doc = json.loads(CARDS_JSON.read_text(encoding="utf-8"))
    dignities = json.loads(DIG_JSON.read_text(encoding="utf-8"))

    by_norm = {}
    for c in cards_doc["cards"]:
        by_norm[norm_card(clean_display_name(c))] = c
        by_norm[norm_card(c["name_en"])] = c

    examples = []
    skipped = 0
    unmatched_names = set()

    three_card_lenses = [
        ("Past, Present, Future", ["Past", "Present", "Future"]),
        ("Situation, Obstacle, Advice", ["Situation", "Obstacle", "Advice"]),
        ("Mind, Body, Spirit", ["Mind", "Body", "Spirit"]),
        ("Three-Card Reading", ["First", "Second", "Third"]),
    ]

    with open(DENDORY_CSV, encoding="utf-8", newline="") as f:
        rdr = csv.DictReader(f)
        for idx, row in enumerate(rdr):
            c1_raw = (row.get("Card 1") or "").strip()
            c2_raw = (row.get(" Card 2") or row.get("Card 2") or "").strip()
            c3_raw = (row.get(" Card 3") or row.get("Card 3") or "").strip()
            reading = clean_prose(row.get(" Reading") or row.get("Reading") or "")

            c1 = by_norm.get(norm_card(c1_raw))
            c2 = by_norm.get(norm_card(c2_raw))
            c3 = by_norm.get(norm_card(c3_raw))
            for raw_n, found in [(c1_raw, c1), (c2_raw, c2), (c3_raw, c3)]:
                if not found and raw_n:
                    unmatched_names.add(raw_n)
            if not (c1 and c2 and c3) or len(reading.split()) < 30 or len(reading.split()) > 340:
                skipped += 1
                continue

            sp_name, pos_labels = three_card_lenses[idx % len(three_card_lenses)]
            entries = [
                {"card": c1, "pos_label": pos_labels[0], "is_reversed": False},
                {"card": c2, "pos_label": pos_labels[1], "is_reversed": False},
                {"card": c3, "pos_label": pos_labels[2], "is_reversed": False},
            ]
            src = format_seq2seq_input(sp_name, "general", "", entries, dignities)
            examples.append({"source": src, "target": reading, "kind": "dendory_3card"})

    # Add our 78 pure, natural-prose Hasti Tarot reading voices (both upright poetic voice
    # and fluent full-sentence reversed reflection) — strictly clean full sentences!
    hasti_examples = []
    for c in cards_doc["cards"]:
        disp = clean_display_name(c)
        voice = clean_prose(c["hasti_voice"]["en"])
        voice = re.sub(r"^(Card\s+[0IVX]+\s*[—–-]\s*[^:]+:|[^:]+:)\s*", "", voice).strip()
        if len(voice.split()) >= 20:
            src = format_seq2seq_input(
                "Card of the Day", "spiritual", "",
                [{"card": c, "pos_label": "Today's Guiding Flame", "is_reversed": False}],
                dignities,
            )
            hasti_examples.append({"source": src, "target": voice, "kind": "hasti_1card_up"})

        # Fluent reversed prose using full-sentence RWS shadow items + reflection question
        rev_items = [x.strip().rstrip(".") for x in (c["meanings"].get("reversed_list") or [])[:2] if x.strip()]
        q = (c["questions_to_ask"][0] if c["questions_to_ask"] else "What gentle step restores balance today?").strip()
        if rev_items:
            clause = " or ".join(x[0].lower() + x[1:] if len(x) > 1 else x for x in rev_items)
            rev_target = (
                f"When {disp} appears reversed on the velvet, its {c['element'].lower()} energy turns inward for honest reflection. "
                f"Watch gently for moments of {clause}. "
                f"Instead of forcing an outcome, pause and bring calm self-awareness to what feels blocked. {q}"
            )
            src_rev = format_seq2seq_input(
                "Card of the Day", "general", "",
                [{"card": c, "pos_label": "Today's Guiding Flame", "is_reversed": True}],
                dignities,
            )
            hasti_examples.append({"source": src_rev, "target": rev_target, "kind": "hasti_1card_rev"})

    rng = random.Random(42)
    rng.shuffle(examples)
    val_count = min(300, max(150, int(len(examples) * 0.05)))
    val_rows = examples[:val_count]
    train_rows = examples[val_count:] + hasti_examples * 3
    rng.shuffle(train_rows)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / "train.jsonl", "w", encoding="utf-8") as f:
        for r in train_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(OUT_DIR / "val.jsonl", "w", encoding="utf-8") as f:
        for r in val_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Prepared clean Seq2Seq dataset -> {OUT_DIR}")
    print(f"  Dendory matched: {len(examples)} / 5769 (skipped {skipped}) | Unmatched names: {sorted(unmatched_names)[:10]}")
    print(f"  Hasti native pairs: {len(hasti_examples)} (x3 in train)")
    print(f"  Final split -> train: {len(train_rows)} | val: {len(val_rows)}")
    print("\nSample 3-card pair:")
    s3 = next(r for r in train_rows if r["kind"] == "dendory_3card")
    print("  SRC:", s3["source"][:260])
    print("  TGT:", s3["target"][:260])
    print("\nSample Hasti 1-card pair:")
    s1 = next(r for r in train_rows if r["kind"] == "hasti_1card_up")
    print("  SRC:", s1["source"][:260])
    print("  TGT:", s1["target"][:260])


if __name__ == "__main__":
    main()
