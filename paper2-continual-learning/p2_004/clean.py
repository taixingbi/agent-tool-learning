"""Exploratory, no model: drop parameters given as null, "" or [] when the tool does not require them, then execute and score again.
clean.py make      writes <stem>_clean.jsonl for Qwen 7B's first attempts and retries; then run observe.sh SET <stem>_clean
clean.py score     -> results/P2_004_clean.json"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scores as X  # noqa: E402

Q, G = "qwen7b-4bit", X.G
STEMS = (f"{Q}_first", f"{Q}_retry", f"{G.BIG}@{Q}_retry")


def clean(call, tools):
    """The call without empty optional parameters. Reads only the call and the tool definitions."""
    if not call or not isinstance(call.get("arguments"), dict):
        return call
    f = next((t.get("function", t) for t in tools if t.get("function", t)["name"] == call.get("name")), None)
    need = set((f or {}).get("parameters", {}).get("required", []))
    return {**call, "arguments": {k: v for k, v in call["arguments"].items() if k in need or v not in (None, "", [])}}


def make():
    for d in ("s2", "s3"):
        it = {i["item_id"]: i for i in G.rd(d, "items_public")}
        for s in STEMS:
            R = G.rd(d, s)
            if R:
                new = [{**r, "call": clean(r["call"], it[r["key"].partition("|")[0]]["tools"])} for r in R]
                (G.DATA / d / f"{s}_clean.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new))
                print(d, s, len(R), "calls,", sum(a["call"] != b["call"] for a, b in zip(R, new)), "changed")


def score():
    o = {}
    grp = {(d, i["item_id"]): i for d in ("s2", "s3") for i in G.rd(d, "items_public")}
    wrong = {(d, r["key"]) for d in ("s2", "s3") for r in G.rd(d, f"{Q}_wrongparams") if r["wrong"]}
    pool = {}
    for d in ("s2", "s3"):
        for s in STEMS:
            a, b = G.by(d, f"{s}_gold"), G.by(d, f"{s}_clean_gold")
            for k in b:
                i, _, arm = k.partition("|")
                n = s.split("_")[-1] if not arm else ("Mistral " if "@" in s else "7B ") + arm.split(".")[0]
                for name in ((f"first {d}", "first all", *(["first, parameter failures"] if (d, i) in wrong else [])) if not arm else (n,)):
                    pool.setdefault(name, []).append(({"group": grp[d, i]["group"], "family": grp[d, i]["family"]}, bool(a[k]["ok"]), bool(b[k]["ok"])))
    for n, P in pool.items():
        o[n] = {"n": len(P), "before": sum(a for _, a, _ in P), "after": sum(b for *_, b in P), "fixed": sum(b and not a for _, a, b in P), "broken": sum(a and not b for _, a, b in P), "gain": X.cluster([(r, b - a) for r, a, b in P], "group")}
        print(n, {k: v for k, v in o[n].items()})
    for who, s, pairs in (("7B", f"{Q}_retry", (("R4", "R1"), ("R6", "R1"), ("R6", "R4"))), ("Mistral", f"{G.BIG}@{Q}_retry", (("R6", "R1"),))):
        ok = {(d, *r["key"].split("|")): bool(r["ok"]) for d in ("s2", "s3") for r in G.rd(d, f"{s}_clean_gold")}
        for a, b in pairs:                                                                  # the registered comparisons with the rule applied to both arms
            P = [({"group": grp[d, i]["group"]}, v - ok[d, i, f"{b}.0"]) for (d, i, x), v in ok.items() if x == f"{a}.0" and (d, i, f"{b}.0") in ok]
            o[f"{who} {a}-{b}, both cleaned"] = X.cluster(P, "group", X.LEVEL if "R1" == b else 95)
            print(who, a, b, o[f"{who} {a}-{b}, both cleaned"])
    X.save("clean", o)


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
