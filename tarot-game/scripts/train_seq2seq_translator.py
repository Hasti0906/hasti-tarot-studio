"""Fine-tune Google's google/flan-t5-base (250M Encoder-Decoder Seq2Seq) into a dedicated
lightweight Hasti Tarot Translator on RTX 4060 (bf16), then save & benchmark strictly on CPU!

All caches and saved weights stay 100% on D: drive (zero C: bloat, 100% reversible).
Output model: tarot-studio/tarot-game/models/flan_t5_tarot_v1/
"""

import json
import math
import os
import pathlib
import time

GAME_ROOT = pathlib.Path(__file__).resolve().parent.parent
MODELS_ROOT = GAME_ROOT / "models"
HF_CACHE = MODELS_ROOT / "hf_cache"
DATA_DIR = GAME_ROOT / "data" / "seq2seq"
OUT_DIR = MODELS_ROOT / "flan_t5_tarot_v1"

# Lock all Hugging Face caches strictly onto D: drive!
HF_CACHE.mkdir(parents=True, exist_ok=True)
os.environ["HF_HOME"] = str(HF_CACHE)
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import torch
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, get_cosine_schedule_with_warmup

BASE_MODEL = "google/flan-t5-base"
EPOCHS = 3
BATCH_SIZE = 8
GRAD_ACCUM = 2
LR = 1.5e-4
MAX_SRC_LEN = 224
MAX_TGT_LEN = 256


class TarotSeq2SeqDataset(Dataset):
    def __init__(self, jsonl_path):
        self.rows = [json.loads(line) for line in jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, idx):
        return self.rows[idx]["source"], self.rows[idx]["target"]


def make_collate_fn(tokenizer):
    def collate(batch):
        srcs = [b[0] for b in batch]
        tgts = [b[1] for b in batch]
        enc = tokenizer(srcs, max_length=MAX_SRC_LEN, padding=True, truncation=True, return_tensors="pt")
        dec = tokenizer(text_target=tgts, max_length=MAX_TGT_LEN, padding=True, truncation=True, return_tensors="pt")
        labels = dec["input_ids"]
        labels[labels == tokenizer.pad_token_id] = -100
        enc["labels"] = labels
        return enc
    return collate


