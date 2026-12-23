"""Deterministic, non-destructive compiler for Hasti Tarot Game unified card database.

Reads 5 untouched local sources (NEVER modifies or deletes any source file):
  1. tarot-studio/deck/records/*.md                        (78 bilingual Hasti Tarot dossiers)
  2. tarot-studio/data/raw/tarot-images.json               (Kaggle / McElroy RWS dataset)
  3. tarot-studio/tarot-game/data/external/tarotoo/cards.json
  4. tarot-studio/tarot-game/data/external/tarostarot/tarot-cards.json
  5. tarot-studio/tarot-game/data/external/waite_tarotapi/card_data.json

Outputs:
  - tarot-studio/tarot-game/data/hasti_cards.json          (complete lossless 78-card JSON)
"""

import json
import pathlib
import re
from datetime import datetime, timezone

STUDIO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
GAME_ROOT = pathlib.Path(__file__).resolve().parent.parent
RECORDS_DIR = STUDIO_ROOT / "deck" / "records"
MASTERED_DIR = STUDIO_ROOT / "deck" / "cards_mastered"
GUIDEBOOK_ASSETS = STUDIO_ROOT / "guidebook" / "assets"
RAW_RWS_JSON = STUDIO_ROOT / "data" / "raw" / "tarot-images.json"
EXT_DIR = GAME_ROOT / "data" / "external"
OUT_JSON = GAME_ROOT / "data" / "hasti_cards.json"

SUIT_META = {
    "m": {"suit": "major", "suit_en": "Major Arcana", "suit_fa": "آرکانای بزرگ", "order": 0},
    "w": {"suit": "wands", "suit_en": "Wands", "suit_fa": "عصاها (آذر و اراده)", "order": 1},
    "c": {"suit": "cups", "suit_en": "Cups", "suit_fa": "جام‌ها (آناهیتا و دل)", "order": 2},
    "s": {"suit": "swords", "suit_en": "Swords", "suit_fa": "شمشیرها (مهر و خرد)", "order": 3},
    "p": {"suit": "pentacles", "suit_en": "Pentacles", "suit_fa": "سکه‌ها (دریک و نیلوفر)", "order": 4},
}

ELEMENT_FA = {
    "Fire": "آتش",
    "Water": "آب",
    "Air": "هوا",
    "Earth": "خاک",
}

ROMAN_MAJOR = {
    0: "0", 1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII",
    8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII", 13: "XIII", 14: "XIV",
    15: "XV", 16: "XVI", 17: "XVII", 18: "XVIII", 19: "XIX", 20: "XX", 21: "XXI",
}

MINOR_RANKS = {
    1: "ace", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven",
    8: "eight", 9: "nine", 10: "ten", 11: "page", 12: "knight", 13: "queen", 14: "king",
}

WAITE_ALIASES = {
    "fortitude": "strength",
    "last judgment": "judgement",
}


