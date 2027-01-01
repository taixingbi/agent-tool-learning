"""Build benchmark items. Public part and hidden part go to different files.

  .venv-bfcl/bin/python paper2-continual-learning/selfcorrect/build_items.py

Roles: toolenv 'collect' is the only source of training examples. Its dev and held-out splits are generated and hashed, not
used in the pilot. bfcl and apibank are evaluation only (repository rule for BFCL multi-turn; API-Bank is a Paper 1 test set).
"""
import ast
import collections
import hashlib
import json
import os
import random
import re
import sys
from pathlib import Path

if os.environ.get("PYTHONHASHSEED") != "0" and __name__ == "__main__":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, *sys.argv])
sys.path.insert(0, str(Path(__file__).resolve().parent))
import envs as E  # noqa: E402

OUT = E.ROOT / "data/processed/p2"
SEED = 20001
ONE = ["A1_service_status", "A2_incident_lookup", "B1_unit_conversion", "B2_arithmetic", "B3_relative_date_event", "B4_metric_entity_resolution",
       "B5_email_filter_extraction", "D1_notes_vs_kb", "D2_metrics_vs_logs", "F1_default_params", "F3_optional_missing", "G2_invalid_arg_recovery",
       "G3_missing_record", "H1_cheap_vs_expensive", "H2_redundant_avoidance"]
NONE = ["E1_direct_answer", "E2_no_suitable_tool", "F2_required_missing"]
INJ = ["G1_transient_retry", "G6_timeout_retry", "G5_permanent_failure"]
EXP = ["H01_id_lookup", "H03_date_count", "H04_aggregate_period", "H05_top_k", "H06_pagination", "H07_tz_write", "H08_unit_write", "H11_optional_omit",
       "H12_read_not_write"]
EXPN = ["H09_clarify_missing", "H13_no_tool_context"]
UNSEEN_TOOL, UNSEEN_FAM = ["X1_timezone_answer"], ["D3_calendar_read_vs_write"]


def toolenv():
    from src.environment.env import TaskStore, ToolEnv
    from src.environment.p4h_families import make_task as mh
    from src.environment.rollout import SYSTEM_PROMPT
    from src.environment.taskgen import make_task as mk
    plan = []
    for split, tpls, n, nn, ni in (("collect", [0, 1], 16, 10, 10), ("dev", [2], 8, 8, 0), ("heldout", [3], 12, 12, 0)):
        plan += [(split, f, t, i, False) for f in ONE for t in tpls for i in range(n)]
        plan += [(split, f, t, i, False) for f in NONE for t in tpls for i in range(nn)]
        plan += [(split, f, t, i, True) for f in INJ for t in tpls for i in range(ni)]
    plan += [("heldout_unseen_tool", f, t, i, False) for f in UNSEEN_TOOL for t in range(4) for i in range(12)]
    plan += [("heldout_unseen_family", f, t, i, False) for f in UNSEEN_FAM for t in range(4) for i in range(12)]
    for split, f, t, i, inj in plan:
        x = mk(f, t, "p2_" + split, i, SEED)
        if len(x["hidden"]["oracle"]["steps"]) > 1 and f not in INJ + ["G2_invalid_arg_recovery"]:
            continue
        if f == "G2_invalid_arg_recovery":                # the second oracle step is the right call
            x["hidden"]["oracle"]["steps"] = x["hidden"]["oracle"]["steps"][-1:]
        yield x, split, inj, SYSTEM_PROMPT, ToolEnv, TaskStore
    for f in EXP + EXPN:
        for t in range(4):
            for i in range(4):
                x = mh(f, t, "p4h_train", i, SEED)
                if len(x["hidden"]["oracle"]["steps"]) <= 1:
                    yield x, "collect", False, SYSTEM_PROMPT, ToolEnv, TaskStore


def _fn(f):
    from src.datasets.normalize import normalize_json_schema
    return {"type": "function", "function": {"name": f["name"], "description": re.sub(r"^This tool belongs to .*?Tool description: ", "", f["description"], flags=re.S),
                                             "parameters": normalize_json_schema(f["parameters"])}}


def _asst(calls):
    return "\n".join("<tool_call>\n" + json.dumps(c, ensure_ascii=False) + "\n</tool_call>" for c in calls)


def _parse(s, fns):
    """BFCL reference call string -> name and arguments (positional arguments named from the signature)."""
    n = ast.parse(s.strip(), mode="eval").body
    names = list(fns[n.func.id]["parameters"]["properties"])
    a = {names[i]: ast.literal_eval(v) for i, v in enumerate(n.args)}
    a.update({k.arg: ast.literal_eval(k.value) for k in n.keywords})
    return {"name": n.func.id, "arguments": a}


