"""Executable benchmarks behind one interface (runs in .venv-bfcl: needs bfcl_eval and jsonschema).

Three sources, each reused from Paper 1 or from an official repository:
  toolenv   src/environment (this repository's deterministic environment), fresh tasks   -> data collection
  bfcl      BFCL v4 multi-turn simulators, turns that need exactly one call              -> evaluation only
  apibank   API-Bank level-1 executable APIs                                             -> evaluation only

Two functions, kept apart on purpose:
  execute(item, gold, call, prior)  what an agent can observe at run time: a result or an error. `gold` is used only
                                    to rebuild the world (seed, earlier turns); nothing derived from the label returns.
  judge_gold(item, gold, call)      the hidden label. Called only by score.py, never by the agent or a verifier.
Every attempt starts from the same restored state; `state_changed` records whether a rollback would have been needed.
"""
from __future__ import annotations

import ast
import copy
import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts/bfcl_mt"))
APIBANK = ROOT / "data/raw/p2_apibank"
MAXLEN = 1500


def obs(status, result=None, error=None, changed=False):
    return {"status": status, "result": result, "error": error, "state_changed": bool(changed)}


# ------------------------------------------------------------------ toolenv
def _env(gold, prior=()):
    from src.environment.env import TaskStore, ToolEnv
    t = gold["task"]
    env = ToolEnv(TaskStore([t]))
    env.reset(t["task_id"])
    for c in prior:
        env.execute_tool(c["name"], c["arguments"])
    return env


def te_execute(item, gold, call, prior=()):
    env = _env(gold, prior)
    r = env.execute_tool(call["name"], call["arguments"])
    s = env.get_execution_trace()[-1]
    if s["status"] == "ok":
        return obs("ok", r, None, s["state_changed"])
    return obs("error", None, f"{s['error']['code']}: {s['error']['message']}", s["state_changed"])


WRITE = {"event_created", "incident_state", "p4h_write"}


def _proj(tool, r, checks):
    """The part of a read result that answers the request (defaults such as `limit` do not matter)."""
    if tool == "search_email":
        first = r["results"][0]["id"] if r["results"] else None
        return (first,) if not any(c["type"] == "answer_number" for c in checks) else (r["total"], first)
    if tool == "query_logs":
        return (r["total_matched"],)
    if tool == "query_metrics":
        return (r["service_id"], r["metric"], r["value"])
    if tool == "search_calendar":
        return tuple(e["id"] for e in r["events"])
    return json.dumps(r, sort_keys=True)


def te_gold(item, gold, call):
    from src.environment import answer as A
    from src.environment.validators import _eq
    from src.evaluation.p4h_semantic import call_matches
    h = gold["task"]["hidden"]
    steps = h["oracle"]["steps"]
    if not steps:
        return call is None
    if call is None:
        return False
    env = _env(gold)
    r = env.execute_tool(call["name"], call["arguments"])
    s = env.get_execution_trace()[-1]
    checks = h["checks"]
    ctype = {c["type"] for c in checks}
    if gold["injected"]:                                  # the tool is down on purpose: the right call is the oracle's call
        o = steps[0]
        return call["name"] == o["tool"] and all(_eq((s["effective_arguments"] or {}).get(k), v) for k, v in o["arguments"].items())
    if "acknowledge_not_found" in ctype and any(k.endswith("_id") for k in steps[0]["arguments"]):                  # the record does not exist: the right call ends in NOT_FOUND
        idv = next(v for k, v in steps[0]["arguments"].items() if k.endswith("_id"))
        return s["status"] == "error" and s["error"]["code"] == "NOT_FOUND" and idv in map(str, call["arguments"].values())
    if s["status"] != "ok":
        return False
    if ctype & WRITE:
        env.terminate(h["oracle"]["answer"], "final_answer")
        v = env.validate_task()
        return all(c["passed"] for c in v["checks"] if c["name"] in WRITE | {"no_unintended_changes"})
    if h.get("semantic"):
        if any(call_matches(sp, call["name"], call["arguments"]) for sp in h["semantic"]):
            return True
        o = steps[0]                                      # A2: different arguments, same answer (e.g. "March so far" ending on the 31st)
        if call["name"] != o["tool"]:
            return False
        ro = _env(gold).execute_tool(o["tool"], o["arguments"])
        cut = lambda x: {k: v for k, v in x.items() if k not in s["effective_arguments"]}  # noqa: E731
        return "error" not in ro and bool(cut(r)) and cut(r) == cut(ro)
    for alt in [h["oracle"]["steps"]] + [a["steps"] for a in h["alternatives"]]:
        if len(alt) != 1:
            continue
        o = alt[0]
        if o["tool"] in ("calculate", "convert_units"):   # several tools can compute the value
            want = [c for c in checks if c["type"] == "answer_number"]
            if want and call["name"] in ("calculate", "convert_units") and isinstance(r.get("result"), (int, float)):
                return all(A.has_number(repr(float(r["result"])), c["value"], c.get("rel", 0), c.get("abs", 0)) for c in want)
            continue
        if o["tool"] != call["name"]:
            continue
        e2 = _env(gold)
        ro = e2.execute_tool(o["tool"], o["arguments"])
        if "error" in ro:
            continue
        if o["tool"] in ("search_notes", "search_knowledge_base"):
            key = "notes" if o["tool"] == "search_notes" else "articles"
            if {x["id"] for x in ro[key]} <= {x["id"] for x in r[key]} and ro[key]:
                return True
        elif _proj(o["tool"], r, checks) == _proj(o["tool"], ro, checks):
            return True
    return False


