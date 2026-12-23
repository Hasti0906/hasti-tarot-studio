"""Step 3.1 — Build Gold EN -> Hasti-Persian (صمیمیِ ادبی · TTS-Ready) Fine-Tuning Dataset.

Creates ~400 high-signal, zero-noise English->Persian Tarot translation pairs for QLoRA
fine-tuning TranslateGemma-4B on Hasti's RTX 4060:
  - 100% coverage of all 78 cards (both Upright & Reversed = 156 card-focused pairs)
  - 32 Pre-Islamic Iranian heritage & Hasti Tarot mythological pairs
  - ~210 realistic multi-sentence 3-card spread readings matching flan_t5_tarot_v1 cadence

Strict linguistic & Phase 4 Persian TTS quality gates:
  - Warm literary second-person 'تو' (صمیمیِ ادبی) — never bureaucratic 'شما'
  - Clean standard Persian spelling (zero slang شکسته‌نویسی so Ava-82M / F5-TTS pronounces cleanly)
  - Strict Persian ی/ک, Persian digits ۰-۹, strict ZWNJ (نیم‌فاصله), zero forbidden literal slips
"""

from __future__ import annotations

import json
import pathlib
import random
import re
from typing import Dict, List, Tuple

GAME_DIR = pathlib.Path(__file__).resolve().parent.parent
CARDS_PATH = GAME_DIR / "data" / "hasti_cards.json"
OUT_DIR = GAME_DIR / "data" / "en_fa_finetune"
SAMPLE_REPORT = GAME_DIR / "research" / "step3_1_dataset_samples.md"

# Clean Persian ZWNJ & character normalizer
_FA_C = r"[\u0622\u0627-\u0628\u067E\u062A-\u062C\u0686\u062D-\u0632\u0698\u0633-\u063A\u0641-\u0642\u06A9\u06AF\u0644-\u0648\u06CC]"
_RE_MI = re.compile(rf"(^|[\s«\"(\[])(ن?می)\s+(?!(?:را|و|یا|در|به|از|که|این|آن|با|برای|تا|هم|نیز|اگر|اما|ولی|چون|پس|است)\b)({_FA_C}{{2,}})")
_RE_HA = re.compile(rf"({_FA_C}{{2,}})\s+(ها|های|هایی|هایم|هایت|هایش|هایمان|هایتان|هایشان)(?=$|[\s،؛.؟!«»)\]])")
_RE_TAR = re.compile(rf"({_FA_C}{{2,}})\s+(تر|ترین)(?=$|[\s،؛.؟!«»)\]])")


def clean_fa(s: str) -> str:
    s = s.replace("\u064a", "\u06cc").replace("\u0643", "\u06a9")
    s = _RE_MI.sub("\\1\\2\u200c\\3", s)
    s = _RE_HA.sub("\\1\u200c\\2", s)
    s = _RE_TAR.sub("\\1\u200c\\2", s)
    return re.sub(r"[ \t]+", " ", s).strip()


def short_fa_name(name_fa: str) -> str:
    return clean_fa(name_fa.split("/")[0].strip())


def short_en_name(name_en: str) -> str:
    return name_en.split(":")[-1].strip()


def with_reversed_fa(fa_name: str) -> str:
    """Attach 'وارونه' with grammatically accurate Persian Ezafe (یِ / ٔ / ِ)."""
    if fa_name.endswith(("ا", "و")):
        return f"{fa_name}یِ وارونه"
    if fa_name.endswith("ه"):
        return f"{fa_name}\u0654 وارونه"
    return f"{fa_name}\u0650 وارونه"


