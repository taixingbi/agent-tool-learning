"""How often are stored corrections right, per status? Evaluation only: reads the hidden labels beside the store and never writes to it.
-> results/P2_002_store_precision.json   (.venv-p2)   store_precision.py"""
import json
import sqlite3
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P2 / "selfcorrect")]
import analyze as A  # noqa: E402

D2 = P2.parent / "data/processed/p2_002"
rd = lambda p: [json.loads(x) for x in open(p)]  # noqa: E731
key = lambda i, c: i + json.dumps(c, sort_keys=True)  # noqa: E731


def main():
    o = {}
    for name, db, steps, gold in (("P2-001, checked by the 7B", "p2001_experience.sqlite", [A.D / f"{a}_recover_obs.jsonl" for a in ("qwen1.5b", "granite2b-lenient")], [A.D / f"{a}_recover_gold.jsonl" for a in ("qwen1.5b", "granite2b-lenient")]),
                                  ("P2-002, checked by Mistral", "experience.sqlite", [D2 / "qwen1.5b_retry_obs.jsonl"], [D2 / "qwen1.5b_retry_gold.jsonl"])):
        ok = {}
        for s, g in zip(steps, gold):
            lab = {r["key"]: r["ok"] for r in rd(g)}
            ok |= {key(r["key"].split("|")[0], r["call"]): lab[r["key"]] for r in rd(s)}
        db = sqlite3.connect(f"file:{D2 / db}?mode=ro", uri=True)
        rows = [{"st": st, "group": json.loads(p)["template"], "ok": ok[key(json.loads(p)["item_id"], {"name": t, "arguments": json.loads(a)})]} for st, t, a, p in db.execute("select status, corrected_tool, corrected_parameters, provenance from experience")]
        o[name] = {s: A.ratio(rows, lambda r: r["ok"], lambda r, s=s: r["st"] == s) for s in ("auto_verified", "unverified")}
    (A.RES / "P2_002_store_precision.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    print(json.dumps(o, default=float, indent=1))


main()
