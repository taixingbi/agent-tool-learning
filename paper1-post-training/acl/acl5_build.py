"""Paper 1 ACL Tier 2 / ACL5-A,B (D-108): map public benchmarks to the frozen D-107 router item format (CPU; no model output).

  python3 -I paper1-post-training/acl/acl5_build.py   (MetaTool files: data/raw/metatool, manifest data/manifests/metatool.json)

Writes data/processed/pt/acl5/{bfcl,w2c,mt}.jsonl and their _dev / _test parts (gitignored; third-party text) and results/ACL5_manifest.json
(counts, exclusions, sha256 of every input and output file).

Item format = ACL-1 / D-107 (paper1-tool-routing/routing/conditions.py, cond R_name): request, candidates [{name,
description, tool_id}], gold [tool_id] or ["NO_CALL"], label in {tool, no_call, rfi}, k, split in {dev, test}.
The frozen router sees only tool names and descriptions (descriptions truncated at 400 characters by the frozen prompt).

Registered mapping rules (ACL5 preregistration section 2):
  BFCL v4 @ gorilla 6ea5797 (Apache-2.0), single-turn, categories simple_python, multiple, live_simple, live_multiple
    (label tool; gold = the one function name of the one ground-truth call) and irrelevance, live_irrelevance (label
    no_call). Excluded: parallel / parallel_multiple / live_parallel* (several calls), multi-turn, the reserved
    confirmatory set (simple_java, simple_javascript, live_relevance; D-023, frozen, never scored), items with zero
    functions (the frozen router needs a list), items whose first
    turn has more than one message (system + user) or whose gold name is not among the offered functions.
    Split = the project's frozen D-016 split (dev 300 / holdout 3,175): dev -> dev, holdout -> test.
  When2Call test MCQ (nvidia/When2Call, CC-BY-4.0). correct_answer tool_call -> label tool (gold = target_tool name);
    cannot_answer with >= 1 tool -> label no_call; cannot_answer with 0 tools -> excluded (the frozen router needs a
    list); request_for_info -> label rfi (kept separate; never scored as NO_CALL: the router does not see parameter
    schemas, so it cannot detect a missing argument). Split by source_id (the BFCL v2 live item each When2Call item
    was derived from), seeded 20 % dev.
  MetaTool @ 35e81bb (MIT), dataset/tmp_dataset: Task2-Subtask1 (similar-choice selection, label tool), Task2-Subtask3
    (reliability: the same queries with the correct tool removed, label no_call), Task2-Subtask2 (scenario selection,
    label tool; secondary). Candidates parsed from the official action prompt (name and description in the official
    order; a description stored as a Python list literal is joined, duplicates removed). Excluded: Task1 (awareness
    has no candidate list), Task2-Subtask4 (two tools required). Split by gold tool, seeded 20 % of the 199 tools dev.
"""
from __future__ import annotations

import argparse
import ast
import collections
import hashlib
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
OUT = ROOT / "data/processed/pt/acl5"
MAN = ROOT / "results/ACL5_manifest.json"
SEED = 108001
BFCL_CALL = ("simple_python", "multiple", "live_simple", "live_multiple")
BFCL_NC = ("irrelevance", "live_irrelevance")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tid(name, desc):
    return "x_" + hashlib.sha1(f"{name}\x00{desc}".encode()).hexdigest()[:10]


def cand(name, desc):
    return {"name": name, "description": desc, "tool_id": tid(name, desc)}


def item(bench, iid, split, track, label, request, cands, gold_name, prov):
    ids = [c["tool_id"] for c in cands]
    assert len(set(ids)) == len(ids), iid
    if label in ("tool", "rfi"):
        g = [c["tool_id"] for c in cands if c["name"] == gold_name]
        assert len(g) == 1, (iid, gold_name)
    else:
        g = ["NO_CALL"]
    return {"id": f"acl5.{bench}.{iid}", "split": split, "track": track, "label": label, "k": len(cands), "request": request,
            "candidates": cands, "gold": g, "gold_name": gold_name if label != "no_call" else None,
            "provenance": {"benchmark": bench, "source_id": iid, **prov}}