# Authentic upright & reversed themes for all 78 cards:
# key = clean English card name -> (en_up, fa_up, en_rev, fa_rev)
CARD_THEMES: Dict[str, Tuple[str, str, str, str]] = {
    # --- 22 MAJOR ARCANA ---
    "The Fool": (
        "a fresh leap of faith, open curiosity, and stepping onto an unmapped dawn road",
        "جهشی تازه با دلِ روشن، کنجکاویِ بی‌پروا و گام نهادن در راهِ سپیده‌دم",
        "rushing ahead without looking at the cliff or letting fear of the unknown freeze your step",
        "شتاب‌زدگیِ بی‌احتیاط یا اجازه دادن به ترسِ ناشناخته‌ها برای متوقف کردنِ گام‌هایت",
    ),
    "The Magician": (
        "focused willpower, creative alchemy, and having every tool you need already in your hands",
        "ارادهٔ متمرکز، کیمیاگریِ آفرینش و در دست داشتنِ تمام ابزارهایی که برای ساختنِ راهت نیاز داری",
        "scattered energy, self-doubt, or leaving your gifts unused on the altar",
        "پراکندگیِ نیرو، تردید به توانایی‌هایت یا رها کردنِ استعدادهایت بدونِ بهره‌گیری",
    ),
    "The High Priestess": (
        "quiet intuition, inner knowing, and wisdom that speaks clearest in stillness",
        "شهودِ آرام، داناییِ درونی و خردی که در سکوت و خلوت روشن‌تر از هر زمان سخن می‌گوید",
        "ignoring your gut feeling or drowning out your inner voice with outside noise",
        "نادیده گرفتنِ حسِ درونی یا گم کردنِ صدایِ دلت در هیاهویِ بیرون",
    ),
    "The Empress": (
        "warm abundance, gentle nurturing, and creative ideas coming into full bloom",
        "فراوانیِ گرم، پرورشِ مهربان و شکوفا شدنِ ایده‌ها و احساساتت در باغِ زندگی",
        "neglecting your own rest while pouring all your care into others",
        "فراموش کردنِ آسایشِ خودت در حالی که تمامِ مهر و توانت را صرفِ دیگران می‌کنی",
    ),
    "The Emperor": (
        "steady leadership, clear boundaries, and building a structure that lasts",
        "رهبریِ استوار، مرزهایِ روشن و بنا کردنِ پایه‌ای محکم که در گذرِ زمان پایدار می‌ماند",
        "rigid control, stubbornness, or refusing to soften when flexibility is needed",
        "سخت‌گیریِ بیش از اندازه، لجاجت یا سر باز زدن از انعطاف در جایی که نرمش لازم است",
    ),
    "The Hierophant": (
        "timeless wisdom, honest mentorship, and honoring the values that anchor your spirit",
        "خردِ دیرینه، راهنماییِ صادقانه و وفاداری به ارزش‌هایی که جانت را استوار نگه می‌دارند",
        "outgrowing old rules that no longer fit and daring to trust your own path",
        "فراتر رفتن از قواعدِ کهنه‌ای که دیگر به اندازه‌ات نیستند و شهامتِ پیمودنِ راهِ خودت",
    ),
    "The Lovers": (
        "deep heart alignment, mutual devotion, and choosing what truly resonates with your soul",
        "هم‌دلیِ ژرف، پیوندِ دوطرفه و انتخابِ چیزی که واقعاً با ژرفایِ جانت هم‌نواست",
        "inner conflict, mixed signals, or hesitating between two paths of the heart",
        "دوگانگیِ درونی، نشانه‌هایِ مبهم یا تردید میانِ دو مسیرِ دل",
    ),
    "The Chariot": (
        "determined forward motion, self-mastery, and steering opposing forces toward victory",
        "حرکتِ مصمم به پیش، خویشتن‌داری و هدایت کردنِ نیروهایِ متضاد به سویِ پیروزی",
        "pulling in two directions at once or trying to force speed without clear direction",
        "کشیده شدن به دو سویِ مختلف یا شتاب‌زدگی بدونِ داشتنِ جهتِ روشن",
    ),
    "Strength": (
        "quiet courage, gentle patience, and meeting intense emotions with compassion rather than force",
        "شجاعتِ آرام، صبرِ مهربان و روبه‌رو شدن با احساساتِ پرقدرت با مدارا به جایِ زور",
        "self-doubt, inner exhaustion, or letting impatience overshadow your gentle power",
        "تردید به خود، خستگیِ درونی یا سایه انداختنِ بی‌تابی بر توانِ آرامِ دلت",
    ),
    "The Hermit": (
        "wise solitude, honest inner reflection, and carrying your own lantern through the night",
        "خلوتِ خردمندانه، درنگِ صادقانه با خود و روشن نگه داشتنِ چراغِ درونت در شب",
        "withdrawing too far into isolation or avoiding the quiet truth you already sense",
        "انزوایِ بیش از اندازه یا گریختن از حقیقتِ آرامی که در دلِ خود حس می‌کنی",
    ),
    "Wheel of Fortune": (
        "a turning tide of destiny, lucky timing, and welcoming a new cycle with open eyes",
        "چرخشِ سرنوشت، زمان‌بندیِ فرخنده و استقبالِ آگاهانه از فصلِ تازه‌ای که در راه است",
        "resisting inevitable change or clinging to a chapter whose season has already passed",
        "مقاومت در برابرِ تغییرِ ناگزیر یا چسبیدن به فصلی که زمانش به پایان رسیده است",
    ),
    "Justice": (
        "fairness, clear truth, and reaping the honest harvest of your past choices",
        "دادگری، حقیقتِ شفاف و چیدنِ ثمرهٔ صادقانهٔ انتخاب‌هایِ گذشته‌ات",
        "avoiding accountability or letting bias cloud a decision that calls for honesty",
        "شانه خالی کردن از پاسخ‌گویی یا تیره شدنِ تصمیمی که نیازمندِ راستی و انصاف است",
    ),
    "The Hanged Man": (
        "a willing pause, seeing life from a fresh angle, and finding insight in surrender",
        "درنگی آگاهانه، نگریستن به زندگی از زاویه‌ای تازه و یافتنِ روشنی در آرامش و رهایی",
        "feeling stuck in limbo or delaying a choice long after its lesson is clear",
        "ماندن در بلاتکلیفی یا به تأخیر انداختنِ تصمیمی که درسش را پیش‌تر آموخته‌ای",
    ),
    "Death": (
        "deep transformation, graceful release of the old, and making room for a brighter dawn",
        "دگرگونیِ ژرف، رها کردنِ آگاهانهٔ گذشته و گشودنِ جا برایِ طلوعِ سپیده‌دمی تازه",
        "clinging tightly to what has already ended out of fear of stepping into the new",
        "چسبیدن به آنچه به پایان رسیده از سرِ هراسِ گام نهادن در فصلِ تازه",
    ),
    "Temperance": (
        "gentle balance, patient healing, and blending fire and water into quiet harmony",
        "توازنِ لطیف، التیامِ صبورانه و آمیختنِ آتش و آب در هماهنگیِ آرام",
        "going to extremes, losing your center, or rushing a healing process that needs time",
        "افتادن در افراط و تفریط، از دست دادنِ تعادل یا شتاب در التیامی که به زمان نیاز دارد",
    ),
    "The Devil": (
        "spotting hidden attachments, reclaiming your freedom, and breaking out of self-made chains",
        "شناختنِ دلبستگی‌هایِ پنهان، پس گرفتنِ آزادی و گسستنِ زنجیرهایی که خودت به دست و پایت بسته‌ای",
        "awakening from an old illusion and finally loosening a habit that drained your spirit",
        "بیدار شدن از وهمی کهنه و رها کردنِ عادتی که توانِ جانت را می‌گرفت",
    ),
    "The Tower": (
        "sudden breakthrough truth that clears away fragile foundations so something real can rise",
        "حقیقتی ناگهانی و رهایی‌بخش که پایه‌هایِ سست را کنار می‌زند تا بنایی راستین قد بکشد",
        "quietly holding back a necessary change in hopes of avoiding disruption",
        "در سکوت نگه داشتنِ تغییری ناگزیر به امیدِ دور ماندن از آشفتگی",
    ),
    "The Star": (
        "gentle hope, quiet renewal, and steady light guiding you after a long storm",
        "امیدِ آرام، جانی تازه و نوری پایدار که پس از طوفانی طولانی راهت را روشن می‌کند",
        "temporary discouragement or forgetting how much light still shines within you",
        "دلسردیِ گذرا یا فراموش کردنِ نوری که هنوز در ژرفایِ جانت می‌تابد",
    ),
    "The Moon": (
        "vivid dreams, deep mystery, and walking carefully through uncertainty with intuition as your guide",
        "رؤیاهایِ زنده، رازهایِ پنهان و گام برداشتنِ هوشیارانه در مه با چراغِ شهود",
        "mist beginning to lift, unspoken truths surfacing, and confusion giving way to clarity",
        "کنار رفتنِ مهِ ابهام، آشکار شدنِ حقیقت‌هایِ ناگفته و رسیدنِ ذهن به روشنی",
    ),
    "The Sun": (
        "radiant warmth, unmistakable clarity, and joyful renewal stepping into the light without fear",
        "گرمایِ تابناک، روشنیِ بی‌تردید و جانی تازه که بی‌هراس قدم در نور می‌گذارد",
        "a brief cloud passing over your joy or hesitating to let yourself celebrate fully",
        "ابری گذرا بر آسمانِ شادمانی‌ات یا درنگ در پذیرفتنِ شادیِ تمام و کمال",
    ),
    "Judgement": (
        "an unmistakable inner awakening, forgiving the past, and answering a higher calling",
        "بیداریِ روشنِ درون، بخشیدنِ گذشته و پاسخ دادن به ندایی که تو را به فصلِ بالاتر می‌خواند",
        "harsh self-criticism or ignoring the quiet call asking you to rise anew",
        "سرزنشِ سخت‌گیرانهٔ خود یا ناشنیده گرفتنِ ندایِ آرامی که تو را به برخاستن می‌خواند",
    ),
    "The World": (
        "wholeness, proud completion of a major cycle, and stepping freely into wider horizons",
        "کمال و تمامیت، پایانِ سربلندِ یک چرخهٔ بزرگ و گام نهادنِ آزادانه به افق‌هایِ گسترده‌تر",
        "leaving one final loose thread unfinished right before the finish line",
        "ناتمام ماندنِ یک گرهِ کوچک درست در آستانهٔ پایانِ راه",
    ),

    # --- 14 WANDS (عصاها) ---
    "Ace of Wands": (
        "a fresh spark of creative fire, bold inspiration, and taking the first brave step",
        "جرقه‌ای تازه از آتشِ آفرینش، الهامی پرشور و برداشتنِ نخستین گامِ جسورانه",
        "a creative spark waiting for clear direction or hesitating before lighting the flame",
        "جرقه‌ای در انتظارِ جهتِ روشن یا درنگ پیش از برافروختنِ شعلهٔ آغاز",
    ),
    "Two of Wands": (
        "looking out over wide horizons, bold planning, and choosing growth beyond the familiar",
        "نگریستن به افق‌هایِ گسترده، برنامه‌ریزیِ جسورانه و انتخابِ رشد فراتر از مرزهایِ آشنا",
        "playing it too safe or fearing the stretch required to expand your world",
        "ماندن در حاشیهٔ امنِ همیشگی یا هراس از گشودنِ افق‌هایِ تازه",
    ),
    "Three of Wands": (
        "earlier efforts reaching distant shores, expansion, and new doors opening ahead",
        "به ثمر رسیدنِ تلاش‌هایِ گذشته در افق‌هایِ دور و گشوده شدنِ درهایِ تازه پیشِ رویت",
        "minor delays along the route asking for patience while your plans mature",
        "تأخیرهایی کوچک در مسیر که تا رسیدنِ ثمرهٔ کارهایت از تو شکیبایی می‌طلبند",
    ),
    "Four of Wands": (
        "warm celebration, welcoming harmony, and pausing to rejoice in a meaningful milestone",
        "جشن و شادمانیِ گرم، هم‌دلیِ خانه و مکث کردن برایِ گرامی داشتنِ یک دستاوردِ ارزشمند",
        "feeling slightly unsettled at home or rushing past a victory without honoring it",
        "ناآرامیِ گذرا در فضایِ خانه یا عبورِ شتاب‌زده از موفقیتی که شایستهٔ جشن است",
    ),
    "Five of Wands": (
        "lively competition, clashing ideas, and sharpening your skill through honest challenge",
        "رقابتِ پویا، برخوردِ دیدگاه‌ها و آبدیده شدنِ مهارتت در میانِ چالشِ سالم",
        "stepping away from pointless friction and choosing peace over noisy debate",
        "کنار کشیدن از تنش‌هایِ بی‌ثمر و برگزیدنِ آرامش به جایِ کشمکشِ پرهیاهو",
    ),
    "Six of Wands": (
        "well-earned recognition, confident triumph, and carrying success with grace",
        "سربلندیِ به‌حق، پیروزیِ آگاهانه و همراه داشتنِ موفقیت با وقار و فروتنی",
        "doubting your own worth or waiting for outside applause instead of trusting your work",
        "تردید در ارزشِ کارهایت یا چشم‌انتظاری برایِ تشویقِ دیگران به جایِ باور به خودت",
    ),
    "Seven of Wands": (
        "standing firm on high ground, defending your truth, and holding your boundary with courage",
        "ایستادگیِ استوار بر بلندایِ حقیقت و پاسداری از مرزها و باورت با شجاعت",
        "feeling worn down by constant defense or wondering which battles are truly worth fighting",
        "خستگی از دفاعِ پی‌درپی یا بازاندیشی در اینکه کدام نبردها واقعاً ارزشِ جنگیدن دارند",
    ),
    "Eight of Wands": (
        "swift momentum, clear messages arriving quickly, and obstacles clearing from your path",
        "شتابِ روشنِ رویدادها، رسیدنِ پیام‌هایِ سریع و هموار شدنِ راهِ پیشِ رویت",
        "slowing down scattered haste so an important message does not get misread",
        "کاستن از شتابِ پراکنده تا پیامی مهم در عجله بد فهمیده نشود",
    ),
    "Nine of Wands": (
        "resilient endurance, guarding your last ember, and knowing you are closer to the end than you think",
        "تاب‌آوریِ پهلوانانه، پاسداری از آخرین اخگرِ امید و دانستنِ اینکه بیش از آنچه می‌پنداری به پایانِ راه نزدیکی",
        "exhaustion from staying on guard too long and needing to lower your shield to rest",
        "خستگی از هوشیاریِ طولانی و نیاز به پایین آوردنِ سپر برایِ کمی آسایش",
    ),
    "Ten of Wands": (
        "carrying a heavy load near the finish line and learning which burdens you can finally set down",
        "حملِ باری سنگین در آستانهٔ مقصد و آموختنِ اینکه کدام مسئولیت‌ها را می‌توانی سرانجام زمین بگذاری",
        "releasing obligations that were never yours and letting others share the weight",
        "رها کردنِ بارهایی که از آغاز بر دوشِ تو نبوده‌اند و شریک کردنِ دیگران در مسیر",
    ),
    "Page of Wands": (
        "playful curiosity, exciting news, and an eager spark ready to explore new terrain",
        "کنجکاویِ پرشور، خبرِ دل‌انگیز و جرقه‌ای مشتاق برایِ کشفِ سرزمین‌هایِ تازه",
        "restless ideas that bounce around without settling into a clear first step",
        "ایده‌هایِ بی‌قرار که هنوز رویِ یک گامِ نخستِ روشن آرام نگرفته‌اند",
    ),
    "Knight of Wands": (
        "passionate momentum, fearless adventure, and charging forward with blazing enthusiasm",
        "شتابِ پرشور، ماجراجوییِ بی‌باک و پیش تاختن با انگیزه‌ای شعله‌ور",
        "acting on impulse too fast or burning energy before checking where the road leads",
        "عمل کردن از رویِ هیجانِ آنی یا سوزاندنِ توانت پیش از سنجیدنِ مسیر",
    ),
    "Queen of Wands": (
        "warm magnetism, radiant confidence, and inspiring everyone around you simply by being yourself",
        "جذابیتِ گرم، اعتمادبه‌نفسِ تابناک و الهام‌بخشی به اطرافیانت تنها با اصالتِ خودت",
        "shrinking your light to please others or letting insecurity dim your natural warmth",
        "کمرنگ کردنِ روشنیِ خودت برایِ خشنودیِ دیگران یا سایه انداختنِ تردید بر گرمایِ ذاتی‌ات",
    ),
    "King of Wands": (
        "bold vision, generous leadership, and turning high ideals into living reality",
        "بینشِ جسورانه، رهبریِ بزرگ‌منشانه و زنده کردنِ آرمان‌هایِ بلند در دنیایِ واقعی",
        "impatience with slower paces or expecting perfection before others have found their footing",
        "بی‌تابی در برابرِ گام‌هایِ آرام‌تر یا توقعِ بی‌نقصی پیش از آماده شدنِ دیگران",
    ),

    # --- 14 CUPS (جام‌ها) ---
    "Ace of Cups": (
        "an overflowing chalice of new feeling, emotional renewal, and an open heart ready to receive",
        "جامی سرریز از احساسِ تازه، طراوتِ دل و قلبی گشوده برایِ دریافتِ مهر",
        "holding your feelings tightly inside or hesitating to let tenderness flow freely",
        "درون‌ریزیِ احساسات یا درنگ در جاری ساختنِ لطافت و مهرِ دلت",
    ),
    "Two of Cups": (
        "a deep mutual bond built on trust, respect, and open-hearted affection",
        "پیوندی عمیق و دوطرفه که بر پایهٔ اعتماد، احترام و دلی گشوده شکل گرفته است",
        "a tender misunderstanding asking for honest conversation to restore harmony",
        "سوءتفاهمی ظریف که برایِ بازگشتِ هم‌دلی به گفت‌وگویی صادقانه نیاز دارد",
    ),
    "Three of Cups": (
        "joyful gathering, true friendship, and sharing laughter with people who lift your spirit",
        "هم‌نشینیِ شادمانه، دوستیِ راستین و قسمت کردنِ لبخند با کسانی که دلت را گرم می‌کنند",
        "needing a quiet breather from social noise to reconnect with your own heart",
        "نیاز به نفسی آرام به دور از هیاهویِ جمع برایِ دوباره شنیدنِ صدایِ دلت",
    ),
    "Four of Cups": (
        "quiet contemplation and pausing to notice a gentle gift right in front of you",
        "درنگی آرام و توجه کردن به هدیه‌ای لطیف که درست در برابرِ چشمانت نهاده شده است",
        "waking up from weariness and feeling ready to engage with fresh possibilities again",
        "برخاستن از بی‌حوصلگی و آماده شدنِ دوباره برایِ استقبال از فرصت‌هایِ تازه",
    ),
    "Five of Cups": (
        "honoring grief over what spilled while slowly turning to see the two full chalices still standing",
        "پاس داشتنِ اندوهِ آنچه ریخته و چرخاندنِ نگاه به سویِ دو جامِ پُری که هنوز پابرجا هستند",
        "softening old sorrow, forgiving the past, and welcoming gentle healing back into your life",
        "فروکش کردنِ اندوهِ کهنه، بخشیدنِ گذشته و گشودنِ در به رویِ التیامِ آرام",
    ),
    "Six of Cups": (
        "warm nostalgia, innocent kindness, and sweet memories reminding you of what truly matters",
        "دلتنگیِ شیرین، مهربانیِ بی‌چشمداشت و خاطره‌هایی گرم که یادآورِ اصلِ زیباییِ زندگی‌اند",
        "cherishing the past without letting old memories hold you back from today",
        "پاس داشتنِ گذشته‌هایِ خوش بدونِ آنکه خاطره‌ها مانعِ زیستن در امروزت شوند",
    ),
    "Seven of Cups": (
        "rich imagination and many gleaming choices calling you to separate true desire from mirage",
        "خیال‌پردازیِ رنگارنگ و انتخاب‌هایِ فراوان که از تو می‌خواهند آرزویِ راستین را از سراب جدا کنی",
        "clearing away daydreams and grounding yourself in one clear, heartfelt choice",
        "کنار زدنِ سراب‌ها و پا گذاشتن بر یک انتخابِ روشن و برخاسته از دل",
    ),
    "Eight of Cups": (
        "a courageous, quiet departure from what no longer fulfills you in search of deeper truth",
        "هجرتی آرام و شجاعانه از آنچه دیگر جانت را سیراب نمی‌کند در جست‌وجویِ حقیقتی ژرف‌تر",
        "lingering in a familiar place even after your heart knows it is time to move on",
        "ماندن در جایی آشنا با وجودِ آنکه دلت می‌داند زمانِ رفتن و گذر فرا رسیده است",
    ),
    "Nine of Cups": (
        "heartfelt contentment, wishes coming into bloom, and savoring quiet gratitude",
        "خرسندیِ ژرف، شکوفا شدنِ آرزوها و چشیدنِ طعمِ سپاسگزاری و آرامش",
        "checking whether an outer wish truly satisfies the deeper longing of your heart",
        "سنجیدنِ اینکه آیا یک آرزویِ بیرونی واقعاً تشنگیِ ژرف‌ترِ دلت را آرام می‌کند یا نه",
    ),
    "Ten of Cups": (
        "lasting happiness, warm belonging, and emotional harmony filling your home",
        "شادمانیِ پایدار، حسِ دلنشینِ تعلق و هماهنگیِ عاطفی که خانه‌ات را پر از مهر می‌کند",
        "smoothing small tensions at home so love is felt in everyday gestures again",
        "هموار کردنِ تنش‌هایِ کوچکِ خانه تا مهر دوباره در رفتارهایِ روزمره حس شود",
    ),
    "Page of Cups": (
        "gentle wonder, a sweet intuitive nudge, and unexpected warmth touching your heart",
        "شگفتیِ لطیف، اشارهٔ آرامِ شهود و گرمایی غیرمنتظره که به دلت می‌نشیند",
        "guarding sensitive feelings too tightly or hesitating to share your tender creative voice",
        "پنهان کردنِ احساساتِ ظریف یا درنگ در بیانِ صدایِ لطیف و خلاقِ درونت",
    ),
    "Knight of Cups": (
        "romantic grace, following your heart's quest, and bringing poetry into everyday action",
        "لطافتِ عاشقانه، پیروی از ندایِ دل و آوردنِ شعر و زیبایی به کردارِ روزمره",
        "sweeping mood swings or chasing an idealized dream without checking reality",
        "نوسانِ احساسی یا دویدن به دنبالِ رؤیایی بیش از حد آرمانی بدونِ دیدنِ واقعیت",
    ),
    "Queen of Cups": (
        "deep empathy, calm emotional wisdom, and listening with a clear, compassionate heart",
        "هم‌دلیِ ژرف، خردِ آرامِ عاطفی و شنیدنِ جهان با قلبی شفاف و مهربان",
        "absorbing everyone else's emotions until your own inner waters feel drained",
        "به دوش کشیدنِ احساساتِ دیگران تا جایی که آب‌هایِ آرامِ درونت خسته شوند",
    ),
    "King of Cups": (
        "steady emotional balance, wise compassion, and staying calm even on rolling seas",
        "تعادلِ استوارِ عاطفی، مهربانیِ خردمندانه و آرام ماندن حتی بر فرازِ موج‌هایِ ناآرام",
        "bottling up deep feelings behind a quiet mask instead of naming what hurts",
        "فروخوردنِ احساساتِ عمیق پشتِ نقابی آرام به جایِ گفتنِ آنچه آزارت می‌دهد",
    ),

    # --- 14 SWORDS (شمشیرها) ---
    "Ace of Swords": (
        "a crisp flash of truth, clear thinking, and cutting clean through lingering fog",
        "درخششِ شفافِ حقیقت، اندیشهٔ روشن و بریدنِ مهِ تردید با یک نگاهِ دقیق",
        "cloudy thoughts or holding back an honest word that needs gentle clarity first",
        "ابهامِ فکری یا نگه داشتنِ حرفی صادقانه که پیش از بیان به آرامش و روشنی نیاز دارد",
    ),
    "Two of Swords": (
        "a quiet crossroads where calm stillness helps you weigh both sides fairly",
        "دوراهیِ آرامی که در آن سکوت و درنگ به تو کمک می‌کند هر دو سویِ ماجرا را منصفانه بسنجی",
        "avoiding a clear decision out of fear of choosing wrong, even though the answer is near",
        "پرهیز از تصمیمی روشن از ترسِ اشتباه کردن، در حالی که پاسخ بسیار نزدیک است",
    ),
    "Three of Swords": (
        "an honest sorrow whose release clears the sky and lets true healing begin",
        "اندوهی صادقانه که با پذیرش و رهایی‌اش آسمانِ دل صاف می‌شود و التیامِ واقعی آغاز می‌گردد",
        "old heartbreak softening at last as forgiveness and relief take root",
        "فروکش کردنِ دل‌شکستگیِ کهنه و جوانه زدنِ بخشش و آسودگی در دلت",
    ),
    "Four of Swords": (
        "sacred rest, quiet recovery, and giving your mind room to breathe before the next step",
        "آسایشِ آرام‌بخش، بازیابیِ توان و دادنِ فرصتی برایِ تنفس به ذهن پیش از گامِ بعدی",
        "pushing through fatigue when a single quiet afternoon of rest would restore everything",
        "ادامه دادن با خستگی در حالی که کمی سکوت و استراحت تمامِ توانت را بازمی‌گرداند",
    ),
    "Five of Swords": (
        "choosing wisdom over hollow victory and asking whether winning an argument costs your peace",
        "برگزیدنِ خرد به جایِ پیروزیِ تلخ و پرسیدن از خود که آیا بُردنِ یک جدل ارزشِ آرامشت را دارد",
        "letting go of old resentment and walking away cleanly from a draining conflict",
        "رها کردنِ کینه‌ای کهنه و گذرِ آرام از کشمکشی که تنها توانت را می‌گیرد",
    ),
    "Six of Swords": (
        "a gentle crossing from choppy waters toward calmer, wiser shores",
        "گذری آرام از آب‌هایِ مواج و ناآرام به سویِ ساحلی امن‌تر و خردمندانه‌تر",
        "feeling reluctant to leave rough waters behind even as a calmer shore awaits you",
        "درنگ در پشت سر گذاشتنِ روزهایِ طوفانی با وجودِ ساحلِ آرامی که چشم‌به‌راهِ توست",
    ),
    "Seven of Swords": (
        "quiet strategy and a clear warning against hiding your true feelings or taking shortcuts",
        "تدبیرِ هوشیارانه و هشداری روشن که احساساتِ واقعی‌ات را از خودت پنهان نکنی و دنبالِ میان‌بر نروی",
        "coming clean with yourself, dropping old evasions, and choosing transparent honesty",
        "روراست شدن با خودت، کنار گذاشتنِ پنهان‌کاری و انتخابِ صداقتِ بی‌پیرایه",
    ),
    "Eight of Swords": (
        "realizing the blindfold is loose and that the cage holding you back is built mostly of fear",
        "دریافتنِ اینکه چشم‌بند سست است و بندهایی که تو را نگه داشته‌اند بیشتر از جنسِ ترسِ ذهن‌اند",
        "stepping out of limiting beliefs and reclaiming the freedom that was always within reach",
        "بیرون آمدن از باورهایِ محدودکننده و پس گرفتنِ آزادی‌ای که همیشه در دسترسِ تو بود",
    ),
    "Nine of Swords": (
        "late-night worries that look far larger in the dark than they truly are in morning light",
        "نگرانی‌هایِ شبانه که در تاریکی بسیار بزرگ‌تر از اندازهٔ واقعی‌شان در نورِ صبح به نظر می‌رسند",
        "breaking the loop of anxious thoughts by sharing your burden and welcoming dawn",
        "شکستنِ چرخهٔ دلواپسی با در میان گذاشتنِ غصه‌ات و استقبال از روشنیِ بامداد",
    ),
    "Ten of Swords": (
        "the definite end of a long night and the first golden light of a fresh sunrise on the horizon",
        "پایانِ قطعیِ یک شبِ طولانی و نخستین پرتوِ زرینِ سپیده‌دمی تازه بر افق",
        "slowly rising after a hard chapter, knowing the worst is already safely behind you",
        "آرام برخاستن پس از فصلی دشوار با این اطمینان که سخت‌ترین بخشِ راه پشت سر مانده است",
    ),
    "Page of Swords": (
        "sharp curiosity, alert eyes, and asking the brave question that brings clarity",
        "کنجکاویِ تیزبین، چشمانِ بیدار و پرسیدنِ سؤالِ شجاعانه‌ای که روشنی می‌آورد",
        "speaking in haste or chasing rumors before checking the quiet facts",
        "سخن گفتن از رویِ شتاب یا باور کردنِ گمان‌ها پیش از آزمودنِ حقیقت",
    ),
    "Knight of Swords": (
        "decisive clarity, fearless focus, and cutting straight to the heart of the matter",
        "وضوحِ قاطع، تمرکزِ بی‌باک و رفتنِ مستقیم به سویِ هستهٔ اصلیِ ماجرا",
        "charging too sharply with words and forgetting that kindness travels farther than force",
        "تندروی در کلام و فراموش کردنِ اینکه مهربانی از تندی بسیار دورتر می‌رود",
    ),
    "Queen of Swords": (
        "lucid wisdom, graceful honesty, and setting clear boundaries without losing your dignity",
        "خردِ شفاف، صداقتِ باوقار و گذاشتنِ مرزهایِ روشن بدونِ از دست دادنِ متانتت",
        "guarding your heart with cool distance when gentle warmth would heal more deeply",
        "پناه گرفتن پشتِ سردی و فاصله در جایی که اندکی گرما عمیق‌تر التیام می‌بخشد",
    ),
    "King of Swords": (
        "clear judgment, principled truth, and leading with calm fairness and sharp insight",
        "داوریِ روشن، حقیقت‌مداری و تصمیم‌گیری با انصافِ آرام و بینشِ ژرف",
        "leaning too hard on cold logic while overlooking the human feelings in the room",
        "تکیهٔ بیش از اندازه بر منطقِ خشک و نادیده گرفتنِ احساساتِ انسانیِ پیرامونت",
    ),

    # --- 14 PENTACLES (سکه‌ها) ---
    "Ace of Pentacles": (
        "a golden seed of real opportunity, grounded prosperity, and a tangible new beginning",
        "دانه‌ای زرین از فرصتی واقعی، برکتِ پایدار و آغازی ملموس و استوار",
        "hesitating to plant a promising seed or needing more grounded planning before starting",
        "درنگ در کاشتنِ دانه‌ای پرامید یا نیاز به برنامه‌ریزیِ استوارتر پیش از آغاز",
    ),
    "Two of Pentacles": (
        "graceful balance amid shifting priorities and staying light on your feet",
        "توازنِ هوشمندانه در میانِ کارهایِ گوناگون و حفظِ آرامش در تغییرِ اولویت‌ها",
        "juggling too many obligations at once and needing to simplify your schedule",
        "به‌دوش کشیدنِ کارهایِ بیش از اندازه و نیاز به ساده‌تر کردنِ برنامه‌ات",
    ),
    "Three of Pentacles": (
        "skilled craftsmanship, warm teamwork, and building something lasting with trusted allies",
        "استادکاریِ دقیق، همکاریِ صمیمانه و ساختنِ اثری ماندگار در کنارِ همراهانِ قابل‌اعتماد",
        "misaligned teamwork asking for clearer roles and honest respect for each craft",
        "ناهماهنگی در همکاری که به روشن‌تر شدنِ نقش‌ها و ارج نهادن به هنرِ هر فرد نیاز دارد",
    ),
    "Four of Pentacles": (
        "steady security and protecting what you built while remembering not to close your hand too tightly",
        "امنیتِ استوار و پاسداری از دستاوردهایت، در حالی که به یاد داری دستت را بیش از حد بسته نگه نداری",
        "loosening fear-driven grip and trusting that generosity invites fresh flow",
        "گشودنِ دلبستگیِ برخاسته از ترس و اعتماد به اینکه بخشش جریانِ تازه می‌آورد",
    ),
    "Five of Pentacles": (
        "quiet reassurance that warm shelter and helping hands are closer than the winter chill makes them look",
        "اطمینانِ آرام از اینکه پناهِ گرم و دست‌هایِ یاری‌گر بسیار نزدیک‌تر از آن‌اند که در سرمایِ زمستان به نظر می‌رسند",
        "coming in from the cold, accepting support, and watching hard times begin to thaw",
        "بازگشت به گرما، پذیرفتنِ همراهی و آب شدنِ یخِ روزهایِ دشوار",
    ),
    "Six of Pentacles": (
        "generous reciprocity, balanced giving and receiving, and sharing abundance fairly",
        "بخششِ دادگرانه، توازن میانِ دادن و گرفتن و تقسیمِ برکت با دلی گشاده",
        "noticing an uneven exchange and making sure your generosity also honors your own needs",
        "دیدنِ نابرابری در دادوستد و اطمینان از اینکه بخشندگی‌ات نیازهایِ خودت را هم پاس می‌دارد",
    ),
    "Seven of Pentacles": (
        "patient tending, pausing like a wise gardener to measure how deeply your roots have grown",
        "صبرِ باغبانِ خردمند و درنگ کردن برایِ سنجیدنِ عمقِ ریشه‌ها و ثمرهٔ تلاش‌هایت",
        "doubting slow progress right before the harvest is finally ready to ripen",
        "تردید در پیشرفتِ آرامِ کارها درست پیش از آنکه ثمره‌اش به بار بنشیند",
    ),
    "Eight of Pentacles": (
        "devoted mastery, patient craft, and quiet daily care turning skill into art",
        "استادکاریِ پیگیر، هنرِ صبورانه و دقتِ روزانه‌ای که مهارت را به شاهکار تبدیل می‌کند",
        "perfectionism or losing joy in the details when stepping back restores perspective",
        "کمال‌گراییِ خسته‌کننده یا گم کردنِ لذتِ کار در جزئیات، در حالی که کمی فاصله دیدت را تازه می‌کند",
    ),
    "Nine of Pentacles": (
        "graceful independence, refined abundance, and enjoying the serene garden you cultivated yourself",
        "استقلالِ باوقار، برکتِ دلنشین و لذت بردن از باغِ آرامی که با دست‌هایِ خودت پرورانده‌ای",
        "working endlessly without pausing to savor the beauty and freedom you have already earned",
        "تلاشِ بی‌پایان بدونِ مکث برایِ چشیدنِ زیبایی و آزادی‌ای که پیش‌تر به دست آورده‌ای",
    ),
    "Ten of Pentacles": (
        "enduring legacy, deep roots, and shared prosperity passed warmly across generations",
        "میراثِ ماندگار، ریشه‌هایِ استوار و برکتی که با گرما میانِ عزیزانت جاری می‌شود",
        "rethinking old family expectations so your own sense of home feels genuinely yours",
        "بازنگری در انتظارهایِ کهنه تا معنایِ خانه و آرامش واقعاً از آنِ خودت باشد",
    ),
    "Page of Pentacles": (
        "grounded curiosity, eager learning, and planting a practical plan with quiet care",
        "کنجکاویِ استوار، اشتیاقِ یادگیری و کاشتنِ برنامه‌ای عملی با دقت و آرامش",
        "good intentions waiting to turn from notes on paper into one steady daily habit",
        "نیت‌هایِ نیکو که هنوز در انتظارند از خیال به یک گامِ عملی و روزانه تبدیل شوند",
    ),
    "Knight of Pentacles": (
        "unshakable reliability, steady patience, and arriving safely through consistent daily steps",
        "استواریِ بی‌تزلزل، شکیباییِ آرام و رسیدنِ مطمئن با گام‌هایِ پیوستهٔ روزانه",
        "falling into a dull routine or forgetting to leave room for fresh inspiration",
        "فرورفتن در تکراری خسته‌کننده یا فراموش کردنِ گشودنِ پنجره به رویِ الهامِ تازه",
    ),
    "Queen of Pentacles": (
        "warm practicality, abundant care, and turning any space into a grounded sanctuary",
        "مهربانیِ عملی، برکتِ پرمهر و تبدیل کردنِ هر فضا به پناهگاهی گرم و استوار",
        "caring for everyone around you while forgetting to nourish your own body and calm",
        "مراقبت از همهٔ اطرافیان در حالی که تغذیه و آرامشِ خودت را از یاد برده‌ای",
    ),
    "King of Pentacles": (
        "steady craftsmanship, patient stewardship, and lasting material abundance",
        "مهارتِ استوار، تدبیرِ صبورانه و برکت و فراوانیِ پایدار",
        "clinging too tightly to status or comfort instead of trusting your quiet resourcefulness",
        "دلبستگیِ بیش از حد به امنیتِ بیرونی به جایِ اعتماد به توانِ استوارِ درونت",
    ),
}


