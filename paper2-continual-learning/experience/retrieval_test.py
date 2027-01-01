"""Exploratory, retrieval only: does a similar stored experience point to the right tool for a new request?  (.venv-bfcl for the labels)

  retrieval_test.py STORE     -> results/P2_002_retrieval.json
Queries: the 66 P2-001 `dev` requests (new phrasings, never run by any model here). Their labels are used for scoring only. Nothing is given to an agent."""
import collections
import json
import math
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(P2 / "selfcorrect")]
import envs as E  # noqa: E402
from store import Store  # noqa: E402

tok = lambda s: re.findall(r"[a-z]+", s.lower())  # noqa: E731  (numbers and ids are ignored)


def main(path):
    s = Store(path)
    D = E.ROOT / "data/processed/p2"
    pub = [i for i in map(json.loads, open(D / "items_public.jsonl")) if i["split"] == "dev"]
    hid = {h["item_id"]: h for h in map(json.loads, open(D / "items_hidden.jsonl"))}
    out = {"queries": len(pub)}
    for trust in (("auto_verified",), ("auto_verified", "unverified")):
        docs = {}
        for t in trust:
            for i in s.ids(t):
                e = s.get(i)
                docs[i] = (tok(e["request"]), e["corrected_tool"], e["provenance"]["family"])
        df = collections.Counter(w for d, _, _ in docs.values() for w in set(d))
        idf = lambda w: math.log(1 + len(docs) / (1 + df[w]))  # noqa: E731,B023
        avg = sum(len(d) for d, _, _ in docs.values()) / len(docs)

        def bm25(q, d):
            c = collections.Counter(d)
            return sum(idf(w) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * len(d) / avg)) for w in set(q))  # noqa: B023
        n = collections.Counter()
        for p in pub:
            g = E.gold_tool(p, hid[p["item_id"]])
            q = tok(p["messages"][-1]["content"])
            sc, i = max((bm25(q, d), i) for i, (d, _, _) in docs.items())
            n["tool stored at all"] += g in {t for _, t, _ in docs.values()}
            n["top result has the right tool"] += docs[i][1] == g
            n["needs no tool"] += g is None
            n["top result has the same family"] += docs[i][2] == p["family"]
        major = collections.Counter(t for _, t, _ in docs.values()).most_common(1)[0][0]
        n["most common stored tool is right"] = sum(E.gold_tool(p, hid[p["item_id"]]) == major for p in pub)
        out["+".join(trust)] = {"experiences": len(docs), **n}
    (P2 / "results/P2_002_retrieval.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


main(sys.argv[1])
