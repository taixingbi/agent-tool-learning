"""Requests for P2-005 (.venv-bfcl) -> data/processed/p2_005/{c,dev,ev}/      build.py collect | dev | eval

c    collection: every in-house request of P2-001 to P2-004 that Qwen 7B has answered, without the held-out families and without the `orders` tools. Chronological order.
dev  a part of P2-004's S4 (never answered by any model): known families and templates only. Used to choose the memory format; never in the final results.
ev   final evaluation: new requests, seed 70001. Settings: seen template, unseen template, unseen family, unseen tools, control families."""
import collections
import json
import os
import re
import sys
from pathlib import Path

if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, *sys.argv])
P2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P2 / "p2_002"))
import build as B  # noqa: E402

DATA = P2.parent / "data/processed"
OUT, Q, M = DATA / "p2_005", "qwen7b-4bit", "mistral24b-4bit"
EX, OR, SEED = "p4h_train", "p4h_dev", 70001
HELD = ("B4_metric_entity_resolution", "H08_unit_write", "X1_timezone_answer", "D3_calendar_read_vs_write")          # never in the bank
CONTROL = ("A1_service_status", "A2_incident_lookup", "B2_arithmetic", "D2_metrics_vs_logs", "F2_required_missing", "F3_optional_missing", "G3_missing_record", "H01_id_lookup", "H07_tz_write")          # at most 3 failures each before P2-005
SOURCES = (("p2", ("collect",)), ("p2_002", ("fresh",)), ("p2_004/s2", ("fresh",)), ("p2_004/s3", ("fresh",)))          # in the order Qwen 7B saw them
PLAN = [("B3_relative_date_event", (0, 1), 10), ("B5_email_filter_extraction", (0, 1), 10), ("H2_redundant_avoidance", (1,), 8), ("E2_no_suitable_tool", (0, 1), 4), ("G2_invalid_arg_recovery", (0,), 5), ("H1_cheap_vs_expensive", (0, 1), 5),
        ("H03_date_count", (0, 1, 2, 3), 8, EX), ("H04_aggregate_period", (0, 1, 2, 3), 6, EX), *[(f, (0, 1, 2, 3), 5, EX) for f in ("H09_clarify_missing", "H12_read_not_write", "H13_no_tool_context")],
        ("B3_relative_date_event", (3,), 14), ("B5_email_filter_extraction", (3,), 14), ("E2_no_suitable_tool", (3,), 6), ("G2_invalid_arg_recovery", (3,), 6), ("H1_cheap_vs_expensive", (3,), 6), ("H2_redundant_avoidance", (3,), 8),
        ("X1_timezone_answer", (0, 1, 2, 3), 5), ("D3_calendar_read_vs_write", (0, 2, 3), 6), ("B4_metric_entity_resolution", (0, 1, 2, 3), 5), ("H08_unit_write", (0, 1, 2, 3), 5, EX),
        ("H03_date_count", (0, 1), 10, OR), ("H04_aggregate_period", (0, 1), 8, OR), *[(f, (0, 1), 6, OR) for f in ("H08_unit_write", "H09_clarify_missing", "H12_read_not_write", "H13_no_tool_context")],
        ("A2_incident_lookup", (0, 1, 3), 3), ("B2_arithmetic", (0, 2, 3), 4), ("D2_metrics_vs_logs", (0,), 6), ("F2_required_missing", (0,), 6), ("F3_optional_missing", (0, 1, 3), 4), ("G3_missing_record", (0, 1, 3), 3),
        ("H01_id_lookup", (0, 1, 2, 3), 2, EX), ("H07_tz_write", (0, 1, 2, 3), 3, EX)]
rd = lambda p: [json.loads(x) for x in open(p)] if Path(p).exists() else []  # noqa: E731
wr = lambda p, R: Path(p).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in R))  # noqa: E731
words = lambda s: set(re.findall(r"[a-z0-9@.:-]+", s.lower()))  # noqa: E731


def setting(family, group, split):
    """Which question a request answers. Decided by its origin only."""
    if split == "orders":
        return "unseen tools"
    if family in HELD:
        return "unseen family"
    if family in CONTROL:
        return "control"
    return "unseen template" if group.endswith(".t3") and group.count(".") == 1 else "seen template"


def ref(h):
    """Reference step as (tool, arguments), or None. For overlap checks only."""
    s = h["task"]["hidden"]["oracle"]["steps"] if "task" in h else []
    return (s[-1]["tool"], json.dumps(s[-1]["arguments"], sort_keys=True)) if s and s[-1]["arguments"] else None