# Curated Pre-Islamic Persian heritage & Hasti deck pairs (32 rich pairs)
HERITAGE_PAIRS: List[Tuple[str, str]] = [
    (
        "The sacred fire of Azar glows softly across your spread, reminding you that warmth and truth outlast every shadow.",
        "آتشِ سپندِ آذر بر چیدمانِ تو می‌تابد و یادآوری می‌کند که گرما و راستی از هر سایه‌ای ماندگارترند.",
    ),
    (
        "Walk in harmony with Asha — when your thoughts, words, and deeds align, the right path opens naturally before you.",
        "هم‌گام با اشا گام بردار — هرگاه اندیشه، گفتار و کردارِ تو هم‌راستا شوند، راهِ درست خودبه‌خود پیشِ رویت گشوده می‌شود.",
    ),
    (
        "Like the ancient Simurgh watching from Mount Damavand, a wider perspective now lifts you above small daily worries.",
        "همچون سیمرغِ کهن بر فرازِ دماوند، نگاهی گسترده‌تر اکنون تو را از نگرانی‌هایِ کوچکِ روزمره فراتر می‌برد.",
    ),
    (
        "Anahita blesses the flowing waters of your heart, inviting gentle healing, clear feeling, and emotional renewal.",
        "آناهیتا آب‌هایِ جاریِ دلت را برکت می‌دهد و تو را به التیامِ آرام، احساسِ شفاف و طراوتِ دوباره می‌خواند.",
    ),
    (
        "The Three Sacred Fires illuminate your reading: Farnbag brings wisdom from the past, Gushnasp strengthens your courage today, and Burzen-Mihr lights your future harvest.",
        "سه آتشِ سپند فالِ تو را روشن می‌کنند: آذر فرنبغ خردِ گذشته را می‌آورد، آذر گشنسب شجاعتِ امروزت را استوار می‌سازد و آذر برزین‌مهر برکتِ آینده‌ات را می‌تاباند.",
    ),
    (
        "Before the stone columns of Persepolis, patience and craftsmanship build a legacy that endures across centuries.",
        "در برابرِ ستون‌هایِ استوارِ تخت جمشید، شکیبایی و استادکاری میراثی می‌سازند که در گذرِ سده‌ها پایدار می‌ماند.",
    ),
    (
        "You are cultivating your own Pairidaeza — a serene inner garden where beauty, balance, and quiet abundance take root.",
        "تو در حالِ پروراندنِ پردیسِ درونیِ خودت هستی — باغی آرام که در آن زیبایی، توازن و برکتِ بی‌هیاهو ریشه می‌دواند.",
    ),
    (
        "Like a gleaming golden Daric placed gently in your palm, a tangible opportunity now asks for wise and steady care.",
        "همچون دریکِ زرینی که به آرامی در کفِ دستت نهاده شده، فرصتی ملموس اکنون نیازمندِ تدبیر و مراقبتِ استوارِ توست.",
    ),
    (
        "Tend the flame inside your Atashdan with patience; quiet devotion keeps the fire alive far longer than sudden haste.",
        "از شعلهٔ آتشدانِ درونت با شکیبایی پاسداری کن؛ مهر و پیگیریِ آرام آتش را بسیار بیشتر از شتابِ آنی زنده نگه می‌دارد.",
    ),
    (
        "The curved Boteh motif whispers of resilience — bending gracefully in the wind without ever breaking your core.",
        "نقشِ بته‌جقه از تاب‌آوری زمزمه می‌کند — نرم شدن در برابرِ باد بدونِ آنکه استواریِ درونت بشکند.",
    ),
    (
        "Just as Nowruz returns after the longest winter, a fresh season of warmth and renewal is already knocking at your door.",
        "درست همان‌گونه که نوروز پس از طولانی‌ترین زمستان بازمی‌گردد، فصلی تازه از گرما و نوزایی اکنون بر درِ تو می‌کوبد.",
    ),
    (
        "Mithra keeps watch over honest promises; stand by your word today and trust that loyalty will return to you multiplied.",
        "میترا پاسدارِ پیمان‌هایِ راستین است؛ امروز بر سرِ عهدت بمان و باور داشته باش که وفاداری چندبرابر به سویِ تو بازمی‌گردد.",
    ),
    (
        "Like the winged Faravahar reminding you to choose light over fear, your next decision carries quiet spiritual weight.",
        "همچون فروهرِ بال‌گشوده که تو را به برگزیدنِ نور به جایِ ترس می‌خواند، تصمیمِ بعدیِ تو وزنی آرام و ژرف دارد.",
    ),
    (
        "In the spirit of the Shahnameh, true heroism here is not loudness or pride, but steady courage in a testing hour.",
        "به رسمِ شاهنامه، پهلوانیِ راستین در اینجا هیاهو و غرور نیست، بلکه شجاعتِ آرام و استوار در لحظهٔ آزمون است.",
    ),
    (
        "Welcome back to the candlelit table of Hasti Tarot. Take a slow breath and let these cards speak gently to your heart.",
        "به میزِ شمع‌افروختهٔ تاروت هستی خوش آمدی. نفسی آرام بکش و بگذار این کارت‌ها با مهربانی با دلت سخن بگویند.",
    ),
    (
        "The Farnbag card indicates that you are in a period of harmony and calm, and that you have the ability to create the life you desire.",
        "کارت آذر فرنبغ نشان می‌دهد که در دوره‌ای از صلح و آرامش به سر می‌بری و تواناییِ آن را داری که زندگیِ دلخواهت را بیافرینی.",
    ),
    (
        "The Gushnasp card encourages you to use your inner strength and courage to overcome any obstacles that come your way.",
        "کارت آذر گشنسب تو را دلگرم می‌کند که از توان و شجاعتِ درونی‌ات برایِ گذر از هر مانعی در مسیرت بهره ببری.",
    ),
    (
        "The Burzen-Mihr card reveals that patient daily work and honest collaboration will soon bring a rich harvest.",
        "کارت آذر برزین‌مهر آشکار می‌کند که تلاشِ صبورانهٔ روزانه و همکاریِ صادقانه به‌زودی ثمره‌ای پربرکت به بار می‌آورد.",
    ),
    (
        "When Fire and Water meet in your spread, steam rises — passion and deep emotion are teaching each other balance.",
        "وقتی آتش و آب در چیدمانِ تو به هم می‌رسند، کیمیایی تازه شکل می‌گیرد — شور و احساسِ عمیق به یکدیگر توازن می‌آموزند.",
    ),
    (
        "Double Fire amplifies your reading with unmistakable warmth, courage, and the spark to act without hesitation.",
        "هم‌نشینیِ دو عنصرِ آتش، فالِ تو را با گرمایی آشکار، شجاعت و جرقه‌ای برایِ اقدامِ بی‌درنگ دوچندان می‌کند.",
    ),
    (
        "Air and Fire feed each other brightly here, turning a clear idea into swift, inspired movement.",
        "باد و آتش در اینجا یکدیگر را شعله‌ور می‌کنند و اندیشه‌ای روشن را به حرکتی سریع و الهام‌بخش تبدیل می‌سازند.",
    ),
    (
        "Water and Earth nurture one another gently, giving your heartfelt dreams solid ground in which to bloom.",
        "آب و خاک در کنارِ هم به نرمی یکدیگر را می‌پرورانند و برایِ رؤیاهایِ دلت زمینی استوار جهتِ شکوفایی فراهم می‌کنند.",
    ),
    (
        "Air and Earth bring a thoughtful tension — vision wants to fly while patience asks you to check every step on the ground.",
        "باد و خاک تنشی اندیشمندانه می‌آورند — خیال می‌خواهد پر بکشد، در حالی که شکیبایی از تو می‌خواهد هر گام را بر زمین استوار کنی.",
    ),
    (
        "Notice how many Major Arcana cards appeared today: this moment is not ordinary; it marks a turning point in your wider story.",
        "به حضورِ پررنگِ کارت‌هایِ آرکانای کبیر توجه کن: این لحظه ساده و گذرا نیست، بلکه نقطهٔ عطفی در داستانِ بزرگ‌ترِ زندگیِ توست.",
    ),
    (
        "With Cups flowing strongly across your reading, your heart and relationships are asking for tender honesty above all.",
        "با حضورِ پررنگِ جام‌ها در فالِ تو، دل و پیوندهایت بیش از هر چیز نیازمندِ صداقتی مهربان هستند.",
    ),
    (
        "The presence of Wands signals creative momentum — trust the fire rising inside you and let curiosity lead.",
        "حضورِ عصاها نشانهٔ شتاب و خلاقیت است — به آتشی که در درونت زبانه می‌کشد اعتماد کن و بگذار کنجکاوی راهبرت باشد.",
    ),
    (
        "Swords dominate this spread, inviting clear thought, truthful boundaries, and releasing worries that only live in the mind.",
        "شمشیرها در این چیدمان چیره‌اند و تو را به اندیشهٔ روشن، مرزهایِ صادقانه و رها کردنِ نگرانی‌هایِ ذهنی فرامی‌خوانند.",
    ),
    (
        "Pentacles anchor your spread in steady craft, patience, and real steps you can touch and build today.",
        "سکه‌ها چیدمانِ تو را بر پایهٔ مهارتِ استوار، شکیبایی و گام‌هایِ ملموسِ امروز محکم می‌کنند.",
    ),
    (
        "A reversed card is never a curse; it simply invites you to look inward and notice where energy has paused or turned shy.",
        "کارتِ وارونه هرگز نشانهٔ بدشگونی نیست؛ تنها تو را دعوت می‌کند به درون بنگری و ببینی انرژی در کجا مکث کرده یا پنهان مانده است.",
    ),
    (
        "Take this reflection with you tonight: what gentle truth already feels lighter the moment you admit it to yourself?",
        "این پرسش را امشب با خود همراه کن: کدام حقیقتِ آرام همین که با خودت در میانش بگذاری سبک‌تر می‌شود؟",
    ),
    (
        "In the quiet glow of candlelight, remember that the cards are a mirror, not a prison — your own choice writes tomorrow.",
        "در پرتوِ آرامِ شمع به یاد داشته باش که کارت‌ها آینه‌اند، نه قفس — این انتخابِ خودِ توست که فردا را می‌نویسد.",
    ),
    (
        "Let the calm warmth of this reading stay with you as you step gently into your next chapter.",
        "بگذار گرمایِ آرامِ این فال با تو بماند، آن‌گاه که با طمأنینه پا به فصلِ تازهٔ زندگی‌ات می‌گذاری.",
    ),
]


