"""Step 4.1 — Audit Rare Ancient Iranian / Pre-Islamic Terms Across All 78 Cards & 11 Spreads.

Scans data/hasti_cards.json, data/spreads.json, data/elemental_dignities.json, and
data/persian_tarot_glossary.json, extracts frequency of ancient Iranian / Avestan /
Middle-Persian / Shahnameh terms and high-risk Tarot homographs, and writes
data/persian_ancient_pronunciation.json (diacritized Persian + exact Unicode IPA + notes).
"""

from __future__ import annotations

import json
import pathlib
import re
from collections import Counter

GAME_DIR = pathlib.Path(__file__).resolve().parent.parent
CARDS_PATH = GAME_DIR / "data" / "hasti_cards.json"
SPREADS_PATH = GAME_DIR / "data" / "spreads.json"
DIG_PATH = GAME_DIR / "data" / "elemental_dignities.json"
OUT_PATH = GAME_DIR / "data" / "persian_ancient_pronunciation.json"

# Curated Pre-Islamic Iranian, Avestan, Middle-Persian, Shahnameh & Tarot Homograph Lexicon
# Exact modern Iranian Persian (Tehrani literary) IPA + diacritized spelling for both G2P & humans.
ENTRIES = [
    # --- Three Sacred Fires & Zoroastrian/Avestan Core ---
    {"word": "فرنبغ", "diacritized": "فَرنبَغ", "ipa": "fæɾænbæɣ", "category": "sacred_fire", "note_fa": "آتشکده‌ی موبدان و خرد (آذرِ فَرنبَغ)"},
    {"word": "فَرَنبَغ", "diacritized": "فَرنبَغ", "ipa": "fæɾænbæɣ", "category": "sacred_fire", "note_fa": "شکل اعراب‌گذاری‌شده‌ی فرنبغ"},
    {"word": "گشنسب", "diacritized": "گُشنَسپ", "ipa": "ɡoʃnæsp", "category": "sacred_fire", "note_fa": "آتشکده‌ی دلیران و شجاعت (آذرِ گُشنَسپ)"},
    {"word": "گشنَسپ", "diacritized": "گُشنَسپ", "ipa": "ɡoʃnæsp", "category": "sacred_fire", "note_fa": "شکل اعراب‌گذاری‌شده‌ی گشنسب"},
    {"word": "گُشَنسپ", "diacritized": "گُشنَسپ", "ipa": "ɡoʃnæsp", "category": "sacred_fire", "note_fa": "آذرِ گُشنَسپ"},
    {"word": "برزین‌مهر", "diacritized": "بُرزین‌مِهر", "ipa": "boɾzinmehɾ", "category": "sacred_fire", "note_fa": "آتشکده‌ی کشاورزان و پیشه‌وران (آذرِ بُرزین‌مِهر)"},
    {"word": "بُرزین‌مهر", "diacritized": "بُرزین‌مِهر", "ipa": "boɾzinmehɾ", "category": "sacred_fire", "note_fa": "آذرِ بُرزین‌مِهر"},
    {"word": "آذر", "diacritized": "آذَر", "ipa": "ʔɒːzæɾ", "category": "sacred_fire", "note_fa": "آتشِ مقدس و ایزدِ آتش"},
    {"word": "آتشدان", "diacritized": "آتَشدان", "ipa": "ʔɒːtæʃdɒːn", "category": "sacred_fire", "note_fa": "مجمر و جایگاهِ آتشِ سپنتا"},
    {"word": "سپنتا", "diacritized": "سِپَنتا", "ipa": "sepæntɒː", "category": "avestan", "note_fa": "پاک، بالنده و اهورایی"},
    {"word": "سپندارمذ", "diacritized": "سِپَندارمَذ", "ipa": "sepændɒːɾmæz", "category": "avestan", "note_fa": "امشاسپندِ زمین، عشق و فروتنی"},
    {"word": "اشا", "diacritized": "اَشا", "ipa": "ʔæʃɒː", "category": "avestan", "note_fa": "راستی و نظمِ کیهانی"},
    {"word": "اشه", "diacritized": "اَشَه", "ipa": "ʔæʃæ", "category": "avestan", "note_fa": "راستی و هنجارِ هستی"},
    {"word": "فروهر", "diacritized": "فَرَوَهَر", "ipa": "fæɾævæhæɾ", "category": "avestan", "note_fa": "گوهرِ راهنما و نیرویِ نگهبان"},
    {"word": "فرّه", "diacritized": "فَرّه", "ipa": "fæɾɾe", "category": "avestan", "note_fa": "شکوه و نورِ ایزدی"},
    {"word": "فرّ", "diacritized": "فَرّ", "ipa": "fæɾ", "category": "avestan", "note_fa": "فَرّ ایزدی"},
    {"word": "اهورامزدا", "diacritized": "اَهورامَزدا", "ipa": "ʔæhuːɾɒːmæzdɒː", "category": "avestan", "note_fa": "خداوندِ جان و خرد"},
    {"word": "آناهیتا", "diacritized": "آناهیتا", "ipa": "ʔɒːnɒːhitɒː", "category": "avestan", "note_fa": "ایزدبانویِ آب‌ها، پاکی و باروری"},
    {"word": "میترا", "diacritized": "میترا", "ipa": "mitɾɒː", "category": "avestan", "note_fa": "ایزدِ پیمان، روشنایی و خورشید"},
    {"word": "زروان", "diacritized": "زُروان", "ipa": "zoɾvɒːn", "category": "avestan", "note_fa": "زمانِ بی‌کران و چرخه‌ی روزگار"},
    {"word": "تیشتر", "diacritized": "تیشتَر", "ipa": "tiʃtæɾ", "category": "avestan", "note_fa": "ایزدِ باران و ستاره‌ی شباهنگ"},
    {"word": "چینود", "diacritized": "چینوَد", "ipa": "tʃinvæd", "category": "avestan", "note_fa": "پلِ چینوَد (گذار و داوری)"},
    {"word": "دئنا", "diacritized": "دَئِنا", "ipa": "dæʔenɒː", "category": "avestan", "note_fa": "بینش و وجدانِ درونی"},
    {"word": "فرشکرد", "diacritized": "فَرَشکَرد", "ipa": "fæɾæʃkæɾd", "category": "avestan", "note_fa": "نوسازی و کمالِ جهان"},
    {"word": "رشن", "diacritized": "رَشن", "ipa": "ɾæʃn", "category": "avestan", "note_fa": "ایزدِ دادگری و ترازویِ راستی"},
    {"word": "سروش", "diacritized": "سُروش", "ipa": "soɾuːʃ", "category": "avestan", "note_fa": "ایزدِ شنوایی، الهام و نگهبانی"},
    {"word": "بهرام", "diacritized": "بَهرام", "ipa": "bæhɾɒːm", "category": "avestan", "note_fa": "ایزدِ پیروزی و سیاره‌ی مریخ"},
    {"word": "اردویسور", "diacritized": "اَردویسور", "ipa": "ʔæɾdvisuːɾ", "category": "avestan", "note_fa": "لقبِ آناهیتا (نیرومند و بی‌آلایش)"},
    {"word": "امرداد", "diacritized": "اَمُرداد", "ipa": "ʔæmoɾdɒːd", "category": "avestan", "note_fa": "جاودانگی و روییدنی‌ها"},
    {"word": "خرداد", "diacritized": "خُرداد", "ipa": "xoɾdɒːd", "category": "avestan", "note_fa": "رسایی و کمال"},
    {"word": "اردیبهشت", "diacritized": "اُردیبِهِشت", "ipa": "ʔoɾdibeheʃt", "category": "avestan", "note_fa": "بهترین راستی"},
    {"word": "بهمن", "diacritized": "بَهمَن", "ipa": "bæhmæn", "category": "avestan", "note_fa": "نیک‌اندیشی"},
    {"word": "مغ", "diacritized": "مُغ", "ipa": "moɣ", "category": "homograph", "note_fa": "خردمند و نگهبانِ آذر (مُغِ آذر)"},
    {"word": "موبد", "diacritized": "موبَد", "ipa": "muːbæd", "category": "avestan", "note_fa": "پیرِ خردمند و راهنمای آیینی"},

    # --- Shahnameh, Mythic & Archaeological Heritage ---
    {"word": "سیمرغ", "diacritized": "سیمُرغ", "ipa": "simoɾɣ", "category": "shahnameh", "note_fa": "پرنده‌ی افسانه‌ای خرد و التیام"},
    {"word": "شاهنامه", "diacritized": "شاهنامه", "ipa": "ʃɒːhnɒːme", "category": "shahnameh", "note_fa": "حماسه‌ی ملی ایران"},
    {"word": "زال", "diacritized": "زال", "ipa": "zɒːl", "category": "shahnameh", "note_fa": "جوانِ سپیدمو پرورده‌ی سیمرغ"},
    {"word": "رودابه", "diacritized": "رودابه", "ipa": "ɾuːdɒːbe", "category": "shahnameh", "note_fa": "شاهدختِ کابل و مادرِ رستم"},
    {"word": "رستم", "diacritized": "رُستَم", "ipa": "ɾostæm", "category": "shahnameh", "note_fa": "پهلوانِ نامدارِ سیستان"},
    {"word": "سهراب", "diacritized": "سُهراب", "ipa": "sohɾɒːb", "category": "shahnameh", "note_fa": "پسرِ رستم"},
    {"word": "سیاوش", "diacritized": "سیاوَش", "ipa": "sijɒːvæʃ", "category": "shahnameh", "note_fa": "نمادِ پاکی و گذر از آتش"},
    {"word": "جمشید", "diacritized": "جَمشید", "ipa": "dʒæmʃid", "category": "shahnameh", "note_fa": "پادشاهِ هنرآفرین و بنیان‌گذار نوروز"},
    {"word": "کیخسرو", "diacritized": "کِی‌خُسرُو", "ipa": "keɪxosɾoʊ", "category": "shahnameh", "note_fa": "پادشاهِ دادگر و صاحبِ جامِ جهان‌نما"},
    {"word": "فریدون", "diacritized": "فِریدون", "ipa": "feɾeɪduːn", "category": "shahnameh", "note_fa": "پادشاهِ دادگر و پیروز بر ضحاک"},
    {"word": "کاوه", "diacritized": "کاوه", "ipa": "kɒːve", "category": "shahnameh", "note_fa": "کاوه‌ی آهنگر و درفشِ کاویانی"},
    {"word": "آرش", "diacritized": "آرَش", "ipa": "ʔɒːɾæʃ", "category": "shahnameh", "note_fa": "آرشِ کمانگیر"},
    {"word": "تهمینه", "diacritized": "تَهمینه", "ipa": "tæhmine", "category": "shahnameh", "note_fa": "بانویِ سمنگان"},
    {"word": "گردآفرید", "diacritized": "گُردآفَرید", "ipa": "ɡoɾdʔɒːfæɾid", "category": "shahnameh", "note_fa": "شیرزنِ جنگاورِ شاهنامه"},
    {"word": "درفش", "diacritized": "دِرَفش", "ipa": "deɾæfʃ", "category": "archaeology", "note_fa": "پرچم و نشانِ کاویانی"},
    {"word": "پتیو", "diacritized": "پَتیو", "ipa": "pætjuː", "category": "archaeology", "note_fa": "نوار و روبانِ زینتیِ ساسانی"},
    {"word": "دریک", "diacritized": "دَریک", "ipa": "dæɾik", "category": "archaeology", "note_fa": "سکه‌ی زرینِ هخامنشی"},
    {"word": "آکیناکس", "diacritized": "آکیناکِس", "ipa": "ʔɒːkinɒːkes", "category": "archaeology", "note_fa": "خنجر و شمشیرِ کوتاهِ هخامنشی"},
    {"word": "بته‌جقه", "diacritized": "بُته‌جِقه", "ipa": "botedʒeɣe", "category": "archaeology", "note_fa": "نقشِ سروِ خمیده و شعله‌ی آذر"},
    {"word": "پردیس", "diacritized": "پَردیس", "ipa": "pæɾdis", "category": "archaeology", "note_fa": "باغِ چهارگوشِ ایرانی (ریشه‌ی Paradise)"},
    {"word": "تخت جمشید", "diacritized": "تَختِ جَمشید", "ipa": "tæxte dʒæmʃid", "category": "archaeology", "note_fa": "پارسه، پایتختِ آیینیِ هخامنشی"},
    {"word": "هگمتانه", "diacritized": "هِگمَتانه", "ipa": "heɡmætɒːne", "category": "archaeology", "note_fa": "پایتختِ کهنِ مادها"},
    {"word": "دماوند", "diacritized": "دَماوَند", "ipa": "dæmɒːvænd", "category": "archaeology", "note_fa": "قله‌ی اسطوره‌ای البرز"},
    {"word": "البرز", "diacritized": "اَلبُرز", "ipa": "ʔælboɾz", "category": "archaeology", "note_fa": "رشته‌کوهِ اسطوره‌ای ایران"},
    {"word": "پاسارگاد", "diacritized": "پاسارگاد", "ipa": "pɒːsɒːɾɡɒːd", "category": "archaeology", "note_fa": "آرامگاهِ کوروش و نخستین باغِ پردیس"},
    {"word": "هخامنشی", "diacritized": "هَخامَنِشی", "ipa": "hæxɒːmæneʃi", "category": "archaeology", "note_fa": "دورانِ هخامنشیان"},
    {"word": "ساسانی", "diacritized": "ساسانی", "ipa": "sɒːsɒːni", "category": "archaeology", "note_fa": "دورانِ ساسانیان"},
    {"word": "اشکانی", "diacritized": "اَشکانی", "ipa": "ʔæʃkɒːni", "category": "archaeology", "note_fa": "دورانِ اشکانیان"},
    {"word": "نوروز", "diacritized": "نُوروز", "ipa": "noʊɾuːz", "category": "archaeology", "note_fa": "جشنِ آغازِ بهار و نوزایی"},
    {"word": "یلدا", "diacritized": "یَلدا", "ipa": "jældɒː", "category": "archaeology", "note_fa": "شبِ چله و زایشِ مهر"},
    {"word": "مشی و مشیانه", "diacritized": "مَشی و مَشیانه", "ipa": "mæʃi væ mæʃjɒːne", "category": "avestan", "note_fa": "نخستین زوجِ انسانی در اسطوره‌ی ایران"},
    {"word": "گوکرن", "diacritized": "گوکَرن", "ipa": "ɡuːkæɾn", "category": "avestan", "note_fa": "درختِ درمان‌بخشِ اسطوره‌ای"},
    {"word": "فراخ‌کرت", "diacritized": "فَراخ‌کَرت", "ipa": "fæɾɒːxkæɾt", "category": "avestan", "note_fa": "دریایِ کیهانی در اوستا"},

    # --- High-Risk Tarot Homographs (هم‌نویسه‌های پرتکرار در تاروت هستی) ---
    {"word": "مهر", "diacritized": "مِهر", "ipa": "mehɾ", "category": "homograph", "note_fa": "در تاروت هستی به‌معنای عشق، خورشید و ایزد مِهر (نه مُهرِ اداری)"},
    {"word": "سرو", "diacritized": "سَرو", "ipa": "sæɾv", "category": "homograph", "note_fa": "درختِ سَرو (استواری و آزادگی، نه سِرو کردن)"},
    {"word": "دَه", "diacritized": "دَه", "ipa": "dæh", "category": "homograph", "note_fa": "عددِ ۱۰ (دَهِ جام، دَهِ سکه؛ نه دِه به معنای روستا)"},
    {"word": "دَهِ", "diacritized": "دَهِ", "ipa": "dæhe", "category": "homograph", "note_fa": "دَهِ جام / عصا / شمشیر / سکه"},
    {"word": "شیر", "diacritized": "شیر", "ipa": "ʃiːɾ", "category": "homograph", "note_fa": "شیرِ ایرانی در کارتِ قدرت"},
    {"word": "پیک", "diacritized": "پِیک", "ipa": "peɪk", "category": "homograph", "note_fa": "پِیک (پیام‌آور، کارت Page در تاروت هستی)"},
    {"word": "پیکِ", "diacritized": "پِیکِ", "ipa": "peɪke", "category": "homograph", "note_fa": "پِیکِ جام / عصا / شمشیر / سکه"},
    {"word": "آرکانای", "diacritized": "آرکانایِ", "ipa": "ʔɒːɾkɒːnɒːje", "category": "tarot", "note_fa": "آرکانای بزرگ و کوچک"},
    {"word": "تاروت", "diacritized": "تاروت", "ipa": "tɒːɾuːt", "category": "tarot", "note_fa": "تاروتِ هستی"},
]


