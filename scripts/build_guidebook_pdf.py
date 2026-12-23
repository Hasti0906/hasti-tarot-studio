"""Build a clean, bilingual (English LTR / Persian RTL) facing-page PDF guidebook (v1)
for Hasti Tarot (تاروت هستی) from deck/records/*.md and deck/cards_mastered/*.

Outputs (all saved cleanly in tarot-studio/guidebook/ for easy future editing):
  - tarot-studio/guidebook/assets/             (print-optimized card thumbnails)
  - tarot-studio/guidebook/hasti_tarot_guidebook_v1.html
  - tarot-studio/guidebook/hasti_tarot_guidebook_v1.pdf
"""

import html
import pathlib
import re
import subprocess
import sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
RECORDS_DIR = ROOT / "deck" / "records"
MASTERED_DIR = ROOT / "deck" / "cards_mastered"
FRAMES_DIR = ROOT / "deck" / "frames"
OUT_DIR = ROOT / "guidebook"
ASSETS_DIR = OUT_DIR / "assets"

SUIT_ORDER = [
    ("m", "Major Arcana", "آرکانای بزرگ", "کارت‌های بنیادین سفر روح و فَرّ ایزدی"),
    ("w", "Suit of Wands", "جامه‌ی عصاها — آذر و اراده", "عنصر آتش · شوق، آفرینش و پایداری"),
    ("c", "Suit of Cups", "جام‌ها — آناهیتا و دل", "عنصر آب · مهر، شهود و پیوندهای قلبی"),
    ("s", "Suit of Swords", "شمشیرها — مهر و خرد", "عنصر هوا · راستی، اندیشه و برشِ تردید"),
    ("p", "Suit of Pentacles", "سکه‌ها — دریک و نیلوفر", "عنصر خاک · فراوانی، ریشه و دستاوردِ پایدار"),
]

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def to_persian_digits(num):
    trans = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    return str(num).translate(trans)


def md_inline_to_html(text):
    """Convert basic Markdown bold/italic/code inline formatting to safe HTML."""
    s = html.escape(text.strip())
    # Bold + italic ***...***
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold **...**
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    # Italic *...*
    s = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", s)
    # Inline code `...`
    s = re.sub(r"`([^`]+?)`", r"<code>\1</code>", s)
    return s