# Hand-crafted flagship 3-card reading paragraphs (matching our gold reference quality!)
FLAGSHIP_READINGS: List[Tuple[str, str]] = [
    (
        "The Two of Cups appears in your past, reminding you of a deep mutual bond built on trust and open-hearted affection. Right now, Strength invites you to meet your emotions with quiet courage and gentle patience rather than force. Ahead, The Sun promises warmth, clarity, and joyful renewal — let your heart step into the light without fear.",
        "کارت دوِ جام در گذشتهٔ تو نشسته و یادآور پیوندی عمیق و دوطرفه است که بر پایهٔ اعتماد و دلی گشوده شکل گرفته. در حال حاضر، کارت قدرت تو را دعوت می‌کند که به جای زور و فشار، با شجاعتی آرام و صبری مهربان به استقبال احساساتت بروی. و پیشِ رویت، خورشید نوید گرما، روشنی و جانی تازه می‌دهد — بی‌هراس بگذار قلبت قدم در نور بگذارد.",
    ),
    (
        "With The Tower reversed, you have been quietly holding back a change you already know is necessary, hoping to avoid disruption. The Seven of Swords warns against hiding your true feelings from yourself or rushing into clever shortcuts. Pause and listen to The Hermit: a brief season of solitude and honest inner reflection will show you the wisest path forward.",
        "با کارت برجِ وارونه، مدتی است در سکوت جلوی تغییری را گرفته‌ای که در دل خود می‌دانی ناگزیر است، فقط به امید آنکه از آشفتگی دور بمانی. کارت هفتِ شمشیر هشدار می‌دهد که احساسات واقعی‌ات را از خودت پنهان نکنی و دنبال میان‌برهای زیرکانه نروی. لحظه‌ای مکث کن و به ندای گوشه‌نشین گوش بسپار: کمی خلوت و درنگِ صادقانه با خود، خردمندانه‌ترین راهِ پیشِ رو را به تو نشان خواهد داد.",
    ),
    (
        "The King of Pentacles grounds your work in steady craftsmanship, patience, and material abundance. Together with the Three of Wands, your earlier efforts are finally reaching distant horizons and opening new doors. Now the Ace of Wands sparks a fresh wave of creative fire — trust your vision and take the bold first step.",
        "کارت شاهِ سکه کار و مسیرت را بر پایهٔ مهارتِ استوار، شکیبایی و برکت و فراوانیِ مادی محکم می‌کند. در کنار سه‌عصا، تلاش‌های گذشته‌ات سرانجام به افق‌های دورتر می‌رسند و درهای تازه‌ای به رویت می‌گشایند. و اکنون تکِ عصا جرقه‌ای تازه از آتشِ آفرینش در جانت می‌زند — به بینشت اعتماد کن و نخستین گامِ جسورانه را بردار.",
    ),
    (
        "The High Priestess sits quietly at the heart of your question, reminding you that you already sense the answer beneath the surface. Beside her, Four of Swords asks you to rest your tired mind instead of forcing a decision tonight. Soon, The Star rises over your horizon with gentle hope and quiet healing.",
        "کارت کاهنه اعظم به آرامی در مرکزِ پرسشِ تو نشسته و یادآوری می‌کند که پاسخ را پیش‌تر در لایه‌هایِ عمیق‌ترِ دلت حس کرده‌ای. در کنارش، چهارِ شمشیر از تو می‌خواهد به جایِ فشار آوردن برایِ تصمیم‌گیریِ امشب، به ذهنِ خسته‌ات استراحت بدهی. به‌زودی ستاره با امیدی آرام و التیامی لطیف بر افقِ تو طلوع می‌کند.",
    ),
    (
        "In the past, Five of Cups shows you lingered over a loss that still stung your heart. Right now, Temperance gently mixes patience and grace so your inner balance returns piece by piece. Looking ahead, Ten of Cups brings lasting emotional harmony and the warm feeling of truly belonging.",
        "در گذشته، کارت پنجِ جام نشان می‌دهد که مدتی کنارِ اندوهی مانده‌ای که هنوز دلت را می‌آزرد. اکنون، کارت اعتدال به آرامی شکیبایی و لطافت را در هم می‌آمیزد تا تعادلِ درونت ذره‌ذره بازگردد. و در پیشِ رو، دَهِ جام هماهنگیِ پایدارِ عاطفی و حسِ دلنشینِ تعلق را به خانه‌ات می‌آورد.",
    ),
    (
        "Eight of Swords reversed signals that an old mental cage is finally losing its grip on you. Paired with Ace of Swords upright, a crisp flash of honesty helps you name what you truly want without hesitation. Follow the Fool's quiet curiosity and step lightly onto the new road waiting ahead.",
        "کارت هشتِ شمشیرِ وارونه خبر می‌دهد که قفسِ ذهنیِ کهنه‌ای سرانجام چنگالش را از تو رها می‌کند. در کنارِ تکِ شمشیرِ راست، درخششی شفاف از صداقت به تو کمک می‌کند بی‌درنگ نامِ خواستِ واقعی‌ات را بر زبان بیاوری. کنجکاویِ آرامِ ابله را دنبال کن و سبک‌بال پا در راهِ تازه‌ای بگذار که پیشِ رویت گشوده است.",
    ),
    (
        "Three of Pentacles highlights the value of skilled teamwork and sharing your craft with people who respect your care. Right now, Seven of Pentacles asks for a gardener's patience while your roots deepen beneath the soil. Trust that Nine of Pentacles waits ahead with quiet independence and well-earned abundance.",
        "کارت سه سکه ارزشِ همکاریِ هنرمندانه و شریک شدنِ مهارتت را با کسانی که دقتت را ارج می‌نهند پررنگ می‌کند. اکنون، هفتِ سکه صبرِ باغبانی خردمند را از تو می‌طلبد تا ریشه‌هایت در خاک ژرف‌تر شوند. مطمئن باش که نُهِ سکه با استقلالِ باوقار و برکتی به‌حق چشم‌به‌راهِ توست.",
    ),
    (
        "The Moon brings vivid dreams and unanswered questions to your evening, inviting you to walk slowly instead of jumping to conclusions. With Two of Swords in the present, take a quiet breath and weigh both sides without letting outside voices rush you. Once the mist lifts, Justice restores clear truth and fair balance.",
        "کارت ماه رؤیاهایِ زنده و پرسش‌هایِ بی‌پاسخ را به شبت می‌آورد و تو را دعوت می‌کند به جایِ شتاب در نتیجه‌گیری، آهسته گام برداری. با دوِ شمشیر در زمانِ حال، نفسی آرام بکش و هر دو سو را بسنج، بی‌آنکه هیاهویِ بیرون تو را به عجله بیندازد. همین که مه کنار برود، عدالت حقیقتِ شفاف و توازنِ دادگرانه را بازمی‌گرداند.",
    ),
    (
        "Knight of Wands rushes into your reading with blazing enthusiasm and the urge to leap right away. Yet Queen of Pentacles gently anchors that fire, reminding you to tend practical details and nourish your own calm. Together they lead toward Six of Wands — proud recognition earned through both passion and care.",
        "کارت شهسوارِ عصا با انگیزه‌ای شعله‌ور و شوقِ جهشِ فوری واردِ فالِ تو می‌شود. با این حال، ملکه سکه به نرمی این آتش را استوار می‌کند و یادآوری می‌نماید که از جزئیاتِ عملی و آرامشِ خودت غافل نشوی. این دو در کنار هم تو را به ششِ عصا می‌رسانند — سربلندی و پیروزی‌ای که هم از شور و هم از دقت زاده شده است.",
    ),
    (
        "The Hanged Man asks you to pause willingly and look at this situation from a completely fresh angle. Beside it, Six of Swords confirms you are already crossing away from rough waters toward a quieter shore. Let The World remind you that a meaningful chapter is coming full circle with grace.",
        "کارت مرد به دار آویخته از تو می‌خواهد با میلِ خود مکث کنی و این ماجرا را از زاویه‌ای کاملاً تازه ببینی. در کنارش، ششِ شمشیر گواهی می‌دهد که پیش‌تر گذر از آب‌هایِ ناآرام به سویِ ساحلی آرام‌تر را آغاز کرده‌ای. بگذار جهان به تو یادآوری کند که فصلی ارزشمند با وقار به کمال می‌رسد.",
    ),
    (
        "Ten of Wands reversed whispers that it is finally safe to set down burdens that were never meant for your shoulders alone. In the present, Queen of Cups invites you to treat your own heart with the same deep kindness you offer everyone else. Ahead, Four of Wands promises warm celebration and a peaceful sense of home.",
        "کارت دَهِ عصایِ وارونه زمزمه می‌کند که سرانجام زمانِ آن رسیده بارهایی را که هرگز قرار نبود به تنهایی بر دوش بکشی زمین بگذاری. در زمانِ حال، ملکه جام تو را دعوت می‌کند با دلِ خودت همان مهربانیِ ژرفی را داشته باشی که نثارِ دیگران می‌کنی. و در پیشِ رو، چهارِ عصا نوید جشنِ گرم و آرامشِ خانه را می‌دهد.",
    ),
    (
        "The Lovers brings a heartfelt choice into focus — not just between options outside you, but about honoring your own truth. With The Magician beside it, every skill and spark you need to shape this path is already resting in your hands. Move forward with The Chariot's steady resolve and do not look back in doubt.",
        "کارت عشاق انتخابی برخاسته از دل را پیشِ چشمت می‌گذارد — نه فقط میانِ گزینه‌هایِ بیرونی، بلکه دربارهٔ وفاداری به حقیقتِ خودت. در کنارِ مُغِ آذر، تمامِ مهارت و جرقه‌ای که برایِ ساختنِ این مسیر لازم داری همین حالا در دست‌هایِ توست. با عزمِ استوارِ ارابه پیش برو و با تردید به پشت سر نگاه نکن.",
    ),
    (
        "Nine of Swords shows that late-night worries have been circling in your thoughts louder than reality deserves. Listen to The Empress right now: step back into warmth, beauty, and simple physical comfort to quiet your mind. Soon, Ace of Pentacles places a grounded, golden beginning right in front of you.",
        "کارت نُهِ شمشیر نشان می‌دهد که نگرانی‌هایِ شبانه در ذهنت بلندتر از اندازهٔ واقعی‌شان چرخیده‌اند. اکنون به ندایِ ملکه گوش بسپار: به گرما، زیبایی و آسایشِ سادهٔ تن بازگرد تا ذهنت آرام بگیرد. به‌زودی تکِ سکه آغازی زرین و استوار را درست پیشِ رویت می‌گذارد.",
    ),
    (
        "Eight of Cups reflects a quiet courage — walking away from something familiar because your soul longs for deeper meaning. In the center, Wheel of Fortune turns gently in your favor, shifting old patterns into fresh timing. Ahead, Ace of Cups overflows with emotional renewal and an open heart.",
        "کارت هشتِ جام بازتابِ شجاعتی آرام است — گذشتن از چیزی آشنا به این دلیل که جانت در پیِ معنایی ژرف‌تر است. در مرکزِ فال، چرخ بخت به آرامی به سودِ تو می‌چرخد و الگوهایِ کهنه را به زمان‌بندیِ تازه پیوند می‌زند. و پیشِ رویت، تکِ جام با طراوتِ عاطفی و قلبی گشوده سرریز می‌شود.",
    ),
    (
        "The Devil reversed marks a liberating moment: an old habit or quiet fear is finally losing its power over your choices. Paired with Queen of Swords, clear boundaries and honest self-respect protect your new freedom. Step forward under Judgement's bright call and forgive the version of yourself who did not know better yet.",
        "کارت شیطانِ وارونه لحظه‌ای رهایی‌بخش را رقم می‌زند: عادتی کهنه یا ترسی پنهان سرانجام تسلطش را بر انتخاب‌هایت از دست می‌دهد. در کنارِ ملکه شمشیر، مرزهایِ روشن و احترامِ صادقانه به خود از این آزادیِ تازه پاسداری می‌کنند. با ندایِ روشنِ داوری پیش برو و نسخهٔ پیشینِ خودت را که هنوز این آگاهی را نداشت ببخش.",
    ),
    (
        "Page of Pentacles arrives with grounded curiosity and the quiet excitement of learning something new. Beside it, Eight of Pentacles encourages steady daily craft rather than chasing overnight miracles. In time, Ten of Pentacles rewards that devotion with lasting security and deep roots.",
        "کارت پیکِ سکه با کنجکاویِ استوار و شوقِ آرامِ آموختنِ مهارتی تازه از راه می‌رسد. در کنارش، هشتِ سکه تو را به پیگیریِ صبورانهٔ روزانه به جایِ انتظار برایِ معجزهٔ یک‌شبه دلگرم می‌کند. در گذرِ زمان، دَهِ سکه پاسخِ این دلبستگی و پشتکار را با امنیتِ پایدار و ریشه‌هایِ استوار می‌دهد.",
    ),
]