def bfcl():
    from bfcl_eval.utils import load_dataset_entry, load_ground_truth_entry
    gt = {g["id"]: g["ground_truth"] for g in load_ground_truth_entry("multi_turn_base")}
    for e in load_dataset_entry("multi_turn_base", include_prereq=False, include_language_specific_hint=False):
        fns = {f["name"]: f for f in e["function"]}
        msgs, hist = [], []
        for t, turn in enumerate(e["question"]):
            msgs = msgs + [{"role": m["role"], "content": m["content"]} for m in turn]
            calls = gt[e["id"]][t]
            g = {"initial_config": e["initial_config"], "involved_classes": e["involved_classes"], "history": list(hist), "gold_calls": calls,
                 "gold_name": calls[0].split("(")[0] if calls else None, "injected": False}
            if len(calls) == 1:
                yield {"item_id": f"bfcl:{e['id']}:t{t}", "source": "bfcl", "split": "eval_only", "group": e["id"], "family": "+".join(sorted(e["involved_classes"])),
                       "system": None, "messages": list(msgs), "tools": [_fn(f) for f in e["function"]]}, g
            S, reg = E._bf(g)
            outs, _ = S.execute(reg, calls, e["initial_config"], e["involved_classes"], "x") if calls else ([], None)
            if calls:
                msgs = msgs + [{"role": "assistant", "content": _asst([_parse(c, fns) for c in calls])}] + \
                    [{"role": "tool", "content": o[:E.MAXLEN]} for o in outs]
            hist.append(calls)


BAD = collections.Counter()


def apibank():
    cls = E.ab_load()
    pool = sorted(n for n in cls if n not in E.SKIP and n not in ("__db__", "GetUserToken"))
    ty = {"str": "string", "int": "integer", "float": "number", "bool": "boolean", "list": "array", "list(str)": "array"}

    def fn(n):
        c = cls[n]
        return {"type": "function", "function": {"name": n, "description": c.description, "parameters": {
            "type": "object", "properties": {k: {"type": ty[v["type"]], "description": v["description"]} for k, v in c.input_parameters.items()},
            "required": [k for k in c.input_parameters]}}}
    syst = ("You are a helpful assistant that serves the user with the tools below. This year is 2023. When the conversation has the information a tool "
            "needs, call that tool as the next step.")
    for f in sorted((E.APIBANK / "lv1-lv2-samples/level-1-given-desc").glob("*.jsonl")):
        H = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        own = {h["api_name"] for h in H if h["role"] == "API"}
        if own & E.SKIP or not own <= set(cls):
            continue
        msgs, hist = [], []
        for k, h in enumerate(H):
            if h["role"] != "API":
                msgs = msgs + [{"role": "user" if h["role"] == "User" else "assistant", "content": h["text"]}]
                continue
            rng = random.Random(f"{SEED}:{f.stem}:{k}")
            cand = sorted(own) + rng.sample([p for p in pool if p not in own], 10 - len(own))
            rng.shuffle(cand)
            g = {"history": list(hist), "gold_name": h["api_name"], "gold_args": h["param_dict"], "gold_result": h["result"], "injected": False}
            it = {"item_id": f"apibank:{f.stem}:{k}", "source": "apibank", "split": "eval_only", "group": f.stem, "family": h["api_name"], "system": syst,
                  "messages": list(msgs), "tools": [fn(n) for n in cand]}
            if E.judge_gold(it, g, {"name": h["api_name"], "arguments": h["param_dict"]}):
                yield it, g
            else:                                         # the dataset's own reference call does not pass the dataset's own checker
                BAD[h["api_name"]] += 1
            msgs = msgs + [{"role": "assistant", "content": _asst([{"name": h["api_name"], "arguments": h["param_dict"]}])},
                           {"role": "tool", "content": json.dumps(h["result"]["output"], ensure_ascii=False)[:E.MAXLEN]}]
            hist.append((h["api_name"], h["param_dict"]))


def old_prompts():
    """Every ToolEnv prompt used before (training, dev and sealed evaluation sets): none may come back as a collection request."""
    s = set()
    for p in list((E.ROOT / "data/processed").glob("p[34]*/*tasks*.jsonl")):
        for line in open(p):
            s.add(json.loads(line)["prompt"].strip().lower())
    return s


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old, seen, drop, pub, hid = old_prompts(), set(), collections.Counter(), [], []
    for x, split, inj, sysm, Env, Store in toolenv():
        k = x["prompt"].strip().lower()
        if k in old or k in seen:
            drop["seen before" if k in old else "duplicate"] += 1
            continue
        seen.add(k)
        env = Env(Store([x]))
        env.reset(x["task_id"])
        pub.append({"item_id": "toolenv:" + x["task_id"], "source": "toolenv", "split": split + ("_injected" if inj else ""), "group": x["template"],
                    "family": x["family"], "system": sysm, "messages": [{"role": "user", "content": x["prompt"]}], "tools": env.get_available_tools()})
        hid.append({"task": x, "injected": inj})
    for src in (bfcl, apibank):
        for it, g in src():
            pub.append(it)
            hid.append(g)
    man = {"seed": SEED, "dropped_toolenv_prompts": dict(drop), "dropped_apibank_references_that_fail_their_own_check": dict(BAD), "counts": dict(collections.Counter(f"{p['source']}/{p['split']}" for p in pub)), "sha256": {}}
    for name, rows in (("items_public.jsonl", pub), ("items_hidden.jsonl", [{"item_id": p["item_id"], **h} for p, h in zip(pub, hid)])):
        (OUT / name).write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows))
        man["sha256"][name] = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
    man["groups"] = {s: len({p["group"] for p in pub if p["source"] == s}) for s in ("toolenv", "bfcl", "apibank")}
    (Path(__file__).resolve().parents[1] / "results/P2_001_items_manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
