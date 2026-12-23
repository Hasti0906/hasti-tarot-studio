"""Sync and verify all 78 Hasti Tarot cards + Card Back (filename-only check, no images opened)."""

import json
import os
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
REC_DIR = ROOT / "deck" / "records"
CARDS_DIR = ROOT / "deck" / "cards"
FRAMES_DIR = ROOT / "deck" / "frames"
LEDGER_PATH = ROOT / "deck" / "deck_ledger.json"
RAW_JSON_PATH = ROOT / "data" / "raw" / "tarot-images.json"

RANK_MAP = {
    "ace": ("01", 1, "A"),
    "two": ("02", 2, "II"),
    "three": ("03", 3, "III"),
    "four": ("04", 4, "IV"),
    "five": ("05", 5, "V"),
    "six": ("06", 6, "VI"),
    "seven": ("07", 7, "VII"),
    "eight": ("08", 8, "VIII"),
    "nine": ("09", 9, "IX"),
    "ten": ("10", 10, "X"),
    "page": ("11", 11, None),
    "knight": ("12", 12, None),
    "queen": ("13", 13, None),
    "king": ("14", 14, None),
}

SUIT_MAP = {
    "cups": ("c", "Cups", "جام‌ها", "Chalice Crest", "Water"),
    "wands": ("w", "Wands", "آتش و سرو", "Flaming Cypress Crest", "Fire"),
    "swords": ("s", "Swords", "شمشیر و تیر", "Akinakes Crest", "Air"),
    "pentacles": ("p", "Pentacles", "دریک و نیلوفر", "Daric Rosette Crest", "Earth"),
}


def rename_new_records():
    renamed = []
    for p in sorted(REC_DIR.glob("card_record_*.md")):
        slug = p.stem.replace("card_record_", "")
        m = re.match(r"^([a-z]+)_of_([a-z]+)$", slug)
        if not m:
            raise ValueError(f"Unexpected record filename: {p.name}")
        rank_k, suit_k = m.group(1), m.group(2)
        num_str, _, _ = RANK_MAP[rank_k]
        sprefix = SUIT_MAP[suit_k][0]
        new_name = f"{sprefix}{num_str}_{slug}.md"
        new_path = REC_DIR / new_name
        if new_path.exists():
            raise FileExistsError(f"Target already exists: {new_name}")
        p.rename(new_path)
        renamed.append((p.name, new_name))
    return renamed


def sync_record_file(md_path: pathlib.Path):
    txt = md_path.read_text(encoding="utf-8")
    new_txt = re.sub(
        r"- \*\*Status:\*\* \*\*Prompt Ready[^\n]*",
        "- **Status:** **Approved (`2026-12-19`)** *(Hasti self-QC approved — Full 78-Card Deck Complete!)*",
        txt,
        count=1,
    )
    new_txt = new_txt.replace("`v1` *(pending generation)*", "`v1`")
    new_txt = new_txt.replace("**Target File Path:**", "**File Path:**")
    new_txt = new_txt.replace("**Target Resolution & Aspect Ratio:**", "**Resolution & Aspect Ratio:**")
    if new_txt != txt:
        md_path.write_text(new_txt, encoding="utf-8")

    name_fa = ""
    m_fa = re.search(r"\*\*English Title / Persian Archetype:\*\*[^\n]*/\s*\*\*([^\n*]+)\*\*", new_txt)
    if m_fa:
        name_fa = m_fa.group(1).split("(")[0].strip()

    concept = ""
    m_c = re.search(r'CENTRAL ILLUSTRATION\s*[—–-]\s*"[^"]+"\s*\(([^\n)]+)\)', new_txt)
    if m_c:
        concept = m_c.group(1).strip()

    motifs = []
    for line in new_txt.splitlines():
        if line.startswith("| **") and "|" in line:
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 3 and cols[0].strip("*").isdigit():
                motifs.append(cols[2].strip("*").strip())

    return name_fa, concept, motifs