# Varied natural single-card & multi-card sentence templates (all strictly صمیمیِ ادبی & TTS-ready!)
UP_TEMPLATES: List[Tuple[str, str]] = [
    (
        "The {en} card appears upright today, bringing {en_t}.",
        "کارت {fa} امروز به صورتِ راست آشکار می‌شود و {fa_t} را با خود می‌آورد.",
    ),
    (
        "{en} invites you to welcome {en_t} with an open heart.",
        "کارت {fa} تو را دعوت می‌کند با دلی گشوده به استقبالِ {fa_t} بروی.",
    ),
    (
        "In your reading, {en} highlights {en_t} as your quiet guide right now.",
        "در فالِ تو، کارت {fa} بر {fa_t} به عنوانِ راهنمایِ آرامِ اکنونت نور می‌تاباند.",
    ),
    (
        "Trust the message of {en}: this chapter asks for {en_t}.",
        "به پیامِ کارت {fa} اعتماد کن: این فصل از زندگی‌ات نیازمندِ {fa_t} است.",
    ),
]

REV_TEMPLATES: List[Tuple[str, str]] = [
    (
        "With {en} reversed, pause gently and notice {en_t}.",
        "با کارت {fa} به صورتِ وارونه، لحظه‌ای به آرامی مکث کن و مراقبِ {fa_t} باش.",
    ),
    (
        "{en} reversed tenderly warns against {en_t}.",
        "کارت {fa_rev} با مهربانی دربارهٔ {fa_t} هشدار می‌دهد.",
    ),
    (
        "Seeing {en} reversed invites honest inner reflection around {en_t}.",
        "دیدنِ کارت {fa} به صورتِ وارونه تو را به درنگی صادقانه دربارهٔ {fa_t} فرامی‌خواند.",
    ),
    (
        "When {en} turns reversed in your spread, it highlights {en_t} so you can restore balance.",
        "وقتی کارت {fa} در چیدمانت وارونه می‌نشیند، {fa_t} را نشان می‌دهد تا بتوانی تعادل را بازگردانی.",
    ),
]

