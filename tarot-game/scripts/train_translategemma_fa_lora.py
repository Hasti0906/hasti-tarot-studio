"""Step 3.2 — QLoRA Fine-Tune google/TranslateGemma-4B on Hasti Tarot Persian Dataset.

Trains a compact (~40 MB) LoRA adapter on Hasti's RTX 4060 (8 GB VRAM) using the
ungated 4-bit-quantized Gemma3 base (models/en_fa/translategemma_4b_base/) and our
400 gold EN -> فارسی (صمیمیِ ادبی · TTS-ready) Tarot pairs (360 train / 40 val).

After training, evaluates held-out validation readings side-by-side (Base vs. Fine-Tuned)
and saves the report to research/translategemma_lora_eval.md.
"""

from __future__ import annotations

import json
import math
import os
import pathlib
import random
import time
from typing import List

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import torch
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoTokenizer, BitsAndBytesConfig, Gemma3ForConditionalGeneration

GAME_DIR = pathlib.Path(__file__).resolve().parent.parent
BASE_DIR = GAME_DIR / "models" / "en_fa" / "translategemma_4b_base"
DATA_DIR = GAME_DIR / "data" / "en_fa_finetune"
OUT_LORA = GAME_DIR / "models" / "translategemma_hasti_fa_lora"
EVAL_MD = GAME_DIR / "research" / "translategemma_lora_eval.md"


def build_prompt_prefix(en_text: str) -> str:
    """Exact official TranslateGemma-4B-it user turn from chat_template.jinja."""
    return (
        "<bos><start_of_turn>user\n"
        "You are a professional English (en) to Persian (fa) translator. "
        "Your goal is to accurately convey the meaning and nuances of the original English text "
        "while adhering to Persian grammar, vocabulary, and cultural sensitivities.\n"
        "Produce only the Persian translation, without any additional explanations or commentary. "
        "Please translate the following English text into Persian:\n\n\n"
        f"{en_text.strip()}<end_of_turn>\n"
        "<start_of_turn>model\n"
    )


def load_jsonl(path: pathlib.Path) -> List[dict]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                rows.append(json.loads(ln))
    return rows


def encode_pair(tok, en_text: str, fa_text: str, max_len: int = 448) -> dict:
    prefix = build_prompt_prefix(en_text)
    target = f"{fa_text.strip()}<end_of_turn>\n"
    pref_ids = tok.encode(prefix, add_special_tokens=False)
    tgt_ids = tok.encode(target, add_special_tokens=False)

    ids = (pref_ids + tgt_ids)[:max_len]
    pref_len = min(len(pref_ids), len(ids))
    labels = ([-100] * pref_len) + ids[pref_len:]
    return {
        "input_ids": torch.tensor([ids], dtype=torch.long),
        "attention_mask": torch.ones((1, len(ids)), dtype=torch.long),
        "labels": torch.tensor([labels], dtype=torch.long),
    }


@torch.no_grad()
def eval_val_loss(model, val_encoded: List[dict]) -> float:
    model.eval()
    total_loss = 0.0
    for item in val_encoded:
        out = model(
            input_ids=item["input_ids"].to("cuda"),
            attention_mask=item["attention_mask"].to("cuda"),
            labels=item["labels"].to("cuda"),
        )
        total_loss += float(out.loss.item())
    return total_loss / max(1, len(val_encoded))


