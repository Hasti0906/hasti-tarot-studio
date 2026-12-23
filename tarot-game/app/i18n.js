/**
 * Hasti Tarot Bilingual Localization Module (English LTR + فارسی RTL)
 *
 * Tone: صمیمیِ ادبی (warm, grounded literary Persian — zero slang, zero Arabic ي/ك, strict ZWNJ نیم‌فاصله).
 */

export const LANG_STORAGE_KEY = "hasti_tarot_lang_v1";

const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];

export function toFaDigits(value) {
  return String(value ?? "").replace(/\d/g, (d) => FA_DIGITS[Number(d)]);
}

export function fmtNum(value, lang = "en") {
  return lang === "fa" ? toFaDigits(value) : String(value ?? "");
}

export function formatJournalDate(ts, lang = "en") {
  const dt = new Date(ts);
  if (Number.isNaN(dt.getTime())) return "";
  if (lang === "fa") {
    try {
      return dt.toLocaleString("fa-IR", {
        year: "numeric",
        month: "long",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    } catch (_) {
      return toFaDigits(dt.toLocaleString());
    }
  }
  return dt.toLocaleString();
}

export function shortCardName(card, lang = "en") {
  if (!card) return "";
  if (lang === "fa") {
    const raw = (card.name_fa || card.name_en || "").trim();
    return raw.split("/")[0].trim();
  }
  return card.name_en || "";
}

export function fullCardName(card, lang = "en") {
  if (!card) return "";
  if (lang === "fa") {
    return (card.name_fa || card.name_en || "").trim();
  }
  return card.name_en || "";
}

export function getElementLabel(el, lang = "en") {
  if (lang !== "fa") return el;
  const map = {
    Fire: "آتش",
    Water: "آب",
    Air: "هوا",
    Earth: "خاک",
  };
  return map[el] || el;
}

export function getSuitLabel(suitKey, lang = "en") {
  const enMap = {
    major: "Major Arcana",
    wands: "Wands",
    cups: "Cups",
    swords: "Swords",
    pentacles: "Pentacles",
  };
  const faMap = {
    major: "آرکانای بزرگ",
    wands: "عصاها",
    cups: "جام‌ها",
    swords: "شمشیرها",
    pentacles: "سکه‌ها",
  };
  return (lang === "fa" ? faMap : enMap)[suitKey] || suitKey;
}

export function getDomainLabel(domain, lang = "en") {
  const enMap = {
    auto: "Auto",
    general: "General",
    love: "Love",
    career: "Career",
    mood: "Mood",
    spiritual: "Spiritual",
    yes_no: "Yes / No",
  };
  const faMap = {
    auto: "خودکار",
    general: "عمومی",
    love: "عشق و رابطه",
    career: "کار و مسیر",
    mood: "حال‌وهوا",
    spiritual: "معنوی و درونی",
    yes_no: "بله یا خیر",
  };
  return (lang === "fa" ? faMap : enMap)[domain] || domain;
}

export function getYesNoLabel(val, lang = "en") {
  const k = String(val || "maybe").toLowerCase();
  if (lang === "fa") {
    if (k === "yes") return "بله";
    if (k === "no") return "خیر";
    return "شاید";
  }
  return k.toUpperCase();
}

export function getMoodLabel(mood, lang = "en") {
  const k = String(mood || "balanced").toLowerCase();
  if (lang === "fa") {
    const map = {
      fire: "آذرین و پرشور",
      water: "احساسی و ژرف",
      air: "شفاف و اندیشمند",
      earth: "آرام و استوار",
      shadow: "سایه‌روشن",
      ceremonial: "آیینی و باوقار",
      balanced: "گرم و متعادل",
    };
    return map[k] || "گرم و متعادل";
  }
  return k.charAt(0).toUpperCase() + k.slice(1);
}

export const STRINGS = {
  en: {
    pageTitle: "Hasti Tarot — Interactive Reading Table",
    brandTitle: "HASTI TAROT",
    brandSub: "Pre-Islamic Persian · Azar Sacred Fire Edition",
    btnNewReading: "↺ New Reading",
    btnNewReadingTitle: "Start a new spread",
    handOn: "✋ Hand: On",
    handOff: "✋ Hand: Off",
    handTitle: "Toggle illustrated hand flip animation",
    journalLabel: "📖 Journal",
    journalTitle: "Open saved readings",
    modelsBtnLabel: "Models",
    modelsBtnTitle: "Open local AI models warm-up & cool-down controls",
    modelsEyebrow: "LOCAL AI ENGINES · 100% OFFLINE",
    modelsHeading: "Models & Warm-Up",
    modelsWarmAll: "🔥 Warm Up All",
    modelsCoolAll: "❄ Cool Down All",
    modelsWarmBtn: "Warm Up",
    modelsCoolBtn: "Cool Down",
    modelsStatusWarm: "Warm",
    modelsStatusCold: "Cold",
    modelsStatusBusy: "Working…",
    modelsStatusUnavailable: "Not Installed",
    modelsGroupCore: "Core Models (Included in Warm Up All)",
    modelsGroupOptional: "Optional Models (Outside Warm Up All)",
    modelsQwenHint: "Heavy (~5 GB VRAM) · Warming this cools down TranslateGemma & F5-TTS to fit 8 GB VRAM.",
    modelsSummary: (warm, total, badge) => `${warm} of ${total} active · ${badge}`,
    modelsFooterNote: "Core models stay warm together until you close the game. Qwen2.5-7B stays outside Warm Up All so your GPU stays fast and balanced.",
    modelsActionWarming: "Warming up…",
    modelsActionCooling: "Cooling down…",
    modelsRefreshTitle: "Refresh model status",
    cardZoomBtn: "🔍 View Full Card",
    cardZoomTitle: "Click to view full-resolution card artwork",
    lightboxRotateUpright: "↻ View Upright",
    lightboxRotateReversed: "↻ View Reversed",
    langToggleBtn: "فارسی",
    langToggleTitle: "Switch interface and reading language to Persian (فارسی)",
    musicOff: "Music Off",
    musicNey: "Persian Ney",
    musicJazz: "Cozy Jazz",
    musicPlayTitle: "Play / Pause ambient music",
    musicVolTitle: "Music Volume",
    talismanTitle: "Your personal Yin pendant (drag gently to adjust, scroll to rotate)",
    shuffleCaption: "Shuffling the 78 cards · Hold your question softly in mind…",
    quickDraw: "✦ Quick Draw Remaining",
    revealAll: "✦ Reveal Remaining",
    readSynthesis: "Read Synthesis →",
    revealHintStart: "Click any face-down card to turn it over",
    revealHintAll: "All cards revealed — click any card to inspect its Persian symbolism",
    setupEyebrow: "ENTER THE CANDLELIT SANCTUARY",
    setupTitle: "Begin a Hasti Tarot Reading",
    setupDesc: "Set a quiet intention, choose your spread, and draw intuitively from your 78-card Pre-Islamic Persian deck.",
    questionLabel: "Your Question or Intention",
    optional: "(optional)",
    questionPlaceholder: "e.g., What energy should I welcome into my next chapter?",
    focusLens: "Focus Lens",
    domainChips: {
      auto: "Auto (Spread Default)",
      general: "General",
      love: "Love",
      career: "Career",
      spiritual: "Spiritual",
      yes_no: "Yes / No",
    },
    reversalPhilosophy: "Reversal Philosophy",
    reversalChips: {
      classic: "Classic (~30% Reversed)",
      upright_only: "Upright Only",
      elemental_dignity: "Elemental Dignity",
    },
    chooseSpread: "Choose Your Spread",
    startRitual: "✦ Shuffle & Begin Reading",
    autoMusicHtml: "Play ambient music (<em>Persian Ney</em> on shuffle → <em>Cozy Calm Jazz</em> during reading)",
    tabFullReading: "Full Reading",
    tabCardDetails: "Card Details",
    btnSave: "★ Save",
    btnSaved: "✓ Saved",
    btnSaveTitle: "Save this reading to your local journal",
    btnClosePanelTitle: "Collapse panel",
    journalEyebrow: "LOCAL ARCHIVE",
    journalHeading: "Reading Journal",
    btnExportJournal: "⬇ Export JSON",
    journalEmptyHtml: "No readings saved yet. Complete a spread and click <strong>★ Save</strong> to keep it in your local journal.",
    journalQuestionPrefix: "Question:",
    journalCardsPrefix: "Cards:",
    revShort: "Rev",
    revFull: "Reversed",
    uprightFull: "Upright",
    cardSingular: "Card",
    cardPlural: "Cards",
    pickCardPrompt: (n, total, label) => `Pick card ${n} of ${total} — ${label}`,
    spreadPill: (name, count) => `${name} (${count} ${count === 1 ? "Card" : "Cards"})`,
    readingHeader: (spreadName, domainLabel) => `${spreadName} · ${domainLabel.toUpperCase()} READING`,
    aiBadgeOffline: "✦ Tarot Translator · 100% Offline",
    aiBadgePersonal: "✦ Personal Reading",
    aiBadgeLocal: "✦ Local Tarot Translator (Offline)",
    aiTranslateAgain: "↻ Translate Again",
    aiTranslateSpread: "✦ Translate Spread",
    aiIdleHint: "Pick any local model above and click Translate Spread to compare quality vs. laptop energy.",
    aiNotePrefix: "Note:",
    aiPreparingStage: "Preparing your spread…",
    aiUnavailable: "Local translator unavailable.",
    instantSynthesisSummary: "✦ Instant Structured Synthesis & Core Notes",
    elementalBalance: "Elemental Balance",
    elementalDignities: "Elemental Dignities (Card-to-Card Chemistry)",
    spreadPatternScanner: "Spread Pattern Scanner",
    cardByCardHeader: "Card-by-Card Breakdown (Click Any Card for Full Details)",
    clickToInspect: (name) => `Click to inspect ${name}`,
    inspectorEmpty: "Reveal a card on the table to inspect its full Hasti Tarot meaning.",
    elementLabelPrefix: "Element:",
    hastiVoiceHeading: "Hasti Tarot Reading Voice",
    tradShadowNotes: "Traditional Shadow / Reversed Notes",
    tradLightNotes: "Traditional Light / Upright Notes",
    reflectionQuestions: "Reflection Questions",
    bridgeSummary: (n) => `✦ Pre-Islamic Persian Symbolic Bridge (${n} motifs)`,
    ttsWeaving: "Weaving Voice…",
    ttsPause: "❚❚ Pause Voice",
    ttsResume: "▶ Resume Voice",
    ttsListen: "🔊 Listen to Reading",
    ttsCardWeaving: "Weaving…",
    ttsCardPause: "❚❚ Pause",
    ttsCardResume: "▶ Resume",
    ttsCardListen: "🔊 Listen",
    ttsStop: "■ Stop",
    ttsStopTitle: "Stop narration",
    ttsPhase4Note: "Persian storytelling voice (Ava-82M / F5-TTS) is scheduled for Phase 4 — switch to English to hear Kokoro-82M narration.",
    ttsPersonaTitle: "Choose storytelling voice persona",
    ttsPreparing: "Preparing storytelling voice…",
    ttsInflecting: (badge) => `Inflecting emotional pacing & Persian pronunciations (${badge})…`,
    ttsSpeaking: (mood, dur) => `Speaking · ${mood} mood${dur ? ` · ${dur}s` : ""} · Cozy Jazz gently ducked`,
    ttsPaused: "Paused · click Resume to continue",
    ttsVoiceNotePrefix: "Voice note:",
    ttsCached: "Saved for this reading · instant replay (0s)",
    ttsReadyMeta: (badge) => `Kokoro-82M Emotional Storyteller · 100% Offline (${badge}) · Auto-ducks music`,
    ttsSeekTitle: "Seek narration",
    progressOfflineFallback: "100% Local Offline",
    secSuffix: "s",
    loadAlert: "Could not load Tarot data. Make sure to launch via run_game.py (http://127.0.0.1:8765/tarot-game/app/).",
  },
  fa: {
    pageTitle: "تاروتِ هستی — میز تعامل‌گر فال",
    brandTitle: "تاروتِ هستی",
    brandSub: "ایرانِ باستان · ویرایشِ آذرِ سپنتا",
    btnNewReading: "↺ فالِ تازه",
    btnNewReadingTitle: "آغازِ یک چیدمانِ تازه",
    handOn: "✋ دستِ ورق‌زن: روشن",
    handOff: "✋ دستِ ورق‌زن: خاموش",
    handTitle: "روشن یا خاموش کردنِ پویانماییِ دست هنگام برگرداندنِ کارت",
    journalLabel: "📖 دفترچهٔ فال",
    journalTitle: "باز کردنِ فال‌های ذخیره‌شده",
    modelsBtnLabel: "مدل‌ها",
    modelsBtnTitle: "مدیریت و گرم/خنک کردنِ مدل‌های هوش مصنوعی",
    modelsEyebrow: "موتورهای محلیِ هوش مصنوعی · ۱۰۰٪ آفلاین",
    modelsHeading: "وضعیت و گرم کردنِ مدل‌ها",
    modelsWarmAll: "🔥 گرم کردنِ همه",
    modelsCoolAll: "❄ خنک کردنِ همه",
    modelsWarmBtn: "گرم کردن",
    modelsCoolBtn: "خنک کردن",
    modelsStatusWarm: "گرم و آماده",
    modelsStatusCold: "سرد (خاموش)",
    modelsStatusBusy: "در حالِ انجام…",
    modelsStatusUnavailable: "نصب نشده",
    modelsGroupCore: "مدل‌های اصلی (شاملِ «گرم کردنِ همه»)",
    modelsGroupOptional: "مدل‌های اختیاری (خارج از «گرم کردنِ همه»)",
    modelsQwenHint: "سنگین (حدود ۵ گیگ VRAM) · گرم کردنِ این مدل برای حفظِ حافظه، TranslateGemma و F5-TTS را موقتاً خنک می‌کند.",
    modelsSummary: (warm, total, badge) => `${toFaDigits(warm)} از ${toFaDigits(total)} مدل گرم است · ${badge}`,
    modelsFooterNote: "مدل‌های اصلی تا زمانِ بستنِ بازی در کنار هم گرم می‌مانند. Qwen2.5-7B خارج از «گرم کردنِ همه» نگه داشته شده تا فشارِ اضافی به کارت گرافیک نیاید.",
    modelsActionWarming: "در حالِ گرم کردن…",
    modelsActionCooling: "در حالِ خنک کردن…",
    modelsRefreshTitle: "به‌روزرسانیِ وضعیتِ مدل‌ها",
    cardZoomBtn: "🔍 مشاهدهٔ کاملِ کارت",
    cardZoomTitle: "برای دیدنِ تصویرِ کامل و باکیفیتِ کارت کلیک کن",
    lightboxRotateUpright: "↻ نمایشِ صاف",
    lightboxRotateReversed: "↻ نمایشِ وارونه",
    langToggleBtn: "English",
    langToggleTitle: "تغییر زبانِ برنامه و فال به انگلیسی",
    musicOff: "موسیقی خاموش",
    musicNey: "نِیِ ایرانی",
    musicJazz: "جَزِ آرام",
    musicPlayTitle: "پخش یا توقفِ موسیقیِ پس‌زمینه",
    musicVolTitle: "بلندیِ صدا",
    talismanTitle: "آویزِ شخصیِ یین (به‌آرامی بکش و با غلتکِ ماوس بچرخان)",
    shuffleCaption: "در حالِ بُر زدنِ ۷۸ کارت · پرسشت را آرام در دل نگه دار…",
    quickDraw: "✦ برداشتِ سریعِ باقی‌مانده",
    revealAll: "✦ آشکارسازیِ باقی‌مانده",
    readSynthesis: "← خواندنِ جمع‌بندیِ فال",
    revealHintStart: "روی هر کارتِ پشت‌رو کلیک کن تا با دستِ فال‌گیر برگردد",
    revealHintAll: "همهٔ کارت‌ها آشکار شدند — روی هر کارت کلیک کن تا نمادشناسیِ ایرانی‌اش را ببینی",
    setupEyebrow: "ورود به خلوتِ شمع‌آجین",
    setupTitle: "آغازِ فالِ تاروتِ هستی",
    setupDesc: "نیتی آرام در دل بگذار، چیدمانِ دلخواهت را برگزین و به‌صورتِ شهودی از دستهٔ ۷۸ کارتیِ ایرانِ باستان بردار.",
    questionLabel: "پرسش یا نیتِ تو",
    optional: "(اختیاری)",
    questionPlaceholder: "مثلاً: چه انرژی‌ای در فصلِ تازهٔ زندگی‌ام به سویم می‌آید؟",
    focusLens: "دریچهٔ تمرکز",
    domainChips: {
      auto: "خودکار (پیش‌فرضِ چیدمان)",
      general: "عمومی",
      love: "عشق و رابطه",
      career: "کار و مسیر",
      spiritual: "معنوی",
      yes_no: "بله یا خیر",
    },
    reversalPhilosophy: "شیوهٔ کارت‌های وارونه",
    reversalChips: {
      classic: "کلاسیک (حدود ۳۰٪ وارونه)",
      upright_only: "فقط صاف (راست)",
      elemental_dignity: "هم‌نشینیِ عناصر",
    },
    chooseSpread: "چیدمانِ کارت‌ها را برگزین",
    startRitual: "✦ بُر زدن و آغازِ فال",
    autoMusicHtml: "پخشِ موسیقیِ پس‌زمینه (<em>نِیِ ایرانی</em> هنگام بُر زدن ← <em>جَزِ آرام</em> در زمانِ فال)",
    tabFullReading: "فالِ کامل",
    tabCardDetails: "جزئیاتِ کارت",
    btnSave: "★ ذخیره",
    btnSaved: "✓ ذخیره شد",
    btnSaveTitle: "ذخیرهٔ این فال در دفترچهٔ محلی",
    btnClosePanelTitle: "بستنِ پنل",
    journalEyebrow: "بایگانیِ محلی",
    journalHeading: "دفترچهٔ فال‌ها",
    btnExportJournal: "⬇ دریافتِ JSON",
    journalEmptyHtml: "هنوز فالی ذخیره نشده است. یک چیدمان را کامل کن و روی <strong>★ ذخیره</strong> بزن تا در دفترچهٔ محلی بماند.",
    journalQuestionPrefix: "پرسش:",
    journalCardsPrefix: "کارت‌ها:",
    revShort: "وارونه",
    revFull: "وارونه",
    uprightFull: "صاف",
    cardSingular: "کارت",
    cardPlural: "کارت",
    pickCardPrompt: (n, total, label) => `کارتِ ${toFaDigits(n)} از ${toFaDigits(total)} را شهودی برگزین — ${label}`,
    spreadPill: (name, count) => `${name} (${toFaDigits(count)} کارت)`,
    readingHeader: (spreadName, domainLabel) => `${spreadName} · دریچهٔ ${domainLabel}`,
    aiBadgeOffline: "✦ مترجمِ هوشمندِ تاروت · ۱۰۰٪ آفلاین",
    aiBadgePersonal: "✦ روایتِ شخصیِ فال",
    aiBadgeLocal: "✦ مترجمِ محلیِ تاروت (آفلاین)",
    aiTranslateAgain: "↻ بازخوانیِ دوباره",
    aiTranslateSpread: "✦ روایتِ فارسیِ چیدمان",
    aiIdleHint: "مدلِ محلیِ دلخواهت را انتخاب کن و روی «روایتِ فارسیِ چیدمان» بزن.",
    aiNotePrefix: "یادداشت:",
    aiPreparingStage: "در حالِ آماده‌سازیِ چیدمان…",
    aiUnavailable: "مترجمِ محلی در دسترس نیست.",
    instantSynthesisSummary: "✦ جمع‌بندیِ ساختاریِ فوری و نکاتِ کلیدی",
    elementalBalance: "توازنِ چهار عنصر",
    elementalDignities: "هم‌نشینیِ عناصر (پیوندِ کارت‌ها)",
    spreadPatternScanner: "الگوهای کلانِ چیدمان",
    cardByCardHeader: "بررسیِ کارت‌به‌کارت (برای جزئیات روی هر کارت کلیک کن)",
    clickToInspect: (name) => `مشاهدهٔ جزئیاتِ ${name}`,
    inspectorEmpty: "کارتی را روی میز برگردان تا معنای کاملِ آن در تاروتِ هستی را ببینی.",
    elementLabelPrefix: "عنصر:",
    hastiVoiceHeading: "صدای خوانشِ تاروتِ هستی",
    tradShadowNotes: "نکاتِ سنتی در حالتِ وارونه (سایه)",
    tradLightNotes: "نکاتِ سنتی در حالتِ صاف (نور)",
    reflectionQuestions: "پرسش‌های درنگ و تأمل",
    bridgeSummary: (n) => `✦ پلِ نمادشناسیِ ایرانِ باستان (${toFaDigits(n)} بن‌مایه)`,
    ttsWeaving: "در حالِ بافتنِ صدا…",
    ttsPause: "❚❚ مکث",
    ttsResume: "▶ ادامه",
    ttsListen: "🔊 شنیدنِ فال",
    ttsCardWeaving: "در حالِ بافتن…",
    ttsCardPause: "❚❚ مکث",
    ttsCardResume: "▶ ادامه",
    ttsCardListen: "🔊 شنیدن",
    ttsStop: "■ توقف",
    ttsStopTitle: "توقفِ روایتِ صوتی",
    ttsPhase4Note: "صدای گویندهٔ فارسی در فاز ۴ اضافه می‌شود — برای شنیدنِ روایتِ صوتیِ انگلیسی می‌توانی به زبانِ English بروی.",
    ttsPersonaTitle: "انتخابِ صدای راویِ فارسی (سریع یا باکیفیت)",
    ttsPreparing: "آماده‌سازیِ صدای راویِ فارسی…",
    ttsInflecting: (badge) => `تنظیمِ لحنِ داستانی و تلفظِ نام‌های کهن (${badge})…`,
    ttsSpeaking: (mood, dur) => `در حالِ روایت · حال‌وهوای ${mood}${dur ? ` · ${toFaDigits(dur)} ثانیه` : ""} · موسیقی به‌آرامی کم شد`,
    ttsPaused: "متوقف شد · برای ادامه روی «ادامه» بزن",
    ttsVoiceNotePrefix: "یادداشتِ صدا:",
    ttsCached: "ذخیره‌شده برای همین فال · پخشِ فوری (۰ ثانیه)",
    ttsReadyMeta: (badge) => `راویِ داستانیِ فارسی · ۱۰۰٪ آفلاین (${badge}) · تنظیمِ خودکارِ موسیقی`,
    ttsSeekTitle: "جابه‌جایی در زمانِ روایت",
    progressOfflineFallback: "۱۰۰٪ محلی و آفلاین",
    secSuffix: " ثانیه",
    loadAlert: "بارگذاریِ داده‌های تاروت ناموفق بود. لطفاً بازی را از طریقِ run_game.py اجرا کن.",
  },
};

export function t(lang, key) {
  return (STRINGS[lang] || STRINGS.en)[key] ?? STRINGS.en[key];
}
