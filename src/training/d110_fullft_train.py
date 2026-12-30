"""Paper 1 D-110 Phase C (exploratory): FULL fine-tuning of Qwen2.5-1.5B-Instruct on the frozen D-107 SFT data.

  python src/training/d110_fullft_train.py --train <sft_std|sft_hn>.qwen.jsonl.gz --val-dir <dir> --out ckpt/d110/q_full_<m3|m4>_s42
                                           [--max-steps N]   (N: bounded smoke test)

Same data, loss masking (completion-only), steps (250), effective batch (16), seed (42), max length, schedule shape
(cosine, warmup 0.03), weight decay 0 and gradient clipping 1.0 as the D-107 LoRA arms. Changes (registered, D110
preregistration §5): EVERY parameter trainable (verified count), fp32 master weights with bf16 autocast, Adafactor
(factored second moments; fits 24 GB), lr 1e-5 fixed a priori (no tuning), per-device batch 1 x 16 accumulation.
Saves the full model in bf16 (out/model) for vLLM, plus a JSON summary (trainable params, time, peak memory, val losses).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import time
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sft_train", HERE / "sft_train.py")
ST = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ST)

MODEL, REVISION, EOT = "Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306", "<|im_end|>"
CFG = {"learning_rate": 1e-5, "lr_scheduler_type": "cosine", "warmup_ratio": 0.03, "weight_decay": 0.0, "max_grad_norm": 1.0,
       "per_device_train_batch_size": 1, "gradient_accumulation_steps": 16, "max_steps": 250, "seed": 42, "max_seq_length": 3328}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--val-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-steps", type=int, default=None)
    a = ap.parse_args()
    cfg = dict(CFG)
    if a.max_steps:
        cfg["max_steps"] = a.max_steps
    from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainerCallback, TrainingArguments, set_seed
    set_seed(cfg["seed"])
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    rows = ST.read_gz(Path(a.train))
    vals = {p.name.replace(".jsonl.gz", ""): ST.Rows(ST.read_gz(p)) for p in sorted(Path(a.val_dir).glob("val_*.jsonl.gz"))}
    for r in rows[:50]:
        sup = [i for i, l in zip(r["input_ids"], r["labels"]) if l != ST.IGNORE]
        assert sup and sup[-1] == tok.convert_tokens_to_ids(EOT) and len(r["input_ids"]) <= cfg["max_seq_length"]
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, torch_dtype=torch.float32, attn_implementation="sdpa")
    model.config.use_cache = False
    for p in model.parameters():
        p.requires_grad_(True)
    n_train = sum(p.numel() for p in model.parameters() if p.requires_grad)
    n_all = sum(p.numel() for p in model.parameters())
    assert n_train == n_all, (n_train, n_all)
    mem = []

    class Mem(TrainerCallback):
        def on_log(self, args, state, control, logs=None, **kw):
            logs = logs if logs is not None else {}
            logs["gpu_max_alloc_gb"] = round(torch.cuda.max_memory_allocated() / 2**30, 3)
            logs["gpu_max_reserved_gb"] = round(torch.cuda.max_memory_reserved() / 2**30, 3)
            mem.append({"step": state.global_step, **{k: v for k, v in logs.items() if isinstance(v, (int, float))}})
    steps = cfg["max_steps"]
    targs = TrainingArguments(
        output_dir=str(out / "trainer"), per_device_train_batch_size=cfg["per_device_train_batch_size"], per_device_eval_batch_size=1,
        gradient_accumulation_steps=cfg["gradient_accumulation_steps"], learning_rate=cfg["learning_rate"],
        lr_scheduler_type=cfg["lr_scheduler_type"], warmup_ratio=cfg["warmup_ratio"], weight_decay=cfg["weight_decay"],
        max_grad_norm=cfg["max_grad_norm"], max_steps=steps, bf16=True, gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False}, logging_steps=5, eval_strategy="steps",
        eval_steps=max(1, steps // 4), save_strategy="no", seed=cfg["seed"], data_seed=cfg["seed"], report_to=[],
        remove_unused_columns=False, dataloader_num_workers=0, optim="adafactor")
    trainer = Trainer(model=model, args=targs, train_dataset=ST.Rows(rows), eval_dataset=vals,
                      data_collator=ST.make_collator(tok.pad_token_id), callbacks=[Mem()])
    torch.cuda.reset_peak_memory_stats()
    t1 = time.time()
    res = trainer.train()
    train_s = time.time() - t1
    if not a.max_steps:
        model.to(torch.bfloat16).save_pretrained(str(out / "model"), safe_serialization=True)
        tok.save_pretrained(str(out / "model"))
    summ = {"decision": "D-110", "phase": "C (exploratory)", "method": "full fine-tuning", "model": MODEL, "revision": REVISION,
            "train_file": a.train, "config": cfg, "optimizer": "adafactor", "precision": "fp32 master weights, bf16 autocast",
            "trainable_params": n_train, "all_params": n_all, "trainable_frac": n_train / n_all, "train_s": round(train_s, 1),
            "load_s": round(t1 - t0, 1), "peak_alloc_gb": round(torch.cuda.max_memory_allocated() / 2**30, 3),
            "peak_reserved_gb": round(torch.cuda.max_memory_reserved() / 2**30, 3), "train_loss": res.training_loss, "log": mem,
            "smoke": bool(a.max_steps)}
    (out / "summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summ.items() if k != "log"}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