def extract_section(text, sec_num):
    """Extract content under '## <sec_num>. ...' up to the next '## ' heading."""
    pat = rf"^##\s+{sec_num}\.[^\n]*\n(.*?)(?=^##\s+\d+\.|\Z)"
    m = re.search(pat, text, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def extract_field_lines(sec_text, label_keywords):
    """Extract bullet value(s) matching any label keyword (handles single-line and nested bullets)."""
    lines = sec_text.splitlines()
    collected = []
    capturing = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("- **"):
            # Check if this bullet starts one of our target fields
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
    """Parse the Markdown table in Section 3 into a list of (rws, persian_el, reasoning) tuples."""
    rows = []
    for line in sec3_text.splitlines():
        s = line.strip()
        if not s.startswith("|") or not s.endswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 3:
            continue
        # Skip header & separator rows
        joined = "".join(cells).replace("-", "").replace(":", "").replace(" ", "")
        if not joined:
            continue
        first_clean = re.sub(r"[*`#]", "", cells[0]).strip().lower()
        if first_clean in {"", "european rws symbol", "symbol"} or "european" in cells[1].lower():
            continue
        if len(cells) >= 4:
            rows.append((cells[1], cells[2], cells[3]))
        else:
            rows.append((cells[0], cells[1], cells[2]))
    return rows


def extract_sub_voice(sec4_text, lang_heading):
    """Extract prose under '### فارسی...' or '### English...' inside Section 4."""
    pat = rf"^###\s+{re.escape(lang_heading)}[^\n]*\n(.*?)(?=^###\s+|\Z)"
    m = re.search(pat, sec4_text, flags=re.M | re.S)
    if not m:
        return ""
    block = m.group(1).strip()
    cleaned_lines = []
    for line in block.splitlines():
        s = line.strip()
        if s.startswith(">"):
            s = s[1:].strip()
        if s:
            cleaned_lines.append(s)
    return "\n".join(cleaned_lines)


def parse_card_record(md_path):
    txt = md_path.read_text(encoding="utf-8")
    stem = md_path.stem  # e.g., m08_strength, p14_king_of_pentacles
    suit_code = stem[0]
    num_match = re.match(r"^[a-z](\d+)_", stem)
    card_num = int(num_match.group(1)) if num_match else 0

    # Parse H1: # Card Record — VIII: Strength (قدرت — تاروت هستی)
    h1_m = re.search(r"^#\s+(.+)$", txt, flags=re.M)
    h1 = h1_m.group(1).strip() if h1_m else stem
    h1 = re.sub(r"^Card Record\s*[—–-]\s*", "", h1).strip()

    en_title = h1
    fa_title = ""
    pm = re.match(r"^(.+?)\s*\((.+)\)\s*$", h1)
    if pm:
        en_title = pm.group(1).strip()
        fa_title = pm.group(2).strip()
        fa_title = re.sub(r"\s*[—–-]\s*تاروت هستی\s*$", "", fa_title).strip()

    sec1 = extract_section(txt, 1)
    sec2 = extract_section(txt, 2)
    sec3 = extract_section(txt, 3)
    sec4 = extract_section(txt, 4)

    # Extract Persian archetype subtitle from Section 1 if present
    fa_archetype = fa_title
    arch_m = re.search(r"\*\*English Title / Persian Archetype:\*\*[^\n]*/\s*(.+)$", sec1, flags=re.M)
    if arch_m:
        fa_archetype = arch_m.group(1).strip()

    # Layer 1 fields
    kw_raw = " ".join(extract_field_lines(sec2, ["keyword"]))
    keywords = [k.strip(" `*,.") for k in re.split(r"[,،·]", kw_raw) if k.strip(" `*,.")]
    fortune = extract_field_lines(sec2, ["fortune telling"])
    upright = extract_field_lines(sec2, ["light / upright", "upright"])
    reversed_m = extract_field_lines(sec2, ["shadow / reversed", "reversed"])
    corresp = extract_field_lines(sec2, ["correspondence", "astrology", "element"])

    # Layer 2 bridge table
    bridge_rows = parse_bridge_table(sec3)

    # Section 4 bilingual reading voices
    voice_fa = extract_sub_voice(sec4, "فارسی")
    voice_en = extract_sub_voice(sec4, "English")

    return {
        "stem": stem,
        "suit": suit_code,
        "num": card_num,
        "en_title": en_title,
        "fa_title": fa_title or en_title,
        "fa_archetype": fa_archetype,
        "keywords": keywords[:6],
        "fortune": fortune,
        "upright": upright,
        "reversed": reversed_m,
        "corresp": corresp,
        "bridge_rows": bridge_rows,
        "voice_fa": voice_fa,
        "voice_en": voice_en,
    }


def prepare_thumbnails(cards):
    """Create crisp print-sized JPEG thumbnails (540x810) in guidebook/assets/ for fast, sharp PDFs."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    # Card back thumbnail
    cb_src = FRAMES_DIR / "card_back_v1.png"
    cb_dst = ASSETS_DIR / "card_back.jpg"
    if cb_src.exists():
        im = Image.open(cb_src).convert("RGB")
        im = im.resize((600, 900), Image.Resampling.LANCZOS)
        im.save(cb_dst, "JPEG", quality=92, optimize=True)

    img_map = {
        p.stem.replace("_v1", ""): p
        for p in MASTERED_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".jpeg", ".jpg", ".png"}
    }

    for c in cards:
        src = img_map.get(c["stem"])
        dst = ASSETS_DIR / f"{c['stem']}.jpg"
        if src is None:
            raise FileNotFoundError(f"Mastered image missing for {c['stem']}")
        if not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime:
            im = Image.open(src).convert("RGB")
            im = im.resize((540, 810), Image.Resampling.LANCZOS)
            im.save(dst, "JPEG", quality=88, optimize=True)
        c["thumb_rel"] = f"assets/{c['stem']}.jpg"


def format_list_or_para(items, max_chars=460):
    if not items:
        return ""
    if len(items) == 1:
        text = items[0]
        if len(text) > max_chars:
            text = text[: max_chars - 1].rsplit(" ", 1)[0] + "…"
        return f"<p>{md_inline_to_html(text)}</p>"
    out = ["<ul>"]
    total = 0
    for it in items:
        if total + len(it) > max_chars and len(out) > 2:
            break
        out.append(f"<li>{md_inline_to_html(it)}</li>")
        total += len(it)
    out.append("</ul>")
    return "".join(out)


def format_voice_paragraphs(voice_text):
    if not voice_text:
        return ""
    parts = [p.strip() for p in voice_text.splitlines() if p.strip()]
    return "".join(f"<p>{md_inline_to_html(p)}</p>" for p in parts)


def build_html(cards):
    suit_meta = {code: (en, fa, desc) for code, en, fa, desc in SUIT_ORDER}
    pages = []

    # --- PAGE 1: FRONT COVER ---
    pages.append("""
    <section class="page cover-page">
      <div class="cover-frame">
        <div class="cover-top-tag">PRE-ISLAMIC PERSIAN · AZAR SACRED FIRE EDITION</div>
        <h1 class="cover-title-en">HASTI TAROT</h1>
        <div class="cover-title-fa" dir="rtl">تاروتِ هستی</div>
        <div class="cover-card-wrap">
          <img src="assets/card_back.jpg" alt="Hasti Tarot Card Back" class="cover-card-img" />
        </div>
        <div class="cover-sub-en">Bilingual Deck Guidebook &amp; Symbolic Bridge</div>
        <div class="cover-sub-fa" dir="rtl">کتابچه‌ی راهنمای دوزبانه‌ی ۷۸ کارت و پیوند نمادشناسی ایران باستان</div>
        <div class="cover-divider"></div>
        <div class="cover-author">Hasti Azarpour &nbsp;·&nbsp; <span dir="rtl" class="fa-inline">هستی آذرپور</span></div>
        <div class="cover-version">Edition v1 · Complete 78-Card Deck</div>
      </div>
    </section>
    """)

    # --- PAGE 2: BRIEF INTRO & DECK STRUCTURE ---
    toc_blocks = []
    page_cursor = 3
    for code, en_name, fa_name, fa_desc in SUIT_ORDER:
        suit_cards = [c for c in cards if c["suit"] == code]
        start_p = page_cursor
        end_p = page_cursor + len(suit_cards) * 2 - 1
        page_cursor = end_p + 1
        toc_blocks.append(f"""
        <div class="toc-row">
          <div class="toc-en">
            <strong>{html.escape(en_name)}</strong>
            <span class="toc-count">({len(suit_cards)} cards · pp. {start_p}–{end_p})</span>
          </div>
          <div class="toc-fa" dir="rtl">
            <strong>{html.escape(fa_name)}</strong>
            <span class="toc-desc">{html.escape(fa_desc)}</span>
          </div>
        </div>
        """)

    pages.append(f"""
    <section class="page intro-page">
      <div class="page-inner">
        <div class="intro-header">
          <div class="eyebrow">WELCOME TO HASTI TAROT</div>
          <h2>Guidebook Overview &amp; Structure</h2>
          <div class="intro-fa-title" dir="rtl">معرفی کوتاه و راهنمای استفاده از کتابچه</div>
        </div>

        <div class="intro-box-en">
          <p><strong>Hasti Tarot</strong> unites the classic 78-card Rider-Waite-Smith Tarot tradition with authentic <strong>pre-Islamic Iranian mythology, Zoroastrian philosophy, Achaemenid &amp; Sasanian art, and <em>Shahnameh</em> archetypes</strong> — anchored by the luminous element of <strong>Azar (Sacred Fire)</strong>.</p>
          <p>Every card in this v1 guidebook is presented as a <strong>facing-page bilingual spread</strong>: the left page displays the mastered artwork, English keywords, traditional Upright &amp; Reversed meanings, and English reading voice; the right page presents the native Persian (<strong>فارسی</strong>) reading and element-by-element European-to-Persian symbolic bridge.</p>
        </div>

        <div class="intro-box-fa" dir="rtl">
          <p><strong>تاروت هستی</strong> پلی است میانِ ساختارِ کلاسیکِ ۷۸ کارتِ تاروت و فرهنگِ کهنِ <strong>ایرانِ پیشااسلامی، اسطوره‌های شاهنامه، اوستا، و هنر هخامنشی و ساسانی</strong> — با محوریتِ <strong>آذر (آتشِ مقدس)</strong>.</p>
          <p>در این نسخه‌ی نخستِ کتابچه، هر کارت در <strong>دو صفحه‌ی روبه‌رو</strong> آمده است: صفحه‌ی چپ شامل تصویر نهایی کارت، کلیدواژه‌ها، معنای مستقیم و وارونه و روایت انگلیسی؛ و صفحه‌ی راست شامل روایت فارسی و جدولِ پیوندِ نمادهای اروپایی با عناصر اصیل ایرانی.</p>
        </div>

        <div class="toc-section">
          <div class="toc-heading">Deck Sections &nbsp;·&nbsp; <span dir="rtl" class="fa-inline">بخش‌های دک (۷۸ کارت)</span></div>
          {''.join(toc_blocks)}
        </div>

        <div class="page-footer">
          <span>HASTI TAROT · GUIDEBOOK v1</span>
          <span>2</span>
        </div>
      </div>
    </section>
    """)

    # --- PAGES 3..158: 78 CARDS × 2 FACING PAGES ---
    page_num = 3
    for idx, c in enumerate(cards, 1):
        suit_en, suit_fa, _ = suit_meta[c["suit"]]
        left_p = page_num
        right_p = page_num + 1
        page_num += 2

        kw_html = "".join(f'<span class="kw-chip">{html.escape(k)}</span>' for k in c["keywords"])
        corresp_html = format_list_or_para(c["corresp"], max_chars=260)
        fortune_html = format_list_or_para(c["fortune"], max_chars=240)
        upright_html = format_list_or_para(c["upright"], max_chars=400)
        reversed_html = format_list_or_para(c["reversed"], max_chars=380)
        voice_en_html = format_voice_paragraphs(c["voice_en"])
        voice_fa_html = format_voice_paragraphs(c["voice_fa"])

        # Dynamic density class on Right Page so 7-8 row tables fit cleanly on a single A5 page
        n_rows = len(c["bridge_rows"])
        if n_rows >= 7:
            tbl_cls = "bridge-table dense-xl"
        elif n_rows >= 5:
            tbl_cls = "bridge-table dense-md"
        else:
            tbl_cls = "bridge-table"

        bridge_trs = []
        for r_idx, (rws_s, fa_el, reason) in enumerate(c["bridge_rows"], 1):
            bridge_trs.append(f"""
            <tr>
              <td class="col-num">{to_persian_digits(r_idx)}</td>
              <td class="col-el">
                <div class="el-fa">{md_inline_to_html(fa_el)}</div>
                <div class="el-rws" dir="ltr">{md_inline_to_html(rws_s)}</div>
              </td>
              <td class="col-reason">{md_inline_to_html(reason)}</td>
            </tr>
            """)

        # LEFT PAGE (English + Mastered Card Plate)
        pages.append(f"""
        <section class="page card-page left-page">
          <div class="page-inner">
            <div class="card-header-en">
              <div class="suit-badge">{html.escape(suit_en)} &nbsp;·&nbsp; #{idx:02d}</div>
              <h2 class="card-title-en">{html.escape(c['en_title'])}</h2>
            </div>

            <div class="hero-grid">
              <div class="hero-img-col">
                <img src="{c['thumb_rel']}" alt="{html.escape(c['en_title'])}" class="card-plate" />
              </div>
              <div class="hero-meta-col">
                <div class="meta-block">
                  <div class="block-label">KEYWORDS</div>
                  <div class="kw-wrap">{kw_html}</div>
                </div>
                {f'<div class="meta-block"><div class="block-label">CORRESPONDENCES</div><div class="meta-text">{corresp_html}</div></div>' if corresp_html else ''}
                {f'<div class="meta-block"><div class="block-label">TRADITIONAL SEED</div><div class="meta-text italic-note">{fortune_html}</div></div>' if fortune_html else ''}
              </div>
            </div>

            <div class="duality-grid">
              <div class="meaning-box upright-box">
                <div class="meaning-title">▲ Upright / Light</div>
                <div class="meaning-body">{upright_html}</div>
              </div>
              <div class="meaning-box reversed-box">
                <div class="meaning-title">▼ Reversed / Shadow</div>
                <div class="meaning-body">{reversed_html}</div>
              </div>
            </div>

            <div class="voice-box-en">
              <div class="voice-label">HASTI TAROT READING</div>
              <div class="voice-body">{voice_en_html}</div>
            </div>

            <div class="page-footer">
              <span>HASTI TAROT · {html.escape(suit_en.upper())}</span>
              <span>{left_p}</span>
            </div>
          </div>
        </section>
        """)

        # RIGHT PAGE (Persian RTL + Pre-Islamic Persian Symbolic Bridge)
        pages.append(f"""
        <section class="page card-page right-page" dir="rtl">
          <div class="page-inner">
            <div class="card-header-fa">
              <div class="suit-badge-fa">{html.escape(suit_fa)} &nbsp;·&nbsp; کارت {to_persian_digits(idx)} از ۷۸</div>
              <h2 class="card-title-fa">{md_inline_to_html(c['fa_title'])}</h2>
              <div class="card-arch-fa">{md_inline_to_html(c['fa_archetype'])}</div>
            </div>

            <div class="voice-box-fa">
              <div class="voice-label-fa">پیام کارت در تاروتِ هستی</div>
              <div class="voice-body-fa">{voice_fa_html}</div>
            </div>

            <div class="bridge-section">
              <div class="bridge-heading">پیوند نمادشناسی اروپا و ایرانِ باستان</div>
              <table class="{tbl_cls}">
                <thead>
                  <tr>
                    <th class="col-num">#</th>
                    <th class="col-el">عنصر ایرانی / نماد کلاسیک</th>
                    <th class="col-reason">دلیل انتخاب و پیوند معنایی</th>
                  </tr>
                </thead>
                <tbody>
                  {''.join(bridge_trs)}
                </tbody>
              </table>
            </div>

            <div class="page-footer footer-fa">
              <span>تاروتِ هستی · هستی آذرپور</span>
              <span>{to_persian_digits(right_p)}</span>
            </div>
          </div>
        </section>
        """)

    # --- FINAL PAGE: BACK COVER ---
    pages.append("""
    <section class="page cover-page back-cover">
      <div class="cover-frame back-frame">
        <div class="back-ornament">✦ &nbsp; ❖ &nbsp; ✦</div>
        <div class="back-title-fa" dir="rtl">تاروتِ هستی</div>
        <div class="back-title-en">HASTI TAROT</div>
        <p class="back-note-fa" dir="rtl">الهام‌گرفته از آذر (آتشِ مقدس)، شاهنامه، اوستا و هنر ایرانِ باستان</p>
        <p class="back-note-en">Inspired by Azar (Sacred Fire), the Shahnameh, Avestan Wisdom, and Ancient Persian Art</p>
        <div class="cover-divider"></div>
        <div class="back-credit">Created by Hasti Azarpour &nbsp;·&nbsp; <span dir="rtl" class="fa-inline">هستی آذرپور</span></div>
      </div>
    </section>
    """)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Hasti Tarot — Bilingual Guidebook v1</title>
<style>
  @page {{
    size: 148mm 210mm;
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}

  html, body {{
    margin: 0;
    padding: 0;
    background: #FBF8F1;
    color: #182032;
    font-family: "Adobe Garamond Pro", Georgia, "Times New Roman", serif;
  }}

  .fa-inline, [dir="rtl"] {{
    font-family: "IRAN Sans", "B Nazanin", Tahoma, Arial, sans-serif;
  }}

  .page {{
    width: 148mm;
    height: 210mm;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    background: #FBF8F1;
  }}
  .page:last-child {{
    page-break-after: auto;
    break-after: auto;
  }}

  .page-inner {{
    width: 100%;
    height: 100%;
    padding: 9mm 9.5mm 10.5mm 9.5mm;
    display: flex;
    flex-direction: column;
    position: relative;
  }}

  /* Subtle gold border frame on interior pages */
  .card-page::before, .intro-page::before {{
    content: "";
    position: absolute;
    inset: 4.5mm;
    border: 0.45pt solid rgba(196, 152, 68, 0.45);
    pointer-events: none;
  }}

  /* --- COVER & BACK COVER --- */
  .cover-page {{
    background: radial-gradient(circle at 50% 42%, #172B5B 0%, #0D1834 70%, #081024 100%);
    color: #F4E6C3;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 9mm;
  }}
  .cover-frame {{
    width: 100%;
    height: 100%;
    border: 1.5pt solid #D4A94F;
    outline: 0.5pt solid rgba(212, 169, 79, 0.55);
    outline-offset: -3.2mm;
    padding: 10mm 8mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
  }}
  .cover-top-tag {{
    font-size: 6.5pt;
    letter-spacing: 2.2pt;
    color: #CFA756;
    margin-bottom: 3.5mm;
  }}
  .cover-title-en {{
    font-size: 27pt;
    font-weight: 700;
    letter-spacing: 3.5pt;
    color: #F4D891;
    margin: 0;
    line-height: 1.05;
  }}
  .cover-title-fa {{
    font-size: 19pt;
    font-weight: 700;
    color: #EBC97C;
    margin-top: 2mm;
    margin-bottom: 5.5mm;
  }}
  .cover-card-wrap {{
    padding: 2mm;
    border: 0.9pt solid #CFA756;
    background: rgba(8, 16, 36, 0.6);
    box-shadow: 0 4mm 12mm rgba(0, 0, 0, 0.45);
    margin-bottom: 6mm;
  }}
  .cover-card-img {{
    width: 54mm;
    height: 81mm;
    display: block;
    object-fit: cover;
  }}
  .cover-sub-en {{
    font-size: 10.5pt;
    font-style: italic;
    color: #F2E7CE;
    margin-bottom: 1.5mm;
  }}
  .cover-sub-fa {{
    font-size: 9pt;
    color: #D7C69C;
    margin-bottom: 4.5mm;
  }}
  .cover-divider {{
    width: 34mm;
    height: 0.7pt;
    background: linear-gradient(90deg, transparent, #D4A94F, transparent);
    margin: 2mm 0 4mm 0;
  }}
  .cover-author {{
    font-size: 10pt;
    letter-spacing: 0.6pt;
    color: #F4D891;
  }}
  .cover-version {{
    font-size: 7pt;
    letter-spacing: 1.2pt;
    color: rgba(235, 201, 124, 0.65);
    margin-top: 2mm;
    text-transform: uppercase;
  }}

  .back-frame {{
    justify-content: center;
    gap: 3mm;
  }}
  .back-ornament {{
    font-size: 14pt;
    color: #D4A94F;
    margin-bottom: 4mm;
  }}
  .back-title-fa {{
    font-size: 20pt;
    font-weight: 700;
    color: #F4D891;
  }}
  .back-title-en {{
    font-size: 15pt;
    letter-spacing: 3pt;
    color: #D9B768;
    margin-bottom: 5mm;
  }}
  .back-note-fa {{
    font-size: 9pt;
    color: #E6D8B5;
    max-width: 95mm;
    line-height: 1.8;
    margin: 0;
  }}
  .back-note-en {{
    font-size: 9.5pt;
    font-style: italic;
    color: #C9BA97;
    max-width: 95mm;
    line-height: 1.45;
    margin: 0 0 3mm 0;
  }}
  .back-credit {{
    font-size: 9pt;
    color: #EBC97C;
  }}

  /* --- INTRO / TOC PAGE --- */
  .intro-header {{
    text-align: center;
    border-bottom: 0.8pt solid #CFA756;
    padding-bottom: 3mm;
    margin-bottom: 4mm;
  }}
  .eyebrow {{
    font-size: 6.5pt;
    letter-spacing: 2pt;
    color: #9A7025;
  }}
  .intro-header h2 {{
    font-size: 15pt;
    margin: 1mm 0 1mm 0;
    color: #102044;
  }}
  .intro-fa-title {{
    font-size: 10pt;
    color: #7D5B1C;
    font-weight: 700;
  }}
  .intro-box-en, .intro-box-fa {{
    font-size: 8.6pt;
    line-height: 1.48;
    padding: 3mm 3.5mm;
    border-radius: 1.5mm;
    margin-bottom: 3.5mm;
  }}
  .intro-box-en {{
    background: #F4EFE3;
    border-left: 2pt solid #162B5A;
  }}
  .intro-box-fa {{
    background: #F4EFE3;
    border-right: 2pt solid #C8963E;
    font-size: 8pt;
    line-height: 1.8;
  }}
  .intro-box-en p, .intro-box-fa p {{
    margin: 0 0 2mm 0;
  }}
  .intro-box-en p:last-child, .intro-box-fa p:last-child {{
    margin-bottom: 0;
  }}
  .toc-section {{
    margin-top: 2mm;
  }}
  .toc-heading {{
    font-size: 9.5pt;
    font-weight: 700;
    color: #102044;
    border-bottom: 0.6pt solid #D4A94F;
    padding-bottom: 1.5mm;
    margin-bottom: 2.5mm;
  }}
  .toc-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 2.2mm 2.5mm;
    border-bottom: 0.35pt dashed rgba(16, 32, 68, 0.22);
    gap: 3mm;
  }}
  .toc-en {{
    font-size: 8.8pt;
    color: #102044;
  }}
  .toc-count {{
    display: block;
    font-size: 7.4pt;
    color: #6B5C43;
    font-style: italic;
  }}
  .toc-fa {{
    font-size: 7.8pt;
    color: #1A2A4F;
    text-align: right;
  }}
  .toc-desc {{
    display: block;
    font-size: 6.8pt;
    color: #705D3B;
  }}

  /* --- LEFT PAGE (ENGLISH + CARD PLATE) --- */
  .card-header-en {{
    border-bottom: 0.9pt solid #CFA756;
    padding-bottom: 2mm;
    margin-bottom: 3.5mm;
  }}
  .suit-badge {{
    font-size: 6.5pt;
    letter-spacing: 1.5pt;
    text-transform: uppercase;
    color: #8E6520;
    font-weight: 700;
  }}
  .card-title-en {{
    font-size: 15.5pt;
    margin: 0.6mm 0 0 0;
    color: #102044;
    line-height: 1.1;
  }}

  .hero-grid {{
    display: flex;
    gap: 4mm;
    margin-bottom: 3.5mm;
    align-items: flex-start;
  }}
  .hero-img-col {{
    flex: 0 0 47mm;
  }}
  .card-plate {{
    width: 47mm;
    height: 70.5mm;
    display: block;
    border: 0.8pt solid #B98E3E;
    box-shadow: 0 1.5mm 4mm rgba(16, 32, 68, 0.22);
    border-radius: 1mm;
  }}
  .hero-meta-col {{
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 2.3mm;
  }}
  .meta-block {{
    background: #F4EFE2;
    border: 0.4pt solid rgba(185, 142, 62, 0.35);
    border-radius: 1.2mm;
    padding: 1.8mm 2.3mm;
  }}
  .block-label {{
    font-size: 6pt;
    letter-spacing: 1.2pt;
    font-weight: 700;
    color: #8A611C;
    margin-bottom: 1mm;
  }}
  .kw-wrap {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.1mm;
  }}
  .kw-chip {{
    font-size: 7.2pt;
    background: #132550;
    color: #F4DFAA;
    padding: 0.4mm 1.7mm;
    border-radius: 0.8mm;
    line-height: 1.2;
  }}
  .meta-text {{
    font-size: 7.8pt;
    line-height: 1.32;
    color: #202A3F;
  }}
  .meta-text p {{ margin: 0; }}
  .meta-text ul {{ margin: 0; padding-left: 3.5mm; }}
  .meta-text li {{ margin-bottom: 0.5mm; }}
  .italic-note {{ font-style: italic; }}

  .duality-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.5mm;
    margin-bottom: 3.2mm;
  }}
  .meaning-box {{
    padding: 2.2mm 2.5mm;
    border-radius: 1.2mm;
    font-size: 7.6pt;
    line-height: 1.34;
  }}
  .upright-box {{
    background: #F2F6F4;
    border-top: 1.5pt solid #2B8A8E;
  }}
  .reversed-box {{
    background: #F8F1EE;
    border-top: 1.5pt solid #B84A2E;
  }}
  .meaning-title {{
    font-size: 7.2pt;
    font-weight: 700;
    letter-spacing: 0.4pt;
    margin-bottom: 1.1mm;
    color: #122140;
  }}
  .meaning-body p {{ margin: 0; }}
  .meaning-body ul {{ margin: 0; padding-left: 3.4mm; }}
  .meaning-body li {{ margin-bottom: 0.6mm; }}

  .voice-box-en {{
    margin-top: auto;
    margin-bottom: 2.5mm;
    background: linear-gradient(135deg, #102044 0%, #193164 100%);
    color: #F6ECCF;
    padding: 2.8mm 3.3mm;
    border-radius: 1.5mm;
    border: 0.6pt solid #CFA756;
  }}
  .voice-label {{
    font-size: 6pt;
    letter-spacing: 1.5pt;
    color: #E7C371;
    font-weight: 700;
    margin-bottom: 1mm;
  }}
  .voice-body {{
    font-size: 8.1pt;
    line-height: 1.36;
  }}
  .voice-body p {{ margin: 0 0 1mm 0; }}
  .voice-body p:last-child {{ margin-bottom: 0; }}
  .voice-body strong {{ color: #F8DF9F; }}

  /* --- RIGHT PAGE (PERSIAN RTL + BRIDGE TABLE) --- */
  .card-header-fa {{
    border-bottom: 0.9pt solid #CFA756;
    padding-bottom: 2mm;
    margin-bottom: 3mm;
  }}
  .suit-badge-fa {{
    font-size: 6.5pt;
    color: #8E6520;
    font-weight: 700;
  }}
  .card-title-fa {{
    font-size: 12.5pt;
    margin: 0.8mm 0 0.5mm 0;
    color: #102044;
    line-height: 1.35;
  }}
  .card-arch-fa {{
    font-size: 7.3pt;
    color: #6B5737;
    line-height: 1.45;
  }}

  .voice-box-fa {{
    background: #F3ECE0;
    border-right: 2.4pt solid #C8963E;
    border-top: 0.4pt solid rgba(200, 150, 62, 0.35);
    border-bottom: 0.4pt solid rgba(200, 150, 62, 0.35);
    border-left: 0.4pt solid rgba(200, 150, 62, 0.35);
    padding: 2.5mm 3mm;
    border-radius: 1.2mm;
    margin-bottom: 3.2mm;
  }}
  .voice-label-fa {{
    font-size: 7pt;
    font-weight: 700;
    color: #9A6B1C;
    margin-bottom: 1mm;
  }}
  .voice-body-fa {{
    font-size: 7.6pt;
    line-height: 1.78;
    color: #1A2234;
  }}
  .voice-body-fa p {{ margin: 0 0 1mm 0; }}
  .voice-body-fa p:last-child {{ margin-bottom: 0; }}

  .bridge-section {{
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 0;
  }}
  .bridge-heading {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #102044;
    margin-bottom: 1.8mm;
  }}
  .bridge-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 6.9pt;
    line-height: 1.62;
  }}
  .bridge-table.dense-md {{
    font-size: 6.35pt;
    line-height: 1.5;
  }}
  .bridge-table.dense-xl {{
    font-size: 5.75pt;
    line-height: 1.4;
  }}
  .bridge-table th {{
    background: #12244D;
    color: #F3D999;
    padding: 1.4mm 1.6mm;
    text-align: right;
    font-weight: 700;
    border: 0.35pt solid #12244D;
  }}
  .bridge-table td {{
    padding: 1.35mm 1.5mm;
    vertical-align: top;
    border-bottom: 0.4pt solid rgba(185, 142, 62, 0.35);
    border-left: 0.3pt solid rgba(185, 142, 62, 0.2);
    border-right: 0.3pt solid rgba(185, 142, 62, 0.2);
  }}
  .bridge-table.dense-xl td {{
    padding: 0.9mm 1.2mm;
  }}
  .bridge-table tbody tr:nth-child(even) {{
    background: #F6F1E6;
  }}
  .col-num {{
    width: 6mm;
    text-align: center !important;
    font-weight: 700;
    color: #8E6520;
  }}
  .col-el {{
    width: 38mm;
  }}
  .el-fa {{
    font-weight: 700;
    color: #12244D;
    margin-bottom: 0.5mm;
  }}
  .el-rws {{
    font-family: "Adobe Garamond Pro", Georgia, serif;
    font-size: 0.95em;
    color: #6B5C43;
    font-style: italic;
    line-height: 1.25;
  }}
  .col-reason {{
    color: #1D2537;
  }}

  code {{
    font-family: Consolas, monospace;
    font-size: 0.9em;
    background: rgba(18, 36, 77, 0.08);
    padding: 0 0.8mm;
    border-radius: 0.5mm;
  }}

  /* --- FOOTER --- */
  .page-footer {{
    position: absolute;
    bottom: 5.8mm;
    left: 9.5mm;
    right: 9.5mm;
    display: flex;
    justify-content: space-between;
    font-size: 6.4pt;
    letter-spacing: 0.9pt;
    color: #876E43;
    border-top: 0.35pt solid rgba(185, 142, 62, 0.35);
    padding-top: 1.2mm;
  }}
  .footer-fa {{
    letter-spacing: 0;
  }}
</style>
</head>
<body>
{''.join(pages)}
</body>
</html>
"""


def find_browser():
    for c in CHROME_CANDIDATES:
        if pathlib.Path(c).exists():
            return c
    return None


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if "--pdf-only" not in sys.argv:
        # Load all 78 card records in canonical Tarot order
        raw_records = [
            parse_card_record(p)
            for p in RECORDS_DIR.glob("*.md")
            if p.name != "00_card_back.md"
        ]
        suit_rank = {code: idx for idx, (code, _, _, _) in enumerate(SUIT_ORDER)}
        cards = sorted(raw_records, key=lambda c: (suit_rank.get(c["suit"], 99), c["num"]))
        print(f"Parsed {len(cards)} card records cleanly.")

        prepare_thumbnails(cards)
        print(f"Prepared print thumbnails in {ASSETS_DIR}")

        html_content = build_html(cards)
        html_path = OUT_DIR / "hasti_tarot_guidebook_v1.html"
        html_path.write_text(html_content, encoding="utf-8")
        print(f"Wrote standalone HTML -> {html_path} ({html_path.stat().st_size // 1024} KB)")
    else:
        html_path = OUT_DIR / "hasti_tarot_guidebook_v1.html"

    if "--html-only" in sys.argv:
        return

    browser = find_browser()
    if not browser:
        raise RuntimeError("No Chromium/Edge browser found for PDF printing.")

    import tempfile, shutil
    pdf_path = OUT_DIR / "hasti_tarot_guidebook_v1.pdf"
    tmp_profile = tempfile.mkdtemp(prefix="hasti_pdf_")
    try:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--user-data-dir={tmp_profile}",
            f"--print-to-pdf={pdf_path}",
            html_path.resolve().as_uri(),
        ]
        print(f"Rendering PDF with {pathlib.Path(browser).name}...")
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if res.returncode != 0 or not pdf_path.exists():
            print("Return code:", res.returncode)
            print("STDOUT:", res.stdout[:500])
            print("STDERR:", res.stderr[:800])
            sys.exit(res.returncode or 1)
    finally:
        shutil.rmtree(tmp_profile, ignore_errors=True)
    size_mb = pdf_path.stat().st_size / (1024 * 1024)
    print(f"SUCCESS -> {pdf_path} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