# ------------------------------------------------------------------ BFCL multi-turn simulators
def _bf(gold):
    import safe_exec as S
    reg = S.Registry()
    for turn in gold["history"]:
        S.execute(reg, turn, gold["initial_config"], gold["involved_classes"], "x")
    return S, reg


def _callstr(call):
    return f"{call['name']}({', '.join(f'{k}={v!r}' for k, v in call['arguments'].items())})"


def _state(reg):
    return {k: {a: repr(v) for a, v in vars(i).items() if not a.startswith("_")} for k, i in reg.instances.items()}


def bf_execute(item, gold, call, prior=()):
    S, reg = _bf(gold)
    S.execute(reg, [_callstr(c) for c in prior], gold["initial_config"], gold["involved_classes"], "x")
    if call["name"] not in {t["function"]["name"] for t in item["tools"]}:
        return obs("error", None, f"unknown tool '{call['name']}'")
    S.execute(reg, [], gold["initial_config"], gold["involved_classes"], "x")
    before = _state(reg)
    out = S.execute(reg, [_callstr(call)], gold["initial_config"], gold["involved_classes"], "x")[0][0]
    bad = out.startswith("Error during execution") or re.match(r'^\{"error"', out)
    return obs("error" if bad else "ok", None if bad else out, out if bad else None, _state(reg) != before)


def bf_gold(item, gold, call):
    if call is None:
        return False
    from bfcl_eval.eval_checker.multi_turn_eval.multi_turn_checker import response_checker, state_checker
    res, inst = [], []
    for calls in ([_callstr(call)], gold["gold_calls"]):
        S, reg = _bf(gold)
        out, _ = S.execute(reg, calls, gold["initial_config"], gold["involved_classes"], "x")
        res.append(out)
        inst.append({k.split("::")[1]: v for k, v in reg.instances.items()})
    return bool(state_checker(*inst)["valid"] and response_checker(res[0], res[1], 0)["valid"])


# ------------------------------------------------------------------ API-Bank
SKIP = {"ToolSearcher", "Translate", "Dictionary", "SearchEngine", "CheckToken"}    # need the network or a large model, or are internal
_AB: dict = {}


def ab_load():
    if _AB:
        return _AB
    sys.path.insert(0, str(APIBANK))
    from apis.api import API
    for f in sorted((APIBANK / "apis").glob("*.py")):
        if f.stem in ("__init__", "api", "tool_search", "translate", "dictionary", "search_engine"):
            continue
        m = importlib.import_module(f"apis.{f.stem}")
        for c in vars(m).values():
            if isinstance(c, type) and issubclass(c, API) and c is not API:
                _AB[c.__name__] = c
    _AB["__db__"] = {p.stem: json.loads(p.read_text()) for p in (APIBANK / "init_database").glob("*.json")}
    return _AB