SPREAD_OPENERS: List[Tuple[str, str]] = [
    (
        "In the past position, {en} {or_en} points to {en_t}.",
        "در جایگاهِ گذشته، کارت {fa}{or_fa} به {fa_t} اشاره می‌کند.",
    ),
    (
        "Your story begins with {en} {or_en}, reflecting {en_t}.",
        "داستانِ این فال با کارت {fa}{or_fa} آغاز می‌شود و بازتابی از {fa_t} است.",
    ),
    (
        "Looking back, {en} {or_en} reminds you of {en_t}.",
        "در نگاهی به گذشته، کارت {fa}{or_fa} یادآورِ {fa_t} است.",
    ),
    (
        "First, {en} {or_en} sets the foundation through {en_t}.",
        "نخست، کارت {fa}{or_fa} پایهٔ ماجرا را با {fa_t} روشن می‌سازد.",
    ),
]

SPREAD_MIDDLES: List[Tuple[str, str]] = [
    (
        "Right now, {en} {or_en} calls your attention to {en_t}.",
        "در زمانِ حال، کارت {fa}{or_fa} نگاهِ تو را به سویِ {fa_t} می‌کشاند.",
    ),
    (
        "At the heart of the spread, {en} {or_en} invites you to notice {en_t}.",
        "در قلبِ چیدمان، کارت {fa}{or_fa} تو را دعوت می‌کند به {fa_t} توجه کنی.",
    ),
    (
        "Today, {en} {or_en} sits before you, weaving {en_t} into your path.",
        "امروز، کارت {fa}{or_fa} پیشِ رویت نشسته و {fa_t} را در مسیرت می‌تند.",
    ),
    (
        "In the present moment, {en} {or_en} speaks clearly of {en_t}.",
        "در لحظهٔ کنونی، کارت {fa}{or_fa} به روشنی از {fa_t} سخن می‌گوید.",
    ),
]

