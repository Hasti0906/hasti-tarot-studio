/**
 * Hasti Tarot Reading Engine (Phase 3 — Bilingual English & فارسی Synthesis)
 *
 * 100% deterministic, offline, zero-API reading synthesizer powered by:
 *   - data/hasti_cards.json (with *_fa static fields + 78 native Persian essays)
 *   - data/spreads.json (bilingual EN/FA)
 *   - data/elemental_dignities.json (bilingual EN/FA)
 */

import {
  getDomainLabel,
  getElementLabel,
  getSuitLabel,
  getYesNoLabel,
  shortCardName,
  toFaDigits,
} from "./i18n.js";

export class HastiReadingEngine {
  constructor(cardsDoc, spreadsDoc, dignitiesDoc) {
    this.cards = cardsDoc.cards;
    this.cardsById = Object.fromEntries(this.cards.map((c) => [c.id, c]));
    this.spreads = spreadsDoc.spreads;
    this.spreadsById = Object.fromEntries(this.spreads.map((s) => [s.id, s]));
    this.dignities = dignitiesDoc;
  }

  /** Cryptographically fair Fisher-Yates shuffle returning a fresh deck copy. */
  shuffleDeck() {
    const deck = [...this.cards];
    const randBuf = new Uint32Array(deck.length);
    if (window.crypto && window.crypto.getRandomValues) {
      window.crypto.getRandomValues(randBuf);
    } else {
      for (let i = 0; i < deck.length; i++) randBuf[i] = Math.floor(Math.random() * 0xffffffff);
    }
    for (let i = deck.length - 1; i > 0; i--) {
      const j = randBuf[i] % (i + 1);
      [deck[i], deck[j]] = [deck[j], deck[i]];
    }
    return deck;
  }

  /** Decide upright vs. reversed based on selected reversal mode. */
  rollReversed(reversalMode) {
    if (reversalMode === "upright_only" || reversalMode === "elemental_dignity") {
      return false;
    }
    // Classic ~30% reversal probability
    return Math.random() < 0.30;
  }

  /** Return canonical unordered key like "Air+Fire" for elemental_dignities.json. */
  pairKey(elA, elB) {
    return [elA, elB].sort().join("+");
  }

  /** Pick domain-tailored interpretation snippet for a single drawn card in EN or FA. */
  getDomainInsight(card, isReversed, domain, lang = "en") {
    const isFa = lang === "fa";
    const orient = isReversed ? "reversed" : "upright";
    const orientFaKey = isReversed ? "reversed_fa" : "upright_fa";
    const summaryFallback = isFa
      ? (isReversed
          ? card.meanings.reversed_summary_fa || card.meanings.reversed_summary
          : card.meanings.upright_summary_fa || card.meanings.upright_summary)
      : (isReversed ? card.meanings.reversed_summary : card.meanings.upright_summary);

    if (domain === "yes_no") {
      const rawAns = card.yes_no?.[orient] || "maybe";
      const ans = getYesNoLabel(rawAns, lang);
      const tsObj = card.yes_no?.tarostarot && typeof card.yes_no.tarostarot === "object"
        ? card.yes_no.tarostarot
        : null;
      const tsNote = isFa
        ? (tsObj?.summary_fa || tsObj?.summary || "")
        : (tsObj?.summary || tsObj?.explanation || tsObj?.reason || "");
      return {
        label: isFa ? `پاسخِ فال: ${ans}` : `Oracle Answer: ${ans}`,
        badge: ans,
        text: tsNote || summaryFallback,
      };
    }

    if (["love", "career", "spiritual", "mood"].includes(domain)) {
      const domObj = card.domains?.[domain];
      const domText = isFa
        ? (domObj?.[orientFaKey] || domObj?.[orient])
        : domObj?.[orient];
      if (domText) {
        const cap = getDomainLabel(domain, lang);
        return {
          label: isFa
            ? `تمرکزِ ${cap} (${isReversed ? "وارونه" : "صاف"})`
            : `${cap} Focus (${isReversed ? "Reversed" : "Upright"})`,
          badge: cap,
          text: domText,
        };
      }
    }

    return {
      label: isFa
        ? (isReversed ? "رهنمودِ سایه / وارونه" : "رهنمودِ نور / صاف")
        : (isReversed ? "Shadow / Reversed Guidance" : "Light / Upright Guidance"),
      badge: isFa
        ? (isReversed ? "وارونه" : "صاف")
        : (isReversed ? "Reversed" : "Upright"),
      text: summaryFallback,
    };
  }

