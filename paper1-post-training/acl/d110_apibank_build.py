"""Paper 1 D-110 Phase A: routing items from API-Bank level-1 (Li et al., EMNLP 2023; MIT licence), an independent benchmark.

  .venv/bin/python -I paper1-post-training/acl/d110_apibank_build.py

Source files (gitignored, data/raw/d110/apibank/): test-data/level-1-api.json (399 API-call points, 212 dialogs, 49 APIs)
and training-data/lv1-api-train.json (3,178 points over 1,535 generated APIs; a disjoint split used ONLY for calibration).

Routing adaptation (NOT the official API-Bank metric, which scores the full API request with arguments):
  request    = the dialogue context up to the API-call point (the dataset's own input, trailer removed)
  gold       = the API name of the dataset's expected API request
  candidates = tool name + description from the dataset's API definitions (unchanged)
Items per API-call point (test):
  native     the item's own listed APIs (K = 1-4; CALL)                                   -- closest to the official setting
  k5 / k10   CALL: gold + random distractors from the split's API pool
             NO_CALL: gold removed; the same distractor rules (gold-removed construction, as in MetaTool's reliability task)
Distractor rules (the D-107 rules without embeddings): not the gold, name-token Jaccard < 0.34 and description-token
Jaccard < 0.25 against the gold; GetUserToken is never a distractor (an authentication step can legitimately precede
any call, so offering it would make labels ambiguous).
Clusters: one dialog = one cluster (pid = source file name).
"""
import collections
import hashlib
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-tool-routing"))
from routing.core import tokens  # noqa: E402

RAW = ROOT / "data/raw/d110/apibank"
OUT = ROOT / "data/processed/pt/d110"
SEED = 110101
N_CAL_DIALOGS = 200
EXCL = {"GetUserToken"}


def jac(a, b):
    a, b = set(a), set(b)
    return len(a & b) / max(1, len(a | b))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def parse_test():
    d = json.loads((RAW / "level-1-api.json").read_text())
    pool, rows = {}, []
    for idx, e in enumerate(d):                       # A3: uid = position in the file (the dataset's own 'id' restarts per dialogue)
        own = []
        for line in e["instruction"].split("API descriptions:\n", 1)[1].splitlines():
            line = line.strip()
            if line.startswith("{"):
                a = json.loads(line)
                pool.setdefault(a["name"], a["description"])
                own.append(a["name"])
        m = re.match(r"API-Request: \[(\w+)\(", e["expected_output"])
        req = re.sub(r"\n?Generate API Request:\s*$", "", e["input"].strip()).strip()
        rows.append({"pid": "apibank:" + e["file"], "uid": f"t{idx:03d}", "dataset_id": e["id"], "request": req, "gold": m.group(1), "own": own})
    return pool, rows


def parse_train():
    d = json.loads((RAW / "lv1-api-train.json").read_text())
    pool, rows = {}, []
    for k, e in enumerate(d):
        lines = e["input"].split("\n")
        dlg_start = next((i for i, l in enumerate(lines) if l.startswith("User:")), None)
        if dlg_start is None:
            continue
        for l in lines[:dlg_start]:
            l = l.strip()
            if l.startswith("{"):
                try:
                    a = json.loads(l)
                except json.JSONDecodeError:
                    continue
                pool.setdefault(a["apiCode"], a.get("description", ""))
        m = re.match(r"API-Request: \[(\w+)\(", e["output"])
        if not m or m.group(1) not in pool:
            continue
        req = re.sub(r"\n?Generate API Request:\s*$", "", "\n".join(lines[dlg_start:]).strip()).strip()
        rows.append({"pid": f"apibanktrain:{k}", "uid": f"c{k}", "request": req, "gold": m.group(1), "own": []})
    return pool, rows