def dedup_cands(fs):
    """distinct (name, description) in the official order; identical duplicates collapse"""
    out, seen = [], set()
    for n, d in fs:
        if (n, d) not in seen:
            seen.add((n, d))
            out.append(cand(n, d))
    return out


def bfcl(excl):
    sp = json.load(open(ROOT / "data/splits/bfcl_v4_p1_splits.json"))
    dev, hold = set(sp["splits"]["dev"]), set(sp["splits"]["holdout"])
    out = []
    for c in BFCL_CALL + BFCL_NC:
        qs = [json.loads(l) for l in open(RAW / f"bfcl_v4/BFCL_v4_{c}.json")]
        gold = {}
        if c in BFCL_CALL:
            gold = {g["id"]: g["ground_truth"] for g in map(json.loads, open(RAW / f"bfcl_v4/possible_answer/BFCL_v4_{c}.json"))}
        for q in qs:
            sid = f"bfcl_v4-{q['id']}"
            split = "dev" if sid in dev else "test" if sid in hold else None
            if split is None:
                excl[f"bfcl.{c}.not_in_d016_split"] += 1
                continue
            turn = q["question"][0]
            if len(q["question"]) != 1 or len(turn) != 1 or turn[0]["role"] != "user":
                excl[f"bfcl.{c}.not_single_user_message"] += 1
                continue
            cands = dedup_cands([(f["name"], f.get("description") or "") for f in q["function"]])
            if not cands:
                excl[f"bfcl.{c}.zero_functions"] += 1
                continue
            if c in BFCL_CALL:
                gt = gold[q["id"]]
                if len(gt) != 1:
                    excl[f"bfcl.{c}.not_one_call"] += 1
                    continue
                gname = next(iter(gt[0]))
                if sum(x["name"] == gname for x in cands) != 1:
                    excl[f"bfcl.{c}.gold_not_offered_once"] += 1
                    continue
                out.append(item("bfcl", q["id"], split, f"bfcl_{c}", "tool", turn[0]["content"], cands, gname, {"category": c, "d016_split": split}))
            else:
                out.append(item("bfcl", q["id"], split, f"bfcl_{c}", "no_call", turn[0]["content"], cands, None, {"category": c, "d016_split": split}))
    return out


def w2c(excl):
    rows = [json.loads(l) for l in open(RAW / "when2call/test/when2call_test_mcq.jsonl")]
    srcs = sorted({r["source_id"] for r in rows})
    rng = random.Random(SEED)
    dev = set(rng.sample(srcs, round(0.2 * len(srcs))))
    out = []
    for r in rows:
        tools = [json.loads(t) for t in r["tools"]]
        ca = r["correct_answer"]
        if not tools:
            excl[f"w2c.{ca}.zero_tools"] += 1
            continue
        cands = dedup_cands([(t["name"], t.get("description") or "") for t in tools])
        split = "dev" if r["source_id"] in dev else "test"
        prov = {"category": ca, "w2c_source": r["source"], "bfcl_v2_source_id": r["source_id"], "uuid": r["uuid"]}
        if ca == "tool_call":
            g = json.loads(r["target_tool"])["name"]
            out.append(item("w2c", r["uuid"], split, "w2c_tool_call", "tool", r["question"], cands, g, prov))
        elif ca == "cannot_answer":
            out.append(item("w2c", r["uuid"], split, "w2c_cannot_answer", "no_call", r["question"], cands, None, prov))
        elif ca == "request_for_info":
            g = json.loads(r["target_tool"])["name"] if r.get("target_tool") else None
            if g is None or sum(x["name"] == g for x in cands) != 1:
                excl["w2c.request_for_info.target_not_offered"] += 1
                continue
            out.append(item("w2c", r["uuid"], split, "w2c_request_for_info", "rfi", r["question"], cands, g, prov))
        else:
            excl[f"w2c.{ca}.other_category"] += 1
    return out


PAT = re.compile(r"^\d+\. tool name: (.*?), tool description: (.*)$", re.M)


def mt_desc(d):
    d = d.strip()
    if d.startswith("[") and d.endswith("]"):
        try:
            v = ast.literal_eval(d)
            if isinstance(v, list) and all(isinstance(x, str) for x in v):
                return " ".join(dict.fromkeys(x.strip() for x in v))
        except (ValueError, SyntaxError):
            pass
    return d