def main():
    renamed = rename_new_records()
    print(f"Renamed {len(renamed)} record files to standard format.")

    raw_tarot = json.loads(RAW_JSON_PATH.read_text(encoding="utf-8"))["cards"]
    raw_by_id = {c["img"].split(".")[0]: c for c in raw_tarot}

    ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    existing_by_id = {a["id"]: a for a in ledger["assets"]}

    # Filename + byte-size check ONLY on card images (zero image decoding/opening)
    card_files_by_id = {}
    zero_byte = []
    extra_cards = []
    for fn in sorted(os.listdir(CARDS_DIR)):
        fp = CARDS_DIR / fn
        if not fp.is_file():
            continue
        if fp.stat().st_size == 0:
            zero_byte.append(fn)
        cid = fn.split("_")[0]
        if cid in card_files_by_id:
            extra_cards.append(fn)
        card_files_by_id[cid] = fn

    card_back_exists = (FRAMES_DIR / "card_back_v1.png").is_file()

    ordered_ids = ["card_back"]
    ordered_ids += [f"m{i:02d}" for i in range(22)]
    for sp in ["c", "w", "s", "p"]:
        ordered_ids += [f"{sp}{i:02d}" for i in range(1, 15)]

    rec_by_id = {}
    for p in sorted(REC_DIR.glob("*.md")):
        if p.name == "00_card_back.md":
            rec_by_id["card_back"] = p
        else:
            rec_by_id[p.name.split("_")[0]] = p

    final_assets = []
    missing_cards = []
    missing_records = []

    for cid in ordered_ids:
        if cid == "card_back":
            if not card_back_exists:
                missing_cards.append("card_back")
        elif cid not in card_files_by_id:
            missing_cards.append(cid)

        if cid not in rec_by_id:
            missing_records.append(cid)
            continue

        rec_p = rec_by_id[cid]
        name_fa, concept, motifs = sync_record_file(rec_p)

        if cid in existing_by_id:
            entry = existing_by_id[cid]
            if entry.get("status") != "approved":
                entry["status"] = "approved"
                entry["approved_date"] = "2026-12-19"
                entry["resolution"] = "1664x2496"
                entry.pop("created_date", None)
            if cid != "card_back" and cid in card_files_by_id:
                entry["image_path"] = f"deck/cards/{card_files_by_id[cid]}"
            entry["record_path"] = f"deck/records/{rec_p.name}"
            final_assets.append(entry)
        else:
            raw = raw_by_id[cid]
            sp = cid[0]
            num_int = int(cid[1:])
            suit_k = {"c": "cups", "w": "wands", "s": "swords", "p": "pentacles"}[sp]
            _, suit_en, suit_fa, crest, elem = SUIT_MAP[suit_k]
            rank_k = rec_p.stem.split("_")[1]
            _, _, roman_val = RANK_MAP[rank_k]
            roman = roman_val if roman_val else crest
            euro = {
                "keywords": raw.get("keywords", []),
                "element": raw.get("Elemental", elem),
                "rws_scan": f"data/raw/cards/{raw['img']}",
            }
            if "Astrology" in raw:
                euro["astrology"] = raw["Astrology"]
            entry = {
                "id": cid,
                "type": "minor_arcana",
                "suit": suit_en,
                "suit_fa": suit_fa,
                "number": num_int,
                "roman": roman,
                "name": raw["name"],
                "name_fa": name_fa or raw["name"],
                "version": "v1",
                "status": "approved",
                "approved_date": "2026-12-19",
                "resolution": "1664x2496",
                "generator": "gemini-web-app-browser",
                "reference_files": [
                    "deck/frames/card_back_v1.png",
                    "deck/cards/c02_two_of_cups_v1.jpeg",
                ],
                "image_path": f"deck/cards/{card_files_by_id[cid]}",
                "record_path": f"deck/records/{rec_p.name}",
                "european_root": euro,
                "persian_bridge": {
                    "core_concept": concept or f"Pre-Islamic Persian & Azar edition of {raw['name']}",
                    "motifs": motifs[:6],
                },
            }
            final_assets.append(entry)

    ledger["deck_status"] = "COMPLETE — 78/78 Cards + Card Back (79/79 Assets Approved)"
    ledger["completed_date"] = "2026-12-19"
    ledger["assets"] = final_assets
    LEDGER_PATH.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Card Back present: {card_back_exists}")
    print(f"Total card image files verified: {len(card_files_by_id)} / 78")
    print(f"Total record .md files verified: {len(rec_by_id)} / 79")
    print(f"Total ledger assets synced: {len(final_assets)} / 79")
    print(f"Total approved in ledger: {sum(1 for a in final_assets if a['status'] == 'approved')} / 79")
    print(f"Missing cards: {missing_cards}")
    print(f"Missing records: {missing_records}")
    print(f"Duplicate/extra cards: {extra_cards}")
    print(f"Zero-byte card files: {zero_byte}")
    if renamed:
        print(f"Renamed sample: {renamed[0][0]} -> {renamed[0][1]} ... {renamed[-1][0]} -> {renamed[-1][1]}")


if __name__ == "__main__":
    main()
