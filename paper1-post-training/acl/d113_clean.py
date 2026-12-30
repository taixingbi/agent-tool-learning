"""Paper 1 D-113 amendment A1: label-cleaned repeats of the registered contrasts.
  .venv/bin/python -I paper1-post-training/acl/d113_clean.py --labels    # merge the blinded AI readings -> results/D113_ai_labels.json (no model output)
  .venv/bin/python -I paper1-post-training/acl/d113_clean.py             # after collection and freeze check -> results/D113_clean_analysis.json"""
import collections
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ("paper1-post-training/acl", "", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data"):
    sys.path.insert(0, str(ROOT / p))
PT, OUTL = ROOT / "data/processed/pt", ROOT / "results/D113_ai_labels.json"


def labels():
    from pt_n9_build import load_registry
    reg, _ = load_registry()
    O = PT / "d113/review"
    mp = json.loads((O / "batch_map.json").read_text())
    rd = {r["n"]: r for b in range(4) for r in map(json.loads, open(O / f"ai_batch_{b}.jsonl"))}
    assert set(map(int, mp)) == set(rd), "missing entries"
    key = lambda i: (reg[i]["name"], reg[i]["description"])  # noqa: E731
    S = {mp[str(n)]["pid"]: {t: {key(mp[str(n)]["tools"][k]) for k in r[t]} for t in ("suitable", "arguable")} for n, r in rd.items()}
    bad, tab = {"strict": [], "conservative": []}, collections.defaultdict(collections.Counter)
    for e in map(json.loads, open(PT / "acl9/holdout.jsonl")):
        s = S.get(e["provenance"]["pid"])
        if not s or e["label"] == "tool":
            continue
        c = {(x["name"], x["description"]) for x in e["candidates"]}
        a, b = bool(c & s["suitable"]), bool(c & s["arguable"])
        kind = "irrelevant" if e["track"] == "irrelevant" else "unavailable"
        tab[f"{kind}|{e['subtype']}|k{e['k']}"].update(n=1, suitable=a, arguable_only=b and not a)
        if a:
            bad["strict"].append(e["id"])
        if a or b:
            bad["conservative"].append(e["id"])
    OUTL.write_text(json.dumps({"decision": "D-113", "status": "blinded AI reading, not human validation", "requests_read": len(S), "table": {k: dict(v) for k, v in sorted(tab.items())}, "drop": bad}, indent=1) + "\n")
    print(json.dumps({k: dict(v) for k, v in sorted(tab.items())}), {k: len(v) for k, v in bad.items()})


def main():
    import acl6_analyze as A6
    import d110_analyze as D10
    import d113_analyze as A
    fr = json.loads((ROOT / "results/D113_freeze.json").read_text())
    assert all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in fr["files"].items())
    D10.B, D10.SEED = A.B, A.SEED
    cal = {e["id"]: e for e in A6.rows(PT / "acl8/cal.jsonl")}
    excl = set(json.loads((ROOT / "results/D113_contamination.json").read_text())["sets"]["acl9"]["excluded_pids"])
    H = {e["id"]: e for e in A6.rows(PT / "acl9/holdout.jsonl") if e["provenance"]["pid"] not in excl}
    drop, res = json.loads(OUTL.read_text())["drop"], {"decision": "D-113", "amendment": "A1"}
    with ThreadPoolExecutor(2) as ex:
        jobs = {}
        for s, ids in drop.items():
            it = {i: e for i, e in H.items() if i not in set(ids)}
            for fam in A.ARMS:
                if (o := A.load(fam, "acl9")):
                    jobs[s, fam] = ex.submit(A.analyze, fam, "acl9", o, it, cal)
        for (s, fam), j in jobs.items():
            res.setdefault(s, {})[fam] = j.result()
    for s in drop:
        res[s]["registered_rule_on_clean_set"] = A.registered({f: r for f, r in res[s].items()})
    (ROOT / "results/D113_clean_analysis.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({s: res[s]["registered_rule_on_clean_set"] for s in drop}, indent=0))


if __name__ == "__main__":
    labels() if "--labels" in sys.argv else main()
