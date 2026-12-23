"""End-to-end live RTX 4060 test for Hasti Tarot local offline storyteller."""

import json
import pathlib
import sys

GAME_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GAME_ROOT))
import storyteller


def main():
    print("Status before start:", storyteller.get_llm_status())
    cards_doc = json.loads((GAME_ROOT / "data" / "hasti_cards.json").read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in cards_doc["cards"]}

    payload = {
        "spread_name": "The Three Sacred Fires (Hasti Signature)",
        "question": "What energy should I trust as I build my creative projects this month?",
        "domain": "spiritual",
        "cards": [
            {
                "pos_index": 1,
                "pos_label": "Adur Farnbag — Wisdom & Calling",
                "pos_prompt": "Inner truth and higher alignment",
                "card_name": by_id["m08"]["name_en"],
                "is_reversed": False,
                "element": by_id["m08"]["element"],
                "suit": by_id["m08"]["suit_en"],
                "keywords": by_id["m08"]["keywords"]["upright"][:4],
                "domain_text": by_id["m08"]["domains"]["spiritual"]["upright"],
                "hasti_voice_en": by_id["m08"]["hasti_voice"]["en"],
            },
            {
                "pos_index": 2,
                "pos_label": "Adur Gushnasp — Courage & Will",
                "pos_prompt": "Bold action and creative drive",
                "card_name": by_id["c02"]["name_en"],
                "is_reversed": False,
                "element": by_id["c02"]["element"],
                "suit": by_id["c02"]["suit_en"],
                "keywords": by_id["c02"]["keywords"]["upright"][:4],
                "domain_text": by_id["c02"]["domains"]["spiritual"]["upright"],
                "hasti_voice_en": by_id["c02"]["hasti_voice"]["en"],
            },
            {
                "pos_index": 3,
                "pos_label": "Adur Burzen-Mihr — Heart & Harvest",
                "pos_prompt": "Lasting earthly blessing",
                "card_name": by_id["p14"]["name_en"],
                "is_reversed": False,
                "element": by_id["p14"]["element"],
                "suit": by_id["p14"]["suit_en"],
                "keywords": by_id["p14"]["keywords"]["upright"][:4],
                "domain_text": by_id["p14"]["domains"]["spiritual"]["upright"],
                "hasti_voice_en": by_id["p14"]["hasti_voice"]["en"],
            },
        ],
        "pairs": [
            {
                "cardA": "Strength",
                "elA": "Fire",
                "cardB": "Two of Cups",
                "elB": "Water",
                "label": "Steam & Alchemical Tension",
                "summary": "Passion meets tender vulnerability.",
            },
            {
                "cardA": "Two of Cups",
                "elA": "Water",
                "cardB": "King of Pentacles",
                "elB": "Earth",
                "label": "Water Nourishing the Garden",
                "summary": "Heartfelt care supports lasting stability.",
            },
        ],
        "macro_notes": [],
    }

    try:
        res = storyteller.generate_human_reading(payload)
        elapsed = res["elapsed_sec"]
        tokens = res["tokens"]
        print(f"\n=== LIVE RTX 4060 GENERATION OK ({elapsed}s, {tokens} tokens) ===\n")
        print(res["narrative"])
    finally:
        storyteller.stop_llama_server()
        print("\n[Stopped llama-server cleanly]")


if __name__ == "__main__":
    main()
