"""HIDDEN LABEL STEP (.venv-bfcl): which parameters of a wrong call are really wrong?  wrongparams.py STEM  (P2_DATA = folder) -> <STEM>_wrongparams.jsonl
For calls of the right tool only. A parameter is wrong if the call still fails the reference check when every other parameter is set to its reference value.
Used for the oracle arms and for scoring localisation; never given to the practical arms or to the checker."""
import json
import os
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P2 / "selfcorrect"))
import envs as E  # noqa: E402

D = Path(os.environ["P2_DATA"])
rd = lambda n: [json.loads(x) for x in open(D / n)]  # noqa: E731


def wrong(item, gold, call, ref):
    a, out = call["arguments"] or {}, []
    for k in dict.fromkeys([*a, *ref["arguments"]]):
        b = {x: v for x, v in ref["arguments"].items() if x != k}
        if k in a:
            b[k] = a[k]
        if not E.judge_gold(item, gold, {"name": call["name"], "arguments": b}):
            out.append(k)
    return out


def main(stem):
    pub, hid = ({r["item_id"]: r for r in rd(f"items_{x}.jsonl")} for x in ("public", "hidden"))
    ok = {r["key"]: r for r in rd(f"{stem}_first_gold.jsonl")}
    n = z = 0
    with open(D / f"{stem}_wrongparams.jsonl", "w") as f:
        for r in rd(f"{stem}_first.jsonl"):
            k, c = r["key"], r["call"]
            steps = hid[k]["task"]["hidden"]["oracle"]["steps"]
            if ok[k]["ok"] or not steps or not c or c["name"] != steps[0]["tool"] or not isinstance(c["arguments"], dict):
                continue
            w = wrong(pub[k], hid[k], c, {"arguments": steps[0]["arguments"]})
            n, z = n + 1, z + (not w)
            f.write(json.dumps({"key": k, "wrong": w, "ref": {"name": steps[0]["tool"], "arguments": steps[0]["arguments"]}}) + "\n")
    print(stem, n, "parameter failures;", z, "without a single wrong parameter")


main(sys.argv[1])
