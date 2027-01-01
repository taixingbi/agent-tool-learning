"""Build a human-review packet of up to 80 corrections (.venv-p2).   packet.py   -> data/processed/p2_003/review/{packet.sqlite,packet.html}, not committed
Strata use run-time facts only, except that S1's R3 and R4 retries exist only for requests chosen with the hidden label. No label enters the packet; a reviewer sees neither the stratum nor the checker's hint."""
import collections
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "p2_002"), str(HERE.parent / "experience")]
import recovery as Z  # noqa: E402
import review  # noqa: E402
from store import Store  # noqa: E402

PER = 16


def stratum(r, y):
    yes = y["p"] is not None and y["p"] >= .5
    if y["match"] and yes:
        return "accepted"
    if y["match"] != yes and y["p"] is not None:
        return "checker and own answer disagree"
    if not r["err"] and r["kind"] == "WRONG_ARGUMENTS":
        return "silent, parameters suspected"
    if r["err"] and r["kind"] == "WRONG_ARGUMENTS":
        return "error, parameters suspected"
    return "other rejected"


def main():
    out = Z.ROOT / "review"
    out.mkdir(exist_ok=True)
    (out / "packet.sqlite").unlink(missing_ok=True)
    db, G = Store(str(out / "packet.sqlite")), collections.defaultdict(list)
    for s in ("old", "new"):
        for r in Z.load("qwen1.5b", s):
            if r["alarm"] and r["att"]["call"]:
                y = next((y for a in ("R4", "R3", "R1") for y in r["arms"].get(a, []) if y["run"] and y["change"] != "identical"), None)
                if y:
                    G[stratum(r, y)].append((r, y))
    res = lambda q: {"status": q["obs"]["status"], "result": q["obs"]["result"], "error": q["obs"]["error"], "state_changed": q["obs"]["state_changed"]}  # noqa: E731
    rng, n = random.Random(7), collections.Counter()
    for g in sorted(G):
        rng.shuffle(G[g])
        for r, y in G[g][:PER]:
            arm = next(a for a in r["arms"] if y in r["arms"][a])
            i, _ = db.add({"request": r["item"]["messages"][-1]["content"], "candidate_tools": r["item"]["tools"], "initial": {"call": r["att"]["call"], "result": res(r["att"])}, "failure_evidence": "execution_error" if r["err"] else "checker_rejected",
                           "failure_type": r["kind"], "diagnosis": None, "retries": [{"arm": arm, "call": y["call"], "result": res(y["r"])}], "model_version": "Qwen2.5-1.5B-Instruct@989aa79",
                           "provenance": {"experiment": "P2-003", "item_id": r["id"], "split": r["item"]["split"], "template": r["group"], "synthetic": True, "stratum": g}})
            if y["p"] is not None:
                db.add_check(i, "approval", Z.C.BIG, y["p"] >= .5, {"p": y["p"]})
            db.add_check(i, "independent_agreement", Z.C.BIG, y["match"], {})
            n[g] += 1
    (out / "packet.html").write_text(review.page(review.queue(db, seed=7), "P2_003"))
    (Z.A.RES / "P2_003_review_packet.json").write_text(json.dumps({"cases": sum(n.values()), "strata": n, "available": {g: len(v) for g, v in G.items()}, "human_reviews": 0}, indent=1) + "\n")
    print(dict(n), {g: len(v) for g, v in G.items()})


main()