@torch.no_grad()
def eval_loss(model, loader, device, use_bf16):
    model.eval()
    total, count = 0.0, 0
    for batch in loader:
        batch = {k: v.to(device, non_blocking=True) for k, v in batch.items()}
        with torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=use_bf16):
            out = model(**batch)
        total += float(out.loss.item())
        count += 1
    model.train()
    return total / max(1, count)


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    use_bf16 = device.type == "cuda" and torch.cuda.is_bf16_supported()
    print(f"Device: {device} | bf16: {use_bf16} | Base: {BASE_MODEL}", flush=True)

    train_ds = TarotSeq2SeqDataset(DATA_DIR / "train.jsonl")
    val_ds = TarotSeq2SeqDataset(DATA_DIR / "val.jsonl")
    print(f"Loaded dataset -> train={len(train_ds)}, val={len(val_ds)}", flush=True)

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, local_files_only=True)
    model = AutoModelForSeq2SeqLM.from_pretrained(BASE_MODEL, local_files_only=True, use_kernels=False)
    model.to(device)

    collate = make_collate_fn(tokenizer)
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True, collate_fn=collate, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE, shuffle=False, collate_fn=collate, num_workers=0)

    total_steps = math.ceil(len(train_loader) / GRAD_ACCUM) * EPOCHS
    warmup_steps = int(total_steps * 0.08)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.01)
    scheduler = get_cosine_schedule_with_warmup(optimizer, warmup_steps, total_steps)

    print(f"Training {EPOCHS} epochs ({total_steps} optimizer steps, eff batch={BATCH_SIZE * GRAD_ACCUM})...", flush=True)
    init_val = eval_loss(model, val_loader, device, use_bf16)
    print(f"Initial Val Loss (untuned google/flan-t5-base): {init_val:.4f}", flush=True)

    best_val = init_val
    t_start = time.perf_counter()
    model.train()

    for epoch in range(1, EPOCHS + 1):
        ep_t0 = time.perf_counter()
        running_loss = 0.0
        optimizer.zero_grad(set_to_none=True)

        for step, batch in enumerate(train_loader, 1):
            batch = {k: v.to(device, non_blocking=True) for k, v in batch.items()}
            with torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=use_bf16):
                out = model(**batch)
                loss = out.loss / GRAD_ACCUM
            loss.backward()
            running_loss += float(out.loss.item())

            if step % GRAD_ACCUM == 0 or step == len(train_loader):
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad(set_to_none=True)

            if step % 150 == 0 or step == len(train_loader):
                avg_l = running_loss / step
                print(f"  Epoch {epoch}/{EPOCHS} | step {step:3d}/{len(train_loader)} | train_loss={avg_l:.4f}", flush=True)

        val_l = eval_loss(model, val_loader, device, use_bf16)
        ep_dt = time.perf_counter() - ep_t0
        print(f"==> Epoch {epoch} complete in {ep_dt:.1f}s | val_loss={val_l:.4f} (best={best_val:.4f})", flush=True)
        if val_l < best_val:
            best_val = val_l
            OUT_DIR.mkdir(parents=True, exist_ok=True)
            model.save_pretrained(OUT_DIR)
            tokenizer.save_pretrained(OUT_DIR)
            print(f"    [SAVED BEST CHECKPOINT -> {OUT_DIR}]", flush=True)

    total_min = (time.perf_counter() - t_start) / 60.0
    print(f"\nFine-tuning finished in {total_min:.2f} min! Val loss: {init_val:.4f} -> {best_val:.4f}", flush=True)

    # Free GPU memory and test QUIET CPU-ONLY inference right now!
    del model
    if device.type == "cuda":
        torch.cuda.empty_cache()

    print("\n=== QUIET CPU-ONLY INFERENCE TEST (ZERO GPU!) ===", flush=True)
    torch.set_num_threads(4)
    cpu_model = AutoModelForSeq2SeqLM.from_pretrained(OUT_DIR, use_kernels=False).to("cpu").eval()
    cpu_tok = AutoTokenizer.from_pretrained(OUT_DIR)

    test_prompts = [
        (
            "3-Card Sacred Fires",
            "translate tarot spread | spread: The Three Sacred Fires | focus: spiritual | question: What energy guides my creative path this month? | cards: "
            "1. Adur Farnbag: Strength (upright, Fire; courage, inner strength, compassion) "
            "2. Adur Gushnasp: Two of Cups (upright, Water; unity, mutual love, partnership) "
            "3. Adur Burzen-Mihr: King of Pentacles (upright, Earth; wealth, mastery, dependability) "
            "chemistry: Fire+Water (Steam & Alchemical Tension); Earth+Water (Water Nourishing the Garden)",
        ),
        (
            "1-Card Hasti Daily",
            "translate tarot spread | spread: Card of the Day | focus: spiritual | question: open guidance | cards: "
            "1. Today's Guiding Flame: The Star (upright, Air; hope, renewal, inspiration)",
        ),
    ]

    for lbl, prompt in test_prompts:
        t0 = time.perf_counter()
        inp = cpu_tok(prompt, return_tensors="pt", truncation=True, max_length=MAX_SRC_LEN)
        with torch.no_grad():
            gen = cpu_model.generate(
                **inp,
                max_new_tokens=220,
                min_new_tokens=65,
                do_sample=True,
                temperature=0.78,
                top_p=0.92,
                no_repeat_ngram_size=3,
                repetition_penalty=1.18,
            )
        txt = cpu_tok.decode(gen[0], skip_special_tokens=True)
        dt = time.perf_counter() - t0
        print(f"\n--- {lbl} (CPU 4-threads: {dt:.2f}s) ---\n{txt}", flush=True)


if __name__ == "__main__":
    main()
