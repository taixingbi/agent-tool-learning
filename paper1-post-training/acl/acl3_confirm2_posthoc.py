"""Paper 1 ACL extension / ACL-3 (D-106): strict leakage audit of confirm2's unseen-tool track and a POST HOC re-estimate
of the manuscript's "SFT gains as much on unseen as on seen tools" statement (confirm2 is spent; existing predictions only).

  .venv/bin/python -I paper1-post-training/acl/acl3_confirm2_posthoc.py   -> results/ACL3_confirm2_posthoc.json
Rules and helpers are those of acl3_leakage.py (imported unchanged). p034485 stays excluded (D-095).
"""
import collections
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
import acl3_leakage as L  # noqa: E402

PT = ROOT / "data/processed/pt"
RUN = ROOT / "results/pt_runs/confirm2/sealed"
ARMS = {"base": "n7sft", "sft_orig": "sftconv", "sft_ctrl": "ctrl248", "sft_hn": "hn248"}
B, SEED = 10000, 106301


def main():
    reg, M = L.load_registry()
    E = {(t["name"], t["description"]): M[i] for i, t in enumerate(reg)}
    items = [e for e in L.rows(PT / "n8/confirm2.jsonl") if e["provenance"]["pid"] != "p034485"]
    by_id = {e["id"]: e for e in items}
    trains = {"pt": L.rows(PT / "train_sft.jsonl"), "n2": L.rows(PT / "n2/train_hn.jsonl") + L.rows(PT / "n2/train_ctrl.jsonl")}
    res = {"decision": "D-106", "status": "POST HOC (confirm2 is spent)", "audit": {}, "contrasts": {}}
    strict = {}
    for tn, trs in trains.items():
        TI = L.ToolIndex(L.tools_of(trs), E)
        per = {}
        for e in items:
            if e["track"] == "unseen_tool" and e["k"] == 5:
                n, d = L.gold_of(e)
                per[e["provenance"]["pid"]] = TI.check(n, d, E)
        res["audit"][tn] = L.summarise(per)
        strict[tn] = {p for p, r in per.items() if not (r["name"] or r["alias"] or r["desc"] or r["name_tok"])}
        res["audit"][tn]["strict_pass_requests"] = len(strict[tn])
    P = {a: {r["id"]: r for r in L.rows(RUN / f"c2.{m}.R_name.confirm2.jsonl")} for a, m in ARMS.items()}
    rng = np.random.default_rng(SEED)

    def boot(x, y, ids):
        by = collections.defaultdict(list)
        for i in ids:
            by[by_id[i]["provenance"]["pid"]].append(x[i] - y[i])
        k = sorted(by)
        s = np.array([sum(by[q]) for q in k])
        n = np.array([len(by[q]) for q in k])
        idx = rng.integers(0, len(k), size=(B, len(k)))
        bs = s[idx].sum(1) / n[idx].sum(1)
        return {"diff_pp": round(100 * s.sum() / n.sum(), 2), "ci95": [round(100 * float(np.quantile(bs, q)), 2) for q in (.025, .975)], "requests": len(k)}
    for a in ("sft_orig", "sft_ctrl", "sft_hn"):
        src = "pt" if a == "sft_orig" else "n2"
        for tr in ("seen_tool", "unseen_tool"):
            for which in ("all", "strict"):
                if tr == "seen_tool" and which == "strict":
                    continue
                ids = [e["id"] for e in items if e["track"] == tr and (which == "all" or e["provenance"]["pid"] in strict[src])]
                for metric in ("forced", "joint_correct_tool"):
                    f = (lambda r, i: float(r["forced"] in by_id[i]["gold"])) if metric == "forced" else (lambda r, i: float(r["outcome"] == "correct_tool"))
                    x = {i: f(P[a][i], i) for i in ids}
                    y = {i: f(P["base"][i], i) for i in ids}
                    res["contrasts"][f"{a}-base|{tr}|{which}|{metric}"] = boot(x, y, ids)
    (ROOT / "results/ACL3_confirm2_posthoc.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["audit"], indent=1))
    for k, v in res["contrasts"].items():
        print(k, v)


if __name__ == "__main__":
    main()