SPREAD_CLOSERS: List[Tuple[str, str]] = [
    (
        "Ahead, {en} {or_en} opens the horizon toward {en_t} — trust your steady next step.",
        "در پیشِ رو، کارت {fa}{or_fa} افق را به سویِ {fa_t} می‌گشاید — به گامِ استوارِ بعدی‌ات اعتماد کن.",
    ),
    (
        "Finally, {en} {or_en} guides your outcome through {en_t}, lighting the way forward.",
        "در پایان، کارت {fa}{or_fa} سرانجامِ راه را با {fa_t} هدایت می‌کند و مسیرِ پیشِ رویت را روشن می‌سازد.",
    ),
    (
        "As your closing takeaway, let {en} {or_en} anchor you in {en_t}.",
        "به عنوانِ پیامِ پایانی، بگذار کارت {fa}{or_fa} تو را بر {fa_t} استوار نگه دارد.",
    ),
    (
        "Looking ahead, {en} {or_en} promises {en_t} when you move with honest awareness.",
        "در آینده، کارت {fa}{or_fa} نویدِ {fa_t} می‌دهد، هرگاه با آگاهیِ صادقانه گام برداری.",
    ),
]


def format_translategemma_example(en_text: str, fa_text: str, category: str) -> dict:
    """Format in TranslateGemma-4B's clean chat prompt so QLoRA matches inference 1:1."""
    user_prompt = (
        "You are a professional English (en) to Persian (fa) translator. "
        "Your goal is to accurately convey the meaning and nuances of the original English text "
        "while adhering to Persian grammar, vocabulary, and cultural sensitivities. "
        "Produce only the Persian translation, without any additional explanations or commentary.\n\n"
        "Please translate the following English text into Persian:\n\n"
        f"{en_text}"
    )
    return {
        "category": category,
        "en": en_text,
        "fa": clean_fa(fa_text),
        "messages": [
            {"role": "user", "content": user_prompt},
            {"role": "assistant", "content": clean_fa(fa_text)},
        ],
    }


