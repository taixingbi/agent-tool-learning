"""Load stored trajectories into the Experience Store. No hidden label is read.

  ingest.py p2001 AGENT STORE             in-house corrections of P2-001
  ingest.py p2002 AGENT STORE [CHECKER2]  new corrections
One experience per flagged request: the first tool call, the retries up to the proposed correction, and that correction.
The proposed correction is the first one the double check accepts, else the first one the checker accepts, else the first one that ran.
Two rules are recorded, and both must accept before the status becomes auto_verified: `checker` and `independent_agreement`."""
import json
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(P2 / "p2_002"), str(P2 / "selfcorrect")]
import analyze as A  # noqa: E402
from store import Store  # noqa: E402

MODEL = {"qwen1.5b": "Qwen2.5-1.5B-Instruct@989aa79", "granite2b": "granite-3.1-2b-instruct@bbc2aed"}
MODEL["granite2b-lenient"] = MODEL["granite2b"]


def choose(cands):
    """cands: list of (arm, step, checker_ok, agree)."""
    for f in (lambda c: c[2] and c[3], lambda c: c[2], lambda c: True):
        for n, c in enumerate(cands):
            if c[1]["call"] is not None and c[1]["obs"]["status"] == "ok" and f(c):
                return n
    return None


def put(store, item, first, cands, model, checker, diag, run):
    n = choose(cands)
    if n is None:
        return None
    res = lambda r: {"status": r["obs"]["status"], "result": r["obs"]["result"], "error": r["obs"]["error"], "text": r["text"] if r["call"] is None else None, "state_changed": r["obs"]["state_changed"]}  # noqa: E731
    e = {"request": item["messages"][-1]["content"], "candidate_tools": item["tools"], "initial": {"call": first["call"], "result": res(first)},
         "failure_evidence": "execution_error" if first["obs"]["status"] == "error" else "checker_rejected", "diagnosis": diag,
         "retries": [{"arm": a, "call": r["call"], "result": res(r)} for a, r, _, _ in cands[:n + 1]], "model_version": model,
         "provenance": {"experiment": run, "item_id": item["item_id"], "split": item["split"], "template": item["group"], "family": item["family"], "synthetic": True}}
    i, new = store.add(e)
    if new:
        _, _, ck, ag = cands[n]
        store.add_check(i, "checker", checker, ck["ok"], {"p": ck["p"]})
        store.add_check(i, "independent_agreement", checker, ag, {})
    return i


class Ck(dict):
    def __bool__(self):
        return bool(self["ok"])


def p2001(agent, store):
    items = {i["item_id"]: i for i in A.rd("items_public.jsonl")}
    raw = {r["key"]: r for n in ("first", "recover") for r in A.rd(f"{agent}_{n}_obs.jsonl")}
    for r in A.load(agent):
        if r["source"] == "toolenv" and not r["injected"] and r["flag"] and r["arms"]:
            c = [(a, raw[f"{r['id']}|{a}"], Ck(ok=s["judge"], p=s["pj"]), s["agree"]) for a in A.ORDER if (s := r["arms"].get(a))]
            put(store, items[r["id"]], raw[r["id"]], c, MODEL[agent], "Qwen2.5-7B-Instruct-4bit", raw[f"{r['id']}|B3"].get("diagnosis"), "P2-001")


def p2002(agent, store, c2=None):
    import analyze2 as Z
    R, S = Z.rules(c2), Z.S
    raw = {r["key"]: r for n in ("first", "retry") for r in S.rd(f"{agent}_{n}_obs.jsonl")}
    m = c2 or Z.BIG7
    for r in Z.load(agent, c2):
        if r["flag"] and r["arms"]["H2"]:
            c = [(f"{a}.{s}", raw[f"{r['id']}|{a}.{s}"], Ck(ok=R["V2" if c2 else "V1"](x), p=x["p"][m]["overall"]), x["agree"][m]) for s in range(S.K) for a in ("H4", "H3", "H2") if len(r["arms"][a]) > s for x in [r["arms"][a][s]]]
            put(store, r["item"], raw[r["id"]], c, MODEL[agent], m, r["diag"] and r["diag"]["diag"], "P2-002")


if __name__ == "__main__":
    s = Store(sys.argv[3])
    p2001(sys.argv[2], s) if sys.argv[1] == "p2001" else p2002(sys.argv[2], s, sys.argv[4] if len(sys.argv) > 4 else None)
    print(json.dumps(s.counts()))
