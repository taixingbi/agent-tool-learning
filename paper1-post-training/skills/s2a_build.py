"""S2 pilot (D-099): optimization set O2 and validation set V2 (CPU; deterministic).

  .venv/bin/python paper1-post-training/skills/s2a_build.py   -> data/processed/pt/s2/*.jsonl (gitignored),
                                                                data/manifests/derived/pt_s2.json, results/S2A_data_audit.json
O2 / V2 = the S1 O / V TOOL items (unchanged, K = 5-100) + hard-candidate NO_CALL items: every dataset-irrelevance
NO_CALL row of n2/train_hn.jsonl (candidates from the N2 hard-negative builder, as UTRB-v1; one item per request;
no constructed gold-removed rows), split by the S1 rule (sha256("s1v:" + pid) mod 100 < 30 -> V2). The S1 easy
(random-candidate) NO_CALL rows are dropped.
Subsets used in the window (registered):
  O2m (error mining)  every O2 NO_CALL item + the K = 20 and K = 100 items of 600 O2 tool requests (seeded sample)
  V2g (accept / reject gate, matched-call-rate fit)  every V2 NO_CALL item + the K = 20 and K = 100 items of every V2
                      tool request
Checks: pid / normalised-text disjointness from UTRB-v1, confirm3 (pid only; it was audited against train_hn in S1-A
with zero hits) and each other; catalogue hashes (s2_prompt.set_hash).
"""
import collections
import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s2_prompt as P  # noqa: E402

S2 = S.PT / "s2"
SEED = 99001


def is_val(pid):
    return int(hashlib.sha256(f"s1v:{pid}".encode()).hexdigest(), 16) % 100 < 30


def main():
    tool = {sp: [e for e in S.rows(S.S1 / f"{sp}.jsonl") if e["label"] == "tool"] for sp in ("s1_opt", "s1_val")}
    hn = [e for e in S.rows(S.PT / "n2/train_hn.jsonl") if e["label"] == "no_call" and e["provenance"].get("nocall_kind") == "dataset_irrelevant"]
    nc = {"s1_opt": [], "s1_val": []}
    seen = {e["request"].strip().lower() for sp in tool for e in tool[sp]}
    dropped_dup = 0
    for e in hn:
        t = e["request"].strip().lower()
        if t in seen:                       # duplicate request text under another pid: keep the first only
            dropped_dup += 1
            continue
        seen.add(t)
        pid = e["provenance"]["pid"]
        sp = "s1_val" if is_val(pid) else "s1_opt"
        nc[sp].append(dict(e, id=f"s2.{sp}.nocall_hn.{pid}.k{e['k']}", split=sp, track="nocall_hn",
                           provenance=dict(e["provenance"], origin="n2/train_hn.jsonl", origin_id=e["id"])))
    sets = {"O2": tool["s1_opt"] + nc["s1_opt"], "V2": tool["s1_val"] + nc["s1_val"]}
    rng = random.Random(SEED)
    o_tool_pids = sorted({e["provenance"]["pid"] for e in tool["s1_opt"]})
    rng.shuffle(o_tool_pids)
    mine = set(o_tool_pids[:600])
    sets["O2m"] = [e for e in sets["O2"] if e["label"] == "no_call" or (e["provenance"]["pid"] in mine and e["k"] in (20, 100))]
    sets["V2g"] = [e for e in sets["V2"] if e["label"] == "no_call" or e["k"] in (20, 100)]
    pid = lambda rs: {e["provenance"]["pid"] for e in rs}  # noqa: E731
    txt = lambda rs: {e["request"].strip().lower() for e in rs}  # noqa: E731
    utrb, c3 = S.utrb_items(), S.rows(S.S1 / "sealed/confirm3.jsonl")
    checks = {"O2_V2_pid": len(pid(sets["O2"]) & pid(sets["V2"])), "O2_V2_text": len(txt(sets["O2"]) & txt(sets["V2"])),
              "O2V2_utrb_pid": len((pid(sets["O2"]) | pid(sets["V2"])) & pid(utrb)), "O2V2_utrb_text": len((txt(sets["O2"]) | txt(sets["V2"])) & txt(utrb)),
              "O2V2_confirm3_pid": len((pid(sets["O2"]) | pid(sets["V2"])) & pid(c3)), "O2V2_confirm3_text": len((txt(sets["O2"]) | txt(sets["V2"])) & txt(c3))}
    assert all(v == 0 for v in checks.values()), checks
    S2.mkdir(parents=True, exist_ok=True)
    man = {"decision": "D-099", "seed": SEED, "checks_zero": checks, "nocall_duplicate_texts_dropped": dropped_dup, "files": {}}
    for k, rs in sets.items():
        p = S2 / f"{k}.jsonl"
        S.write_jsonl(p, rs)
        man["files"][k] = {"file": str(p.relative_to(S.ROOT)), "sha256": S.sha(p), "items": len(rs), "requests": len(pid(rs)),
                           "by_label_items": dict(collections.Counter(e["label"] for e in rs)),
                           "nocall_requests_by_source": dict(collections.Counter(e["provenance"]["source"] for e in rs if e["label"] == "no_call")),
                           "catalogue_set_sha256": P.set_hash(rs)}
    (S.ROOT / "data/manifests/derived/pt_s2.json").write_text(json.dumps(man, indent=1) + "\n")
    (S.ROOT / "results/S2A_data_audit.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