def build_items(pool, rows, split, natives, rng_tag):
    names = sorted(pool)
    NT = {n: tokens(n) for n in names}
    DT = {n: tokens(pool[n]) for n in names}

    def ok(n, g):
        return n != g and n not in EXCL and jac(NT[n], NT[g]) < 0.34 and jac(DT[n], DT[g]) < 0.25
    items, stats = [], collections.Counter()

    def item(r, kind, label, cands):
        rng = random.Random(f"{SEED}:{rng_tag}:{r['uid']}:{kind}:{label}:fin")
        ids, out = set(), []
        for n in cands:
            while True:
                tid = "t_" + "".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(5))
                if tid not in ids:
                    ids.add(tid)
                    break
            out.append({"tool_id": tid, "name": n, "description": pool[n]})
        rng.shuffle(out)
        gold = [c["tool_id"] for c in out if c["name"] == r["gold"]] if label == "tool" else ["NO_CALL"]
        return {"id": f"d110.apibank.{split}.{kind}.{label}.{r['uid']}", "request": r["request"], "split": split, "track": "apibank",
                "subtype": kind, "label": label, "candidates": out, "gold": gold, "gold_name": r["gold"] if label == "tool" else None,
                "k": len(out), "provenance": {"pid": r["pid"], "source": f"api_bank_{'test' if split == 'test' else 'train'}",
                                              "removed_gold": r["gold"] if label == "no_call" else None, "uid": r["uid"],
                                              "dataset_id": r.get("dataset_id")}}
    for r in rows:
        g = r["gold"]
        elig = [n for n in names if ok(n, g)]
        if natives and r["own"]:
            items.append(item(r, "native", "tool", r["own"]))
        for K in (5, 10):
            rng = random.Random(f"{SEED}:{rng_tag}:{r['uid']}:{K}")
            if len(elig) < K:
                stats[f"skip_k{K}"] += 1
                continue
            d = rng.sample(elig, K)
            items.append(item(r, f"k{K}", "tool", [g] + d[:K - 1]))
            items.append(item(r, f"k{K}", "no_call", d))
    return items, stats


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tpool, trows = parse_test()
    cpool, crows = parse_train()
    test_names = set(tpool)
    crows = [r for r in crows if r["gold"] not in test_names]          # calibration golds disjoint from test APIs
    by = collections.defaultdict(list)
    for r in crows:
        by[r["pid"]].append(r)
    pick = sorted(by)
    random.Random(f"{SEED}:cal").shuffle(pick)
    crows = [r for p in pick[:N_CAL_DIALOGS] for r in by[p]]
    cpool = {n: d for n, d in cpool.items() if n not in test_names}
    titems, ts = build_items(tpool, trows, "test", True, "test")
    citems, cs = build_items(cpool, crows, "dev", False, "cal")
    man = {"decision": "D-110", "builder": "paper1-post-training/acl/d110_apibank_build.py", "builder_sha256": sha(__file__),
           "source": "API-Bank (liminghao1630/API-Bank on the Hugging Face Hub; MIT licence)",
           "raw_sha256": {f: sha(RAW / f) for f in ("level-1-api.json", "lv1-api-train.json")},
           "test": {"api_call_points": len(trows), "dialogs": len({r["pid"] for r in trows}), "apis": len(tpool),
                    "gold_counts": dict(collections.Counter(r["gold"] for r in trows).most_common())},
           "cal": {"api_call_points": len(crows), "dialogs": len({r["pid"] for r in crows}), "apis_in_pool": len(cpool)}, "files": {}}
    for name, items, st in (("apibank_test", titems, ts), ("apibank_cal", citems, cs)):
        p = OUT / f"{name}.jsonl"
        with open(p, "w") as f:
            for e in items:
                f.write(json.dumps(e) + "\n")
        man["files"][name] = {"path": str(p.relative_to(ROOT)), "sha256": sha(p), "items": len(items),
                              "by_kind_label": dict(collections.Counter(f"{e['subtype']}:{e['label']}" for e in items)), "stats": dict(st)}
    (ROOT / "data/manifests/derived/pt_d110_apibank.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps({k: man[k] for k in ("test", "cal")}, indent=1)[:1500])
    print(json.dumps(man["files"], indent=1))


if __name__ == "__main__":
    main()
