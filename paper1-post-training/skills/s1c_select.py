"""S1-C (D-097): registered tool selection and optimizer inputs for the single error-driven rewrite (L3). CPU.

  .venv/bin/python paper1-post-training/skills/s1c_select.py [--preds results/pt_runs/s1/s1opt.n7sft.R_name.s1_opt.jsonl]

Uses ONLY the optimization set O (data/processed/pt/s1/s1_opt.jsonl) and the frozen base model's joint predictions on
it. UTRB-v1, V, N2 dev, confirm2 and confirm3 are never read here.

Error events (per O item; invalid outputs are not description evidence and are counted separately):
  wrong_tool        FN for the gold tool (router chose another tool), FP for the chosen tool
  missed_call       FN for the gold tool (router chose NO_CALL)
  unnecessary_call  FP for the chosen tool (NO_CALL item)
Tool key = (name, original description). Evidence e(t) = number of DISTINCT O requests with an FN or FP event of t.
Selection rule (frozen in reports/S1B_preregistered_pilot.md before this runs):
  eligible  e(t) >= 2, and the tool's original definition (name, description, parameters) is found verbatim in the raw
            source datasets (verified semantics); otherwise the description is left unchanged (recorded)
  order     e(t) desc, then number of events desc, then sha256(name|description) asc
  bound     the first N_MAX = 200 eligible tools
Optimizer evidence per selected tool: up to 6 FN and 6 FP requests (one per request, the largest-K erroneous item;
requests ordered by sha256(pid)), and the 3 most frequent confusers (the other tool of its wrong_tool events).
-> paper1-post-training/skills/libraries/selection.json (tracked: names, counts, no request text)
-> data/processed/pt/s1/kimi_jobs.json (gitignored: includes the O request texts shown to the optimizer)
"""
from __future__ import annotations

import argparse
import collections
import glob
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402