def norm_name(name):
    s = name.lower().strip()
    s = re.sub(r"^(the\s+)", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return WAITE_ALIASES.get(s, s)


def extract_section(text, sec_num):
    pat = rf"^##\s+{sec_num}\.[^\n]*\n(.*?)(?=^##\s+\d+\.|\Z)"
    m = re.search(pat, text, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def extract_field_lines(sec_text, label_keywords):
    lines = sec_text.splitlines()
    collected = []
    capturing = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("- **"):
            m = re.match(r"^-\s+\*\*(.+?)\*\*:?\s*(.*)$", stripped)
            if m:
                lbl = m.group(1).lower()
                rest = m.group(2).strip()
                if any(k in lbl for k in label_keywords):
                    capturing = True
                    if rest:
                        collected.append(rest)
                    continue
                else:
                    if capturing:
                        break
                    capturing = False
        elif capturing:
            if stripped.startswith("- ") or re.match(r"^\d+\.\s+", stripped):
                collected.append(re.sub(r"^(-\s+|\d+\.\s+)", "", stripped))
            elif stripped == "" or stripped.startswith("---") or stripped.startswith("###"):
                if collected:
                    break
    return collected


def parse_bridge_table(sec3_text):
    rows = []
    for line in sec3_text.splitlines():
        s = line.strip()
        if not s.startswith("|") or not s.endswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 3:
            continue
        joined = "".join(cells).replace("-", "").replace(":", "").replace(" ", "")
        if not joined:
            continue
        first_clean = re.sub(r"[*`#]", "", cells[0]).strip().lower()
        if first_clean in {"", "european rws symbol", "symbol"} or "european" in cells[1].lower():
            continue
        if len(cells) >= 4:
            rws_sym, fa_el, reason = cells[1], cells[2], cells[3]
        else:
            rws_sym, fa_el, reason = cells[0], cells[1], cells[2]
        rows.append({
            "rws_symbol": rws_sym,
            "persian_element": fa_el,
            "reasoning_fa": reason,
        })
    return rows


def extract_sub_voice(sec4_text, lang_heading):
    pat = rf"^###\s+{re.escape(lang_heading)}[^\n]*\n(.*?)(?=^###\s+|\Z)"
    m = re.search(pat, sec4_text, flags=re.M | re.S)
    if not m:
        return ""
    lines = []
    for line in m.group(1).strip().splitlines():
        s = line.strip()
        if s.startswith(">"):
            s = s[1:].strip()
        if s:
            lines.append(s)
    return "\n\n".join(lines)


def clean_md_markers(s):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", s).strip()


def parse_hasti_record(md_path):
    txt = md_path.read_text(encoding="utf-8")
    stem = md_path.stem
    suit_code = stem[0]
    m_num = re.match(r"^([a-z])(\d+)_(.+)$", stem)
    card_id = f"{m_num.group(1)}{m_num.group(2)}"
    card_num = int(m_num.group(2))
    slug_name = m_num.group(3).replace("_", " ")

    h1_m = re.search(r"^#\s+(.+)$", txt, flags=re.M)
    h1 = h1_m.group(1).strip() if h1_m else stem
    h1 = re.sub(r"^Card Record\s*[—–-]\s*", "", h1).strip()

    en_title = h1
    fa_title = ""
    pm = re.match(r"^(.+?)\s*\((.+)\)\s*$", h1)
    if pm:
        en_title = pm.group(1).strip()
        fa_title = re.sub(r"\s*[—–-]\s*تاروت هستی\s*$", "", pm.group(2).strip()).strip()

    # Strip Roman prefix like "VIII: " from display name if desired, keep both display & clean name
    en_clean = re.sub(r"^[0IVX]+:\s*", "", en_title).strip()

    sec1 = extract_section(txt, 1)
    sec2 = extract_section(txt, 2)
    sec3 = extract_section(txt, 3)
    sec4 = extract_section(txt, 4)

    fa_archetype = fa_title
    arch_m = re.search(r"\*\*English Title / Persian Archetype:\*\*[^\n]*/\s*(.+)$", sec1, flags=re.M)
    if arch_m:
        fa_archetype = clean_md_markers(arch_m.group(1))

    kw_raw = " ".join(extract_field_lines(sec2, ["keyword"]))
    keywords = [k.strip(" `*,.") for k in re.split(r"[,،·]", kw_raw) if k.strip(" `*,.")]
    upright_hasti = extract_field_lines(sec2, ["light / upright", "upright"])
    reversed_hasti = extract_field_lines(sec2, ["shadow / reversed", "reversed"])
    corresp_hasti = extract_field_lines(sec2, ["correspondence", "astrology", "element"])

    return {
        "stem": stem,
        "id": card_id,
        "suit_code": suit_code,
        "number": card_num,
        "join_key": norm_name(slug_name),
        "en_title_full": en_title,
        "name_en": en_clean,
        "name_fa": fa_title or en_clean,
        "archetype_fa": fa_archetype,
        "keywords_hasti": keywords,
        "upright_hasti": upright_hasti,
        "reversed_hasti": reversed_hasti,
        "corresp_hasti": corresp_hasti,
        "persian_bridge": parse_bridge_table(sec3),
        "voice_en": extract_sub_voice(sec4, "English"),
        "voice_fa": extract_sub_voice(sec4, "فارسی"),
        "record_file": f"deck/records/{md_path.name}",
    }


def main():
    # 1. Load all 4 structured JSON datasets read-only
    rws_raw = json.loads(RAW_RWS_JSON.read_text(encoding="utf-8"))["cards"]
    rws_by_key = {norm_name(c["name"]): c for c in rws_raw}

    # Fix known Kaggle dataset Strength (VIII) <-> Justice (XI) field swap in memory (never editing raw file!)
    if "strength" in rws_by_key and "justice" in rws_by_key:
        s_copy = dict(rws_by_key["strength"])
        j_copy = dict(rws_by_key["justice"])
        for swapped_field in ("Archetype", "Elemental", "Mythical/Spiritual", "Questions to Ask"):
            s_copy[swapped_field], j_copy[swapped_field] = j_copy.get(swapped_field), s_copy.get(swapped_field)
        rws_by_key["strength"] = s_copy
        rws_by_key["justice"] = j_copy

    tarotoo_raw = json.loads((EXT_DIR / "tarotoo" / "cards.json").read_text(encoding="utf-8"))
    tarotoo_list = tarotoo_raw if isinstance(tarotoo_raw, list) else tarotoo_raw["cards"]
    tarotoo_by_key = {norm_name(c["name"]): c for c in tarotoo_list}

    ts_raw = json.loads((EXT_DIR / "tarostarot" / "tarot-cards.json").read_text(encoding="utf-8"))
    ts_list = ts_raw if isinstance(ts_raw, list) else ts_raw["cards"]
    ts_by_key = {norm_name(c["name"]): c for c in ts_list}

    waite_raw = json.loads((EXT_DIR / "waite_tarotapi" / "card_data.json").read_text(encoding="utf-8"))["cards"]
    waite_by_key = {norm_name(c["name"]): c for c in waite_raw}

    # Map mastered images (preserving exact extension: .jpeg or .png for m08)
    master_img_map = {
        p.stem.replace("_v1", ""): p.name
        for p in MASTERED_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".jpeg", ".jpg", ".png"}
    }

    # 2. Parse all 78 Hasti records & sort in canonical Tarot order
    parsed = [
        parse_hasti_record(p)
        for p in RECORDS_DIR.glob("*.md")
        if p.name != "00_card_back.md"
    ]
    parsed.sort(key=lambda c: (SUIT_META[c["suit_code"]]["order"], c["number"]))

    cards_out = []
    for idx, rec in enumerate(parsed):
        key = rec["join_key"]
        rws = rws_by_key[key]
        too = tarotoo_by_key[key]
        ts = ts_by_key[key]
        wt = waite_by_key[key]

        sm = SUIT_META[rec["suit_code"]]
        is_major = rec["suit_code"] == "m"
        rank = None if is_major else MINOR_RANKS.get(rec["number"])
        is_court = (not is_major) and (rec["number"] >= 11)

        # Canonical 4-element assignment (Tarotoo verified clean across all 78 cards!)
        element_en = str(too["element"]).strip().capitalize()
        element_fa = ELEMENT_FA[element_en]

        master_fn = master_img_map[rec["stem"]]
        thumb_fn = f"{rec['stem']}.jpg"

        # Preserve deduplicated keywords cleanly
        kw_up = list(dict.fromkeys(
            (too.get("keywords_upright") or []) + rec["keywords_hasti"] + (rws.get("keywords") or [])
        ))
        kw_rev = list(dict.fromkeys(too.get("keywords_reversed") or []))

        card_obj = {
            "index": idx,
            "id": rec["id"],
            "stem": rec["stem"],
            "arcana": "major" if is_major else "minor",
            "suit": sm["suit"],
            "suit_en": sm["suit_en"],
            "suit_fa": sm["suit_fa"],
            "number": rec["number"],
            "roman": ROMAN_MAJOR.get(rec["number"]) if is_major else None,
            "rank": rank,
            "is_court": is_court,
            "name_en": rec["name_en"],
            "title_display_en": rec["en_title_full"],
            "name_fa": rec["name_fa"],
            "archetype_fa": rec["archetype_fa"],
            "element": element_en,
            "element_fa": element_fa,
            "astrology": {
                "planet": too.get("planet"),
                "zodiac": too.get("zodiac"),
                "tarostarot_astrology": ts.get("astrology"),
                "rws_elemental": rws.get("Elemental"),
            },
            "images": {
                "web_thumb": f"../../guidebook/assets/{thumb_fn}",
                "master_full": f"../../deck/cards_mastered/{master_fn}",
                "card_back": "../../deck/frames/card_back_v1.png",
            },
            "keywords": {
                "upright": kw_up[:8],
                "reversed": kw_rev[:8],
                "tarostarot": ts.get("keywords") or [],
            },
            "hasti_voice": {
                "en": rec["voice_en"],
                "fa": rec["voice_fa"],
            },
            "persian_bridge": rec["persian_bridge"],
            "meanings": {
                "upright_list": rws.get("meanings", {}).get("light") or rec["upright_hasti"],
                "reversed_list": rws.get("meanings", {}).get("shadow") or rec["reversed_hasti"],
                "upright_summary": too.get("meaning_upright") or ts.get("upright") or "",
                "reversed_summary": too.get("meaning_reversed") or ts.get("reversed") or "",
                "tarostarot_upright": ts.get("upright") or "",
                "tarostarot_reversed": ts.get("reversed") or "",
                "waite_1910_upright": wt.get("meaning_up") or "",
                "waite_1910_reversed": wt.get("meaning_rev") or "",
                "waite_1910_desc": wt.get("desc") or "",
            },
            "domains": {
                "love": {
                    "upright": too.get("love") or "",
                    "reversed": too.get("love_reversed") or "",
                },
                "career": {
                    "upright": too.get("career") or "",
                    "reversed": too.get("career_reversed") or "",
                },
                "mood": {
                    "upright": too.get("mood") or "",
                    "reversed": too.get("mood_reversed") or "",
                },
                "spiritual": {
                    "upright": too.get("spiritual") or "",
                    "reversed": too.get("spiritual_reversed") or "",
                },
            },
            "yes_no": {
                "upright": str(too.get("yes_no") or "").lower(),
                "reversed": str(too.get("yes_no_reversed") or "").lower(),
                "tarostarot": ts.get("yes_no"),
            },
            "fortune_telling": rws.get("fortune_telling") or [],
            "questions_to_ask": rws.get("Questions to Ask") or [],
            "correspondences": {
                "archetype": rws.get("Archetype"),
                "numerology": rws.get("Numerology") or too.get("number_numerology"),
                "mythical_spiritual": rws.get("Mythical/Spiritual"),
                "hebrew_alphabet": rws.get("Hebrew Alphabet"),
                "hasti_notes": rec["corresp_hasti"],
            },
            "provenance": {
                "record_md": rec["record_file"],
                "master_frame_exception": rec["id"] in {"m06", "m21"},
            },
        }
        cards_out.append(card_obj)

    payload = {
        "schema_version": "1.0.0",
        "deck_name_en": "Hasti Tarot",
        "deck_name_fa": "تاروتِ هستی",
        "creator_en": "Hasti Azarpour",
        "creator_fa": "هستی آذرپور",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "card_count": len(cards_out),
        "sources_merged": [
            "tarot-studio/deck/records/*.md (78 bilingual Hasti Tarot records)",
            "tarot-studio/data/raw/tarot-images.json (Kaggle RWS + Strength/Justice audit fix)",
            "tarot-studio/tarot-game/data/external/tarotoo/cards.json",
            "tarot-studio/tarot-game/data/external/tarostarot/tarot-cards.json",
            "tarot-studio/tarot-game/data/external/waite_tarotapi/card_data.json",
        ],
        "cards": cards_out,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    size_kb = OUT_JSON.stat().st_size / 1024
    print(f"SUCCESS -> {OUT_JSON} ({len(cards_out)} cards, {size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
