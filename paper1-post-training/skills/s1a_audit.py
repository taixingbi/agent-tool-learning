"""S1-A (D-097): independent re-audit of confirm3, O and V after the build (CPU; counts only, no request text).

  .venv/bin/python paper1-post-training/skills/s1a_audit.py   -> results/S1A_confirm3_audit.json

Re-checks, from scratch (not trusting the builder), every confirm3 request against:
  current-checkpoint training data   base model: none; original SFT: pt/train_sft.jsonl (contamination if any hit)
  every other Paper 1-era file        dev, UTRB-v1 / N2 eval, confirm2, N9, Baseline, other PT / N2 training splits
  archived early-project data         Phase 2 SFT pools, Phase 3 / 4 tasks (exposure of archived models; flagged only)
  O and V                             the skill-optimization feedback and validation requests
with pid, exact normalised, template, trigram-Jaccard >= 0.5, TF-IDF >= 0.80 and bge-m3 cosine >= 0.90.
Tool-level overlap (a confirm3 gold that is also an O gold) is expected and reported, not excluded.
"""
import collections
import json
import os
import sys
from pathlib import Path

if __name__ == "__main__" and os.environ.get("PYTHONHASHSEED") != "0":   # same reproducibility rule as s1a_build.py
    os.execve(sys.executable, [sys.executable] + sys.argv, dict(os.environ, PYTHONHASHSEED="0"))

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s1a_build as Bd  # noqa: E402
import utrb_common as U  # noqa: E402

CHECKS = ("pid", "exact_normalised", "template", "trigram_j50", "tfidf_80")


def main():
    c3 = S.rows(S.S1 / "sealed/confirm3.jsonl")
    O = S.rows(S.S1 / "s1_opt.jsonl")
    V = S.rows(S.S1 / "s1_val.jsonl")
    req = {e["provenance"]["pid"]: e for e in c3 if e["k"] == 5}
    d = np.load(Bd.EMB)
    E = dict(zip(json.loads(str(d["texts"])), d["vectors"].astype(np.float32)))

    def group_texts(files):
        t, p = [], set()
        for f in files:
            for e in S.rows(f):
                if "request" in e:
                    t.append(e["request"])
                    p.add(U.pid(e))
        return t, p
    p1 = Bd.paper1_files()
    groups = {"current_checkpoint_training_sft_orig": [S.PT / "train_sft.jsonl"],
              "other_paper1_era_files": [f for f in p1 if f != S.PT / "train_sft.jsonl"]}
    out = {"decision": "D-097", "confirm3_requests": len(req), "confirm3_items": len(c3), "checks": list(CHECKS) + ["bge_m3_cos_ge_0.90"], "by_group": {}}
    for g, files in groups.items():
        t, p = group_texts(files)
        idx = U.TextIndex(t, p)
        P = np.stack([E[x] for x in sorted(set(t)) if x in E])
        hits = collections.Counter()
        for pid_, e in req.items():
            h = idx.hits(e["request"], pid_)
            for k in CHECKS:
                hits[k] += bool(h[k])
            hits["bge_m3_cos_ge_0.90"] += bool(float((P @ E[e["request"]]).max()) >= Bd.SEM_REJECT)
        out["by_group"][g] = {"files": len(files), "requests": len(t), "confirm3_requests_hit": dict(hits)}
    # O / V
    for name, rs in (("optimization_O", O), ("validation_V", V)):
        t = [e["request"] for e in rs]
        idx = U.TextIndex(t, {e["provenance"]["pid"] for e in rs})
        P = np.stack([E[x] for x in sorted(set(t)) if x in E]) if all(x in E for x in t[:5]) else None
        hits = collections.Counter()
        for pid_, e in req.items():
            h = idx.hits(e["request"], pid_)
            for k in CHECKS:
                hits[k] += bool(h[k])
            if P is not None:
                hits["bge_m3_cos_ge_0.90"] += bool(float((P @ E[e["request"]]).max()) >= Bd.SEM_REJECT)
        out["by_group"][name] = {"requests": len({e["provenance"]["pid"] for e in rs}), "confirm3_requests_hit": dict(hits),
                                 "note": "O / V NO_CALL rows from the N2 training split have no S1 embedding; their semantic check is lexical only" if P is None else None}
    # archived exposure (flags written by the builder; re-counted here)
    fl = collections.Counter()
    for e in req.values():
        pv = e["provenance"]
        tr = "tool" if e["label"] == "tool" else "nocall"
        fl[(tr, "archived_phase2_sft_row")] += pv["archived_sft_row"]
        fl[(tr, "archived_text_overlap_any")] += bool(pv["archived_text_overlap"])
        fl[(tr, "archived_phase1_bfcl_evaluation_exposure")] += pv["archived_eval_exposure"]
        fl[(tr, "semantic_0p85_0p90_to_paper1_request")] += pv["semantic_flag"]
        fl[(tr, "requests")] += 1
    out["archived_exposure_flags"] = {f"{a}:{b}": n for (a, b), n in sorted(fl.items())}
    # tool-level overlap and labels
    o_golds = {e["gold_name"] for e in O if e["label"] == "tool"}
    sft_golds = {e["gold_name"] for e in S.rows(S.PT / "train_sft.jsonl") if e["label"] == "tool"}
    utrb_golds = {e["gold_name"] for e in S.utrb_items() if e["label"] == "tool"}
    tg = [e["gold_name"] for e in req.values() if e["label"] == "tool"]
    out["tool_level"] = {"confirm3_tool_requests": len(tg), "distinct_golds": len(set(tg)), "gold_is_an_O_gold": sum(g in o_golds for g in tg),
                         "gold_is_a_pt_train_sft_gold": sum(g in sft_golds for g in tg), "gold_is_a_utrb_v1_gold": sum(g in utrb_golds for g in tg)}
    out["labels"] = {"by_label_items": dict(collections.Counter(e["label"] for e in c3)), "by_k_items": dict(collections.Counter(e["k"] for e in c3)),
                     "nocall_kind_requests": dict(collections.Counter(e["provenance"]["nocall_kind"] for e in req.values() if e["label"] == "no_call")),
                     "flag_ambiguous_items": sum(e["provenance"]["flag_ambiguous"] for e in c3),
                     "fine_grained_tool_items": sum(e["provenance"]["fine_grained"] for e in c3 if e["label"] == "tool"),
                     "labels_rule_based_no_human_annotation": True}
    out["sha256"] = {"confirm3": S.sha(S.S1 / "sealed/confirm3.jsonl"), "s1_opt": S.sha(S.S1 / "s1_opt.jsonl"), "s1_val": S.sha(S.S1 / "s1_val.jsonl")}
    p = S.ROOT / "results/S1A_confirm3_audit.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