def mt(excl, mdir):
    base = Path(mdir) / "dataset/tmp_dataset"
    s1 = json.load(open(base / "Task2-Subtask1.json"))
    tools = sorted({x["tool"] for x in s1})
    rng = random.Random(SEED + 1)
    dev_tools = set(rng.sample(tools, round(0.2 * len(tools))))
    out = []
    for fn, track, label in (("Task2-Subtask1", "mt_similar", "tool"), ("Task2-Subtask3", "mt_reliability", "no_call"),
                             ("Task2-Subtask2", "mt_scenario", "tool")):
        for k, x in enumerate(json.load(open(base / f"{fn}.json"))):
            blk = x["action_prompt"].split("[List of Tools with Names and Descriptions Start]")[1].split("[List of Tools with Names and Descriptions End]")[0]
            cands = dedup_cands([(n.strip(), mt_desc(d)) for n, d in PAT.findall(blk)])
            names = [c["name"] for c in cands]
            if label == "tool" and names.count(x["tool"]) != 1:
                excl[f"mt.{track}.gold_not_offered_once"] += 1
                continue
            if label == "no_call" and x["tool"] in names:
                excl[f"mt.{track}.gold_present"] += 1
                continue
            split = "dev" if x["tool"] in dev_tools else "test"
            prov = {"category": track, "mt_index": x.get("index"), "mt_gold_tool": x["tool"], "scenario": x.get("scenario"), "row": k}
            out.append(item("mt", f"{track}.{k}", split, track, label, x["query"].strip(), cands,
                            x["tool"] if label == "tool" else None, prov))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metatool-dir", default=str(RAW / "metatool"))
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    excl = collections.Counter()
    sets = {"bfcl": bfcl(excl), "w2c": w2c(excl), "mt": mt(excl, a.metatool_dir)}
    mdir = Path(a.metatool_dir)
    inputs = {str(p.relative_to(ROOT)): sha(p) for p in sorted((RAW / "bfcl_v4").rglob("*.json"))}
    inputs.update({str(p.relative_to(ROOT)): sha(p) for p in sorted((RAW / "when2call/test").glob("*.jsonl"))})
    inputs["data/splits/bfcl_v4_p1_splits.json"] = sha(ROOT / "data/splits/bfcl_v4_p1_splits.json")
    inputs.update({f"data/raw/metatool/dataset/tmp_dataset/{f}.json": sha(mdir / f"dataset/tmp_dataset/{f}.json")
                   for f in ("Task1", "Task2-Subtask1", "Task2-Subtask2", "Task2-Subtask3", "Task2-Subtask4")})
    man = {"decision": "D-108", "seed": SEED, "inputs": inputs, "exclusions": dict(sorted(excl.items())), "files": {}}
    for b, items in sets.items():
        p = OUT / f"{b}.jsonl"
        with open(p, "w") as f:
            for e in items:
                f.write(json.dumps(e, sort_keys=True) + "\n")
        for sp_ in ("dev", "test"):
            q = OUT / f"{b}_{sp_}.jsonl"
            with open(q, "w") as f:
                for e in items:
                    if e["split"] == sp_:
                        f.write(json.dumps(e, sort_keys=True) + "\n")
            man["files"][q.name] = {"rows": sum(e["split"] == sp_ for e in items), "sha256": sha(q)}
        c = collections.Counter((e["split"], e["track"], e["label"]) for e in items)
        man["files"][p.name] = {"rows": len(items), "sha256": sha(p),
                                "by_split_track_label": {"|".join(k): v for k, v in sorted(c.items())},
                                "k_distribution": dict(sorted(collections.Counter(e["k"] for e in items).items())),
                                "nocall_prevalence": {s: round(sum(e["label"] == "no_call" for e in items if e["split"] == s and e["label"] != "rfi") /
                                                               max(1, sum(1 for e in items if e["split"] == s and e["label"] != "rfi")), 4)
                                                      for s in ("dev", "test")}}
    MAN.write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps({k: v for k, v in man.items() if k != "inputs"}, indent=1))


if __name__ == "__main__":
    main()