N_MAX, MIN_EVIDENCE, N_EX, N_CONF = 200, 2, 6, 3
SCHEMA_CAP = 1200


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def schemas():
    """(name, description) -> parameters, from the raw source datasets (local copies; never committed)"""
    sch = {}
    R = S.ROOT / "data/raw"

    def add(t):
        if isinstance(t, str):
            try:
                t = json.loads(t)
            except json.JSONDecodeError:
                return
        if isinstance(t, dict) and "name" in t:
            sch.setdefault((t["name"], t.get("description", "")), t.get("parameters"))
    for r in json.load(open(R / "xlam60k/xlam_function_calling_60k.json")):
        for t in json.loads(r["tools"]):
            add(t)
    for r in json.load(open(R / "xlam_irrelevance/xlam-7.5k-irrelevancek.json")):
        for t in json.loads(r["tools"]):
            add(t)
    for f in sorted(glob.glob(str(R / "bfcl_v4/BFCL_v4_*.json"))):
        for l in open(f):
            for t in json.loads(l).get("function", []):
                add(t)
    for f in sorted(glob.glob(str(R / "when2call/*/*.jsonl"))):
        for l in open(f):
            e = json.loads(l)
            for t in e.get("tools") or []:
                add(t)
    return sch


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preds", default=str(S.RUNS / "s1opt.n7sft.R_name.s1_opt.jsonl"))
    ap.add_argument("--smoke", action="store_true", help="pipeline smoke test only: N2 dev + the stored base N2-dev predictions; "
                    "writes kimi_jobs_smoke.json; the outputs are discarded and never enter a library")
    a = ap.parse_args()
    if a.smoke:
        a.preds = str(S.ROOT / "results/pt_runs/n4/n2dev.n3sft.R_name.dev.jsonl")
        items = {e["id"]: e for e in S.rows(S.PT / "n2/dev.jsonl")}
    else:
        items = {e["id"]: e for e in S.rows(S.S1 / "s1_opt.jsonl")}
    preds = S.rows(a.preds)
    assert {p["id"] for p in preds} == set(items), "predictions must cover exactly the O items"
    sch = schemas()
    ev = collections.defaultdict(lambda: {"fn": {}, "fp": {}, "n_events": 0, "conf": collections.Counter()})
    oc = collections.Counter()
    desc = {}
    for p in preds:
        e = items[p["id"]]
        oc[p["outcome"]] += 1
        if p["outcome"] not in ("wrong_tool", "missed_call", "unnecessary_call"):
            continue
        byid = {c["tool_id"]: c for c in e["candidates"]}
        pid = e["provenance"]["pid"]
        gold = byid[e["gold"][0]] if e["label"] == "tool" else None
        chosen = byid.get(p["pred"])
        for c in (gold, chosen):
            if c is not None:
                desc[S.key(c)] = c["description"]
        if gold is not None:
            g = ev[S.key(gold)]
            g["n_events"] += 1
            prev = g["fn"].get(pid)
            if prev is None or e["k"] > prev["k"]:
                g["fn"][pid] = {"k": e["k"], "request": e["request"], "other": chosen["name"] if chosen else "NO_CALL",
                                "other_desc": chosen["description"] if chosen else None}
            if chosen is not None:
                g["conf"][S.key(chosen)] += 1
        if chosen is not None:
            c_ = ev[S.key(chosen)]
            c_["n_events"] += 1
            prev = c_["fp"].get(pid)
            if prev is None or e["k"] > prev["k"]:
                c_["fp"][pid] = {"k": e["k"], "request": e["request"], "other": gold["name"] if gold else "NO_CALL",
                                 "other_desc": gold["description"] if gold else None}
            if gold is not None:
                c_["conf"][S.key(gold)] += 1
    table = []
    for k, v in ev.items():
        e_t = len(set(v["fn"]) | set(v["fp"]))
        table.append({"name": k[0], "description_orig": k[1], "evidence_requests": e_t, "n_events": v["n_events"],
                      "fn_requests": len(v["fn"]), "fp_requests": len(v["fp"]), "schema_verified": k in sch})
    table.sort(key=lambda r: (-r["evidence_requests"], -r["n_events"], h(r["name"] + "|" + r["description_orig"])))
    sel, skipped = [], collections.Counter()
    for r in table:
        if r["evidence_requests"] < MIN_EVIDENCE:
            skipped["evidence_below_2"] += 1
            continue
        if not r["schema_verified"]:
            skipped["schema_not_verified_left_unchanged"] += 1
            continue
        if len(sel) >= N_MAX:
            skipped["beyond_n_max"] += 1
            continue
        sel.append(r)
    jobs = []
    for r in sel:
        k = (r["name"], r["description_orig"])
        v = ev[k]
        fn = [v["fn"][p] for p in sorted(v["fn"], key=h)][:N_EX]
        fp = [v["fp"][p] for p in sorted(v["fp"], key=h)][:N_EX]
        conf = [{"name": c[0], "description": c[1]} for c, _ in v["conf"].most_common(N_CONF)]
        st = json.dumps(sch[k], sort_keys=True)
        jobs.append({"name": k[0], "description_orig": k[1], "schema": st[:SCHEMA_CAP], "schema_truncated": len(st) > SCHEMA_CAP,
                     "fn": fn, "fp": fp, "confusers": conf, "evidence_requests": r["evidence_requests"]})
    out = {"decision": "D-097", "rule": {"n_max": N_MAX, "min_evidence_requests": MIN_EVIDENCE, "examples_per_type": N_EX, "confusers": N_CONF},
           "preds_file": str(Path(a.preds).relative_to(S.ROOT)), "preds_sha256": S.sha(a.preds), "o_items": len(items),
           "o_outcomes": dict(oc), "tools_with_error_events": len(table), "selected": len(sel), "skipped": dict(skipped),
           "schemas_known": len(sch),
           "selected_tools": [{k_: r[k_] for k_ in ("name", "description_orig", "evidence_requests", "n_events", "fn_requests", "fp_requests")} for r in sel]}
    if a.smoke:
        (S.S1 / "kimi_jobs_smoke.json").write_text(json.dumps({"jobs": jobs[:3]}, indent=1))
        print(json.dumps({"smoke_jobs": 3, "selected_would_be": len(sel)}))
        return 0
    S.LIBDIR.mkdir(parents=True, exist_ok=True)
    (S.LIBDIR / "selection.json").write_text(json.dumps(out, indent=1) + "\n")
    (S.S1 / "kimi_jobs.json").write_text(json.dumps({"jobs": jobs}, indent=1))
    print(json.dumps({k_: out[k_] for k_ in ("o_items", "o_outcomes", "tools_with_error_events", "selected", "skipped")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