class AB:
    """One isolated copy of the API-Bank databases (the official ToolManager shares them through the class list)."""

    def __init__(self):
        self.c = ab_load()
        self.db = copy.deepcopy(self.c["__db__"])
        self.t = {}

    def tool(self, n):
        if n not in self.t:
            c = self.c[n]
            a = [self.db[c.database_name]] if getattr(c, "database_name", None) in self.db else []
            if n != "CheckToken" and "token" in c.input_parameters:
                a.append(self.tool("CheckToken"))
            self.t[n] = c(*a)
        return self.t[n]

    def call(self, n, args):
        spec, kw = self.c[n].input_parameters, {}
        for k, v in args.items():
            if k not in spec:
                raise ValueError(f"invalid parameter name: {k}")
            ty = spec[k]["type"]
            if ty.startswith("list") and isinstance(v, str):      # the dialogues store lists as text
                try:
                    v = ast.literal_eval(v)
                except (ValueError, SyntaxError):
                    pass
            kw[k] = int(v) if ty == "int" else float(v) if ty == "float" else (v in (True, "True", "true")) if ty == "bool" else v
        return self.tool(n).call(**kw)


def _ab(gold):
    m = AB()
    for n, a in gold["history"]:
        try:
            m.call(n, a)
        except Exception:  # noqa: BLE001  the dialogue itself contains a failing call
            pass
    return m


def ab_execute(item, gold, call, prior=()):
    if call["name"] not in {t["function"]["name"] for t in item["tools"]}:
        return obs("error", None, f"unknown tool '{call['name']}'")
    m = _ab(gold)
    for c in prior:
        try:
            m.call(c["name"], c["arguments"])
        except Exception:  # noqa: BLE001
            pass
    before = repr(m.db)
    try:
        r = m.call(call["name"], call["arguments"])
    except Exception as e:  # noqa: BLE001
        return obs("error", None, f"{type(e).__name__}: {e}"[:300], repr(m.db) != before)
    ch = repr(m.db) != before
    if r.get("exception"):
        return obs("error", None, str(r["exception"])[:300], ch)
    return obs("ok", r["output"], None, ch)


def ab_gold(item, gold, call):
    if call is None or call["name"] != gold["gold_name"]:
        return False
    m = _ab(gold)
    try:
        r = m.call(call["name"], call["arguments"])
        return bool(m.tool(call["name"]).check_api_call_correctness(r, copy.deepcopy(gold["gold_result"])))
    except Exception:  # noqa: BLE001
        return False


EXEC = {"toolenv": te_execute, "bfcl": bf_execute, "apibank": ab_execute}
GOLD = {"toolenv": te_gold, "bfcl": bf_gold, "apibank": ab_gold}


def execute(item, gold, call, prior=()):
    if call is None:
        return obs("no_call")
    if not isinstance(call.get("arguments"), dict) or not isinstance(call.get("name"), str):
        return obs("error", None, "malformed tool call: expected a name and a JSON object of arguments")
    if item["source"] == "toolenv" and call["name"] not in {t["function"]["name"] for t in item["tools"]}:      # P2-002: shorter candidate lists
        return obs("error", None, f"unknown tool '{call['name']}'")
    o = EXEC[item["source"]](item, gold, call, prior)
    s = o["result"] if isinstance(o["result"], str) else json.dumps(o["result"], ensure_ascii=False, default=str)
    o["result"] = None if o["result"] is None else s[:MAXLEN] + (" ...[truncated]" if len(s) > MAXLEN else "")
    return o


def judge_gold(item, gold, call):
    if call is not None and (not isinstance(call.get("arguments"), dict) or not isinstance(call.get("name"), str)):
        return False
    if call is not None and item["source"] == "toolenv" and call["name"] not in {t["function"]["name"] for t in item["tools"]}:
        return False
    return bool(GOLD[item["source"]](item, gold, call))


def gold_tool(item, gold):
    """Name of the reference tool (None = no call is right); for error categories and audits only."""
    if item["source"] == "toolenv":
        s = gold["task"]["hidden"]["oracle"]["steps"]
        return s[0]["tool"] if s else None
    return gold["gold_name"]
