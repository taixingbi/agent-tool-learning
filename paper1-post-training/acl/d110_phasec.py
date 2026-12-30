"""Paper 1 D-110 Phase C (EXPLORATORY): full fine-tuning vs LoRA on Qwen2.5-1.5B, same data, same evaluation sets.

  .venv/bin/python -I paper1-post-training/acl/d110_phasec.py   -> results/D110_phasec.json

Arms: base (t4_q) | LoRA standard / hard-negative SFT (frozen D-107 q_m3 / q_m4, seed 42) | full-FT standard / hard-negative
(t5_f3 / t5_f4, seed 42). Same primary populations, metrics and cluster bootstrap as d110_analyze.py; one seed and no
learning-rate tuning for full FT, so nothing here is confirmatory.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d110_analyze as D  # noqa: E402


def main():
    out = {"decision": "D-110", "phase": "C", "status": "exploratory (one seed, lr fixed a priori, no tuning)", "datasets": {}}
    for ds, (tag, tp, cp) in D.DS.items():
        allitems, ref = D.test_items(ds)
        items = {e["id"]: e for e in allitems if e["subtype"] != "native"}
        cal = {e["id"]: e for e in D.A6.rows(cp)}
        flagged = set(json.loads((ROOT / "results/D110_contamination.json").read_text())["sets"][ds]["excluded_pids"])
        clean = {i: e for i, e in items.items() if e["provenance"]["pid"] not in flagged}

        def arm(model):
            t = D.RD / "sealed" / f"{tag}.{model.replace('t4_', 't6_') if ds == 'apibank' else model}.R_name.test.jsonl"
            c = D.RD / f"{tag}_cal.{model}.R_name.dev.jsonl"
            if not t.exists():
                return None
            tr = D.A6.rows(t)
            return {"test": tr, "cal": D.A6.rows(c) if c.exists() else None}
        cfg = {"lora": {k: v for k, v in (("R0", arm("t4_q")), ("SFT", arm("q_m3")), ("HN", arm("q_m4"))) if v},
               "full": {k: v for k, v in (("R0", arm("t4_q")), ("SFT", arm("t5_f3")), ("HN", arm("t5_f4"))) if v}}
        cfg = {k: v for k, v in cfg.items() if len(v) == 3}
        if not cfg:
            out["datasets"][ds] = "not run"
            continue
        res, V, Dz = D.run_dataset(ds, cfg, clean, cal)
        if "lora" in cfg and "full" in cfg:
            res["full_minus_lora"] = {a: {m: D.A6.contrast(Dz, V[("lora", a)], V[("full", a)], m) for m in
                                          ("joint@0.5", "call_acc", "nocall_acc", "miss", "forced", "auroc")} for a in ("SFT", "HN")}
        out["datasets"][ds] = res
    summ = {}
    for t in ("m3", "m4"):
        p = ROOT / f"results/pt_runs/d110_w2/q_full_{t}_summary.json"
        if p.exists():
            s = json.loads(p.read_text())
            summ[t] = {k: s.get(k) for k in ("trainable_params", "all_params", "train_s", "peak_alloc_gb", "peak_reserved_gb", "train_loss", "config", "optimizer", "precision")}
    out["training"] = summ
    (ROOT / "results/D110_phasec.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps({ds: (r if isinstance(r, str) else {"levels": {f: {a: {m: r["levels"][f][a][m]["point"] for m in ("joint@0.5", "call_acc", "nocall_acc", "forced", "auroc")}
                                                                             for a in r["levels"][f]} for f in r["levels"]}}) for ds, r in out["datasets"].items()}, indent=1))


if __name__ == "__main__":
    main()
