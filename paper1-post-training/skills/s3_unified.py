"""S3 (D-100): identical-item unified comparison (descriptive; written after the freeze, during the run; no test).

  .venv/bin/python paper1-post-training/skills/s3_unified.py   -> results/S3_unified.json

Rows: the 18 S3 cells (six prompts x {1.5B base, 1.5B SFT, 7B}) plus the existing UTRB-v1 predictions registered in
benchmark/utrb_compare.py (JOINT: SFT / GRPO checkpoints, all with the P0 = R_name prompt) and the historical Kimi K3.1
run (P0 prompt, sha 54d6a648; joint only: no forced choice, no log-probs). Same 2,840 items; request-clustered CIs; and
each row's paired difference vs 1.5B base P0. Nothing new is evaluated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmark"))
import s1_common as S  # noqa: E402
import s1_analyze as A1  # noqa: E402
import s3_analyze as A3  # noqa: E402
import utrb_compare as UC  # noqa: E402

OK = A3.OK


def main():
    items = {e["id"]: e for e in S.utrb_items()}
    ids = sorted(items)
    bt = A1.Boot({i: items[i]["provenance"]["pid"] for i in ids})
    tool = [i for i in ids if items[i]["label"] == "tool"]
    cells = {}
    for a in A3.ARMS:
        for m in A3.MODELS:
            p = A3.path(a, m)
            if p.exists():
                cells[f"{m}:{a}"] = ({r["id"]: r for r in S.rows(p)}, "S3 cell" if m == "q7" else "S2 cell (reused)", str(p.relative_to(S.ROOT)))
    for name, rel in UC.JOINT.items():
        if name == "qwen7b_base":
            name = "q7:P0 (2026-12-26 run)"
        f = UC.RUN / f"{rel}.jsonl"
        if f.exists():
            rs = {r["id"]: r for r in S.rows(f)}
            if set(ids) <= set(rs):
                cells[f"hist:{name}" if not name.startswith("q7") else name] = ({i: rs[i] for i in ids}, "existing checkpoint, P0 prompt", str(f.relative_to(S.ROOT)))
    kr, krun = UC.kimi_rows()
    if kr and set(ids) <= set(kr):
        cells["hist:kimi_k31"] = ({i: kr[i] for i in ids}, f"historical Kimi K3.1 run {krun}, P0 prompt, joint only", "bedrock-runtime (private repo)")
    ref = cells.get("base:P0", (None,))[0]
    out = {"decision": "D-100", "status": "descriptive; UTRB-v1 screening; written after the S3 freeze", "rows": {}}
    for name, (rows, src, f) in cells.items():
        m = {"source": src, "file": f, "sha256": S.sha(S.ROOT / f) if (S.ROOT / f).exists() else None,
             "joint": bt.mean(lambda i: float(rows[i]["outcome"] in OK), ids),
             "nocall_acc": bt.mean(lambda i: float(rows[i]["outcome"] == "correct_no_call"), [i for i in ids if items[i]["label"] == "no_call"]),
             "correct_tool": bt.mean(lambda i: float(rows[i]["outcome"] == "correct_tool"), tool),
             "invalid": bt.mean(lambda i: float(rows[i]["outcome"] == "invalid_output"), ids)}
        if all("forced" in rows[i] for i in tool):
            m["forced_choice"] = bt.mean(lambda i: float(rows[i]["forced"] in items[i]["gold"]), tool)
        elif name.startswith("hist:") and name[5:] in UC.FORCED_ONLY and (UC.RUN / f"{UC.FORCED_ONLY[name[5:]]}.jsonl").exists():
            fo = {r["id"]: r for r in S.rows(UC.RUN / f"{UC.FORCED_ONLY[name[5:]]}.jsonl")}
            if set(tool) <= set(fo):
                m["forced_choice"] = bt.mean(lambda i: float(fo[i]["forced_outcome"] == "correct_tool"), tool)
                m["forced_source"] = UC.FORCED_ONLY[name[5:]]
        if ref is not None:
            m["vs_base_P0"] = bt.diff(lambda i: float(rows[i]["outcome"] in OK), lambda i: float(ref[i]["outcome"] in OK), ids)
        out["rows"][name] = m
    # post-hoc correction to the latency probe: P1 and P4 are byte-identical, so whichever is sent second for an item
    # finds its whole prompt in the prefix cache; only the first-sent of the pair is comparable with the other arms
    lp = A3.RUNS3 / "latency_probe.jsonl"
    if lp.exists():
        import collections
        import numpy as np
        by = collections.defaultdict(dict)
        for r in S.rows(lp):
            by[r["id"]][r["arm"]] = r
        grp = {"P1/P4 first sent": [min(d["P1"], d["P4"], key=lambda r: r["pos"]) for d in by.values()],
               "P1/P4 second sent (full-prompt cache hit; not comparable)": [max(d["P1"], d["P4"], key=lambda r: r["pos"]) for d in by.values()]}
        grp.update({a: [d[a] for d in by.values()] for a in ("P0", "P2", "P3", "P4flat")})
        out["latency_probe_corrected"] = {k: {"n": len(x), "p50_s": round(float(np.median([r["latency_s"] for r in x])), 4),
                                              "p95_s": round(float(np.quantile([r["latency_s"] for r in x], .95)), 4),
                                              "cached_tokens_mean": round(float(np.mean([r.get("cached_tokens") or 0 for r in x])), 1),
                                              "prompt_tokens_mean": round(float(np.mean([r["prompt_tokens"] for r in x])), 1)} for k, x in grp.items()}
    (S.ROOT / "results/S3_unified.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out["rows"].items():
        print(f"{k:34s} joint {v['joint']['pp']:6.2f} forced {v.get('forced_choice', {}).get('pp', float('nan')):6.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