  /** Analyze Elemental Dignities between neighboring cards in the spread. */
  computeElementalPairs(drawn, lang = "en") {
    const isFa = lang === "fa";
    const pairs = [];
    for (let i = 0; i < drawn.length - 1; i++) {
      const a = drawn[i];
      const b = drawn[i + 1];
      const key = this.pairKey(a.card.element, b.card.element);
      const info = this.dignities.pair_dignities[key];
      if (info) {
        pairs.push({
          fromPos: isFa ? a.position.label_fa || a.position.label_en : a.position.label_en,
          toPos: isFa ? b.position.label_fa || b.position.label_en : b.position.label_en,
          cardA: shortCardName(a.card, lang),
          cardB: shortCardName(b.card, lang),
          cardA_en: a.card.name_en,
          cardB_en: b.card.name_en,
          elA: getElementLabel(a.card.element, lang),
          elB: getElementLabel(b.card.element, lang),
          elA_en: a.card.element,
          elB_en: b.card.element,
          relation: info.relation,
          label: isFa ? info.label_fa || info.label_en : info.label_en,
          label_en: info.label_en,
          summary: isFa ? info.summary_fa || info.summary_en : info.summary_en,
          summary_en: info.summary_en,
        });
      }
    }
    return pairs;
  }

  /** Compute Macro Spread Patterns: Suit Dominance, Missing Elements, Major ratio, Repeating Numbers. */
  computeMacroPatterns(drawn, lang = "en") {
    const isFa = lang === "fa";
    const n = drawn.length;
    const suitCounts = { major: 0, wands: 0, cups: 0, swords: 0, pentacles: 0 };
    const elCounts = { Fire: 0, Water: 0, Air: 0, Earth: 0 };
    const numCounts = {};
    let courtCount = 0;

    for (const d of drawn) {
      suitCounts[d.card.suit] = (suitCounts[d.card.suit] || 0) + 1;
      elCounts[d.card.element] = (elCounts[d.card.element] || 0) + 1;
      if (d.card.is_court) {
        courtCount++;
      } else if (d.card.arcana === "minor" && d.card.number >= 1 && d.card.number <= 10) {
        const k = String(d.card.number);
        numCounts[k] = (numCounts[k] || 0) + 1;
      }
    }

    const highlights = [];

    // Major Arcana dominance
    if (n >= 3 && suitCounts.major / n >= 0.5) {
      highlights.push({
        type: "major",
        title: isFa
          ? `سنگینیِ آرکانای بزرگ (${toFaDigits(suitCounts.major)} از ${toFaDigits(n)})`
          : `Major Arcana Weight (${suitCounts.major}/${n})`,
        title_en: `Major Arcana Weight (${suitCounts.major}/${n})`,
        text: isFa ? this.dignities.suit_dominance.major.fa : this.dignities.suit_dominance.major.en,
        text_en: this.dignities.suit_dominance.major.en,
      });
    }

    // Dominant Minor Suit
    const minorSuits = ["wands", "cups", "swords", "pentacles"];
    const topMinor = minorSuits.sort((a, b) => suitCounts[b] - suitCounts[a])[0];
    if (n >= 3 && suitCounts[topMinor] >= Math.ceil(n * 0.45)) {
      highlights.push({
        type: "suit",
        title: isFa
          ? `دستهٔ غالب: ${getSuitLabel(topMinor, "fa")} (${toFaDigits(suitCounts[topMinor])} از ${toFaDigits(n)})`
          : `Dominant Suit: ${getSuitLabel(topMinor, "en")} (${suitCounts[topMinor]}/${n})`,
        title_en: `Dominant Suit: ${getSuitLabel(topMinor, "en")} (${suitCounts[topMinor]}/${n})`,
        text: isFa ? this.dignities.suit_dominance[topMinor].fa : this.dignities.suit_dominance[topMinor].en,
        text_en: this.dignities.suit_dominance[topMinor].en,
      });
    }

    // Missing element note for 5+ card spreads
    if (n >= 5) {
      for (const el of ["Fire", "Water", "Air", "Earth"]) {
        if (elCounts[el] === 0) {
          highlights.push({
            type: "missing",
            title: isFa ? `عنصرِ خاموش: ${getElementLabel(el, "fa")}` : `Quiet Element: ${el}`,
            title_en: `Quiet Element: ${el}`,
            text: isFa ? this.dignities.missing_element[el].fa : this.dignities.missing_element[el].en,
            text_en: this.dignities.missing_element[el].en,
          });
        }
      }
    }

    // Repeating minor numbers
    for (const [numKey, cnt] of Object.entries(numCounts)) {
      if (cnt >= 2 && this.dignities.repeating_numbers[numKey]) {
        highlights.push({
          type: "number",
          title: isFa
            ? `تکرارِ عدد ${toFaDigits(numKey)} (${toFaDigits(cnt)} بار)`
            : `Echoing Number ${numKey} (×${cnt})`,
          title_en: `Echoing Number ${numKey} (×${cnt})`,
          text: isFa
            ? this.dignities.repeating_numbers[numKey].fa
            : this.dignities.repeating_numbers[numKey].en,
          text_en: this.dignities.repeating_numbers[numKey].en,
        });
      }
    }

    // Court cluster
    if (courtCount >= 2) {
      highlights.push({
        type: "court",
        title: isFa
          ? `حضورِ کارت‌های دربار (${toFaDigits(courtCount)} کارت)`
          : `Court Card Presence (×${courtCount})`,
        title_en: `Court Card Presence (×${courtCount})`,
        text: isFa ? this.dignities.repeating_numbers.court.fa : this.dignities.repeating_numbers.court.en,
        text_en: this.dignities.repeating_numbers.court.en,
      });
    }

    return { suitCounts, elCounts, highlights };
  }