def validate_pairs(pairs: List[dict], expected_fa_names: List[str]) -> dict:
    forbidden_words = [
        "فنجان", "پنتاکل", "واند", "چوبدستی", "چوب‌دستی", "معکوس",
        "مدیریت کنید", "لطفاً", "شما", "بهت", "برات", "می‌شه", "میکنه", "میده", "داره",
    ]
    bad_arabic = 0
    bad_words = []
    all_fa = "\n".join(p["fa"] for p in pairs)

    for idx, p in enumerate(pairs):
        fa = p["fa"]
        if "\u064a" in fa or "\u0643" in fa:
            bad_arabic += 1
        for fw in forbidden_words:
            if re.search(rf"(?<!\w){re.escape(fw)}(?!\w)", fa):
                bad_words.append((idx, fw, fa[:80]))

    missing_cards = [nm for nm in expected_fa_names if nm not in all_fa]
    return {
        "total_pairs": len(pairs),
        "bad_arabic_chars": bad_arabic,
        "forbidden_hits": bad_words,
        "missing_card_names": missing_cards,
    }


def main() -> None:
    rng = random.Random(20261220)
    cards_doc = json.loads(CARDS_PATH.read_text(encoding="utf-8"))
    cards = cards_doc["cards"]

    card_records = []
    for c in cards:
        en_nm = short_en_name(c["name_en"])
        fa_nm = short_fa_name(c["name_fa"])
        if en_nm not in CARD_THEMES:
            raise KeyError(f"Missing curated theme for card: {en_nm}")
        en_up, fa_up, en_rev, fa_rev = CARD_THEMES[en_nm]
        card_records.append({
            "id": c["id"],
            "en": en_nm,
            "fa": fa_nm,
            "en_up": en_up,
            "fa_up": clean_fa(fa_up),
            "en_rev": en_rev,
            "fa_rev": clean_fa(fa_rev),
        })

    pairs: List[dict] = []

    # 1. All 78 cards Upright + Reversed (156 pairs)
    for i, rec in enumerate(card_records):
        en_tpl, fa_tpl = UP_TEMPLATES[i % len(UP_TEMPLATES)]
        pairs.append(format_translategemma_example(
            en_tpl.format(en=rec["en"], en_t=rec["en_up"]),
            fa_tpl.format(fa=rec["fa"], fa_t=rec["fa_up"]),
            "card_upright",
        ))
        en_rtpl, fa_rtpl = REV_TEMPLATES[i % len(REV_TEMPLATES)]
        pairs.append(format_translategemma_example(
            en_rtpl.format(en=rec["en"], en_t=rec["en_rev"]),
            fa_rtpl.format(fa=rec["fa"], fa_rev=with_reversed_fa(rec["fa"]), fa_t=rec["fa_rev"]),
            "card_reversed",
        ))

    # 2. Pre-Islamic Persian heritage & elemental dignity pairs (32 pairs)
    for en_s, fa_s in HERITAGE_PAIRS:
        pairs.append(format_translategemma_example(en_s, fa_s, "persian_heritage"))

    # 3. Hand-crafted flagship 3-card readings (16 pairs)
    for en_s, fa_s in FLAGSHIP_READINGS:
        pairs.append(format_translategemma_example(en_s, fa_s, "flagship_spread"))

    # 4. Diverse composed 3-card reading paragraphs covering all 78 cards naturally (196 pairs)
    for k in range(196):
        c1, c2, c3 = rng.sample(card_records, 3)
        parts_en = []
        parts_fa = []
        slots = [
            (c1, SPREAD_OPENERS[k % len(SPREAD_OPENERS)]),
            (c2, SPREAD_MIDDLES[(k + 1) % len(SPREAD_MIDDLES)]),
            (c3, SPREAD_CLOSERS[(k + 2) % len(SPREAD_CLOSERS)]),
        ]
        for rec, (etpl, ftpl) in slots:
            is_rev = rng.random() < 0.30
            or_en = "reversed" if is_rev else "upright"
            fa_disp = with_reversed_fa(rec["fa"]) if is_rev else rec["fa"]
            en_t = rec["en_rev"] if is_rev else rec["en_up"]
            fa_t = rec["fa_rev"] if is_rev else rec["fa_up"]
            parts_en.append(etpl.format(en=rec["en"], or_en=or_en, en_t=en_t))
            parts_fa.append(ftpl.format(fa=fa_disp, or_fa="", fa_t=fa_t))

        pairs.append(format_translategemma_example(
            " ".join(parts_en),
            " ".join(parts_fa),
            "composed_spread",
        ))

    # Strict automated QA gate
    qa = validate_pairs(pairs, [r["fa"] for r in card_records])
    print("DATASET QA:", json.dumps(qa, ensure_ascii=False))
    if qa["bad_arabic_chars"] > 0 or qa["forbidden_hits"] or qa["missing_card_names"]:
        raise RuntimeError(f"Dataset QA failed: {qa}")

    # Deterministic stratified split (keep 3 flagship + 37 diverse pairs in val = 40 val, 360 train)
    flagships = [p for p in pairs if p["category"] == "flagship_spread"]
    others = [p for p in pairs if p["category"] != "flagship_spread"]
    rng.shuffle(others)

    val_set = flagships[:3] + others[:37]
    train_set = flagships[3:] + others[37:]
    rng.shuffle(train_set)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / "train.jsonl", "w", encoding="utf-8") as f:
        for row in train_set:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(OUT_DIR / "val.jsonl", "w", encoding="utf-8") as f:
        for row in val_set:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    meta = {
        "total": len(pairs),
        "train": len(train_set),
        "val": len(val_set),
        "cards_covered": len(card_records),
        "tone": "صمیمیِ ادبی (Warm Literary 'تو' · Phase 4 Persian TTS Ready)",
        "qa_passed": True,
    }
    (OUT_DIR / "dataset_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Write human-readable preview of diverse samples for Hasti's review
    preview_picks = [
        flagships[0],
        flagships[1],
        flagships[2],
        [p for p in pairs if p["category"] == "persian_heritage"][0],
        [p for p in pairs if p["category"] == "persian_heritage"][4],
        [p for p in pairs if p["category"] == "card_upright"][8],   # Strength
        [p for p in pairs if p["category"] == "card_reversed"][16], # The Tower rev
        [p for p in pairs if p["category"] == "composed_spread"][0],
    ]
    md = [
        "# Step 3.1 — نمونهٔ دیتاستِ فاین‌تیونِ «تاروت هستی» (`صمیمیِ ادبی · آمادهٔ TTS فارسی`)",
        "",
        f"- **تعداد کل جفت‌ها:** `{len(pairs)}` (`{len(train_set)}` آموزش + `{len(val_set)}` ارزیابی)",
        f"- **پوشش کارت‌ها:** `۷۸ / ۷۸` کارت (هر دو حالت راست و وارونه + ۳۲ جفت نمادهای ایران باستان)",
        f"- **بررسی خودکار کیفیت (QA):** `۰` حرف عربی (`ي/ك`) · `۰` واژهٔ ممنوعه (*فنجان، پنتاکل، واند، معکوس، شما*) · `۰` شکسته‌نویسیِ مخربِ TTS",
        "",
    ]
    for i, item in enumerate(preview_picks, 1):
        md.extend([
            f"### نمونهٔ {i} (`{item['category']}`)",
            f"**EN:** {item['en']}",
            "",
            f"**FA:** {item['fa']}",
            "",
        ])
    SAMPLE_REPORT.write_text("\n".join(md), encoding="utf-8")
    print(f"Saved train ({len(train_set)}), val ({len(val_set)}), and sample preview -> {SAMPLE_REPORT}")


if __name__ == "__main__":
    main()
