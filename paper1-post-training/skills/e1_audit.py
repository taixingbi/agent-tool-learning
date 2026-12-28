"""E1 (D-104): post-run integrity audit of the one-time confirm3 pass (descriptive; changes nothing).

1. completeness: every arm has exactly the 2,200 confirm3 ids, no duplicates, no extras, every row labelled as confirm3's label;
2. seals: each file's sha256 equals SEALED.json and E1_analysis.json; the 7B files equal the freeze amendment's hashes;
3. one pass: no SEALED.json entry has a resume record; technical retries / skipped / missing exact scores are 0;
4. prompt contamination: no confirm3 request text (8-gram), request id or request-specific provenance id occurs in a frozen
   system prompt; system hashes in the rows equal the frozen prompt files;
5. the analysis code and every frozen file still hash to results/E1_freeze.json.
Writes results/E1_audit.json."""
import json
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e1_common as E  # noqa: E402

OUT = E.ROOT / "results/E1_audit.json"


def ngrams(t, n=8):
    w = re.findall(r"[a-z0-9]+", t.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def main():
    base = E.S.rows(E.CONFIRM3)
    ids = [r["id"] for r in base]
    lab = {r["id"]: r["label"] for r in base}
    reg = json.loads((E.SEALED / "SEALED.json").read_text())
    ana = json.loads((E.ROOT / "results/E1_analysis.json").read_text())
    fr = json.loads(E.FREEZE.read_text())
    amend7 = fr["amendments"][-1]["sealed_7b_sha256"]
    arms = {}
    for arm in E.ARMS:
        f = E.SEALED / f"{arm}.confirm3.jsonl"
        rows = [json.loads(x) for x in f.read_text().splitlines()]
        rid = [r["id"] for r in rows]
        sha = E.sha_file(f)
        meta = reg[f.name]
        arms[arm] = {
            "rows": len(rows), "unique_ids": len(set(rid)), "missing": len(set(ids) - set(rid)),
            "extra": len(set(rid) - set(ids)), "label_mismatch": sum(r["label"] != lab.get(r["id"]) for r in rows),
            "sha256": sha, "seal_matches_registry": sha == meta["sha256"],
            "seal_matches_analysis": sha == ana["row_files"][arm]["sha256"],
            "seal_matches_amendment": (sha == amend7[f.name]) if f.name in amend7 else None,
            "system_matches_prompt_file": all(r["system_sha256"] == hashlib.sha256(E.system_text(arm).encode()).hexdigest() for r in rows),
            "resumed": "resumes" in meta, "technical_retries": meta["technical_retries"], "skipped": meta["skipped"],
            "exact_score_missing": meta["exact_score_missing"], "wall_s": meta["wall_s"], "utc_end": meta["utc_end"],
        }
    req_grams = set().union(*(ngrams(r["request"]) for r in base))
    pids = {m.group(0) for i in ids for m in [re.search(r"p\d{6}", i)] if m}
    prompts = {}
    for f in sorted({v[3] for v in E.ARMS.values()}):
        t = (E.PR / f).read_text()
        prompts[f] = {"request_8gram_hits": len(ngrams(t) & req_grams),
                      "confirm3_id_or_pid_hits": sum(x in t for x in ids) + sum(x in t for x in pids)}
    frozen_bad = [f for f, h in fr["files"].items() if E.sha_file(E.ROOT / f) != h]
    ok = (all(a["rows"] == a["unique_ids"] == 2200 and not a["missing"] and not a["extra"] and not a["label_mismatch"]
              and a["seal_matches_registry"] and a["seal_matches_analysis"] and a["seal_matches_amendment"] is not False
              and a["system_matches_prompt_file"] and not a["resumed"] and not a["skipped"]
              and not a["exact_score_missing"] for a in arms.values())
          and all(not v["request_8gram_hits"] and not v["confirm3_id_or_pid_hits"] for v in prompts.values())
          and not frozen_bad and E.sha_file(E.CONFIRM3) == E.CONFIRM3_SHA)
    out = {"decision": "D-104", "confirm3_sha256_verified": E.sha_file(E.CONFIRM3) == E.CONFIRM3_SHA,
           "arms": arms, "prompt_contamination": prompts, "frozen_files_changed": frozen_bad,
           "training_overlap": "results/S1A_confirm3_audit.json (D-097): 0 hits on 6 checks against current-checkpoint "
                               "training, the S1 optimization and validation sets and 45 other Paper-1-era files",
           "all_checks_pass": ok}
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print("all_checks_pass:", ok, "| prompts:", prompts, "| frozen changed:", frozen_bad)


if __name__ == "__main__":
    main()