  /**
   * Build a cohesive, warm, human-readable bilingual narrative weaving the question,
   * each card's positional meaning, Elemental Dignities, and Hasti Tarot flavor.
   */
  synthesizeReading({ spreadId, question, domain, reversalMode, drawn, lang = "en" }) {
    const isFa = lang === "fa";
    const spread = this.spreadsById[spreadId];
    const effectiveDomain = domain === "auto" ? spread.default_domain : domain;
    const pairs = this.computeElementalPairs(drawn, lang);
    const macro = this.computeMacroPatterns(drawn, lang);

    const cardReadings = drawn.map((item) => {
      const { card, isReversed, position } = item;
      const dom = this.getDomainInsight(card, isReversed, effectiveDomain, lang);
      const domEn = isFa ? this.getDomainInsight(card, isReversed, effectiveDomain, "en") : dom;
      const kwEn = (isReversed ? card.keywords.reversed : card.keywords.upright).slice(0, 4);
      const kwFa = (
        isReversed
          ? card.keywords.reversed_fa || card.keywords.reversed
          : card.keywords.upright_fa || card.keywords.upright
      ).slice(0, 4);
      return {
        position,
        card,
        isReversed,
        keywords: isFa ? kwFa : kwEn,
        keywordsEn: kwEn,
        domainInsight: dom,
        domainInsightEn: domEn,
        hastiVoiceEn: card.hasti_voice.en,
        hastiVoiceFa: card.hasti_voice.fa,
        uprightList: (isFa ? card.meanings.upright_list_fa || card.meanings.upright_list : card.meanings.upright_list).slice(0, 4),
        reversedList: (isFa ? card.meanings.reversed_list_fa || card.meanings.reversed_list : card.meanings.reversed_list).slice(0, 4),
        questions: (isFa ? card.questions_to_ask_fa || card.questions_to_ask : card.questions_to_ask).slice(0, 3),
        persianBridge: card.persian_bridge,
      };
    });

    let opening = "";
    const weaveLines = [];
    let closing = "";

    if (isFa) {
      const qClause = question && question.trim()
        ? `با نگاه به پرسشِ تو — «${question.trim()}» — `
        : "در کنارِ میزِ شمع‌آجین، ";

      const elementsPresent = Object.entries(macro.elCounts)
        .filter(([, c]) => c > 0)
        .sort((a, b) => b[1] - a[1])
        .map(([el, c]) => `${getElementLabel(el, "fa")} (${toFaDigits(c)})`)
        .join("، ");

      if (drawn.length === 1) {
        const d = cardReadings[0];
        const cName = shortCardName(d.card, "fa");
        const orientWord = d.isReversed ? "وارونه" : "صاف";
        opening = `${qClause}چیدمانِ **${spread.name_fa}** کارتِ **${cName}** را (${orientWord}، عنصرِ ${getElementLabel(d.card.element, "fa")}) آشکار می‌کند. ${d.domainInsight.text}`;
      } else {
        const first = cardReadings[0];
        const last = cardReadings[cardReadings.length - 1];
        const fName = shortCardName(first.card, "fa");
        const lName = shortCardName(last.card, "fa");
        opening = `${qClause}چیدمانِ **${spread.name_fa}** با کارتِ **${fName}**${first.isReversed ? " (وارونه)" : ""} در جایگاهِ *${first.position.label_fa || first.position.label_en}* آغاز می‌شود و به سوی **${lName}**${last.isReversed ? " (وارونه)" : ""} در جایگاهِ *${last.position.label_fa || last.position.label_en}* پیش می‌رود. جریانِ عناصر روی مخمل را ${elementsPresent} هدایت می‌کنند.`;
      }

      if (pairs.length > 0) {
        const keyPair =
          pairs.find((p) => p.relation === "challenging") ||
          pairs.find((p) => p.relation === "friendly") ||
          pairs[0];
        weaveLines.push(
          `میانِ **${keyPair.cardA}** (${keyPair.elA}) و **${keyPair.cardB}** (${keyPair.elB})، *${keyPair.label}* دیده می‌شود: ${keyPair.summary}`
        );
      }
      if (macro.highlights.length > 0) {
        weaveLines.push(macro.highlights[0].text);
      }

      const anchorCard = cardReadings[cardReadings.length - 1];
      const anchorName = shortCardName(anchorCard.card, "fa");
      const closingQuestion =
        anchorCard.questions[0] ||
        cardReadings[0].questions[0] ||
        "کدام گامِ آرام و واقعی هم‌زمان به شهودِ درونی و واقعیتِ امروزِ تو احترام می‌گذارد؟";

      closing = `به‌عنوانِ پیامِ پایانی، بگذار **${anchorName}** راهنمای گامِ بعدیِ تو باشد (${anchorCard.keywords.slice(0, 3).join(" · ")}). پرسشی که همراهِ خود نگه داری: *${closingQuestion}*`;
    } else {
      const qClause = question && question.trim()
        ? `Turning to your question — "${question.trim()}" — `
        : "Gathering around the candlelit table, ";

      const elementsPresent = Object.entries(macro.elCounts)
        .filter(([, c]) => c > 0)
        .sort((a, b) => b[1] - a[1])
        .map(([el, c]) => `${el} (${c})`)
        .join(", ");

      if (drawn.length === 1) {
        const d = cardReadings[0];
        const orientWord = d.isReversed ? "reversed" : "upright";
        opening = `${qClause}${spread.name_en} draws **${d.card.name_en}** (${orientWord}, ${d.card.element}). ${d.domainInsight.text}`;
      } else {
        const first = cardReadings[0];
        const last = cardReadings[cardReadings.length - 1];
        opening = `${qClause}your **${spread.name_en}** spread opens with **${first.card.name_en}**${first.isReversed ? " (Reversed)" : ""} in *${first.position.label_en}* and moves toward **${last.card.name_en}**${last.isReversed ? " (Reversed)" : ""} in *${last.position.label_en}*. The elemental currents on the velvet are led by ${elementsPresent}.`;
      }

      if (pairs.length > 0) {
        const keyPair =
          pairs.find((p) => p.relation === "challenging") ||
          pairs.find((p) => p.relation === "friendly") ||
          pairs[0];
        weaveLines.push(
          `Between **${keyPair.cardA}** (${keyPair.elA}) and **${keyPair.cardB}** (${keyPair.elB}), we see *${keyPair.label}*: ${keyPair.summary}`
        );
      }
      if (macro.highlights.length > 0) {
        weaveLines.push(macro.highlights[0].text);
      }

      const anchorCard = cardReadings[cardReadings.length - 1];
      const closingQuestion =
        anchorCard.questions[0] ||
        cardReadings[0].questions[0] ||
        "What single calm step honors both your intuition and practical reality right now?";

      closing = `As your closing takeaway, let **${anchorCard.card.name_en}** guide your next move (${anchorCard.keywords.slice(0, 3).join(" · ")}). Reflection to carry with you: *${closingQuestion}*`;
    }

    return {
      lang,
      timestamp: new Date().toISOString(),
      spread,
      domain: effectiveDomain,
      reversalMode,
      question: question?.trim() || "",
      opening,
      weaveLines,
      closing,
      cardReadings,
      pairs,
      macro,
    };
  }
}
