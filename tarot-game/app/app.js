import { HastiReadingEngine } from "./reading_engine.js?v=20261221b";
import {
  LANG_STORAGE_KEY,
  fmtNum,
  formatJournalDate,
  fullCardName,
  getDomainLabel,
  getElementLabel,
  getMoodLabel,
  shortCardName,
  t,
} from "./i18n.js?v=20261221b";

const JOURNAL_KEY = "hasti_tarot_journal_v1";

function loadSavedLang() {
  try {
    const v = localStorage.getItem(LANG_STORAGE_KEY);
    return v === "fa" ? "fa" : "en";
  } catch (_) {
    return "en";
  }
}

const state = {
  lang: loadSavedLang(),
  engine: null,
  selectedSpreadId: "three_sacred_fires",
  selectedDomain: "auto",
  reversalMode: "classic",
  handEnabled: true,
  shuffledDeck: [],
  drawn: [], // [{ position, card, isReversed, revealed }]
  reading: null,
  selectedCardIdx: null,
  animatingHand: false,
  selectedModelId: "flan_t5_cpu",
  aiCache: {}, // { ["modelId:lang"]: { narrative, modelLabel, elapsedSec } }
  aiNarrative: null,
  aiModelLabel: null,
  aiElapsedSec: null,
  aiLoading: false,
  aiError: null,
  aiProgress: null, // { pct, stage, detail, elapsed, badge }
  llmStatus: null,
  musicEnabled: false,
  activeTrack: null, // 'ney' | 'jazz'
  duckFactor: 1.0,
  duckAnimId: 0,
  audioCtx: null,
  // Phase 2C & Phase 4: Local Emotional Storytelling TTS (EN Kokoro + FA Piper/F5)
  ttsStatus: null,
  selectedPersonaEn: "candlelit_mystic",
  selectedPersonaFa: "piper_mana_fast",
  ttsState: "idle", // 'idle' | 'loading' | 'playing' | 'paused'
  ttsTarget: null, // 'reading' | 'card'
  ttsProgress: null, // { pct, stage, detail, elapsed, badge }
  ttsCache: new Map(), // cacheKey -> { audio, blobUrl, meta }
  ttsActiveKey: null,
  ttsAudio: null,
  ttsMeta: null,
  ttsError: null,
  // Local AI Models Warm-Up / Cool-Down Manager
  modelsStatus: null,
  modelsBusy: false,
  modelsBusyTarget: null, // model_id | 'warm_all' | 'cool_all'
  modelsError: null,
  modelsProgress: null,
};

const els = {
  brandTitle: document.getElementById("brandTitle"),
  brandSub: document.getElementById("brandSub"),
  btnLangToggle: document.getElementById("btnLangToggle"),
  journalBtnText: document.getElementById("journalBtnText"),
  shuffleCaption: document.getElementById("shuffleCaption"),
  setupEyebrow: document.getElementById("setupEyebrow"),
  setupTitle: document.getElementById("setupTitle"),
  setupDesc: document.getElementById("setupDesc"),
  lblQuestion: document.getElementById("lblQuestion"),
  lblOptional: document.getElementById("lblOptional"),
  lblFocusLens: document.getElementById("lblFocusLens"),
  lblReversal: document.getElementById("lblReversal"),
  lblChooseSpread: document.getElementById("lblChooseSpread"),
  lblAutoMusic: document.getElementById("lblAutoMusic"),
  tabBtnSynthesis: document.getElementById("tabBtnSynthesis"),
  tabBtnInspector: document.getElementById("tabBtnInspector"),
  journalEyebrow: document.getElementById("journalEyebrow"),
  journalHeading: document.getElementById("journalHeading"),
  tableStage: document.getElementById("tableStage"),
  spreadBoard: document.getElementById("spreadBoard"),
  setupOverlay: document.getElementById("setupOverlay"),
  questionInput: document.getElementById("questionInput"),
  domainChips: document.getElementById("domainChips"),
  reversalChips: document.getElementById("reversalChips"),
  spreadGrid: document.getElementById("spreadGrid"),
  btnStartRitual: document.getElementById("btnStartRitual"),
  chkAutoMusic: document.getElementById("chkAutoMusic"),
  shuffleOverlay: document.getElementById("shuffleOverlay"),
  fanTray: document.getElementById("fanTray"),
  fanPrompt: document.getElementById("fanPrompt"),
  fanArc: document.getElementById("fanArc"),
  btnQuickDraw: document.getElementById("btnQuickDraw"),
  revealBar: document.getElementById("revealBar"),
  revealHint: document.getElementById("revealHint"),
  btnRevealAll: document.getElementById("btnRevealAll"),
  btnOpenPanel: document.getElementById("btnOpenPanel"),
  readerHand: document.getElementById("readerHand"),
  activeSpreadPill: document.getElementById("activeSpreadPill"),
  btnNewReading: document.getElementById("btnNewReading"),
  btnToggleHand: document.getElementById("btnToggleHand"),
  readingPanel: document.getElementById("readingPanel"),
  tabSynthesis: document.getElementById("tabSynthesis"),
  tabInspector: document.getElementById("tabInspector"),
  btnSaveJournal: document.getElementById("btnSaveJournal"),
  btnClosePanel: document.getElementById("btnClosePanel"),
  btnJournal: document.getElementById("btnJournal"),
  journalCount: document.getElementById("journalCount"),
  journalModal: document.getElementById("journalModal"),
  journalList: document.getElementById("journalList"),
  btnExportJournal: document.getElementById("btnExportJournal"),
  btnCloseJournal: document.getElementById("btnCloseJournal"),
  btnModels: document.getElementById("btnModels"),
  modelsBtnDot: document.getElementById("modelsBtnDot"),
  modelsBtnText: document.getElementById("modelsBtnText"),
  modelsWarmBadge: document.getElementById("modelsWarmBadge"),
  modelsModal: document.getElementById("modelsModal"),
  modelsEyebrow: document.getElementById("modelsEyebrow"),
  modelsHeading: document.getElementById("modelsHeading"),
  btnRefreshModels: document.getElementById("btnRefreshModels"),
  btnCloseModels: document.getElementById("btnCloseModels"),
  btnWarmAll: document.getElementById("btnWarmAll"),
  btnCoolAll: document.getElementById("btnCoolAll"),
  modelsSummaryText: document.getElementById("modelsSummaryText"),
  modelsProgressWrap: document.getElementById("modelsProgressWrap"),
  modelsError: document.getElementById("modelsError"),
  modelsList: document.getElementById("modelsList"),
  modelsFooterNote: document.getElementById("modelsFooterNote"),
  btnHomeModels: document.getElementById("btnHomeModels"),
  homeModelsDot: document.getElementById("homeModelsDot"),
  homeModelsText: document.getElementById("homeModelsText"),
  homeModelsBadge: document.getElementById("homeModelsBadge"),
  cardLightbox: document.getElementById("cardLightbox"),
  lightboxTitle: document.getElementById("lightboxTitle"),
  lightboxSub: document.getElementById("lightboxSub"),
  lightboxImg: document.getElementById("lightboxImg"),
  btnLightboxFlip: document.getElementById("btnLightboxFlip"),
  btnCloseLightbox: document.getElementById("btnCloseLightbox"),
  btnMusicPlay: document.getElementById("btnMusicPlay"),
  musicTrackLabel: document.getElementById("musicTrackLabel"),
  musicVolume: document.getElementById("musicVolume"),
  audioNey: document.getElementById("audioNey"),
  audioJazz: document.getElementById("audioJazz"),
  talisman: document.getElementById("personalTalisman"),
};

