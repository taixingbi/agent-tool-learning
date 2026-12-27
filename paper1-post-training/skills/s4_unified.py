"""S4-E (D-101): identical-item unified comparison across S1-S4 and post-training (descriptive; written after the S4 freeze,
while screening ran; no test).

  .venv/bin/python paper1-post-training/skills/s4_unified.py   -> results/S4_unified.json

Rows (all on the same 2,840 UTRB-v1 items, request-clustered bootstrap seed 93001):
  * S1 cells (1.5B base / SFT x tool-description libraries L0-L3), results/pt_runs/s1/sealed/
  * S2/S3 cells (P0-P4flat x {1.5B base, 1.5B SFT, 7B}) and the post-training checkpoints, as listed in results/S3_unified.json
  * S4 arms (7B: P0 rerun, P0-Cal, P3-Transfer, Q1, Q2, Q3, Q-Control), results/pt_runs/s4/sealed/ (P0-Cal from S4_analysis tau)
  * historical Kimi K3.1 (P0 prompt; joint only), copied from results/S3_unified.json
Every local row gets its paired joint difference vs the S4 7B P0 rerun and vs 1.5B base P0. Nothing new is evaluated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s1_analyze as A1  # noqa: E402
import s4_analyze as A4  # noqa: E402

ROOT = S.ROOT
OK = A4.OK


def main():
    items = {e["id"]: e for e in S.utrb_items()}
    ids = sorted(items)
    bt = A1.Boot({i: items[i]["provenance"]["pid"] for i in ids})
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    s3u = json.loads((ROOT / "results/S3_unified.json").read_text())
    s4a = json.loads((ROOT / "results/S4_analysis.json").read_text())
    cells = {}  # name -> (stage, model, prompt/library, path)
    for f in sorted((ROOT / "results/pt_runs/s1/sealed").glob("s1L*.eval.jsonl")):
        lib, m = f.name.split(".")[0][2:], f.name.split(".")[1]
        cells[f"S1:{'base' if m == 'n7sft' else 'sft'}:{lib}"] = ("S1", "1.5B base" if m == "n7sft" else "1.5B SFT", f"P0 prompt, library {lib}", f)
    for k, v in s3u["rows"].items():
        if k == "hist:kimi_k31" or k == "hist:qwen15_base":
            continue
        stage = "post-training (P0 prompt)" if k.startswith("hist:") else ("S3" if k.startswith("q7") else "S2")
        if k.startswith("q7:P0 ("):
            stage = "earlier 7B run"
        model = {"base": "1.5B base", "sft": "1.5B SFT", "q7": "7B"}.get(k.split(":")[0], "1.5B checkpoint")
        cells[f"{stage.split(' ')[0]}:{k}"] = (stage, model, k.split(":", 1)[1], ROOT / v["file"])
    for a in ("P0", "P3T", "Q1", "Q2", "Q3", "QC"):
        cells[f"S4:q7:{a}"] = ("S4", "7B", a, ROOT / f"results/pt_runs/s4/sealed/{a}.utrb.jsonl")
    rows = {}
    for name, (_, _, _, p) in cells.items():
        if p.exists():
            r = {x["id"]: x for x in S.rows(p)}
            if set(ids) <= set(r):
                rows[name] = r
    rows["S4:q7:P0Cal"] = A4.calibrated(rows["S4:q7:P0"], items, s4a["P0Cal"]["tau"])
    cells["S4:q7:P0Cal"] = ("S4", "7B", f"P0-Cal (tau={s4a['P0Cal']['tau']})", None)
    ref7, ref15 = rows["S4:q7:P0"], rows["S2:base:P0"]
    J = lambda rr: (lambda i: float(rr[i]["outcome"] in OK))  # noqa: E731
    out = {"decision": "D-101", "status": "descriptive; UTRB-v1 screening (development-era); written after the S4 freeze", "rows": {}}
    for name, rr in rows.items():
        stage, model, prompt, p = cells[name]
        m = {"stage": stage, "model": model, "prompt_or_library": prompt,
             "file": str(p.relative_to(ROOT)) if p else "derived from S4:q7:P0", "sha256": S.sha(p) if p else None,
             "joint": bt.mean(J(rr), ids),
             "nocall_acc": bt.mean(lambda i: float(rr[i]["outcome"] == "correct_no_call"), nc),
             "correct_tool": bt.mean(lambda i: float(rr[i]["outcome"] == "correct_tool"), tool),
             "invalid": bt.mean(lambda i: float(rr[i]["outcome"] == "invalid_output"), ids),
             "call_rate": round(100 * sum(rr[i]["outcome"] in ("correct_tool", "wrong_tool", "unnecessary_call") for i in ids) / len(ids), 2)}
        if all("forced" in rr[i] for i in tool):
            m["forced_choice"] = bt.mean(lambda i: float(rr[i]["forced"] in items[i]["gold"]), tool)
        elif name.split(":", 1)[1] in s3u["rows"] and "forced_choice" in s3u["rows"][name.split(":", 1)[1]]:
            m["forced_choice"] = s3u["rows"][name.split(":", 1)[1]]["forced_choice"]
            m["forced_source"] = "copied from results/S3_unified.json (separate forced-only run)"
        m["vs_S4_7B_P0"] = bt.diff(J(rr), J(ref7), ids)
        m["vs_15B_base_P0"] = bt.diff(J(rr), J(ref15), ids)
        out["rows"][name] = m
    k = s3u["rows"].get("hist:kimi_k31")
    if k:
        out["rows"]["hist:kimi_k31"] = {"stage": "historical frontier", "model": "Kimi K3.1", "prompt_or_library": "P0", "source": k["source"],
                                        "joint": k["joint"], "nocall_acc": k.get("nocall_acc"), "correct_tool": k.get("correct_tool"),
                                        "invalid": k.get("invalid"), "note": "copied from results/S3_unified.json; no paired CI vs the S4 rows"}
    (ROOT / "results/S4_unified.json").write_text(json.dumps(out, indent=1) + "\n")
    for n, v in sorted(out["rows"].items(), key=lambda kv: -kv[1]["joint"]["pp"]):
        print(f"{n:40s} joint {v['joint']['pp']:6.2f} nc {v['nocall_acc']['pp'] if v.get('nocall_acc') else float('nan'):6.2f} "
              f"forced {v.get('forced_choice', {}).get('pp', float('nan')):6.2f} vs7B {v.get('vs_S4_7B_P0', {}).get('diff_pp', float('nan')):6.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
