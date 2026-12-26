# Engineering Notebook & Research Index

> Curated guide to all cultural symbolism bibles, ML evaluations, Persian TTS benchmarks, RTL UI guides, and systems latency studies across **[Hasti Tarot Studio](../README.md)**.

---

## 1. Cultural Symbolism & Deck Design

| Document | Focus |
| :--- | :--- |
| [`research/persian_preislamic_symbolism.md`](../research/persian_preislamic_symbolism.md) | Complete English Pre-Islamic & Indigenous Iranian Symbolism Bible + full 78-card Tarot mapping |
| [`research/persian_preislamic_symbolism_fa.md`](../research/persian_preislamic_symbolism_fa.md) | نسخه کامل فارسی کتابچه نمادشناسی ایران باستان و فرهنگ غیرِاسلامی + نگاشت ۷۸ کارت تاروت |
| [`deck/DECK_BIBLE.md`](../deck/DECK_BIBLE.md) | Visual style lock (Sasanian Gold-Foil Illuminated Engraving), palette, and border rules |
| [`deck/frames/frame_restoration_notes.md`](../deck/frames/frame_restoration_notes.md) | Computer-vision master-frame extraction and border alignment notes |
| [`PROGRESS_LOG.md`](../PROGRESS_LOG.md) | Chronological studio milestone log with creative and engineering rationale |

---

## 2. Tarot Knowledge Graph, Combinatorics & Reading Architecture

| Document | Focus |
| :--- | :--- |
| [`tarot-game/research/tarot_reading_and_databases_research.md`](../tarot-game/research/tarot_reading_and_databases_research.md) | Survey of open Tarot datasets, lossless 5-source schema unification, and reading synthesis design |
| [`tarot-game/research/persian_architecture_and_combinatorics_study.md`](../tarot-game/research/persian_architecture_and_combinatorics_study.md) | Bilingual Persian reading architecture and spread/dignity combinatorics study |
| [`tarot-game/data/external/DATASET_CATALOG.md`](../tarot-game/data/external/DATASET_CATALOG.md) | Provenance and licensing notes for all external Tarot metadata sources |

---

## 3. Seq2Seq Storytelling, EN→FA Translation & QLoRA Fine-Tuning

| Document | Focus |
| :--- | :--- |
| [`tarot-game/research/lightweight_tarot_translator_research.md`](../tarot-game/research/lightweight_tarot_translator_research.md) | Evaluating lightweight offline Seq2Seq models (`flan-t5-base`) for Tarot-as-Translation |
| [`tarot-game/research/en_fa_translator_taste_test.md`](../tarot-game/research/en_fa_translator_taste_test.md) | Initial qualitative taste test of offline English→Persian translators on Tarot prose |
| [`tarot-game/research/en_fa_dedicated_translators_taste_test.md`](../tarot-game/research/en_fa_dedicated_translators_taste_test.md) | Dedicated GGUF/local EN→FA translator comparison (`IRIS-1.0`, `NLLB-200`, `TranslateGemma-4B`) |
| [`tarot-game/research/persian_translator_full_comparison.md`](../tarot-game/research/persian_translator_full_comparison.md) | Full quantitative and qualitative benchmark across candidate Persian translation models |
| [`tarot-game/research/persian_formality_style_transfer_research.md`](../tarot-game/research/persian_formality_style_transfer_research.md) | Shifting stiff formal Persian (*«شما»*) into warm literary Tarot Persian (*«صمیمیِ ادبی»*) |
| [`tarot-game/research/step3_1_dataset_samples.md`](../tarot-game/research/step3_1_dataset_samples.md) | Curated 360/40 EN→FA literary fine-tuning dataset samples & quality criteria |
| [`tarot-game/research/translategemma_lora_eval.md`](../tarot-game/research/translategemma_lora_eval.md) | **Headline QLoRA Eval:** Val loss `5.3112 → 0.3593`, held-out terminology accuracy `3/9 → 9/9 (100%)` |

---

## 4. Offline Emotional TTS & Ancient Iranian Pronunciation

| Document | Focus |
| :--- | :--- |
| [`tarot-game/research/storytelling_emotional_tts_research.md`](../tarot-game/research/storytelling_emotional_tts_research.md) | English emotional storytelling narration design (`Kokoro-82M`, blended personas, IPA overrides) |
| [`tarot-game/research/persian_offline_tts_research.md`](../tarot-game/research/persian_offline_tts_research.md) | Architectural survey of offline Persian TTS models, G2P (`Homo-GE2PE`), and ancient homographs |
| [`tarot-game/research/persian_tts_benchmark_report.md`](../tarot-game/research/persian_tts_benchmark_report.md) | **4-Model Benchmark:** `Kokoro-82M` vs. `Ava-82M`, `F5-TTS-Persian`, and `Mana-Persian-Piper` (latency, RTF, VRAM) |

---

## 5. Systems Performance, RTL Typography & Production Logs

| Document | Focus |
| :--- | :--- |
| [`tarot-game/research/pipeline_latency_report.md`](../tarot-game/research/pipeline_latency_report.md) | **Full RTX 4060 8 GB VRAM & Latency Study:** CPU vs. GPU timings (`~66s → ~5.0s`), pre-warming, coexistence budget |
| [`tarot-game/research/persian_ui_rtl_design_guide.md`](../tarot-game/research/persian_ui_rtl_design_guide.md) | Bilingual RTL layout, bidirectional punctuation, and Persian UI engineering standards |
| [`tarot-game/research/phase3_persian_font_and_ui_plan.md`](../tarot-game/research/phase3_persian_font_and_ui_plan.md) | Locked 5-font Persian typography system (`B Titr`, `B Mehr`, `B Koodak`, `Far.Khodkar`, `Vazirmatn RD FD`) |
| [`tarot-game/CHANGELOG.md`](../tarot-game/CHANGELOG.md) | Versioned release history (`v0.6.0-bilingual-voice`) and reversibility ledger |
| [`tarot-game/DISK_INVENTORY.md`](../tarot-game/DISK_INVENTORY.md) | Local model footprint and disk cleanup inventory |
