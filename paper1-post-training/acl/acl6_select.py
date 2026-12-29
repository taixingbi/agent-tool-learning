"""Paper 1 ACL Tier 3 (D-109): development-only prompt selection and freeze of the final prompts (registered rule).

  .venv-gepa/bin/python paper1-post-training/acl/acl6_select.py write-candidates <fam>   # candidate files from both GEPA runs
    .venv-gepa/bin/python paper1-post-training/acl/acl6_select.py select <fam>               # apply the rule to the sel rows

Reads ONLY the sel partition rows (results/pt_runs/acl6/t3s_*.R_name.dev.jsonl). Never reads cal or holdout rows.

Rule (ACL6 preregistration §5):
  eligible   validator-clean (acl6_gepa.check), sel invalid-output rate <= P0's + 1 pp, sel CALL accuracy >= P0's - 5 pp
             (missed-call tolerance), whole system message <= 400 tokens
  P2 / P3    for GEPA seed 0 / seed 1: the eligible candidate (seed candidate excluded) with the highest sel joint accuracy
             (ties: fewer tokens, then lower index). If its sel joint accuracy is not above P0's, the deployable choice is P0
             (recorded as "no improvement"; the arm is then P0 and is not counted as an optimized prompt).
  PN0 / PN1  GEPA-native: GEPA's own best_idx on D_pareto (descriptive, evaluated without the sel filter)
  P1         the better of the two existing valid hand-written / earlier-written prompts (PNC = P0 + the project's
             hand-written NO_CALL rule; S2-P3, the D-107 transferred prompt) by sel joint accuracy
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "results/pt_runs/acl6"
PD = ROOT / "paper1-post-training/acl/prompts/acl6"
CANDS = PD / "candidates"
OKO = ("correct_tool", "correct_no_call")


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()


def write_candidates(fam):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import acl6_gepa as G
    sys.path.insert(0, str(ROOT / "paper1-tool-routing"))
    from routing import conditions as C
    CANDS.mkdir(parents=True, exist_ok=True)
    out = {"fam": fam, "candidates": []}
    for seed in (0, 1):
        rd = RUNS / f"gepa_{fam}_s{seed}"
        if not (rd / "result.json").exists():
            out["candidates"].append({"seed": seed, "missing": True})
            continue
        d = json.loads((rd / "result.json").read_text())
        texts = d["acl6"]["system_texts"]
        for i, t in enumerate(texts):
            name = f"{fam}_s{seed}_c{i:02d}"
            (CANDS / f"{name}.txt").write_text(t)
            out["candidates"].append({"name": name, "seed": seed, "idx": i, "is_seed_candidate": i == 0, "native_best": i == d.get("best_idx"),
                                      "violations": G.check(t), "tokens": G.K.ntok(t), "sha256": sha(t),
                                      "pareto_aggregate": (d.get("val_aggregate_scores") or [None] * len(texts))[i]})
    for nm, t in (("PNC", G.P0 + C.NC_RULE), ("S2P3", (ROOT / "paper1-post-training/skills/prompts/P3.txt").read_text())):
        (CANDS / f"{fam}_{nm}.txt").write_text(t)
        out["candidates"].append({"name": f"{fam}_{nm}", "baseline": nm, "violations": G.check(t), "tokens": G.K.ntok(t), "sha256": sha(t)})
    (CANDS / f"{fam}_index.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"fam": fam, "n": len(out["candidates"]),
                      "clean": sum(1 for c in out["candidates"] if c.get("violations") == [])}, indent=1))


def sel_metrics(path):
    rows = [json.loads(l) for l in open(path)]
    tool = [r for r in rows if r["label"] == "tool"]
    return {"n": len(rows), "joint": sum(r["outcome"] in OKO for r in rows) / len(rows),
            "call_acc": sum(r["outcome"] == "correct_tool" for r in tool) / len(tool),
            "nocall_acc": sum(r["outcome"] == "correct_no_call" for r in rows if r["label"] == "no_call") / max(1, len(rows) - len(tool)),
            "invalid": sum(r["outcome"] == "invalid_output" for r in rows) / len(rows),
            "skipped": sum(r["outcome"] == "skipped" for r in rows)}


def select(fam):
    idx = json.loads((CANDS / f"{fam}_index.json").read_text())
    served = {"q": "t3_q", "g": "t3_g"}[fam]
    rowp = lambda tag: RUNS / f"t3s_{tag}.{served}.R_name.dev.jsonl"  # noqa: E731
    p0 = sel_metrics(rowp("P0"))
    assert p0["n"] == 440 and p0["skipped"] == 0, p0
    rec = {"fam": fam, "P0_sel": p0, "rule": "ACL6 preregistration §5", "evaluated": {}}
    for c in idx["candidates"]:
        if c.get("missing"):
            continue
        p = rowp(c["name"])
        if p.exists():
            m = sel_metrics(p)
            assert m["n"] == 440 and m["skipped"] == 0, (c["name"], m)
            rec["evaluated"][c["name"]] = m
    out = {}
    for seed in (0, 1):
        cs = [c for c in idx["candidates"] if c.get("seed") == seed and not c.get("missing")]
        if not cs:
            out[f"P{2 + seed}"] = {"status": "GEPA run missing", "choice": None}
            continue
        elig = []
        for c in cs:
            m = rec["evaluated"].get(c["name"])
            if c["is_seed_candidate"] or c["violations"] or m is None:
                continue
            if m["invalid"] <= p0["invalid"] + 0.01 and m["call_acc"] >= p0["call_acc"] - 0.05 and c["tokens"] <= 400:
                elig.append((-m["joint"], c["tokens"], c["idx"], c["name"]))
        best = sorted(elig)[0] if elig else None
        if best and -best[0] > p0["joint"]:
            out[f"P{2 + seed}"] = {"status": "optimized candidate selected", "choice": best[3], "sel_joint": -best[0]}
        else:
            out[f"P{2 + seed}"] = {"status": "no improvement: deployable choice is P0", "choice": "P0",
                                   "best_eligible": best[3] if best else None, "best_eligible_sel_joint": -best[0] if best else None}
        nat = next((c for c in cs if c.get("native_best")), None)
        out[f"PN{seed}"] = {"status": "GEPA-native (descriptive)", "choice": nat["name"] if nat else None,
                            "native_is_seed_candidate": bool(nat and nat["is_seed_candidate"])}
    bl = [(rec["evaluated"][f"{fam}_{b}"]["joint"], b) for b in ("PNC", "S2P3") if f"{fam}_{b}" in rec["evaluated"]]
    out["P1"] = {"status": "best existing prompt by sel joint", "choice": f"{fam}_{max(bl)[1]}" if bl else None}
    PD.mkdir(parents=True, exist_ok=True)
    frozen = {}
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import acl6_gepa as G
    P0 = G.P0
    for arm, v in out.items():
        ch = v.get("choice")
        if ch is None:
            continue
        t = P0 if ch == "P0" else (CANDS / f"{ch}.txt").read_text()
        (PD / f"{fam}_{arm}.txt").write_text(t)
        frozen[arm] = {"source": ch, "sha256": sha(t), "is_P0": t == P0}
    rec["selection"], rec["frozen"] = out, frozen
    (PD / f"{fam}_selection.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"selection": out, "frozen": frozen}, indent=1))


if __name__ == "__main__":
    {"write-candidates": write_candidates, "select": select}[sys.argv[1]](sys.argv[2])
