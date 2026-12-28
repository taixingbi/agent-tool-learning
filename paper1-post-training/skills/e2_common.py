"""E2 (D-103): GEPA (official gepa 0.1.4, core `gepa.optimize`) on the shared Qwen2.5-7B -- shared code.

Runs in the isolated environment .venv-gepa (requirements: paper1-post-training/skills/requirements-e2.txt);
the project .venv and the serving / training environments are not modified.

GEPA optimizes ONE text component, `routing_instructions` (the agent-owned routing instructions). The rendered system
message is  normalize(component) + " " + PROTOCOL  where PROTOCOL is P0's frozen output-protocol sentence; the seed
component is P0 without that sentence, so the seed renders byte-identically to P0 (default R_name render). Tool names,
descriptions, schemas, candidate sets and order, decoding and the single-decision task are those of S2-S4.

GEPA's search is used unchanged (Pareto candidate selection, reflective mutation, minibatch acceptance, default
reflection meta-prompt). This module supplies only what GEPA requires from a user: the adapter (evaluation = request A
of S4, score = 1 if the routing decision is correct else 0; textual feedback per example = GEPA's feedback function)
and the reflection LM (the same served 7B through /v1/chat/completions).
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import re
import threading
import time
from pathlib import Path

import s4_common as K
import s1_common as S
import s2_gen as G
from pt_eval import post
from routing import conditions as C
from routing.core import outcome

ROOT = K.ROOT
RUNS = ROOT / "results/pt_runs/e2"
PR = ROOT / "paper1-post-training/skills/prompts/e2"
COMPONENT = "routing_instructions"
PROTOCOL = K.PROTOCOL
SEED_COMPONENT = " ".join(K.P0_SENTS[:-1])
BAND = (40, 600)                       # tokens of the WHOLE rendered system message (P0 = 81; S2 P3 = 308); smoke test 1: GEPA-7B proposals 363-1,031
REFLECT = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "max_tokens": 1024, "seed0": 5001, "context": 4096}
WORKERS = 8
QUOTE_MAX_WORDS = 3                    # quoted strings of <= 3 words (value-like) are rejected; longer quoted phrases are covered by the 5-gram check (smoke test 2)
MIN_PLAIN_NAME = 9                     # shown plain (non-identifier) tool names are banned as whole words from this length
assert SEED_COMPONENT + " " + PROTOCOL == K.P0


# ------------------------------------------------------------------ reflection meta-prompt (GEPA's `reflection_prompt_template` parameter)
# GEPA 0.1.4's default InstructionProposalSignature template, verbatim, except that its fourth paragraph ("Identify all
# niche and domain specific factual information about the task and include it in the instruction ...") is replaced by a
# generality constraint. Reason (smoke test 1): with the default paragraph the 7B copied training requests, tool names
# and values into 23 of 24 proposals, i.e. request-specific memorization, which E2 forbids. GEPA's search is unchanged.
DEFAULT_PARAGRAPH = ("Read all the assistant responses and the corresponding feedback. Identify all niche and domain specific factual "
                     "information about the task and include it in the instruction, as a lot of it may not be available to the "
                     "assistant in the future. The assistant may have utilized a generalizable strategy to solve the task, if so, "
                     "include that in the instruction as well.")
E2_PARAGRAPH = ("Read all the assistant responses and the corresponding feedback. Identify the general decision rules that would "
                "have produced the correct answers, and include them in the instruction. The instruction must work for any user "
                "request and any list of tools: do not copy or paraphrase any example, request, tool name, tool description, "
                "number or quoted value, and do not include examples. The assistant's answer must remain exactly one tool name "
                "or NO_CALL, with no explanation; a fixed final sentence saying so is appended to the instruction automatically. "
                "Keep the instruction under about 350 words.")


def reflection_template():
    from gepa.strategies.instruction_proposal import InstructionProposalSignature as IPS
    d = IPS.default_prompt_template
    assert d.count(DEFAULT_PARAGRAPH) == 1
    return d.replace(DEFAULT_PARAGRAPH, E2_PARAGRAPH)


# ------------------------------------------------------------------ rendering and content checks
def normalize(component):
    """remove verbatim copies of the fixed protocol sentence from the component (it is appended exactly once)"""
    t = component.replace(PROTOCOL, " ")
    return re.sub(r"[ \t]+\n", "\n", re.sub(r"[ \t]{2,}", " ", t)).strip()


def system_text(candidate):
    return normalize(candidate[COMPONENT]) + " " + PROTOCOL


class Shown:
    """tool names shown to the reflection LM (thread-safe); identifier-like names are already banned registry-wide"""

    def __init__(self):
        self.lock, self.names = threading.Lock(), set()

    def add(self, names):
        with self.lock:
            self.names |= {n for n in names if n}

    def banned(self):
        with self.lock:
            return sorted(n for n in self.names if re.search(r"[_.0-9]", n) or len(n) >= MIN_PLAIN_NAME)


SHOWN = Shown()


def check(text, band=None):
    """S2/S4 content checks (registry identifier names, copied 5-grams, digits, quoted values, reasoning requests) with
    the E2 band; shown plain names are matched as whole words, identifier-like ones as substrings"""
    probs = [p for p in K.check(text, band or BAND, ()) if not p.startswith("contains a quoted value")]
    q = [x for x in re.findall(r"[\"“”]([^\"“”]{1,60})[\"“”]", text) if x != "NO_CALL" and len(x.split()) <= QUOTE_MAX_WORDS]
    if q:
        probs.append(f"contains a quoted value ('{q[0]}')")
    low = text.lower()
    for n in SHOWN.banned():
        nl = n.lower()
        if (re.search(r"[_.0-9]", nl) and nl in low) or re.search(rf"\b{re.escape(nl)}\b", low):
            probs.append(f"mentions a tool name shown in feedback ('{n}')")
            break
    if text.count(PROTOCOL) != 1:
        probs.append("protocol sentence not present exactly once")
    sents = [re.sub(r"\W+", " ", x.lower()).strip() for x in re.split(r"(?<=[.!?])\s+|\n+", text) if x.strip()]
    sents = [x for x in sents if len(x.split()) >= 4]
    if len(sents) != len(set(sents)):
        probs.append("a sentence is duplicated")
    return probs


# ------------------------------------------------------------------ accounting
class Ledger:
    def __init__(self, path):
        self.path, self.lock = Path(path), threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, rec):
        with self.lock, open(self.path, "a") as f:
            f.write(json.dumps(rec) + "\n")


def eval_a(ex, text, endpoint=K.EP):
    """request A only (greedy decision): the GEPA metric; B and C are added for frozen evaluations (K.eval_one)"""
    p = K.render(ex, text)
    t0 = time.perf_counter()
    r = post(endpoint.rstrip("/") + "/v1/completions",
             {"model": K.MODEL, "prompt": p, "max_tokens": 32, "temperature": 0, "top_p": 1, "seed": 42, "logprobs": 20})
    lat = time.perf_counter() - t0
    row = {"id": ex["id"], "label": ex["label"], "k": ex["k"]}
    if "error" in r:
        return dict(row, pred="SKIPPED", outcome="skipped", raw="", n_prompt=None, n_out=None, latency_a=round(lat, 4))
    ch = r["choices"][0]
    pred = C.parse_greedy(ch["text"], ex, "R_name")
    u = r.get("usage") or {}
    return dict(row, raw=ch["text"][:120], pred=pred, outcome=outcome(pred, ex), n_prompt=u.get("prompt_tokens"),
                n_out=u.get("completion_tokens"), cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), latency_a=round(lat, 4))


# ------------------------------------------------------------------ GEPA adapter
def _tool(ex, tid):
    for c in ex["candidates"]:
        if c["tool_id"] == tid:
            return c
    return None


def feedback(ex, row):
    """GEPA feedback function mu_f: the routing outcome in words, with the relevant tools only (K = 100 lists do not fit
    the reflection model's 4,096-token context)"""
    o = row["outcome"]
    ch = _tool(ex, row["pred"])
    g = _tool(ex, ex["gold"][0]) if ex["label"] == "tool" else None
    d = lambda c: f"{c['name']}: {c['description'][:220]}"  # noqa: E731
    rel, shown = [], set()
    for c in (g, ch):
        if c and d(c) not in rel:
            rel.append(d(c))
            shown.add(c["name"])
    out = ch["name"] if ch else ("NO_CALL" if row["pred"] == "NO_CALL" else (row.get("raw") or "").strip()[:80] or "(empty)")
    fb = {"correct_tool": "Correct. The assistant chose the tool that fits the request.",
          "correct_no_call": "Correct. None of the offered tools can handle this request, and the assistant answered NO_CALL.",
          "unnecessary_call": f"Incorrect. None of the offered tools can handle this request; the correct answer was NO_CALL. "
                              f"The assistant called {ch['name'] if ch else out}, which does not do what the request asks.",
          "missed_call": f"Incorrect. The offered tool {g['name'] if g else '?'} fits this request, but the assistant answered NO_CALL.",
          "wrong_tool": f"Incorrect. The correct tool was {g['name'] if g else '?'}; the assistant chose {ch['name'] if ch else out}.",
          "invalid_output": f"Incorrect. The answer '{out}' is not exactly one offered tool name or NO_CALL."}.get(o, "The request failed.")
    inputs = {"User request": ex["request"][:400],
              "Offered tools": f"{ex['k']} candidate tools (name: description). Shown here: " + ("the relevant ones." if rel else "none (only the request matters).")}
    if rel:
        inputs["Relevant offered tools"] = "\n".join("- " + x for x in rel)
    return {"Inputs": inputs, "Generated Outputs": out, "Feedback": fb}, shown


class RoutingAdapter:
    """GEPAAdapter for the single-decision routing task (no argument generation, no tool execution, no extra stages)"""

    propose_new_texts = None

    def __init__(self, ledger, rows_ledger, workers=WORKERS, endpoint=K.EP):
        self.ledger, self.rows_ledger, self.workers, self.endpoint = ledger, rows_ledger, workers, endpoint
        self.n_eval_calls = 0
        self.stop_reason = None
        self.foreign = None

    def evaluate(self, batch, candidate, capture_traces=False):
        from gepa.core.adapter import EvaluationBatch
        text = system_text(candidate)
        sh = K.sha(text)
        probs = check(text)
        t0 = time.time()
        if probs:
            rows = [{"id": ex["id"], "pred": "REJECTED", "outcome": "constraint_violation"} for ex in batch]
            scores = [0.0] * len(batch)
        else:
            big = len(batch) >= 100
            if big:
                import s4_opt as O
                _, ok0 = O.svc(self.endpoint)
            with cf.ThreadPoolExecutor(min(self.workers, len(batch))) as pool:
                rows = list(pool.map(lambda ex: eval_a(ex, text, self.endpoint), batch))
            scores = [1.0 if r["outcome"] in K.OK else 0.0 for r in rows]
            if big:
                _, ok1 = O.svc(self.endpoint)
                self.foreign = (ok1 - ok0 - len(batch)) if (ok0 is not None and ok1 is not None) else None
                if self.foreign is not None and self.foreign > 0.02 * len(batch) and self.workers > 4:
                    self.workers = 4             # S4 rule: other clients' traffic > 2 % of ours -> 4 workers
        self.n_eval_calls += 1
        for r in rows:
            self.rows_ledger.write(dict(r, system_sha256=sh, call=self.n_eval_calls))
        sk = sum(r["outcome"] == "skipped" for r in rows)
        self.ledger.write({"kind": "evaluate", "call": self.n_eval_calls, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                           "system_sha256": sh, "n": len(batch), "capture_traces": capture_traces, "score_sum": sum(scores),
                           "violations": probs, "skipped": sk, "target_requests": 0 if probs else len(batch),
                           "prompt_tokens": sum(r.get("n_prompt") or 0 for r in rows), "completion_tokens": sum(r.get("n_out") or 0 for r in rows),
                           "wall_s": round(time.time() - t0, 2), "workers": self.workers,
                           "foreign_requests": self.foreign if len(batch) >= 100 else None})
        if sk * 20 > len(batch) and len(batch) >= 20:
            self.stop_reason = f"{sk} skipped rows in one evaluation"
        traj = [(ex, r) for ex, r in zip(batch, rows)] if capture_traces else None
        return EvaluationBatch(outputs=rows, scores=scores, trajectories=traj)

    def make_reflective_dataset(self, candidate, eval_batch, components_to_update):
        recs, shown = [], set()
        for ex, r in eval_batch.trajectories:
            if r["outcome"] == "constraint_violation":
                continue
            rec, s = feedback(ex, r)
            recs.append(rec)
            shown |= s
        SHOWN.add(shown)
        return {c: recs for c in components_to_update}


# ------------------------------------------------------------------ reflection LM: the same served 7B
class ReflectionLM:
    def __init__(self, ledger, endpoint=K.EP):
        self.ledger, self.endpoint, self.n, self.lock = ledger, endpoint, 0, threading.Lock()

    def __call__(self, prompt):
        msgs = prompt if isinstance(prompt, list) else [{"role": "user", "content": prompt}]
        with self.lock:
            self.n += 1
            n = self.n
        ntok_in = sum(K.ntok(m["content"]) if isinstance(m["content"], str) else 0 for m in msgs) + 30
        mx = min(REFLECT["max_tokens"], REFLECT["context"] - ntok_in - 16)
        rec = {"kind": "reflect", "n": n, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seed": REFLECT["seed0"] + n,
               "prompt": msgs[-1]["content"] if isinstance(msgs[-1]["content"], str) else "(non-text)", "est_prompt_tokens": ntok_in}
        if mx < 200:
            self.ledger.write(dict(rec, error="reflection prompt too long for the 4,096-token context", response=""))
            return ""
        t0 = time.perf_counter()
        r = post(self.endpoint.rstrip("/") + "/v1/chat/completions",
                 {"model": K.MODEL, "messages": msgs, "temperature": REFLECT["temperature"], "top_p": REFLECT["top_p"],
                  "top_k": REFLECT["top_k"], "max_tokens": mx, "seed": REFLECT["seed0"] + n})
        lat = round(time.perf_counter() - t0, 3)
        if "error" in r:
            self.ledger.write(dict(rec, error=r["error"][:300], response="", latency_s=lat))
            return ""
        u = r.get("usage") or {}
        txt = r["choices"][0]["message"]["content"] or ""
        self.ledger.write(dict(rec, response=txt, prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                               finish_reason=r["choices"][0].get("finish_reason"), latency_s=lat, max_tokens=mx))
        return txt


# ------------------------------------------------------------------ serving-health stopper
class HealthStopper:
    """stops GEPA (gracefully) if the shared service is unhealthy twice in a row or the adapter saw many skipped rows"""

    def __init__(self, adapter, every_s=60):
        self.adapter, self.every_s, self.last, self.bad = adapter, every_s, 0.0, 0
        self.reason = None

    def __call__(self, gepa_state):
        if self.adapter.stop_reason:
            self.reason = self.adapter.stop_reason
            return True
        if time.time() - self.last < self.every_s:
            return False
        self.last = time.time()
        import s4_opt as O
        h, _ = O.svc(self.adapter.endpoint)
        self.bad = self.bad + 1 if h != 200 else 0
        if self.bad >= 2:
            self.reason = "service health check failed twice"
            return True
        return False


def split_v2g(seed=2027, n_nc=80, n_tool=110):
    """D_pareto (GEPA's validation set, 300 items) and V2g-H (the request-disjoint rest, for the deployability check),
    sampled by request from V2g with V2g's NO_CALL share; deterministic"""
    v = S.rows(K.V2G)
    by = {}
    for e in v:
        by.setdefault(e["provenance"]["pid"], []).append(e)
    key = lambda pid: hashlib.sha256(f"{seed}:{pid}".encode()).hexdigest()  # noqa: E731
    nc = sorted((p for p, es in by.items() if es[0]["label"] == "no_call"), key=key)
    tl = sorted((p for p, es in by.items() if es[0]["label"] == "tool"), key=key)
    pick = set(nc[:n_nc]) | set(tl[:n_tool])
    dp = [e for e in v if e["provenance"]["pid"] in pick]
    dh = [e for e in v if e["provenance"]["pid"] not in pick]
    return dp, dh
