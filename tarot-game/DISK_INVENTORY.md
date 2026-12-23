# Hasti Tarot Game — Large Assets & Disk Inventory (`D:` Drive)

> **Policy:** Nothing is deleted automatically. Large model weights and long-form MP3s are excluded from Git via `.gitignore` so your repository stays lightweight and GitHub-ready, while everything on disk is tracked right here.

| Asset / Folder | Location | Approx. Size | Git Tracked? | Current Status | Notes |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`flan_t5_tarot_v1/`** | `tarot-game/models/flan_t5_tarot_v1/` | `947 MB` | Ignored | **Active Default Storyteller** | Fine-tuned Google `flan-t5-base` (250M Seq2Seq Tarot Translator, Auto-GPU `bfloat16` / CPU fallback); reproducible via `scripts/train_seq2seq_translator.py` |
| **`en_fa/translategemma_4b_base/`** | `tarot-game/models/en_fa/translategemma_4b_base/` | `8.05 GB` | Ignored | **Active Persian QLoRA Base** | Ungated safetensors (`Infomaniak-AI/vllm-translategemma-4b-it`) loaded in 4-bit NF4 with Hasti's LoRA adapter |
| **`translategemma_hasti_fa_lora/`** | `tarot-game/models/translategemma_hasti_fa_lora/` | `157 MB` | Ignored | **Active Fine-Tuned Persian Adapter** | Custom Hasti Tarot QLoRA (`r=16`, Epoch 2 best `val_loss 5.31 → 0.3593`, 78-Card Glossary + `صمیمیِ ادبی` voice) |
| **`en_fa/iris_1_0/`** | `tarot-game/models/en_fa/iris_1_0/` | `241 MB` | Ignored | **Active CPU Fallback (`EN→FA`)** | `track9/IRIS-Translate-1.0` INT8 automatic CPU fallback when CUDA GPU is unavailable |
| **`Qwen2.5-7B-Instruct-Q4_K_M.gguf`** | `tarot-game/models/gguf/` | `4.36 GB` | Ignored | **Kept (Opt-in Comparison)** | Heavy 7B GPU model (`qwen25_7b_gpu`); never auto-run; kept at Hasti's request |
| **`llama.cpp` CUDA 12.4 (`llama_bin/`)** | `tarot-game/models/llama_bin/` | `1.38 GB` | Ignored | **Kept (Opt-in Runtime)** | Runs `Qwen2.5-7B` GGUF on GPU or CPU; reproducible via `scripts/setup_local_llm.py` |
| **`kokoro-v1.0.onnx` & `voices-v1.0.bin`** | `C:\Users\msp\.gemini\config\skills\read-aloud\models\` *(read-only link)* | `0 MB` extra (`354 MB` reused) | External | **Active English TTS (`Kokoro-82M`)** | Reused read-only from existing `read-aloud` install — zero files duplicated or modified |
| **`models/tts_fa/mana_piper/` + `ava_cache/homo-ge2pe/`** | `tarot-game/models/tts_fa/` | `155 MB` | Ignored | **Active Default Persian TTS (`Piper`)** | Fast featherweight Persian voice (`~2.6s` warm, `0.05 GB` VRAM) + shared `Homo-GE2PE` G2P |
| **`models/tts_fa/f5_persian_ipa/` + `hf_cache/` (Vocos)** | `tarot-game/models/tts_fa/` | `1.44 GB` | Ignored | **Active Studio Persian TTS (`F5-TTS`, Lazy)** | High-warmth storytelling voices (`f5_arvand_calm`, `f5_poetic_story`, `1.97 GB` VRAM when selected) |
| **`models/venv_fa_tts/`** | `tarot-game/models/venv_fa_tts/` | `5.84 GB` | Ignored | **Active Isolated Python 3.11 Venv** | Keeps `torch 2.6+cu124`, `f5-tts`, and `piper-tts` isolated from main `.venv` and `read-aloud` |
| **`models/tts_tmp/`, `_tmp/`** | `tarot-game/models/` | `0 MB` (`0` files) | Ignored | Auto-cleaned scratch dirs | Keeps `C:` drive clean; WAVs deleted immediately after `/api/tts` returns bytes |
| **`cozy_calm_jazz_60min.mp3`** | `tarot-game/assets/audio/` | `55.4 MB` | Ignored | **Active (Main BGM)** | Reproducible via `scripts/fetch_bg_music.py` |
| **`persian_ney_meditation_22min.mp3`** | `tarot-game/assets/audio/` | `20.5 MB` | Ignored | **Active (Shuffle/Intro BGM)** | Reproducible via `scripts/fetch_bg_music.py` |
| **`data/seq2seq/` (`train.jsonl`, `val.jsonl`)** | `tarot-game/data/seq2seq/` | `5.6 MB` | Ignored | Training dataset (`5,949` / `288` pairs) | Reproducible anytime via `scripts/prepare_seq2seq_dataset.py` |
| **`data/external/`** | `tarot-game/data/external/` | `~4.2 MB` | **Tracked** | Reference Tarot datasets | `tarotoo`, `tarostarot`, `dendory_tarot` (`5,769` readings), `waite_tarotapi` |

---

## Completed Cleanups
- **`2026-12-23` (Tier A Cleanup — `9.96 GB` reclaimed, `Qwen2.5-7B` kept):** Removed unused/rejected benchmark models and old download caches (`_pip_cache`, `hf_cache`, raw `translategemma_4b` GGUF, `persian_text_to_ipa_byt5`, `hy_mt_1_8b`, `nllb_600m_ct2_int8`, `ava_82m`, `ava_cache/huggingface`, `research/tts_fa_samples`, `data/static_cards_fa_cache.json`, and `deck/cards_mastered_test*`). Verified all active models and `78/78` cards pass with `0` errors.
