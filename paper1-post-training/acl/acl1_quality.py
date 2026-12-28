"""Paper 1 ACL extension / ACL-1 (D-106): automated quality heuristics of the sealed ACL-1 holdout (F1 method; no model output).

  HF_HUB_OFFLINE=1 .venv/bin/python -I paper1-post-training/acl/acl1_quality.py   -> results/ACL1_quality.json
Embedding (bge-m3) and lexical heuristics are FLAGS of possible ambiguity, never relabelling. The same function
(skills/f1_audit.semantic) produced the confirm3 / confirm2 / UTRB-v1 numbers in the F1 audit, so they are comparable.
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))
import f1_audit as F1  # noqa: E402


def main():
    ER = F1.load_emb(F1.EMB_REQ + [ROOT / "data/processed/pt/utrb/acl1_embeddings.npz"])
    ET = F1.load_emb(F1.EMB_TOOL + [ROOT / "data/processed/pt/utrb/acl1_embeddings.npz"])
    its = [json.loads(l) for l in open(ROOT / "data/processed/pt/acl1/eval.jsonl")]
    out = {"decision": "D-106", "set": "acl1/eval.jsonl", "structural": dict(zip(("checks", "rates"), F1.structural(its)[:2]))}
    by_track = collections.defaultdict(list)
    for e in its:
        by_track[e["track"]].append(e)
    out["semantic_all"] = F1.semantic(its, ER, ET)[0]
    out["semantic_by_track"] = {t: F1.semantic(v, ER, ET)[0] for t, v in sorted(by_track.items())}
    out["flag_ambiguous_items_by_track"] = {t: sum(e["provenance"]["flag_ambiguous"] for e in v) for t, v in sorted(by_track.items())}
    out["nocall_sources"] = dict(collections.Counter(e["provenance"]["source"] for e in by_track["nocall"] if e["k"] == 5))
    (ROOT / "results/ACL1_quality.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1)[:3500])


if __name__ == "__main__":
    main()