def gather_corpus_text() -> str:
    blobs = []
    cards_doc = json.loads(CARDS_PATH.read_text(encoding="utf-8"))
    for c in cards_doc["cards"]:
        blobs.append(c.get("name_fa") or "")
        blobs.append(c.get("archetype_fa") or "")
        blobs.append((c.get("hasti_voice") or {}).get("fa") or "")
        for b in c.get("persian_bridge") or []:
            blobs.append(b.get("persian_element") or "")
            blobs.append(b.get("reasoning_fa") or "")
    spreads_doc = json.loads(SPREADS_PATH.read_text(encoding="utf-8"))
    for s in spreads_doc["spreads"]:
        blobs.append(s.get("name_fa") or "")
        blobs.append(s.get("tagline_fa") or "")
        for p in s.get("positions") or []:
            blobs.append(p.get("label_fa") or "")
            blobs.append(p.get("prompt_fa") or "")
    dig_doc = json.loads(DIG_PATH.read_text(encoding="utf-8"))
    blobs.append(json.dumps(dig_doc, ensure_ascii=False))
    return "\n".join(blobs)


def main() -> None:
    corpus = gather_corpus_text()
    # Normalize diacritics for occurrence counting
    plain_corpus = re.sub(r"[\u064B-\u0652\u0670]", "", corpus)

    enriched = []
    seen_words = set()
    for e in ENTRIES:
        w = e["word"]
        if w in seen_words:
            continue
        seen_words.add(w)
        plain_w = re.sub(r"[\u064B-\u0652\u0670]", "", w)
        hits = len(re.findall(re.escape(plain_w), plain_corpus))
        item = dict(e)
        item["corpus_hits"] = hits
        enriched.append(item)

    doc = {
        "schema_version": "1.0.0",
        "description": "Pre-Islamic Iranian, Avestan, Shahnameh & Tarot Homograph Pronunciation Dictionary (Diacritics + Unicode IPA) for Phase 4 Local Offline Persian TTS.",
        "entry_count": len(enriched),
        "entries": enriched,
    }
    OUT_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")

    top_hits = sorted([e for e in enriched if e["corpus_hits"] > 0], key=lambda x: -x["corpus_hits"])[:20]
    print(f"Wrote {len(enriched)} entries to {OUT_PATH}")
    print("Top 20 active terms found across 78 cards + 11 spreads:")
    for e in top_hits:
        print(f"  {e['word']} -> {e['diacritized']}  /{e['ipa']}/  (hits={e['corpus_hits']}, {e['category']})")


if __name__ == "__main__":
    main()
