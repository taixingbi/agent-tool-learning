"""S4 (D-101): model-specific agent prompt optimization on the shared Qwen2.5-7B -- shared code.

Evaluation (one item = three requests, at most `workers` items in flight; the shared 7B, no downtime):
  A  greedy, 32 tokens, top-20 first-token log-probs  -> decision, P(call), top-20 P(NO_CALL)   (pt_eval request A)
  B  decoding constrained to the candidate names       -> forced choice                         (pt_eval request B)
  C  prompt log-probs of [prompt + first token of "NO_CALL"] -> EXACT log P("NO" | prompt)        (S3 top-20 limitation)
Only the agent-owned system message changes (s2_prompt.render_s2; P0 uses the default R_name render, byte-identical).
Optimizer: the same served 7B through /v1/chat/completions (sampling, registered seeds). Content checks reuse s2_gen.
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import math
import re
import sys
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ("paper1-post-training/skills", "paper1-post-training/eval", "paper1-tool-routing"):
    if str(ROOT / p) not in sys.path:
        sys.path.insert(0, str(ROOT / p))
import s1_common as S  # noqa: E402
import s2_gen as G  # noqa: E402
import s2_prompt as P  # noqa: E402
from pt_eval import post  # noqa: E402
from routing import conditions as C  # noqa: E402
from routing.core import outcome  # noqa: E402

MODEL = "Qwen/Qwen2.5-7B-Instruct"
EP = "http://127.0.0.1:18000"
RUNS = ROOT / "results/pt_runs/s4"
PR = ROOT / "paper1-post-training/skills/prompts/s4"
O2M, V2G = S.PT / "s2/O2m.jsonl", S.PT / "s2/V2g.jsonl"
UTRB = S.PT / "s1/items/utrb_L0.jsonl"
OK = ("correct_tool", "correct_no_call")
P0 = P.P0
P0_SENTS = re.split(r"(?<=\.)\s+", P0.strip())          # 5 sentences; the last is the output-protocol sentence
PROTOCOL = P0_SENTS[-1]                                  # appended unchanged to every S4 prompt
BUDGET = {"Q1": (40, 200), "Q2": (40, 160), "Q3": (40, 200), "Q3_rule": (5, 50)}
GEN = {"temperature": 0.7, "top_p": 0.9, "max_tokens": 450, "retries": 2, "seed0": 4101}


@lru_cache(None)
def tok():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(str(ROOT / "data/raw/qwen25_1p5b_tokenizer"))


def ntok(text):
    return len(tok()(text)["input_ids"])


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def render(ex, system_text):
    return C.render(tok(), ex, "R_name") if system_text == P0 else P.render_s2(tok(), ex, system_text)


# ------------------------------------------------------------------ evaluation
def eval_one(ex, system_text, prompt=None, endpoint=EP):
    url = endpoint.rstrip("/") + "/v1/completions"
    p = prompt or render(ex, system_text)
    t0 = time.perf_counter()
    r = post(url, {"model": MODEL, "prompt": p, "max_tokens": 32, "temperature": 0, "top_p": 1, "seed": 42, "logprobs": 20})
    lat = time.perf_counter() - t0
    row = {"id": ex["id"], "split": ex["split"], "track": ex["track"], "label": ex["label"], "k": ex["k"], "model": MODEL,
           "system_sha256": sha(system_text)}
    if "error" in r:
        return dict(row, pred="SKIPPED", outcome="skipped", error=r["error"][:120])
    ch = r["choices"][0]
    top = (ch.get("logprobs") or {}).get("top_logprobs") or [None]
    pc, pn, _ = C.first_token_probs(top[0], ex, "R_name")
    pred = C.parse_greedy(ch["text"], ex, "R_name")
    u = r.get("usage") or {}
    row.update(raw=ch["text"][:120], pred=pred, outcome=outcome(pred, ex), p_call=pc, p_nc=pn, n_prompt=u.get("prompt_tokens"),
               n_out=u.get("completion_tokens"), cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), latency_a=round(lat, 4))
    idmap = C.identifiers(ex, "R_name")
    rb = post(url, {"model": MODEL, "prompt": p, "max_tokens": 64, "temperature": 0, "top_p": 1, "seed": 42, "logprobs": 1,
                    "structured_outputs": {"choice": list(idmap)}})
    row["forced"] = idmap.get(rb["choices"][0]["text"].strip(), "INVALID") if "error" not in rb else "INVALID"
    ids = tok().encode(p) + [NO_ID]
    t1 = time.perf_counter()
    rc = post(url, {"model": MODEL, "prompt": ids, "max_tokens": 1, "temperature": 0, "prompt_logprobs": 0})
    row["latency_c"] = round(time.perf_counter() - t1, 4)
    try:
        last = rc["choices"][0]["prompt_logprobs"][-1]
        row["lp_no_exact"] = float(last[str(NO_ID)]["logprob"])
    except (KeyError, IndexError, TypeError):
        row["lp_no_exact"] = None
    return row


NO_ID = 8996      # Qwen2.5 token "NO", the first token of "NO_CALL" (checked in s4_freeze / tests)


def evaluate(items, system_text, workers=8, endpoint=EP):
    t0 = time.perf_counter()
    prompts = {ex["id"]: render(ex, system_text) for ex in items}
    with cf.ThreadPoolExecutor(workers) as pool:
        rows = list(pool.map(lambda ex: eval_one(ex, system_text, prompts[ex["id"]], endpoint), items))
    return rows, round(time.perf_counter() - t0, 1)


def s_exact(r):
    """exact call score S* = log(1 - P(NO)) - log P(NO), P(NO) from request C"""
    lp = r.get("lp_no_exact")
    if lp is None:
        return None
    p = min(max(math.exp(lp), 1e-15), 1 - 1e-15)
    return math.log1p(-p) - math.log(p)


def called(r):
    return r["outcome"] != "invalid_output" and r["pred"] not in ("NO_CALL", "SKIPPED")


def summary(rows, items):
    """gate metrics (pp) on a set of rows"""
    by = {e["id"]: e for e in items}
    tool = [r for r in rows if r["label"] == "tool"]
    nc = [r for r in rows if r["label"] == "no_call"]
    f = lambda xs, cond: round(100 * sum(map(cond, xs)) / max(1, len(xs)), 3)  # noqa: E731
    return {"n": len(rows), "joint": f(rows, lambda r: r["outcome"] in OK), "nocall_acc": f(nc, lambda r: r["outcome"] == "correct_no_call"),
            "correct_tool": f(tool, lambda r: r["outcome"] == "correct_tool"),
            "forced_choice": f(tool, lambda r: r.get("forced") in by[r["id"]]["gold"]),
            "unnecessary_call": f(nc, lambda r: r["outcome"] == "unnecessary_call"), "missed_call": f(tool, lambda r: r["outcome"] == "missed_call"),
            "wrong_tool": f(tool, lambda r: r["outcome"] == "wrong_tool"), "invalid": f(rows, lambda r: r["outcome"] == "invalid_output"),
            "call_rate": f(rows, called), "skipped": sum(r["outcome"] == "skipped" for r in rows),
            "exact_score_missing": sum(r.get("lp_no_exact") is None for r in rows)}


def write_rows(path, rows):
    S.write_jsonl(path, rows)
    return S.sha(path)


# ------------------------------------------------------------------ optimizer: the served 7B itself
GEN_SYSTEM = ("You write the agent-owned routing instructions (the system prompt) of a tool router. The router is a 7B-parameter "
              "language model. It receives a user request and a list of candidate tools (name: description) written by third "
              "parties, which you cannot change, and must answer with exactly one tool name or NO_CALL, in a single short answer "
              "with no explanation. Your instructions must be general decision rules that work for any catalogue: never mention "
              "specific tools, tool names, requests, people, places, numbers or quoted values; plain English; short sentences. "
              "Reply with JSON only.")


def chat(user, seed, endpoint=EP):
    r = post(endpoint.rstrip("/") + "/v1/chat/completions",
             {"model": MODEL, "messages": [{"role": "system", "content": GEN_SYSTEM}, {"role": "user", "content": user}],
              "temperature": GEN["temperature"], "top_p": GEN["top_p"], "max_tokens": GEN["max_tokens"], "seed": seed})
    if "error" in r:
        return None, {"error": r["error"][:200]}
    u = r.get("usage") or {}
    return r["choices"][0]["message"]["content"], {"prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens")}


def parse_json(text, key):
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    try:
        d = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        return None
    v = d.get(key) if isinstance(d, dict) else None
    return " ".join(str(v).split()) if isinstance(v, str) and v.strip() else None


def check(text, band, shown_names=()):
    """s2_gen content checks (tool names, copied 5-grams, digits, quoted values, reasoning requests) with an S4 token band"""
    old = G.BAND
    try:
        G.BAND = band
        return G.check(text, shown_names)
    finally:
        G.BAND = old


def generate(user, build, band, label, seed, shown_names=(), log=None, workload=None):
    """build(reply_text) -> full system text or None. Up to GEN['retries'] corrective retries (content checks only)."""
    msg, hist = user, []
    for att in range(GEN["retries"] + 1):
        txt, use = chat(msg, seed + att)
        if workload is not None:
            workload.append(dict(use, label=label, attempt=att + 1))
        sys_text = build(txt) if txt else None
        probs = check(sys_text, band, shown_names) if sys_text else ["no usable JSON reply"]
        hist.append({"attempt": att + 1, "seed": seed + att, "raw_reply": (txt or "")[:1500], "problems": probs,
                     "tokens": ntok(sys_text) if sys_text else None})
        if not probs:
            break
        msg = user + "\n\nYour previous answer was rejected: " + "; ".join(probs) + ". Write a corrected answer."
    ok = not hist[-1]["problems"]
    if log is not None:
        log.append({"label": label, "accepted_by_checks": ok, "attempts": hist, "system_text": sys_text if ok else None})
    return (sys_text if ok else None), hist