def collect():
    out = collections.defaultdict(list)
    for d, splits in SOURCES:
        D = DATA / d
        pub, hid = ({i["item_id"]: i for i in rd(D / f"items_{x}.jsonl")} for x in ("public", "hidden"))
        big = {r["key"]: r for r in rd(D / f"{M}_first_obs.jsonl")}
        gold = {r["key"]: r for r in rd(D / f"{Q}_first_gold.jsonl")}
        keep = {k for k, i in pub.items() if i["source"] == "toolenv" and i["split"] in splits and i["family"] not in HELD}
        n = 0
        for r in rd(D / f"{Q}_first_obs.jsonl"):                      # file order = the order the agent answered them
            k = r["key"]
            if k not in keep:
                continue
            n += 1
            new = f"{d}/{k}"
            out["items_public"].append({**pub[k], "item_id": new, "list_id": d + "/" + str(pub[k].get("list_id", "all"))})
            out["items_hidden"].append({**hid[k], "item_id": new})
            out[f"{Q}_first_obs"].append({**r, "key": new})
            out[f"{Q}_first"].append({x: v for x, v in {**r, "key": new}.items() if x != "obs"})
            out[f"{Q}_first_gold"].append({**gold[k], "key": new})
            if k in big:
                out[f"{M}_first_obs"].append({**big[k], "key": new})
        retries = DATA / ("p2_003/old" if d == "p2_002" else d)        # P2-003 repaired P2-002's requests
        for r in rd(retries / f"{Q}_retry.jsonl"):
            k, arm = r["key"].split("|")
            if k in keep and arm in ("R1.0", "R4.0") and not gold[k]["ok"]:          # never R6 or R7: they read the hidden label
                out[f"{Q}_retry"].append({**r, "key": f"{d}/{k}|{arm}"})
        print(d, n, "requests")
    for n, R in out.items():
        wr(OUT / "c" / f"{n}.jsonl", R)
    print({n: len(R) for n, R in out.items()})


def dev():
    D = DATA / "p2_004/s4"
    pub = [i for i in rd(D / "items_public.jsonl") if setting(i["family"], i["group"], i["split"]) in ("seen template", "control")]
    ids = {i["item_id"] for i in pub}
    wr(OUT / "dev/items_public.jsonl", pub)
    wr(OUT / "dev/items_hidden.jsonl", [h for h in rd(D / "items_hidden.jsonl") if h["item_id"] in ids])
    print("dev", len(pub), collections.Counter(i["family"] for i in pub))


SEEN = ("p2_005/c", "p2_005/dev")          # texts that must not come back, with every Paper 1 and ToolEnv set. Other earlier Paper 2 texts may: weights are frozen and those sets never enter the bank


def tasks():
    from src.environment.p4h_families import make_task as mh
    from src.environment.taskgen import make_task as mk
    old = B.B.old_prompts() | {i["messages"][-1]["content"].strip().lower() for d in SEEN for i in rd(DATA / d / "items_public.jsonl") if i["source"] == "toolenv"}
    refs = {x for h in rd(OUT / "c/items_hidden.jsonl") if (x := ref(h))}          # only the collection set can enter the bank
    bags = [words(i["messages"][-1]["content"]) for i in rd(OUT / "c/items_public.jsonl")]
    for f, tp, n, *dom in PLAN:
        for t in tp:
            got, mine = 0, set()
            for i in range(80):
                x = mh(f, t, dom[0], i, SEED) if dom else mk(f, t, "p2_005", i, SEED)
                s, k = x["hidden"]["oracle"]["steps"], x["prompt"].strip().lower()
                if f == "G2_invalid_arg_recovery":
                    x["hidden"]["oracle"]["steps"] = s[-1:]
                elif len(s) > 1:
                    continue
                w, r = words(k), ref({"task": x})
                if k in old or r and (r in refs or r in mine) or any(len(w & b) / len(w | b) >= .9 for b in bags):          # same text, same reference call, or nearly the same words
                    DROP[f] += 1
                    continue
                old.add(k)
                mine.add(r)
                yield x, "orders" if dom == [OR] else "fresh"
                got += 1
                if got == n:
                    break


DROP = collections.Counter()
if __name__ == "__main__":
    if sys.argv[1] != "eval":
        {"collect": collect, "dev": dev}[sys.argv[1]]()
    else:
        B.OUT, B.SEED, B.TAG, B.MANIFEST, B.N_LISTS, B.MIN_IN = OUT / "ev", SEED, "p2_005", "P2_005_items_eval.json", 12, 4
        B.EARLIER, B.tasks = tuple(DATA / d / "items_public.jsonl" for d in SEEN), tasks
        B.main()
        P = rd(OUT / "ev/items_public.jsonl")
        print("dropped for overlap", dict(DROP))
        print(len(P), collections.Counter(setting(i["family"], i["group"], i["split"]) for i in P), {s: len({i["group"] for i in P if setting(i["family"], i["group"], i["split"]) == s}) for s in ("seen template", "unseen template", "unseen family", "unseen tools", "control")})
        print(collections.Counter(i["family"] for i in P))