/* --- UTILITIES --- */
function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function mdToHtml(s) {
  let out = esc(s);
  out = out.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  out = out.replace(/(?<!\*)\*([^*]+?)\*(?!\*)/g, "<em>$1</em>");
  return out;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function makeJobId(prefix) {
  return `${prefix}_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
}

function formatClock(sec) {
  if (!Number.isFinite(sec) || sec < 0) return "0:00";
  const s = Math.floor(sec);
  const m = Math.floor(s / 60);
  const rem = s % 60;
  return `${m}:${rem < 10 ? "0" : ""}${rem}`;
}

function aiCacheKey(modelId = state.selectedModelId, lang = state.lang) {
  return `${modelId}:${lang}`;
}

function renderProgressBoxHtml(prefix, prog) {
  const pct = Math.max(3, Math.min(100, Math.round(prog?.pct ?? 4)));
  const stage = prog?.stage || t(state.lang, "aiPreparingStage");
  const detail = prog?.detail || t(state.lang, "progressOfflineFallback");
  const badge = prog?.badge || "CPU";
  const elapsedRaw = Number.isFinite(prog?.elapsed) ? prog.elapsed.toFixed(1) : "0.0";
  const numsText = `${fmtNum(pct, state.lang)}% · ${fmtNum(elapsedRaw, state.lang)}${t(state.lang, "secSuffix")}`;
  return `
    <div class="tarot-progress" id="${prefix}ProgressBox">
      <div class="tarot-progress-head">
        <span class="tarot-progress-stage">
          <span class="flame-pulse" style="width:8px;height:8px"></span>
          <span id="${prefix}ProgressStage">${esc(stage)}</span>
        </span>
        <span class="tarot-progress-nums" id="${prefix}ProgressNums">${esc(numsText)}</span>
      </div>
      <div class="tarot-progress-track">
        <div class="tarot-progress-fill" id="${prefix}ProgressFill" style="width:${pct}%"></div>
      </div>
      <div class="tarot-progress-sub">
        <span id="${prefix}ProgressDetail"><bdi dir="auto">${esc(detail)}</bdi></span>
        <span><bdi dir="ltr">${esc(badge)}</bdi></span>
      </div>
    </div>`;
}

function patchProgressDom(prefix, prog) {
  const fill = document.getElementById(`${prefix}ProgressFill`);
  if (!fill) return;
  const pct = Math.max(3, Math.min(100, Math.round(prog?.pct ?? 4)));
  fill.style.width = `${pct}%`;
  const stageEl = document.getElementById(`${prefix}ProgressStage`);
  if (stageEl && prog?.stage) stageEl.textContent = prog.stage;
  const numsEl = document.getElementById(`${prefix}ProgressNums`);
  if (numsEl) {
    const elRaw = Number.isFinite(prog?.elapsed) ? prog.elapsed.toFixed(1) : "0.0";
    numsEl.textContent = `${fmtNum(pct, state.lang)}% · ${fmtNum(elRaw, state.lang)}${t(state.lang, "secSuffix")}`;
  }
  const detEl = document.getElementById(`${prefix}ProgressDetail`);
  if (detEl && prog?.detail) detEl.textContent = prog.detail;
}

function startProgressPoll(jobId, initialStage, badge, onUpdate) {
  let stopped = false;
  const startedAt = performance.now();
  let lastPct = 4;
  let lastStage = initialStage;
  let lastDetail = "";

  const timer = setInterval(async () => {
    if (stopped) return;
    const localElapsed = (performance.now() - startedAt) / 1000;
    try {
      const r = await fetch(`/api/progress?job=${encodeURIComponent(jobId)}`, { cache: "no-store" });
      if (stopped) return;
      if (r.ok) {
        const data = await r.json();
        if (data.found) {
          lastPct = Math.max(lastPct, data.pct || 4);
          if (data.stage) lastStage = data.stage;
          if (data.detail !== undefined) lastDetail = data.detail;
        }
      }
    } catch (_) {
      // Ignore transient poll errors while request is still running
    }
    if (!stopped) {
      onUpdate({
        pct: lastPct,
        stage: lastStage,
        detail: lastDetail,
        badge,
        elapsed: localElapsed,
      });
    }
  }, 240);

  return () => {
    stopped = true;
    clearInterval(timer);
  };
}

function updateTtsScrubberDom() {
  const audio = state.ttsAudio;
  const seek = document.getElementById("ttsSeekInput");
  const timeEl = document.getElementById("ttsTimeLabel");
  if (!audio || !seek || !timeEl) return;
  const dur = Number.isFinite(audio.duration) && audio.duration > 0
    ? audio.duration
    : parseFloat(state.ttsMeta?.duration || "0");
  const cur = audio.currentTime || 0;
  const pct = dur > 0 ? Math.min(100, (cur / dur) * 100) : 0;
  seek.value = String(pct.toFixed(2));
  seek.style.setProperty("--seek-pct", `${pct.toFixed(2)}%`);
  timeEl.textContent = `${formatClock(cur)} / ${formatClock(dur)}`;
}

function renderTtsScrubberHtml() {
  const audio = state.ttsAudio;
  const dur = audio && Number.isFinite(audio.duration) && audio.duration > 0
    ? audio.duration
    : parseFloat(state.ttsMeta?.duration || "0");
  const cur = audio ? audio.currentTime || 0 : 0;
  const pct = dur > 0 ? Math.min(100, (cur / dur) * 100) : 0;
  return `
    <div class="tts-scrubber" dir="ltr">
      <input
        id="ttsSeekInput"
        class="tts-seek"
        type="range"
        min="0"
        max="100"
        step="0.2"
        value="${pct.toFixed(2)}"
        style="--seek-pct:${pct.toFixed(2)}%"
        title="${esc(t(state.lang, "ttsSeekTitle"))}"
      />
      <span class="tts-time" id="ttsTimeLabel"><bdi dir="ltr">${formatClock(cur)} / ${formatClock(dur)}</bdi></span>
    </div>`;
}

function bindTtsScrubber() {
  const seek = document.getElementById("ttsSeekInput");
  if (!seek || !state.ttsAudio) return;
  seek.addEventListener("input", () => {
    const audio = state.ttsAudio;
    if (!audio) return;
    const dur = Number.isFinite(audio.duration) && audio.duration > 0
      ? audio.duration
      : parseFloat(state.ttsMeta?.duration || "0");
    const pct = parseFloat(seek.value) || 0;
    seek.style.setProperty("--seek-pct", `${pct.toFixed(2)}%`);
    if (dur > 0) {
      audio.currentTime = (pct / 100) * dur;
      const timeEl = document.getElementById("ttsTimeLabel");
      if (timeEl) timeEl.textContent = `${formatClock(audio.currentTime)} / ${formatClock(dur)}`;
    }
  });
}

/* --- SUBTLE PROCEDURAL PAPER-FLIP & SHUFFLE SFX (Web Audio API) --- */
function playCardSfx(kind = "flip") {
  try {
    if (!state.audioCtx) {
      state.audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    }
    const ctx = state.audioCtx;
    if (ctx.state === "suspended") ctx.resume();

    const dur = kind === "shuffle" ? 0.24 : 0.14;
    const len = Math.floor(ctx.sampleRate * dur);
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      const t = i / len;
      const env = kind === "shuffle"
        ? Math.sin(Math.PI * t) * (0.65 + 0.35 * Math.sin(t * 28))
        : Math.pow(Math.sin(Math.PI * t), 1.4);
      data[i] = (Math.random() * 2 - 1) * env * 0.16;
    }

    const src = ctx.createBufferSource();
    src.buffer = buf;

    const filter = ctx.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = kind === "shuffle" ? 1350 : 1850;
    filter.Q.value = 1.2;

    const gain = ctx.createGain();
    gain.gain.value = kind === "shuffle" ? 0.24 : 0.22;

    src.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);
    src.start();
  } catch (_) {
    // Ignore autoplay-blocked SFX silently
  }
}

/* --- DUAL AMBIENT AUDIO CONTROLLER (Ney -> Cozy Jazz Cross-Fade + Smooth TTS Ducking) --- */
function targetVol() {
  return parseFloat(els.musicVolume.value);
}

function effectiveMusicVol() {
  return Math.max(0, Math.min(1, targetVol() * state.duckFactor));
}

function applyActiveMusicVolume() {
  const v = effectiveMusicVol();
  if (!els.audioNey.paused) els.audioNey.volume = v;
  if (!els.audioJazz.paused) els.audioJazz.volume = v;
}

function animateMusicDuck(targetFactor, durationMs = 650) {
  const animId = ++state.duckAnimId;
  const startFactor = state.duckFactor;
  const startTime = performance.now();

  function tick(now) {
    if (animId !== state.duckAnimId) return;
    const t = Math.min(1, (now - startTime) / Math.max(1, durationMs));
    // Smooth cosine ease-in-out
    const ease = 0.5 * (1 - Math.cos(Math.PI * t));
    state.duckFactor = startFactor + (targetFactor - startFactor) * ease;
    applyActiveMusicVolume();
    if (t < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

async function crossfadeTo(track) {
  state.activeTrack = track;
  const incoming = track === "ney" ? els.audioNey : els.audioJazz;
  const outgoing = track === "ney" ? els.audioJazz : els.audioNey;
  els.musicTrackLabel.textContent = track === "ney" ? t(state.lang, "musicNey") : t(state.lang, "musicJazz");

  if (!state.musicEnabled) return;

  try {
    incoming.volume = 0;
    if (incoming.paused) await incoming.play();
    els.btnMusicPlay.textContent = "❚❚";
  } catch (_) {
    return;
  }

  const steps = 16;
  const startOut = outgoing.paused ? 0 : outgoing.volume;
  for (let i = 1; i <= steps; i++) {
    const f = i / steps;
    incoming.volume = Math.min(1, effectiveMusicVol() * f);
    if (!outgoing.paused) outgoing.volume = Math.max(0, startOut * (1 - f));
    await sleep(45);
  }
  if (!outgoing.paused) outgoing.pause();
}

/* --- LOCAL EMOTIONAL STORYTELLING TTS CONTROLLER (Kokoro-82M) --- */
function clearAllTtsCache() {
  for (const entry of state.ttsCache.values()) {
    try {
      entry.audio.pause();
    } catch (_) {}
    if (entry.blobUrl) {
      URL.revokeObjectURL(entry.blobUrl);
    }
  }
  state.ttsCache.clear();
  state.ttsActiveKey = null;
  state.ttsAudio = null;
  state.ttsMeta = null;
}

function stopNarration(clearAll = false) {
  if (state.ttsAudio) {
    try {
      state.ttsAudio.pause();
      state.ttsAudio.currentTime = 0;
    } catch (_) {}
  }
  if (clearAll) {
    clearAllTtsCache();
  }
  state.ttsState = "idle";
  state.ttsTarget = null;
  state.ttsError = null;
  animateMusicDuck(1.0, 1000);
  refreshTtsUi();
}

function refreshTtsUi() {
  if (state.reading) renderSynthesisTab(state.reading);
  if (state.selectedCardIdx !== null && state.drawn[state.selectedCardIdx]?.revealed) {
    renderInspectorTab(state.selectedCardIdx);
  }
}

function getReadingSpeakText() {
  if (!state.reading) return "";
  if (state.aiNarrative) return state.aiNarrative;
  const r = state.reading;
  return [r.opening, ...r.weaveLines, r.closing].filter(Boolean).join("\n\n");
}

function activeTtsInfo(lang = state.lang) {
  return lang === "fa" ? state.ttsStatus?.fa || null : state.ttsStatus || null;
}

function activeTtsPersona(lang = state.lang) {
  return lang === "fa" ? state.selectedPersonaFa : state.selectedPersonaEn;
}

function setActiveTtsPersona(val, lang = state.lang) {
  if (lang === "fa") state.selectedPersonaFa = val;
  else state.selectedPersonaEn = val;
}

function getCardSpeakText(idx) {
  const entry = state.drawn[idx];
  if (!entry || !entry.revealed) return "";
  const { card, isReversed, position } = entry;
  const spread = state.engine.spreadsById[state.selectedSpreadId];
  const effDom = state.selectedDomain === "auto" ? spread.default_domain : state.selectedDomain;
  const dom = state.engine.getDomainInsight(card, isReversed, effDom, state.lang);
  if (state.lang === "fa") {
    const posLbl = position.label_fa || position.label_en;
    const cName = shortCardName(card, "fa");
    const revStr = isReversed ? "، به صورتِ وارونه" : "";
    return `${posLbl}، کارتِ ${cName}${revStr}. ${dom.text}\n\n${card.hasti_voice.fa || card.hasti_voice.en}`;
  }
  const orient = isReversed ? "reversed" : "upright";
  return `${position.label_en}: ${card.name_en}, ${orient}. ${dom.text}\n\n${card.hasti_voice.en}`;
}

function makeTtsCacheKey(target, text, persona = activeTtsPersona(), lang = state.lang) {
  return JSON.stringify({ lang, target, persona, text });
}

async function toggleNarration(target = "reading", cardIdx = null) {
  if (state.ttsState === "loading") return;

  const reqLang = state.lang;
  const reqPersona = activeTtsPersona(reqLang);
  const ttsInfo = activeTtsInfo(reqLang);
  if (!ttsInfo?.available) return;

  const text = target === "card" ? getCardSpeakText(cardIdx ?? state.selectedCardIdx) : getReadingSpeakText();
  if (!text) return;

  const cacheKey = makeTtsCacheKey(target, text, reqPersona, reqLang);

  // Pause / resume if toggling the exact same active clip
  if (state.ttsActiveKey === cacheKey && state.ttsTarget === target && state.ttsAudio) {
    if (state.ttsState === "playing") {
      state.ttsAudio.pause();
      state.ttsState = "paused";
      animateMusicDuck(1.0, 900);
      refreshTtsUi();
      return;
    }
    if (state.ttsState === "paused") {
      try {
        animateMusicDuck(0.22, 550);
        await state.ttsAudio.play();
        state.ttsState = "playing";
        refreshTtsUi();
        return;
      } catch (e) {
        state.ttsError = e.message || "Could not resume audio.";
        stopNarration(false);
        return;
      }
    }
  }

  // Stop any other currently playing audio without erasing cached clips
  if (state.ttsAudio) {
    try {
      state.ttsAudio.pause();
      state.ttsAudio.currentTime = 0;
    } catch (_) {}
  }

  // Instant playback if this exact (model text + voice persona) clip is already cached!
  const cached = state.ttsCache.get(cacheKey);
  if (cached) {
    try {
      cached.audio.currentTime = 0;
      state.ttsAudio = cached.audio;
      state.ttsMeta = cached.meta;
      state.ttsActiveKey = cacheKey;
      state.ttsTarget = target;
      state.ttsError = null;
      animateMusicDuck(0.22, 550);
      await cached.audio.play();
      state.ttsState = "playing";
      refreshTtsUi();
      return;
    } catch (_) {
      // Fall through to fresh synthesis if cached audio object failed
      state.ttsCache.delete(cacheKey);
      if (cached.blobUrl) URL.revokeObjectURL(cached.blobUrl);
    }
  }

  const cardsPayload =
    target === "card" && state.drawn[cardIdx ?? state.selectedCardIdx]
      ? [
          {
            element: state.drawn[cardIdx ?? state.selectedCardIdx].card.element,
            suit: state.drawn[cardIdx ?? state.selectedCardIdx].card.suit_en,
            is_reversed: state.drawn[cardIdx ?? state.selectedCardIdx].isReversed,
          },
        ]
      : (state.reading?.cardReadings || []).map((cr) => ({
          element: cr.card.element,
          suit: cr.card.suit_en,
          is_reversed: cr.isReversed,
        }));

  const isF5 = reqLang === "fa" && reqPersona.startsWith("f5_");
  const ttsBadge = reqLang === "fa"
    ? (isF5 ? (ttsInfo?.device_badge || "RTX 4060 GPU") : "CPU · Piper")
    : (ttsInfo?.device_badge || "CPU");
  state.ttsState = "loading";
  state.ttsTarget = target;
  state.ttsActiveKey = cacheKey;
  state.ttsError = null;
  state.ttsProgress = {
    pct: 4,
    stage: t(reqLang, "ttsPreparing"),
    detail: reqLang === "fa"
      ? (isF5 ? "F5-TTS · Homo-GE2PE" : "Mana-Piper · Homo-GE2PE")
      : "Kokoro-82M Emotional Storyteller",
    badge: ttsBadge,
    elapsed: 0,
  };
  refreshTtsUi();

  const jobId = makeJobId("tts");
  const stopPoll = startProgressPoll(jobId, state.ttsProgress.stage, ttsBadge, (prog) => {
    state.ttsProgress = prog;
    patchProgressDom("tts", prog);
  });

  try {
    const resp = await fetch("/api/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        job_id: jobId,
        lang: reqLang,
        text,
        persona: reqPersona,
        cards: cardsPayload,
      }),
    });

    if (!resp.ok) {
      let errMsg = `HTTP ${resp.status}`;
      try {
        const j = await resp.json();
        if (j.error) errMsg = j.error;
      } catch (_) {}
      throw new Error(errMsg);
    }

    const duration = resp.headers.get("X-TTS-Duration");
    const genSec = resp.headers.get("X-TTS-Gen-Sec");
    const mood = resp.headers.get("X-TTS-Mood") || "balanced";

    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const audio = new Audio(url);
    const meta = { duration, genSec, mood };

    audio.addEventListener("timeupdate", () => {
      if (state.ttsAudio === audio) updateTtsScrubberDom();
    });
    audio.addEventListener("loadedmetadata", () => {
      if (state.ttsAudio === audio) updateTtsScrubberDom();
    });
    audio.addEventListener("ended", () => {
      if (state.ttsAudio === audio) {
        state.ttsState = "idle";
        animateMusicDuck(1.0, 1200);
        refreshTtsUi();
      }
    });
    audio.addEventListener("error", () => {
      if (state.ttsAudio === audio) {
        state.ttsError = "Audio playback interrupted.";
        state.ttsState = "idle";
        animateMusicDuck(1.0, 900);
        refreshTtsUi();
      }
    });

    state.ttsCache.set(cacheKey, { audio, blobUrl: url, meta });
    state.ttsAudio = audio;
    state.ttsActiveKey = cacheKey;
    state.ttsMeta = meta;
    state.ttsProgress = null;

    animateMusicDuck(0.22, 600);
    await audio.play();
    state.ttsState = "playing";
  } catch (err) {
    state.ttsError = err.message || "Local storytelling voice unavailable.";
    state.ttsState = "idle";
    state.ttsTarget = null;
    state.ttsProgress = null;
    animateMusicDuck(1.0, 800);
  } finally {
    stopPoll();
    refreshTtsUi();
    fetchModelsStatus();
  }
}

function toggleMusic() {
  state.musicEnabled = !state.musicEnabled;
  if (!state.musicEnabled) {
    els.audioNey.pause();
    els.audioJazz.pause();
    els.btnMusicPlay.textContent = "▶";
    els.musicTrackLabel.textContent = t(state.lang, "musicOff");
  } else {
    crossfadeTo(state.activeTrack || "jazz");
  }
}

/* --- DRAGGABLE PERSONAL YIN PENDANT --- */
function initDraggableTalisman() {
  const tal = els.talisman;
  let dragging = false;
  let angle = -52;
  tal.addEventListener("pointerdown", (e) => {
    dragging = true;
    tal.classList.add("dragging");
    tal.setPointerCapture(e.pointerId);
  });
  window.addEventListener("pointermove", (e) => {
    if (!dragging) return;
    const r = els.tableStage.getBoundingClientRect();
    const x = Math.max(5, Math.min(95, ((e.clientX - r.left) / r.width) * 100));
    const y = Math.max(7, Math.min(93, ((e.clientY - r.top) / r.height) * 100));
    tal.style.left = `${x.toFixed(2)}%`;
    tal.style.top = `${y.toFixed(2)}%`;
  });
  window.addEventListener("pointerup", () => {
    dragging = false;
    tal.classList.remove("dragging");
  });
  tal.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      angle += e.deltaY > 0 ? 5 : -5;
      tal.style.transform = `translate(-50%, -50%) rotate(${angle}deg)`;
    },
    { passive: false }
  );
}

/* --- SETUP UI & BILINGUAL LANGUAGE ENGINE --- */
function getSpreadName(sp, lang = state.lang) {
  return lang === "fa" ? sp.name_fa || sp.name_en : sp.name_en;
}
function getSpreadTagline(sp, lang = state.lang) {
  return lang === "fa" ? sp.tagline_fa || sp.tagline_en : sp.tagline_en;
}
function getPosLabel(pos, lang = state.lang) {
  return lang === "fa" ? pos.label_fa || pos.label_en : pos.label_en;
}

function updateActiveBoardLanguage() {
  const spread = state.engine?.spreadsById?.[state.selectedSpreadId];
  if (!spread) return;
  if (!els.activeSpreadPill.classList.contains("hidden")) {
    els.activeSpreadPill.textContent = t(state.lang, "spreadPill")(getSpreadName(spread), spread.card_count);
  }
  // Update empty slot placeholders without altering card positions
  els.spreadBoard.querySelectorAll(".card-slot").forEach((slot) => {
    const idx = parseInt(slot.dataset.posIdx, 10);
    const pos = spread.positions[idx];
    if (!pos) return;
    const phNum = slot.querySelector(".slot-num");
    const phLbl = slot.querySelector(".slot-lbl");
    if (phNum) phNum.textContent = fmtNum(pos.index, state.lang);
    if (phLbl) phLbl.textContent = getPosLabel(pos);

    const entry = state.drawn[idx];
    if (entry) {
      const revRib = slot.querySelector(".rev-ribbon");
      if (revRib) revRib.textContent = t(state.lang, "revShort");
      const cap = slot.querySelector(".card-caption");
      if (cap) {
        if (entry.revealed) {
          cap.textContent = `${fmtNum(pos.index, state.lang)}. ${shortCardName(entry.card, state.lang)}${
            entry.isReversed ? ` (${t(state.lang, "revShort")})` : ""
          }`;
        } else {
          cap.textContent = `${fmtNum(pos.index, state.lang)}. ${getPosLabel(pos)}`;
        }
      }
    }
  });
  if (!els.fanTray.classList.contains("hidden")) {
    updateFanPrompt(spread);
  }
  if (!els.revealBar.classList.contains("hidden")) {
    const allRevealed = state.drawn.length > 0 && state.drawn.every((d) => d.revealed);
    els.revealHint.textContent = allRevealed ? t(state.lang, "revealHintAll") : t(state.lang, "revealHintStart");
  }
}

function applyLanguage(lang, { triggerAutoAi = true } = {}) {
  state.lang = lang === "fa" ? "fa" : "en";
  try {
    localStorage.setItem(LANG_STORAGE_KEY, state.lang);
  } catch (_) {}

  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "fa" ? "rtl" : "ltr";
  document.title = t(state.lang, "pageTitle");

  els.brandTitle.textContent = t(state.lang, "brandTitle");
  els.brandSub.textContent = t(state.lang, "brandSub");
  els.btnNewReading.textContent = t(state.lang, "btnNewReading");
  els.btnNewReading.title = t(state.lang, "btnNewReadingTitle");
  els.btnToggleHand.textContent = state.handEnabled ? t(state.lang, "handOn") : t(state.lang, "handOff");
  els.btnToggleHand.title = t(state.lang, "handTitle");
  els.journalBtnText.textContent = t(state.lang, "journalLabel");
  els.btnJournal.title = t(state.lang, "journalTitle");
  els.modelsBtnText.textContent = t(state.lang, "modelsBtnLabel");
  els.btnModels.title = t(state.lang, "modelsBtnTitle");
  if (els.homeModelsText) els.homeModelsText.textContent = t(state.lang, "modelsBtnLabel");
  if (els.btnHomeModels) els.btnHomeModels.title = t(state.lang, "modelsBtnTitle");
  els.modelsEyebrow.textContent = t(state.lang, "modelsEyebrow");
  els.modelsHeading.textContent = t(state.lang, "modelsHeading");
  els.btnRefreshModels.title = t(state.lang, "modelsRefreshTitle");
  els.btnWarmAll.textContent = t(state.lang, "modelsWarmAll");
  els.btnCoolAll.textContent = t(state.lang, "modelsCoolAll");
  els.modelsFooterNote.textContent = t(state.lang, "modelsFooterNote");
  updateModelsBadge();
  if (els.modelsModal && !els.modelsModal.classList.contains("hidden")) {
    renderModelsModal();
  }
  els.btnLangToggle.textContent = t(state.lang, "langToggleBtn");
  els.btnLangToggle.title = t(state.lang, "langToggleTitle");
  els.btnMusicPlay.title = t(state.lang, "musicPlayTitle");
  els.musicVolume.title = t(state.lang, "musicVolTitle");
  els.musicTrackLabel.textContent = state.musicEnabled
    ? state.activeTrack === "ney"
      ? t(state.lang, "musicNey")
      : t(state.lang, "musicJazz")
    : t(state.lang, "musicOff");
  els.talisman.title = t(state.lang, "talismanTitle");

  els.shuffleCaption.textContent = t(state.lang, "shuffleCaption");
  els.btnQuickDraw.textContent = t(state.lang, "quickDraw");
  els.btnRevealAll.textContent = t(state.lang, "revealAll");
  els.btnOpenPanel.textContent = t(state.lang, "readSynthesis");

  els.setupEyebrow.textContent = t(state.lang, "setupEyebrow");
  els.setupTitle.textContent = t(state.lang, "setupTitle");
  els.setupDesc.textContent = t(state.lang, "setupDesc");
  els.lblQuestion.textContent = t(state.lang, "questionLabel");
  els.lblOptional.textContent = t(state.lang, "optional");
  els.questionInput.placeholder = t(state.lang, "questionPlaceholder");
  els.lblFocusLens.textContent = t(state.lang, "focusLens");
  els.lblReversal.textContent = t(state.lang, "reversalPhilosophy");
  els.lblChooseSpread.textContent = t(state.lang, "chooseSpread");
  els.btnStartRitual.textContent = t(state.lang, "startRitual");
  els.lblAutoMusic.innerHTML = t(state.lang, "autoMusicHtml");

  const domLabels = t(state.lang, "domainChips");
  els.domainChips.querySelectorAll(".chip").forEach((c) => {
    if (domLabels[c.dataset.val]) c.textContent = domLabels[c.dataset.val];
  });
  const revLabels = t(state.lang, "reversalChips");
  els.reversalChips.querySelectorAll(".chip").forEach((c) => {
    if (revLabels[c.dataset.val]) c.textContent = revLabels[c.dataset.val];
  });

  els.tabBtnSynthesis.textContent = t(state.lang, "tabFullReading");
  els.tabBtnInspector.textContent = t(state.lang, "tabCardDetails");
  els.btnSaveJournal.textContent = t(state.lang, "btnSave");
  els.btnSaveJournal.title = t(state.lang, "btnSaveTitle");
  els.btnClosePanel.title = t(state.lang, "btnClosePanelTitle");

  els.journalEyebrow.textContent = t(state.lang, "journalEyebrow");
  els.journalHeading.textContent = t(state.lang, "journalHeading");
  els.btnExportJournal.textContent = t(state.lang, "btnExportJournal");

  if (state.engine) {
    renderSpreadGrid();
    updateJournalBadge();
    updateActiveBoardLanguage();
  }

  // Pause active TTS cleanly when switching language (keeps cached audio intact!)
  if (state.ttsState === "playing" || state.ttsState === "paused") {
    stopNarration(false);
  }

  if (state.reading && state.engine) {
    state.reading = state.engine.synthesizeReading({
      spreadId: state.selectedSpreadId,
      question: state.reading.question,
      domain: state.selectedDomain,
      reversalMode: state.reversalMode,
      drawn: state.drawn,
      lang: state.lang,
    });
    const saved = state.aiCache[aiCacheKey(state.selectedModelId, state.lang)];
    if (saved) {
      state.aiNarrative = saved.narrative;
      state.aiModelLabel = saved.modelLabel;
      state.aiElapsedSec = saved.elapsedSec;
      state.aiError = null;
      renderSynthesisTab(state.reading);
    } else {
      state.aiNarrative = null;
      state.aiModelLabel = null;
      state.aiElapsedSec = null;
      state.aiError = null;
      renderSynthesisTab(state.reading);
      const chosenModel = (state.llmStatus?.models || []).find((m) => m.id === state.selectedModelId);
      if (triggerAutoAi && chosenModel && chosenModel.auto_run && !state.aiLoading) {
        requestHumanReading(false);
      }
    }
    if (state.selectedCardIdx !== null && state.drawn[state.selectedCardIdx]?.revealed) {
      renderInspectorTab(state.selectedCardIdx);
    }
  } else if (state.selectedCardIdx !== null && state.drawn[state.selectedCardIdx]?.revealed) {
    renderInspectorTab(state.selectedCardIdx);
  }

  if (!els.journalModal.classList.contains("hidden")) {
    renderJournalModal();
  }
}

function renderSpreadGrid() {
  els.spreadGrid.innerHTML = "";
  for (const sp of state.engine.spreads) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `spread-opt${sp.id === state.selectedSpreadId ? " active" : ""}${sp.is_signature ? " signature" : ""}`;
    const countLabel = state.lang === "fa"
      ? `${fmtNum(sp.card_count, "fa")} کارت`
      : `${sp.card_count} ${sp.card_count === 1 ? "Card" : "Cards"}`;
    btn.innerHTML = `
      <div class="spread-opt-top">
        <span class="spread-opt-name">${esc(getSpreadName(sp))}</span>
        <span class="spread-opt-count">${esc(countLabel)}</span>
      </div>
      <div class="spread-opt-tag">${esc(getSpreadTagline(sp))}</div>
    `;
    btn.addEventListener("click", () => {
      state.selectedSpreadId = sp.id;
      renderSpreadGrid();
    });
    els.spreadGrid.appendChild(btn);
  }
}

function wireChipGroup(container, onSelect) {
  container.addEventListener("click", (e) => {
    const chip = e.target.closest(".chip");
    if (!chip) return;
    container.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    onSelect(chip.dataset.val);
  });
}

/* --- RITUAL FLOW: SHUFFLE -> FAN DRAW -> HAND FLIP -> SYNTHESIS --- */
async function startRitual() {
  const spread = state.engine.spreadsById[state.selectedSpreadId];
  state.shuffledDeck = state.engine.shuffleDeck();
  state.drawn = [];
  state.reading = null;
  state.selectedCardIdx = null;
  state.aiCache = {};
  state.aiNarrative = null;
  state.aiModelLabel = null;
  state.aiElapsedSec = null;
  state.aiLoading = false;
  state.aiError = null;
  stopNarration(true);

  els.setupOverlay.classList.add("hidden");
  els.readingPanel.classList.add("collapsed");
  els.revealBar.classList.add("hidden");
  els.btnOpenPanel.classList.add("hidden");
  els.btnNewReading.classList.remove("hidden");
  els.activeSpreadPill.textContent = t(state.lang, "spreadPill")(getSpreadName(spread), spread.card_count);
  els.activeSpreadPill.classList.remove("hidden");

  if (els.chkAutoMusic.checked && !state.musicEnabled) {
    state.musicEnabled = true;
  }
  if (state.musicEnabled) {
    crossfadeTo("ney");
  }

  // Render empty slots on the velvet table
  renderEmptySlots(spread);

  // Brief mystical shuffle visual
  els.shuffleOverlay.classList.remove("hidden");
  playCardSfx("shuffle");
  await sleep(650);
  playCardSfx("shuffle");
  await sleep(700);
  els.shuffleOverlay.classList.add("hidden");

  // Open fanned arc of face-down cards to pick intuitively
  openFanDeck(spread);
}

function renderEmptySlots(spread) {
  els.spreadBoard.innerHTML = "";
  for (const pos of spread.positions) {
    const slot = document.createElement("div");
    slot.className = "card-slot";
    slot.dataset.posIdx = String(pos.index - 1);
    slot.style.left = `${pos.x}%`;
    slot.style.top = `${pos.y}%`;
    slot.style.setProperty("--slot-scale", String(spread.card_scale || 1));
    if (pos.rotate_deg) {
      slot.style.transform = `translate(-50%, -50%) rotate(${pos.rotate_deg}deg)`;
    }
    slot.innerHTML = `
      <div class="slot-placeholder${pos.index === 1 ? " next-target" : ""}">
        <span class="slot-num">${fmtNum(pos.index, state.lang)}</span>
        <span class="slot-lbl">${esc(getPosLabel(pos))}</span>
      </div>
    `;
    els.spreadBoard.appendChild(slot);
  }
}

function openFanDeck(spread) {
  els.fanTray.classList.remove("hidden");
  els.fanArc.innerHTML = "";
  updateFanPrompt(spread);

  // Display 26 intuitive fanned cards drawn from the top of the cryptographically shuffled 78-card deck
  const count = 26;
  const spreadAngle = 46;
  for (let i = 0; i < count; i++) {
    const frac = i / (count - 1) - 0.5; // -0.5 .. +0.5
    const rot = frac * spreadAngle;
    const fx = frac * 540;
    const fy = Math.abs(frac) * Math.abs(frac) * 90;

    const div = document.createElement("div");
    div.className = "fan-card";
    div.style.setProperty("--fx", `${fx.toFixed(1)}px`);
    div.style.setProperty("--fy", `${fy.toFixed(1)}px`);
    div.style.setProperty("--frot", `${rot.toFixed(1)}deg`);
    div.style.transform = `translate(${fx.toFixed(1)}px, ${fy.toFixed(1)}px) rotate(${rot.toFixed(1)}deg)`;
    div.style.zIndex = String(i + 1);
    div.innerHTML = `<img src="../../deck/frames/card_back_v1.png" alt="Face-down card" />`;

    div.addEventListener("click", () => {
      if (state.drawn.length >= spread.card_count) return;
      div.classList.add("picked");
      placeCardIntoNextSlot(spread, state.shuffledDeck[i]);
    });
    els.fanArc.appendChild(div);
  }
}

function updateFanPrompt(spread) {
  const nextNum = state.drawn.length + 1;
  const pos = spread.positions[nextNum - 1];
  if (pos) {
    els.fanPrompt.textContent = t(state.lang, "pickCardPrompt")(nextNum, spread.card_count, getPosLabel(pos));
  }
}

function placeCardIntoNextSlot(spread, card) {
  const idx = state.drawn.length;
  const pos = spread.positions[idx];
  const isReversed = state.engine.rollReversed(state.reversalMode);
  const entry = { position: pos, card, isReversed, revealed: false };
  state.drawn.push(entry);

  playCardSfx("flip");

  const slot = els.spreadBoard.querySelector(`.card-slot[data-pos-idx="${idx}"]`);
  slot.innerHTML = `
    <div class="tarot-card" data-card-idx="${idx}">
      <div class="card-face card-back">
        <img src="../../deck/frames/card_back_v1.png" alt="Card back" />
      </div>
      <div class="card-face card-front${isReversed ? " is-reversed" : ""}">
        <img src="${esc(card.images.web_thumb)}" alt="${esc(shortCardName(card, state.lang))}" />
        ${isReversed ? `<span class="rev-ribbon">${esc(t(state.lang, "revShort"))}</span>` : ""}
      </div>
    </div>
    <div class="card-caption">${fmtNum(pos.index, state.lang)}. ${esc(getPosLabel(pos))}</div>
  `;

  const cardEl = slot.querySelector(".tarot-card");
  cardEl.addEventListener("click", () => onBoardCardClick(idx));

  // Highlight next empty slot
  const nextSlotPh = els.spreadBoard.querySelector(`.card-slot[data-pos-idx="${idx + 1}"] .slot-placeholder`);
  if (nextSlotPh) nextSlotPh.classList.add("next-target");

  if (state.drawn.length >= spread.card_count) {
    // All cards drawn! Transition cleanly into Reveal phase & crossfade to Cozy Calm Jazz
    els.fanTray.classList.add("hidden");
    els.revealBar.classList.remove("hidden");
    els.btnRevealAll.classList.remove("hidden");
    els.revealHint.textContent = t(state.lang, "revealHintStart");
    if (state.musicEnabled) {
      crossfadeTo("jazz");
    }
  } else {
    updateFanPrompt(spread);
  }
}

async function quickDrawRemaining() {
  const spread = state.engine.spreadsById[state.selectedSpreadId];
  const unpicked = Array.from(els.fanArc.querySelectorAll(".fan-card:not(.picked)"));
  let cursor = 0;
  while (state.drawn.length < spread.card_count && cursor < unpicked.length) {
    const pick = unpicked[cursor++];
    pick.click();
    await sleep(160);
  }
}

/* --- ILLUSTRATED HAND + 3D CARD FLIP --- */
async function onBoardCardClick(idx) {
  const entry = state.drawn[idx];
  if (!entry) return;

  if (!entry.revealed) {
    if (state.animatingHand) return;
    await flipCardWithHand(idx);
  } else {
    selectAndInspectCard(idx);
  }
}

async function flipCardWithHand(idx) {
  const entry = state.drawn[idx];
  const slot = els.spreadBoard.querySelector(`.card-slot[data-pos-idx="${idx}"]`);
  const cardEl = slot.querySelector(".tarot-card");
  if (!cardEl || entry.revealed) return;

  state.animatingHand = true;

  if (state.handEnabled && !els.readerHand.dataset.missing) {
    const hand = els.readerHand;
    hand.classList.remove("hidden", "turning");
    // Position off-bottom first directly underneath the target card
    hand.style.left = `${Math.min(92, entry.position.x + 4)}%`;
    hand.style.top = "112%";
    // Force layout flush
    void hand.offsetWidth;
    hand.classList.add("active");
    // Glide up to touch the lower-right corner of the card
    hand.style.left = `${entry.position.x + 2.5}%`;
    hand.style.top = `${entry.position.y + 6.5}%`;
    await sleep(390);

    // Subtle lift & wrist turn synced with 3D card flip
    hand.classList.add("turning");
    cardEl.classList.add("is-lifting");
    await sleep(130);
    playCardSfx("flip");
    cardEl.classList.remove("is-lifting");
    cardEl.classList.add("is-flipped");
    await sleep(280);

    // Glide gracefully back below table edge
    hand.classList.remove("turning");
    hand.style.top = "116%";
    await sleep(340);
    hand.classList.remove("active");
    hand.classList.add("hidden");
  } else {
    playCardSfx("flip");
    cardEl.classList.add("is-flipped");
    await sleep(260);
  }

  entry.revealed = true;
  state.animatingHand = false;

  // Update caption to show revealed card name
  const cap = slot.querySelector(".card-caption");
  if (cap) {
    cap.textContent = `${fmtNum(entry.position.index, state.lang)}. ${shortCardName(entry.card, state.lang)}${
      entry.isReversed ? ` (${t(state.lang, "revShort")})` : ""
    }`;
  }

  // Auto-open reading panel immediately on each revealed card, and show Full Reading once all are revealed
  const allRevealed = state.drawn.every((d) => d.revealed);
  if (allRevealed) {
    els.btnRevealAll.classList.add("hidden");
    els.btnOpenPanel.classList.remove("hidden");
    els.revealHint.textContent = t(state.lang, "revealHintAll");
    buildAndShowSynthesis();
  } else {
    els.btnOpenPanel.classList.remove("hidden");
    selectAndInspectCard(idx, true);
  }
}

async function revealAllRemaining() {
  for (let i = 0; i < state.drawn.length; i++) {
    if (!state.drawn[i].revealed) {
      await flipCardWithHand(i);
      await sleep(120);
    }
  }
}

/* --- SYNTHESIS & CARD INSPECTOR --- */
function buildAndShowSynthesis() {
  state.reading = state.engine.synthesizeReading({
    spreadId: state.selectedSpreadId,
    question: els.questionInput.value,
    domain: state.selectedDomain,
    reversalMode: state.reversalMode,
    drawn: state.drawn,
    lang: state.lang,
  });

  state.aiCache = {};
  state.aiNarrative = null;
  state.aiModelLabel = null;
  state.aiElapsedSec = null;
  state.aiError = null;
  stopNarration(true);
  renderSynthesisTab(state.reading);
  if (state.selectedCardIdx === null) state.selectedCardIdx = 0;
  renderInspectorTab(state.selectedCardIdx);

  els.readingPanel.classList.remove("collapsed");
  switchPanelTab("synthesis");

  // Auto-run ONLY lightweight CPU-silent / auto-GPU default models (never auto-launch the heavy 7B GPU model!)
  const chosenModel = (state.llmStatus?.models || []).find((m) => m.id === state.selectedModelId);
  if (chosenModel && chosenModel.auto_run) {
    requestHumanReading();
  }
}

async function requestHumanReading(force = false) {
  if (!state.reading || state.aiLoading) return;
  const modelId = state.selectedModelId;
  const reqLang = state.lang;
  const cacheK = aiCacheKey(modelId, reqLang);

  // Pause active playback without deleting cached voice clips!
  stopNarration(false);

  // Instant restore when switching back to a (model + lang) already generated for this spread
  if (!force && state.aiCache[cacheK]) {
    const saved = state.aiCache[cacheK];
    state.aiNarrative = saved.narrative;
    state.aiModelLabel = saved.modelLabel;
    state.aiElapsedSec = saved.elapsedSec;
    state.aiError = null;
    renderSynthesisTab(state.reading);
    return;
  }

  state.aiLoading = true;
  state.aiError = null;
  const chosen = (state.llmStatus?.models || []).find((m) => m.id === modelId);
  const faBadge = state.llmStatus?.fa_translator?.device_badge;
  const badge = reqLang === "fa" && faBadge
    ? faBadge
    : chosen?.device_badge || (state.llmStatus?.device_badge || "CPU");
  state.aiProgress = {
    pct: 4,
    stage: t(reqLang, "aiPreparingStage"),
    detail: reqLang === "fa"
      ? (state.llmStatus?.fa_translator?.label || "TranslateGemma-4B Hasti LoRA")
      : (chosen ? chosen.label : "Local Translator"),
    badge,
    elapsed: 0,
  };
  renderSynthesisTab(state.reading);

  const jobId = makeJobId("ai");
  const stopPoll = startProgressPoll(jobId, state.aiProgress.stage, badge, (prog) => {
    state.aiProgress = prog;
    patchProgressDom("ai", prog);
  });

  const r = state.reading;
  const payload = {
    job_id: jobId,
    lang: reqLang,
    model_id: modelId,
    spread_name: r.spread.name_en,
    question: r.question,
    domain: r.domain,
    cards: r.cardReadings.map((cr) => ({
      pos_index: cr.position.index,
      pos_label: cr.position.label_en,
      pos_prompt: cr.position.prompt_en,
      card_name: cr.card.name_en,
      is_reversed: cr.isReversed,
      element: cr.card.element,
      suit: cr.card.suit_en,
      keywords: cr.keywordsEn || cr.keywords,
      domain_text: (cr.domainInsightEn || cr.domainInsight).text,
      hasti_voice_en: cr.hastiVoiceEn,
    })),
    pairs: r.pairs.map((p) => ({
      ...p,
      cardA: p.cardA_en || p.cardA,
      cardB: p.cardB_en || p.cardB,
      elA: p.elA_en || p.elA,
      elB: p.elB_en || p.elB,
      label: p.label_en || p.label,
      summary: p.summary_en || p.summary,
    })),
    macro_notes: r.macro.highlights.map((h) => ({
      ...h,
      title: h.title_en || h.title,
      text: h.text_en || h.text,
    })),
  };

  try {
    const resp = await fetch("/api/narrate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok || !data.ok) {
      throw new Error(data.error || `HTTP ${resp.status}`);
    }
    const saved = {
      narrative: data.narrative,
      modelLabel: data.model || modelId,
      elapsedSec: data.elapsed_sec,
    };
    state.aiCache[cacheK] = saved;
    // Bonus: when Persian succeeds, also pre-cache its English stage-1 prose so toggling to EN is 0s instant!
    if (reqLang === "fa" && data.narrative_en && !state.aiCache[aiCacheKey(modelId, "en")]) {
      state.aiCache[aiCacheKey(modelId, "en")] = {
        narrative: data.narrative_en,
        modelLabel: (data.model || "").split("+")[0].trim() || modelId,
        elapsedSec: null,
      };
    }
    if (state.lang === reqLang) {
      state.aiNarrative = saved.narrative;
      state.aiModelLabel = saved.modelLabel;
      state.aiElapsedSec = saved.elapsedSec;
    }
  } catch (err) {
    state.aiError = err.message || t(reqLang, "aiUnavailable");
  } finally {
    stopPoll();
    state.aiLoading = false;
    state.aiProgress = null;
    if (state.reading) renderSynthesisTab(state.reading);
    fetchModelsStatus();
  }
}

function renderSynthesisTab(r) {
  const isFa = state.lang === "fa";
  const elPills = ["Fire", "Water", "Air", "Earth"]
    .map(
      (el) => `
      <div class="el-pill">
        <strong>${fmtNum(r.macro.elCounts[el], state.lang)}</strong>
        <span>${esc(getElementLabel(el, state.lang))}</span>
      </div>`
    )
    .join("");

  const pairsHtml = r.pairs.length
    ? `<div class="sec-block">
        <div class="sec-label">${esc(t(state.lang, "elementalDignities"))}</div>
        ${r.pairs
          .map(
            (p) => `
          <div class="pair-item ${esc(p.relation)}">
            <div><strong>${esc(p.cardA)}</strong> (${esc(p.elA)}) ↔ <strong>${esc(p.cardB)}</strong> (${esc(p.elB)}) — <em>${esc(p.label)}</em></div>
            <div style="margin-top:3px;color:var(--muted)">${esc(p.summary)}</div>
          </div>`
          )
          .join("")}
      </div>`
    : "";

  const macroHtml = r.macro.highlights.length
    ? `<div class="sec-block">
        <div class="sec-label">${esc(t(state.lang, "spreadPatternScanner"))}</div>
        ${r.macro.highlights
          .map(
            (h) => `
          <div class="macro-item">
            <strong>${esc(h.title)}:</strong> ${esc(h.text)}
          </div>`
          )
          .join("")}
      </div>`
    : "";

  const cardsSummaryHtml = r.cardReadings
    .map((cr, i) => {
      const cName = shortCardName(cr.card, state.lang);
      const revSuffix = cr.isReversed ? ` (${t(state.lang, "revFull")})` : "";
      return `
      <div class="pos-mini-card" data-inspect-idx="${i}">
        <img src="${esc(cr.card.images.web_thumb)}" class="${cr.isReversed ? "rev" : ""}" alt="${esc(cName)}" />
        <div>
          <div class="pos-mini-pos">${fmtNum(cr.position.index, state.lang)}. ${esc(getPosLabel(cr.position))} · ${esc(getElementLabel(cr.card.element, state.lang))}</div>
          <div class="pos-mini-title">${esc(cName)}${esc(revSuffix)}</div>
          <div class="pos-mini-text">${esc(cr.domainInsight.text)}</div>
        </div>
      </div>`;
    })
    .join("");

  const galleryHtml = r.cardReadings
    .map((cr, i) => {
      const cName = shortCardName(cr.card, state.lang);
      return `
      <div class="gallery-thumb" data-inspect-idx="${i}" title="${esc(t(state.lang, "clickToInspect")(cName))}">
        <img src="${esc(cr.card.images.web_thumb)}" class="${cr.isReversed ? "rev" : ""}" alt="${esc(cName)}" />
        <div class="gallery-thumb-lbl">${fmtNum(cr.position.index, state.lang)}. ${esc(cName)}</div>
      </div>`;
    })
    .join("");

  const ttsBarHtml = (() => {
    const ttsInfo = activeTtsInfo(state.lang);
    if (!ttsInfo?.available) {
      return isFa ? `<div class="tts-phase4-note">🎙️ ${esc(t("fa", "ttsPhase4Note"))}</div>` : "";
    }
    const personas = ttsInfo.personas || [];
    const curPersona = activeTtsPersona(state.lang);
    const isThis = state.ttsTarget === "reading";
    const loading = isThis && state.ttsState === "loading";
    const playing = isThis && state.ttsState === "playing";
    const paused = isThis && state.ttsState === "paused";

    const btnLabel = loading
      ? `<span class="flame-pulse" style="width:8px;height:8px"></span> ${esc(t(state.lang, "ttsWeaving"))}`
      : playing
      ? esc(t(state.lang, "ttsPause"))
      : paused
      ? esc(t(state.lang, "ttsResume"))
      : esc(t(state.lang, "ttsListen"));

    const moodLabel = state.ttsMeta?.mood ? getMoodLabel(state.ttsMeta.mood, state.lang) : "";

    const curReadingText = getReadingSpeakText();
    const isReadingAudioCached = Boolean(
      curReadingText && state.ttsCache.has(makeTtsCacheKey("reading", curReadingText, curPersona, state.lang))
    );

    const isF5 = isFa && curPersona.startsWith("f5_");
    const ttsBadge = isFa
      ? (isF5 ? (ttsInfo?.device_badge || "RTX 4060 GPU") : "CPU · Piper")
      : (ttsInfo?.device_badge || "CPU");
    const metaText = loading
      ? t(state.lang, "ttsInflecting")(ttsBadge)
      : playing
      ? t(state.lang, "ttsSpeaking")(moodLabel, state.ttsMeta?.duration)
      : paused
      ? t(state.lang, "ttsPaused")
      : state.ttsError
      ? `${t(state.lang, "ttsVoiceNotePrefix")} ${state.ttsError}`
      : isReadingAudioCached
      ? t(state.lang, "ttsCached")
      : t(state.lang, "ttsReadyMeta")(ttsBadge);

    const progressOrScrubberHtml = loading
      ? renderProgressBoxHtml("tts", state.ttsProgress)
      : playing || paused
      ? renderTtsScrubberHtml()
      : "";

    return `
      <div class="tts-bar">
        <button id="btnTtsReading" type="button" class="tts-play-btn${playing ? " is-playing" : ""}" ${loading ? "disabled" : ""}>${btnLabel}</button>
        ${playing || paused ? `<button id="btnTtsStop" type="button" class="tts-stop-btn" title="${esc(t(state.lang, "ttsStopTitle"))}">${esc(t(state.lang, "ttsStop"))}</button>` : ""}
        <select id="personaSelect" class="persona-select" title="${esc(t(state.lang, "ttsPersonaTitle"))}">
          ${personas
            .map((p) => {
              const cachedMark =
                curReadingText && state.ttsCache.has(makeTtsCacheKey("reading", curReadingText, p.id, state.lang))
                  ? "✓ "
                  : "";
              return `<option value="${esc(p.id)}" ${p.id === curPersona ? "selected" : ""}>${cachedMark}${esc(p.label)}</option>`;
            })
            .join("")}
        </select>
        ${progressOrScrubberHtml}
        ${!loading ? `<div class="tts-meta${playing ? " is-active" : ""}">${esc(metaText)}</div>` : ""}
      </div>`;
  })();

  const aiSectionHtml = (() => {
    const models = state.llmStatus?.models || [];
    const selectorHtml = models.length
      ? `<select id="modelSelect" class="model-select" dir="ltr" title="Choose local translator model">
          ${models
            .map(
              (m) =>
                `<option value="${esc(m.id)}" ${m.id === state.selectedModelId ? "selected" : ""}>${
                  state.aiCache[aiCacheKey(m.id, state.lang)] ? "✓ " : ""
                }${esc(m.label)}</option>`
            )
            .join("")}
        </select>`
      : "";

    if (state.aiLoading) {
      return `
        <div class="ai-story-box">
          <div class="ai-story-head">
            <span class="ai-badge">${esc(t(state.lang, "aiBadgeOffline"))}</span>
            ${selectorHtml}
          </div>
          ${renderProgressBoxHtml("ai", state.aiProgress)}
        </div>`;
    }
    if (state.aiNarrative) {
      const paras = state.aiNarrative
        .split(/\n+/)
        .map((p) => p.trim())
        .filter(Boolean)
        .map((p) => `<p>${esc(p)}</p>`)
        .join("");
      const elapsedSuffix = state.aiElapsedSec
        ? ` · ${fmtNum(state.aiElapsedSec, state.lang)}${t(state.lang, "secSuffix")}`
        : "";
      return `
        <div class="ai-story-box">
          <div class="ai-story-head">
            <span class="ai-badge">${esc(t(state.lang, "aiBadgePersonal"))}</span>
            <button id="btnWeaveAi" class="gold-btn-sm" style="padding:2px 9px;font-size:11.5px">${esc(t(state.lang, "aiTranslateAgain"))}</button>
          </div>
          <div class="ai-toolbar">
            ${selectorHtml}
            <span class="ai-meta"><bdi dir="ltr">${esc(state.aiModelLabel || "")}</bdi>${esc(elapsedSuffix)}</span>
          </div>
          ${ttsBarHtml}
          <div class="ai-prose">${paras}</div>
        </div>`;
    }
    return `
      <div class="ai-story-box">
        <div class="ai-story-head">
          <span class="ai-badge">${esc(t(state.lang, "aiBadgeLocal"))}</span>
          <button id="btnWeaveAi" class="gold-btn-sm">${esc(t(state.lang, "aiTranslateSpread"))}</button>
        </div>
        <div class="ai-toolbar">
          ${selectorHtml}
        </div>
        ${ttsBarHtml}
        <div class="ai-meta">${esc(t(state.lang, "aiIdleHint"))}</div>
        ${state.aiError ? `<div class="ai-error">${esc(t(state.lang, "aiNotePrefix"))} ${esc(state.aiError)}</div>` : ""}
      </div>`;
  })();

  const qOpen = isFa ? "«" : "“";
  const qClose = isFa ? "»" : "”";
  const headerStr = t(state.lang, "readingHeader")(getSpreadName(r.spread), getDomainLabel(r.domain, state.lang));

  els.tabSynthesis.innerHTML = `
    <div class="sec-block">
      <div class="sec-label">${esc(headerStr)}</div>
      <div class="spread-gallery">${galleryHtml}</div>
      ${r.question ? `<p class="narrative-p question-quote" style="color:var(--gold-hi);font-style:italic">${qOpen}${esc(r.question)}${qClose}</p>` : ""}
    </div>

    ${aiSectionHtml}

    <details class="bridge-accordion" ${state.aiNarrative ? "" : "open"} style="margin-bottom:16px">
      <summary>${esc(t(state.lang, "instantSynthesisSummary"))}</summary>
      <div style="margin-top:10px">
        <p class="narrative-p">${mdToHtml(r.opening)}</p>
        ${r.weaveLines.map((w) => `<p class="narrative-p">${mdToHtml(w)}</p>`).join("")}
        <p class="narrative-p">${mdToHtml(r.closing)}</p>
      </div>
    </details>

    <div class="sec-block">
      <div class="sec-label">${esc(t(state.lang, "elementalBalance"))}</div>
      <div class="el-bars">${elPills}</div>
    </div>

    ${macroHtml}
    ${pairsHtml}

    <div class="sec-block">
      <div class="sec-label">${esc(t(state.lang, "cardByCardHeader"))}</div>
      ${cardsSummaryHtml}
    </div>
  `;

  const weaveBtn = document.getElementById("btnWeaveAi");
  if (weaveBtn) weaveBtn.addEventListener("click", () => requestHumanReading(true));
  const modelSel = document.getElementById("modelSelect");
  if (modelSel) {
    modelSel.addEventListener("change", () => {
      state.selectedModelId = modelSel.value;
      // Restores cached reading instantaneously if already generated, else runs once
      requestHumanReading(false);
    });
  }

  const ttsBtn = document.getElementById("btnTtsReading");
  if (ttsBtn) ttsBtn.addEventListener("click", () => toggleNarration("reading"));
  const ttsStop = document.getElementById("btnTtsStop");
  if (ttsStop) ttsStop.addEventListener("click", () => stopNarration(false));
  bindTtsScrubber();
  const personaSel = document.getElementById("personaSelect");
  if (personaSel) {
    personaSel.addEventListener("change", () => {
      const wasPlaying = state.ttsState === "playing" && state.ttsTarget === "reading";
      setActiveTtsPersona(personaSel.value, state.lang);
      // Pause current voice without deleting cached clips for other voices/models!
      stopNarration(false);
      if (wasPlaying) toggleNarration("reading");
    });
  }

  els.tabSynthesis.querySelectorAll(".pos-mini-card, .gallery-thumb").forEach((el) => {
    el.addEventListener("click", () => {
      selectAndInspectCard(parseInt(el.dataset.inspectIdx, 10), true);
    });
  });
}

function selectAndInspectCard(idx, openPanel = true) {
  state.selectedCardIdx = idx;
  els.spreadBoard.querySelectorAll(".tarot-card").forEach((c) => c.classList.remove("is-selected"));
  const activeCard = els.spreadBoard.querySelector(`.tarot-card[data-card-idx="${idx}"]`);
  if (activeCard) activeCard.classList.add("is-selected");

  renderInspectorTab(idx);
  if (openPanel) {
    els.readingPanel.classList.remove("collapsed");
    switchPanelTab("inspector");
  }
}

function renderInspectorTab(idx) {
  const isFa = state.lang === "fa";
  const entry = state.drawn[idx];
  if (!entry || !entry.revealed) {
    els.tabInspector.innerHTML = `<p style="color:var(--muted)">${esc(t(state.lang, "inspectorEmpty"))}</p>`;
    return;
  }
  const { card, isReversed, position } = entry;
  const spread = state.engine.spreadsById[state.selectedSpreadId];
  const effDom = state.selectedDomain === "auto" ? spread.default_domain : state.selectedDomain;
  const dom = state.engine.getDomainInsight(card, isReversed, effDom, state.lang);
  const kws = (
    isFa
      ? isReversed
        ? card.keywords.reversed_fa || card.keywords.reversed
        : card.keywords.upright_fa || card.keywords.upright
      : isReversed
      ? card.keywords.reversed
      : card.keywords.upright
  ).slice(0, 6);
  const guideList = (
    isFa
      ? isReversed
        ? card.meanings.reversed_list_fa || card.meanings.reversed_list
        : card.meanings.upright_list_fa || card.meanings.upright_list
      : isReversed
      ? card.meanings.reversed_list
      : card.meanings.upright_list
  ).slice(0, 5);
  const qsList = (isFa ? card.questions_to_ask_fa || card.questions_to_ask : card.questions_to_ask).slice(0, 3);

  const bridgeRowsHtml = card.persian_bridge
    .map(
      (b) => `
      <div class="bridge-row">
        <div class="bridge-rws"><bdi dir="ltr">${mdToHtml(b.rws_symbol)}</bdi></div>
        <div class="bridge-fa"><strong>${mdToHtml(b.persian_element)}</strong> — ${mdToHtml(b.reasoning_fa)}</div>
      </div>`
    )
    .join("");

  const cardTtsInfo = activeTtsInfo(state.lang);
  const cardSpeakKey = makeTtsCacheKey("card", getCardSpeakText(idx), activeTtsPersona(state.lang), state.lang);
  const isThisCard = state.ttsTarget === "card" && state.ttsActiveKey === cardSpeakKey;
  const cardLoading = isThisCard && state.ttsState === "loading";
  const cardPlaying = isThisCard && state.ttsState === "playing";
  const cardPaused = isThisCard && state.ttsState === "paused";

  const heroTitle = isFa ? fullCardName(card, "fa") : card.name_en;
  const heroSub = isFa ? card.name_en : card.name_fa;
  const suitDisp = isFa ? card.suit_fa || card.suit_en : card.suit_en;
  const elDisp = getElementLabel(card.element, state.lang);
  const zodiacDisp = isFa ? card.astrology.zodiac_fa || card.astrology.zodiac : card.astrology.zodiac;
  const voiceText = isFa ? card.hasti_voice.fa || card.hasti_voice.en : card.hasti_voice.en;

  els.tabInspector.innerHTML = `
    <div class="insp-hero">
      <div class="insp-card-thumb-wrap">
        <img id="inspCardThumb" src="${esc(card.images.web_thumb)}" class="${isReversed ? "rev" : ""}" alt="${esc(heroTitle)}" title="${esc(t(state.lang, "cardZoomTitle"))}" />
        <button id="btnInspCardZoom" type="button" class="insp-card-zoom-btn" title="${esc(t(state.lang, "cardZoomTitle"))}">${esc(t(state.lang, "cardZoomBtn"))}</button>
      </div>
      <div>
        <div class="sec-label">${fmtNum(position.index, state.lang)}. ${esc(getPosLabel(position))}</div>
        <div class="insp-title">${esc(heroTitle)}${isReversed ? ` (${esc(t(state.lang, "revFull"))})` : ""}</div>
        <div class="insp-fa">${esc(heroSub)}</div>
        <div style="font-size:12px;color:var(--muted)">
          ${esc(suitDisp)} · ${esc(t(state.lang, "elementLabelPrefix"))} <strong>${esc(elDisp)}</strong>
          ${zodiacDisp ? ` · ${esc(zodiacDisp)}` : ""}
        </div>
        <div class="kw-row">${kws.map((k) => `<span class="kw-tag">${esc(k)}</span>`).join("")}</div>
      </div>
    </div>

    <div class="sec-block">
      <div class="sec-label">${esc(dom.label)}</div>
      <p class="narrative-p">${esc(dom.text)}</p>
    </div>

    <div class="sec-block">
      <div class="sec-head-row">
        <div class="sec-label">${esc(t(state.lang, "hastiVoiceHeading"))}</div>
        ${
          cardTtsInfo?.available
            ? `<button id="btnTtsCard" type="button" class="tts-play-btn${
                cardPlaying ? " is-playing" : ""
              }" style="padding:3px 10px;font-size:11.5px" ${
                cardLoading ? "disabled" : ""
              }>${
                cardLoading
                  ? esc(t(state.lang, "ttsCardWeaving"))
                  : cardPlaying
                  ? esc(t(state.lang, "ttsCardPause"))
                  : cardPaused
                  ? esc(t(state.lang, "ttsCardResume"))
                  : esc(t(state.lang, "ttsCardListen"))
              }</button>`
            : ""
        }
      </div>
      ${
        cardLoading
          ? `<div style="margin-bottom:8px">${renderProgressBoxHtml("tts", state.ttsProgress)}</div>`
          : cardPlaying || cardPaused
          ? `<div style="margin-bottom:8px">${renderTtsScrubberHtml()}</div>`
          : ""
      }
      <p class="narrative-p">${mdToHtml(voiceText)}</p>
    </div>

    <div class="sec-block">
      <div class="sec-label">${esc(isReversed ? t(state.lang, "tradShadowNotes") : t(state.lang, "tradLightNotes"))}</div>
      <ul class="bullet-list">
        ${guideList.map((g) => `<li>${esc(g)}</li>`).join("")}
      </ul>
    </div>

    ${
      qsList.length
        ? `<div class="sec-block">
            <div class="sec-label">${esc(t(state.lang, "reflectionQuestions"))}</div>
            <ul class="bullet-list">
              ${qsList.map((q) => `<li class="reflection-q"><em>${esc(q)}</em></li>`).join("")}
            </ul>
          </div>`
        : ""
    }

    <details class="bridge-accordion">
      <summary>${esc(t(state.lang, "bridgeSummary")(card.persian_bridge.length))}</summary>
      ${bridgeRowsHtml}
    </details>
  `;

  const cardTtsBtn = document.getElementById("btnTtsCard");
  if (cardTtsBtn) {
    cardTtsBtn.addEventListener("click", () => toggleNarration("card", idx));
  }
  const openZoom = () => openCardLightbox(card, position, isReversed);
  const thumbImg = document.getElementById("inspCardThumb");
  if (thumbImg) thumbImg.addEventListener("click", openZoom);
  const zoomBtn = document.getElementById("btnInspCardZoom");
  if (zoomBtn) zoomBtn.addEventListener("click", openZoom);
  if (state.ttsTarget === "card") bindTtsScrubber();
}

let _lightboxReversed = false;

function updateLightboxFlipState() {
  if (!els.lightboxImg || !els.btnLightboxFlip) return;
  els.lightboxImg.classList.toggle("is-reversed", _lightboxReversed);
  els.btnLightboxFlip.textContent = _lightboxReversed
    ? t(state.lang, "lightboxRotateUpright")
    : t(state.lang, "lightboxRotateReversed");
}

function openCardLightbox(card, position, isReversed) {
  if (!els.cardLightbox || !els.lightboxImg) return;
  const isFa = state.lang === "fa";
  const heroTitle = isFa ? fullCardName(card, "fa") : card.name_en;
  const heroSub = isFa ? card.name_en : card.name_fa;
  const orientLabel = isReversed ? t(state.lang, "revFull") : t(state.lang, "uprightFull");
  const posLabel = position ? `${fmtNum(position.index, state.lang)}. ${getPosLabel(position)} · ` : "";

  els.lightboxTitle.textContent = `${heroTitle}${isReversed ? ` (${t(state.lang, "revFull")})` : ""}`;
  els.lightboxSub.textContent = `${posLabel}${heroSub} · ${orientLabel}`;

  const fullSrc = card.images?.master_full || card.images?.web_thumb || "";
  const fallbackSrc = card.images?.web_thumb || "";
  els.lightboxImg.onerror = () => {
    if (fallbackSrc && els.lightboxImg.src !== fallbackSrc) {
      els.lightboxImg.onerror = null;
      els.lightboxImg.src = fallbackSrc;
    }
  };
  els.lightboxImg.src = fullSrc;
  els.lightboxImg.alt = heroTitle;

  _lightboxReversed = Boolean(isReversed);
  updateLightboxFlipState();
  els.cardLightbox.classList.remove("hidden");
}

function closeCardLightbox() {
  if (els.cardLightbox) els.cardLightbox.classList.add("hidden");
}

function switchPanelTab(tabName) {
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabName));
  els.tabSynthesis.classList.toggle("hidden", tabName !== "synthesis");
  els.tabInspector.classList.toggle("hidden", tabName !== "inspector");
}

/* --- LOCAL JOURNAL --- */
function loadJournal() {
  try {
    return JSON.parse(localStorage.getItem(JOURNAL_KEY) || "[]");
  } catch (_) {
    return [];
  }
}

function updateJournalBadge() {
  els.journalCount.textContent = fmtNum(loadJournal().length, state.lang);
}

function saveCurrentReadingToJournal() {
  if (!state.reading) return;
  const list = loadJournal();
  const entry = {
    id: Date.now(),
    lang: state.lang,
    timestamp: state.reading.timestamp,
    spread: getSpreadName(state.reading.spread, state.lang),
    question: state.reading.question,
    domain: state.reading.domain,
    cards: state.reading.cardReadings.map((cr) => ({
      position: getPosLabel(cr.position, state.lang),
      card: shortCardName(cr.card, state.lang),
      reversed: cr.isReversed,
    })),
    opening: state.aiNarrative || state.reading.opening,
    closing: state.aiNarrative ? "" : state.reading.closing,
  };
  list.unshift(entry);
  localStorage.setItem(JOURNAL_KEY, JSON.stringify(list));
  updateJournalBadge();
  els.btnSaveJournal.textContent = t(state.lang, "btnSaved");
  setTimeout(() => {
    els.btnSaveJournal.textContent = t(state.lang, "btnSave");
  }, 1800);
}

function renderJournalModal() {
  const list = loadJournal();
  if (!list.length) {
    els.journalList.innerHTML = `<p style="color:var(--muted)">${t(state.lang, "journalEmptyHtml")}</p>`;
    return;
  }
  const qOpen = state.lang === "fa" ? "«" : "“";
  const qClose = state.lang === "fa" ? "»" : "”";
  const revTag = t(state.lang, "revShort");
  els.journalList.innerHTML = list
    .map(
      (j) => `
      <div class="journal-entry">
        <div class="journal-entry-head">
          <span>${esc(j.spread)}</span>
          <span style="font-weight:400;color:var(--muted)">${esc(formatJournalDate(j.timestamp, state.lang))}</span>
        </div>
        ${j.question ? `<div class="journal-entry-meta">${esc(t(state.lang, "journalQuestionPrefix"))} ${qOpen}${esc(j.question)}${qClose}</div>` : ""}
        <div class="journal-entry-meta">
          ${esc(t(state.lang, "journalCardsPrefix"))} ${j.cards.map((c) => `${esc(c.position)}: <strong>${esc(c.card)}${c.reversed ? ` (${esc(revTag)})` : ""}</strong>`).join(" · ")}
        </div>
        <div class="journal-entry-text">${mdToHtml(j.opening)}</div>
      </div>`
    )
    .join("");
}

function exportJournalJson() {
  const blob = new Blob([JSON.stringify(loadJournal(), null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `hasti_tarot_journal_${new Date().toISOString().slice(0, 10)}.json`;
  a.click();
  URL.revokeObjectURL(a.href);
}

/* --- LOCAL AI MODELS WARM-UP / COOL-DOWN WINDOW --- */
function updateModelsBadge() {
  const st = state.modelsStatus;
  const warmCount = st ? Number(st.warm_count || 0) : 0;
  const coreTotal = st ? Number(st.core_total_count || 4) : 4;
  const busy = Boolean(state.modelsBusy || st?.busy);
  const badgeText = `${fmtNum(warmCount, state.lang)}/${fmtNum(coreTotal, state.lang)}`;

  const pairs = [
    [els.btnModels, els.modelsBtnDot, els.modelsWarmBadge],
    [els.btnHomeModels, els.homeModelsDot, els.homeModelsBadge],
  ];
  for (const [btn, dot, badge] of pairs) {
    if (!btn || !dot || !badge) continue;
    badge.textContent = badgeText;
    btn.classList.toggle("has-warm", warmCount > 0);
    dot.classList.toggle("is-busy", busy);
    dot.classList.toggle("is-warm", !busy && warmCount > 0);
    dot.classList.toggle("is-cold", !busy && warmCount === 0);
  }
}

async function fetchModelsStatus() {
  try {
    const res = await fetch("/api/models/status", { cache: "no-store" });
    if (res.ok) {
      state.modelsStatus = await res.json();
      updateModelsBadge();
      if (els.modelsModal && !els.modelsModal.classList.contains("hidden")) {
        renderModelsModal();
      }
    }
  } catch (_) {
    // Ignore transient network errors
  }
}

function renderModelRowHtml(m) {
  const isFa = state.lang === "fa";
  const name = isFa ? m.name_fa : m.name_en;
  const role = isFa ? m.role_fa : m.role_en;
  const isBusyRow =
    state.modelsBusy &&
    (state.modelsBusyTarget === m.id ||
      (state.modelsBusyTarget === "warm_all" && m.in_warm_all && m.available && !m.warm) ||
      (state.modelsBusyTarget === "cool_all" && m.warm));

  let statusClass = "is-cold";
  let statusText = t(state.lang, "modelsStatusCold");
  if (!m.available) {
    statusText = t(state.lang, "modelsStatusUnavailable");
  } else if (isBusyRow) {
    statusClass = "is-busy";
    statusText = t(state.lang, "modelsStatusBusy");
  } else if (m.warm) {
    statusClass = "is-warm";
    statusText = t(state.lang, "modelsStatusWarm");
  }

  const actionBtn = !m.available
    ? ""
    : m.warm
      ? `<button type="button" class="model-row-btn cool-btn" data-action="cool" data-model="${esc(m.id)}" ${state.modelsBusy ? "disabled" : ""}>❄ ${esc(t(state.lang, "modelsCoolBtn"))}</button>`
      : `<button type="button" class="model-row-btn warm-btn" data-action="warm" data-model="${esc(m.id)}" ${state.modelsBusy ? "disabled" : ""}>🔥 ${esc(t(state.lang, "modelsWarmBtn"))}</button>`;

  const qwenHint = m.exclusive_heavy
    ? `<div class="model-row-hint">${esc(t(state.lang, "modelsQwenHint"))}</div>`
    : "";

  return `
    <div class="model-row ${m.warm ? "is-warm" : ""} ${!m.available ? "is-unavailable" : ""}">
      <div class="model-row-info">
        <div class="model-row-name">
          <span>${esc(name)}</span>
          <span class="model-status-pill ${statusClass}">
            <span class="model-dot ${statusClass}"></span>
            <span>${esc(statusText)}</span>
          </span>
        </div>
        <div class="model-row-meta">${esc(role)} · <bdi dir="ltr">${esc(m.device_badge)} · ${esc(m.vram_est)}</bdi></div>
        ${qwenHint}
      </div>
      <div class="model-row-actions">
        ${actionBtn}
      </div>
    </div>`;
}

function renderModelsModal() {
  const st = state.modelsStatus;
  if (!els.modelsList) return;

  const models = st?.models || [];
  const coreModels = models.filter((m) => m.group === "core");
  const optModels = models.filter((m) => m.group !== "core");

  const warmCount = st ? Number(st.warm_count || 0) : 0;
  const totalAvail = st ? Number(st.total_available || 0) : 0;
  const badge = st?.device_badge || "CPU";
  const allCoreWarm = coreModels.filter((m) => m.available).every((m) => m.warm);

  const summaryFn = t(state.lang, "modelsSummary");
  els.modelsSummaryText.textContent =
    typeof summaryFn === "function"
      ? summaryFn(warmCount, totalAvail, badge)
      : `${warmCount} / ${totalAvail} · ${badge}`;
  els.btnWarmAll.disabled = state.modelsBusy || !models.length || allCoreWarm || coreModels.every((m) => !m.available);
  els.btnCoolAll.disabled = state.modelsBusy || warmCount === 0;
  els.btnRefreshModels.disabled = state.modelsBusy;

  if (state.modelsProgress) {
    els.modelsProgressWrap.classList.remove("hidden");
    els.modelsProgressWrap.innerHTML = renderProgressBoxHtml("models", state.modelsProgress);
  } else {
    els.modelsProgressWrap.classList.add("hidden");
    els.modelsProgressWrap.innerHTML = "";
  }

  if (state.modelsError) {
    els.modelsError.classList.remove("hidden");
    els.modelsError.textContent = state.modelsError;
  } else {
    els.modelsError.classList.add("hidden");
    els.modelsError.textContent = "";
  }

  if (!models.length) {
    els.modelsList.innerHTML = `<p style="color:var(--muted);padding:10px 2px;font-size:13px">${
      state.lang === "fa"
        ? "در حالِ اتصال به موتورِ محلی… اگر پنجره خالی ماند، پنجرهٔ بازی را کامل ببند و دوباره باز کن."
        : "Connecting to local AI server… If this stays empty, close the Hasti Tarot window completely and reopen it so the updated local server starts."
    }</p>`;
    return;
  }

  els.modelsList.innerHTML = `
    <div class="models-group-title">${esc(t(state.lang, "modelsGroupCore"))}</div>
    ${coreModels.map(renderModelRowHtml).join("")}
    <div class="models-group-title is-optional">${esc(t(state.lang, "modelsGroupOptional"))}</div>
    ${optModels.map(renderModelRowHtml).join("")}
  `;

  els.modelsList.querySelectorAll(".model-row-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const act = btn.dataset.action;
      const mid = btn.dataset.model;
      if (act && mid) runModelAction(act, mid);
    });
  });
}

async function runModelAction(action, modelId = "") {
  if (state.modelsBusy) return;
  state.modelsBusy = true;
  state.modelsBusyTarget = modelId || action;
  state.modelsError = null;

  const jobId = makeJobId("mdl");
  const isWarm = action === "warm" || action === "warm_all";
  const initStage = isWarm ? t(state.lang, "modelsActionWarming") : t(state.lang, "modelsActionCooling");
  const badge = state.modelsStatus?.device_badge || "CPU";

  state.modelsProgress = { pct: 6, stage: initStage, detail: modelId || action, badge, elapsed: 0 };
  updateModelsBadge();
  renderModelsModal();

  const stopPoll = startProgressPoll(jobId, initStage, badge, (prog) => {
    state.modelsProgress = prog;
    if (document.getElementById("modelsProgressBox")) {
      patchProgressDom("models", prog);
    }
  });

  try {
    const resp = await fetch("/api/models/action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        action,
        model_id: modelId || undefined,
        job_id: jobId,
        lang: state.lang,
      }),
    });
    const data = await resp.json();
    if (data.status) {
      state.modelsStatus = data.status;
    }
    if (!resp.ok || !data.ok) {
      throw new Error(data.error || `HTTP ${resp.status}`);
    }
  } catch (err) {
    state.modelsError = err.message || "Model action failed.";
    await fetchModelsStatus();
  } finally {
    stopPoll();
    state.modelsBusy = false;
    state.modelsBusyTarget = null;
    state.modelsProgress = null;
    updateModelsBadge();
    renderModelsModal();
  }
}

/* --- BOOTSTRAP --- */
async function init() {
  const [cardsRes, spreadsRes, digRes] = await Promise.all([
    fetch("../data/hasti_cards.json"),
    fetch("../data/spreads.json"),
    fetch("../data/elemental_dignities.json"),
  ]);
  const [cardsDoc, spreadsDoc, digDoc] = await Promise.all([
    cardsRes.json(),
    spreadsRes.json(),
    digRes.json(),
  ]);

  state.engine = new HastiReadingEngine(cardsDoc, spreadsDoc, digDoc);

  // Check local translator, storytelling TTS & unified model warm status silently
  try {
    const [stRes, ttsRes, mdlRes] = await Promise.all([
      fetch("/api/llm/status"),
      fetch("/api/tts/status"),
      fetch("/api/models/status"),
    ]);
    if (stRes.ok) {
      state.llmStatus = await stRes.json();
      if (state.llmStatus.default_model) {
        state.selectedModelId = state.llmStatus.default_model;
      }
    }
    if (ttsRes.ok) {
      state.ttsStatus = await ttsRes.json();
      if (state.ttsStatus.default_persona) {
        state.selectedPersonaEn = state.ttsStatus.default_persona;
      }
      if (state.ttsStatus.fa?.default_persona) {
        state.selectedPersonaFa = state.ttsStatus.fa.default_persona;
      }
    }
    if (mdlRes.ok) {
      state.modelsStatus = await mdlRes.json();
    }
  } catch (_) {
    state.llmStatus = state.llmStatus || { ready_to_start: false, models: [] };
    state.ttsStatus = state.ttsStatus || { available: false, personas: [] };
  }

  // Gracefully detect if hand PNG failed to load
  els.readerHand.addEventListener("error", () => {
    els.readerHand.dataset.missing = "1";
  });

  applyLanguage(state.lang, { triggerAutoAi: false });
  initDraggableTalisman();

  els.btnLangToggle.addEventListener("click", () => {
    applyLanguage(state.lang === "fa" ? "en" : "fa", { triggerAutoAi: true });
  });

  wireChipGroup(els.domainChips, (v) => (state.selectedDomain = v));
  wireChipGroup(els.reversalChips, (v) => (state.reversalMode = v));

  els.btnStartRitual.addEventListener("click", startRitual);
  els.btnQuickDraw.addEventListener("click", quickDrawRemaining);
  els.btnRevealAll.addEventListener("click", revealAllRemaining);
  els.btnOpenPanel.addEventListener("click", () => els.readingPanel.classList.remove("collapsed"));
  els.btnClosePanel.addEventListener("click", () => els.readingPanel.classList.add("collapsed"));
  els.btnSaveJournal.addEventListener("click", saveCurrentReadingToJournal);

  els.btnNewReading.addEventListener("click", () => {
    state.aiCache = {};
    stopNarration(true);
    els.setupOverlay.classList.remove("hidden");
    els.readingPanel.classList.add("collapsed");
    els.fanTray.classList.add("hidden");
    els.revealBar.classList.add("hidden");
  });

  els.btnToggleHand.addEventListener("click", () => {
    state.handEnabled = !state.handEnabled;
    els.btnToggleHand.classList.toggle("active", state.handEnabled);
    els.btnToggleHand.textContent = state.handEnabled ? t(state.lang, "handOn") : t(state.lang, "handOff");
  });

  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.addEventListener("click", () => switchPanelTab(b.dataset.tab));
  });

  els.btnJournal.addEventListener("click", () => {
    renderJournalModal();
    els.journalModal.classList.remove("hidden");
  });
  els.btnCloseJournal.addEventListener("click", () => els.journalModal.classList.add("hidden"));
  els.btnExportJournal.addEventListener("click", exportJournalJson);

  const openModelsModal = async () => {
    els.modelsModal.classList.remove("hidden");
    renderModelsModal();
    await fetchModelsStatus();
  };
  els.btnModels.addEventListener("click", openModelsModal);
  if (els.btnHomeModels) els.btnHomeModels.addEventListener("click", openModelsModal);
  els.btnCloseModels.addEventListener("click", () => els.modelsModal.classList.add("hidden"));
  els.btnRefreshModels.addEventListener("click", () => fetchModelsStatus());
  els.btnWarmAll.addEventListener("click", () => runModelAction("warm_all"));
  els.btnCoolAll.addEventListener("click", () => runModelAction("cool_all"));
  els.modelsModal.addEventListener("click", (ev) => {
    if (ev.target === els.modelsModal) els.modelsModal.classList.add("hidden");
  });

  if (els.btnCloseLightbox) els.btnCloseLightbox.addEventListener("click", closeCardLightbox);
  if (els.lightboxImg) els.lightboxImg.addEventListener("click", closeCardLightbox);
  if (els.btnLightboxFlip) {
    els.btnLightboxFlip.addEventListener("click", () => {
      _lightboxReversed = !_lightboxReversed;
      updateLightboxFlipState();
    });
  }
  if (els.cardLightbox) {
    els.cardLightbox.addEventListener("click", (ev) => {
      if (ev.target === els.cardLightbox) closeCardLightbox();
    });
  }

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      if (els.cardLightbox && !els.cardLightbox.classList.contains("hidden")) {
        closeCardLightbox();
      } else if (!els.modelsModal.classList.contains("hidden")) {
        els.modelsModal.classList.add("hidden");
      }
    }
  });

  els.btnMusicPlay.addEventListener("click", toggleMusic);
  els.musicVolume.addEventListener("input", () => {
    applyActiveMusicVolume();
  });
}

init().catch((err) => {
  console.error("Failed to initialize Hasti Tarot Game:", err);
  alert(t(state.lang, "loadAlert"));
});