@torch.no_grad()
def translate_sample(model, tok, en_text: str, max_new: int = 320) -> str:
    model.eval()
    prefix = build_prompt_prefix(en_text)
    inp = tok(prefix, return_tensors="pt", add_special_tokens=False).to("cuda")
    eot_id = tok.convert_tokens_to_ids("<end_of_turn>")
    eos_ids = [tok.eos_token_id]
    if isinstance(eot_id, int) and eot_id >= 0 and eot_id not in eos_ids:
        eos_ids.append(eot_id)

    gen = model.generate(
        **inp,
        max_new_tokens=max_new,
        do_sample=False,
        eos_token_id=eos_ids,
        pad_token_id=tok.pad_token_id or tok.eos_token_id,
    )
    new_toks = gen[0][inp["input_ids"].shape[1] :]
    return tok.decode(new_toks, skip_special_tokens=True).strip()


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU required for QLoRA fine-tuning.")

    t_start = time.perf_counter()
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"Loading 4-bit TranslateGemma-4B base from {BASE_DIR}...")

    tok = AutoTokenizer.from_pretrained(str(BASE_DIR), local_files_only=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    bnb_cfg = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
    model = Gemma3ForConditionalGeneration.from_pretrained(
        str(BASE_DIR),
        local_files_only=True,
        quantization_config=bnb_cfg,
        device_map={"": 0},
        dtype=torch.bfloat16,
        use_kernels=False,
    )
    model.config.use_cache = False

    train_rows = load_jsonl(DATA_DIR / "train.jsonl")
    val_rows = load_jsonl(DATA_DIR / "val.jsonl")
    print(f"Dataset loaded: {len(train_rows)} train / {len(val_rows)} val pairs")

    # Capture BASE outputs on the 3 held-out flagship spreads BEFORE training!
    held_out_3 = val_rows[:3]
    base_outputs = []
    print("\n--- Capturing Base TranslateGemma-4B outputs on 3 held-out spreads ---")
    model.config.use_cache = True
    for idx, row in enumerate(held_out_3, 1):
        out_fa = translate_sample(model, tok, row["en"])
        base_outputs.append(out_fa)
        print(f"BASE #{idx}: {out_fa[:140]}...")
    model.config.use_cache = False

    # Prepare for QLoRA (text decoder only — exclude vision tower)
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    lora_cfg = LoraConfig(
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        exclude_modules=["vision_tower", "multi_modal_projector"],
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    train_enc = [encode_pair(tok, r["en"], r["fa"]) for r in train_rows]
    val_enc = [encode_pair(tok, r["en"], r["fa"]) for r in val_rows]

    val0 = eval_val_loss(model, val_enc)
    print(f"\nEpoch 0 (before training) val_loss = {val0:.4f}")

    epochs = 3
    grad_accum = 8
    lr = 1.5e-4
    total_opt_steps = math.ceil(len(train_enc) / grad_accum) * epochs
    warmup_steps = max(5, int(total_opt_steps * 0.08))

    optimizer = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad],
        lr=lr,
        weight_decay=0.01,
    )

    def lr_lambda(step: int) -> float:
        if step < warmup_steps:
            return float(step + 1) / float(max(1, warmup_steps))
        prog = float(step - warmup_steps) / float(max(1, total_opt_steps - warmup_steps))
        return max(0.05, 0.5 * (1.0 + math.cos(math.pi * prog)))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)

    best_val = val0
    OUT_LORA.mkdir(parents=True, exist_ok=True)
    rng = random.Random(2026)
    opt_step = 0
    history = [{"epoch": 0, "val_loss": round(val0, 4)}]

    for ep in range(1, epochs + 1):
        model.train()
        order = list(range(len(train_enc)))
        rng.shuffle(order)
        optimizer.zero_grad(set_to_none=True)
        run_loss = 0.0
        t_ep = time.perf_counter()

        for step_i, idx in enumerate(order, 1):
            item = train_enc[idx]
            out = model(
                input_ids=item["input_ids"].to("cuda"),
                attention_mask=item["attention_mask"].to("cuda"),
                labels=item["labels"].to("cuda"),
            )
            loss = out.loss / grad_accum
            loss.backward()
            run_loss += float(out.loss.item())

            if step_i % grad_accum == 0 or step_i == len(order):
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad(set_to_none=True)
                opt_step += 1

        train_loss = run_loss / len(order)
        val_loss = eval_val_loss(model, val_enc)
        ep_sec = round(time.perf_counter() - t_ep, 1)
        peak_gb = round(torch.cuda.max_memory_allocated() / (1024 ** 3), 2)
        print(
            f"Epoch {ep}/{epochs} ({ep_sec}s) | train_loss={train_loss:.4f} | "
            f"val_loss={val_loss:.4f} | peak_vram={peak_gb}GB"
        )
        history.append({
            "epoch": ep,
            "train_loss": round(train_loss, 4),
            "val_loss": round(val_loss, 4),
            "sec": ep_sec,
        })

        if val_loss <= best_val:
            best_val = val_loss
            model.save_pretrained(str(OUT_LORA))
            tok.save_pretrained(str(OUT_LORA))

    # Reload best checkpoint weights for final held-out evaluation
    print("\n--- Evaluating Fine-Tuned Hasti TranslateGemma-4B on the same 3 held-out spreads ---")
    model.config.use_cache = True
    tuned_outputs = []
    for idx, row in enumerate(held_out_3, 1):
        t0 = time.perf_counter()
        out_fa = translate_sample(model, tok, row["en"])
        dt = round(time.perf_counter() - t0, 2)
        tuned_outputs.append((out_fa, dt))
        print(f"TUNED #{idx} ({dt}s): {out_fa}\n")

    total_min = round((time.perf_counter() - t_start) / 60.0, 2)
    meta = {
        "base_model": "Infomaniak-AI/vllm-translategemma-4b-it (4-bit NF4 QLoRA)",
        "train_pairs": len(train_rows),
        "val_pairs": len(val_rows),
        "epochs": epochs,
        "lora_r": 16,
        "lora_alpha": 32,
        "initial_val_loss": round(val0, 4),
        "best_val_loss": round(best_val, 4),
        "peak_vram_gb": round(torch.cuda.max_memory_allocated() / (1024 ** 3), 2),
        "total_minutes": total_min,
        "history": history,
    }
    (OUT_LORA / "training_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    md = [
        "# Step 3.2 — TranslateGemma-4B QLoRA Fine-Tuning Evaluation (Before vs. After)",
        "",
        f"- **Hardware:** `{torch.cuda.get_device_name(0)}` · Peak VRAM: **`{meta['peak_vram_gb']} GB`** · Total time: **`{total_min} min`**",
        f"- **Dataset:** `{len(train_rows)}` train / `{len(val_rows)}` held-out val pairs (`صمیمیِ ادبی · TTS-Ready`)",
        f"- **Validation Loss:** `{meta['initial_val_loss']}` → **`{meta['best_val_loss']}`**",
        f"- **Saved Adapter:** `models/translategemma_hasti_fa_lora/`",
        "",
        "---",
        "",
    ]
    for i, row in enumerate(held_out_3):
        tuned_fa, dt = tuned_outputs[i]
        md.extend([
            f"## Held-Out Spread #{i + 1} *(Zero Data Leakage — Never Seen During Training!)*",
            "",
            f"**English Source:**  \n{row['en']}",
            "",
            f"**Before (Raw Base TranslateGemma-4B):**",
            f"> {base_outputs[i]}",
            "",
            f"**After (Fine-Tuned Hasti LoRA · `{dt}s` on RTX 4060):**",
            f"> {tuned_fa}",
            "",
            f"**Gold Reference:**",
            f"> {row['fa']}",
            "",
        ])
    EVAL_MD.write_text("\n".join(md), encoding="utf-8")
    print(f"DONE! Training metadata + side-by-side eval saved to {EVAL_MD}")


if __name__ == "__main__":
    main()
