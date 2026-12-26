"""S1-C (D-097): generate the L3 (single error-driven rewrite), L1 (structured, no feedback) and L2 (generic rewrite,
no feedback, length-matched) descriptions with Kimi K3.1 on Bedrock; rule checks; blind automated judge; cost ledger.

  <bedrock-runtime venv>/bin/python paper1-post-training/skills/s1c_kimi.py --jobs data/processed/pt/s1/kimi_jobs.json \
      --out-dir paper1-post-training/skills/libraries --cap-usd 25 [--smoke 3]

Standard library + the bedrock-runtime repository's `bedrock_runtime.client.converse` (least-privilege profile
`research-user`; no root credentials). Kimi K3 list prices are used as a PROXY for K3.1 (K3.1 is not in the AWS Price
List); the ledger is an estimate, not billing.

Per selected tool (pipeline; tools run concurrently):
  1. L3: original description + dataset schema + up to 6 missed / 6 wrongly-attracted O requests + 3 confusers.
     Length 120-380 characters (R_name renders at most 400).
  2. L1 and L2 (in parallel): original description + schema ONLY (no requests, no confusers, no error information);
     target length = len(L3) +- 10%. L1: structured "Purpose: ... Use when: ... Inputs: ..."; L2: plain-prose rewrite.
  3. Rule checks on every text (one retry with the failure named): <= 400 chars; one line; no digit string, quoted
     string or 5-word sequence that occurs in a shown request but not in the original description / schema.
  4. Blind judge (one call, variants labelled A/B/C in a per-tool shuffled order): same functionality as the
     definition (no added / removed capabilities, inputs, permissions or side effects) and no request-specific
     content. A variant failing either is judged again alone in a second, independent call; it is reverted to the
     original description for that library only if the second call also fails it (rule fixed after the N2-dev smoke
     test, before the freeze; applied identically to L1, L2 and L3).
  If L3 fails its rule checks twice the tool is left unchanged in ALL libraries (the modified-tool set stays matched).
The automated judge is not human validation.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import random
import re
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BEDROCK = ROOT.parent.parent / "model-serving/bedrock-runtime"


def converse(*args, **kw):
    """bedrock_runtime.client.converse, imported on first use (the rule checks need no AWS dependency)"""
    if str(BEDROCK) not in sys.path:
        sys.path.insert(0, str(BEDROCK))
    from bedrock_runtime.client import converse as _c
    return _c(*args, **kw)

MODEL = "us.moonshotai.kimi-k3.1"
REGION, PROFILE = "us-east-1", "research-user"
PRICE = {"input": 3.30, "output": 16.50, "cache_read": 0.33, "cache_write": 4.125}   # USD / M tokens, Kimi K3 proxy
CAP = 400
L3_LO, L3_HI = 120, 380

SYSTEM = ("You write tool descriptions for a tool-routing catalogue. A small language model sees a user request and a list of "
          "candidate tools (name: description) and must answer with exactly one tool name, or NO_CALL when no candidate fits. "
          "You rewrite only the description text of one tool. Rules: keep the tool's functionality exactly as defined (add no "
          "capabilities, inputs, permissions or side effects; remove none); never mention specific requests, people, places, "
          "values or identifiers that are not in the tool definition; plain text, one paragraph, no markdown, no line breaks. "
          'Reply with JSON only: {"description": "..."}')

JUDGE_SYSTEM = ("You audit rewritten tool descriptions against the original tool definition. Be strict. Reply with JSON only.")


def tool_block(j):
    return f"Tool name: {j['name']}\nOriginal description: {j['description_orig']}\nTool definition (parameters, from the dataset schema): {j['schema']}"


def l3_prompt(j):
    fn = "\n".join(f'- "{x["request"]}" -> router chose: {x["other"]}' + (f' ({x["other_desc"]})' if x["other_desc"] else " (no tool)") for x in j["fn"]) or "- (none)"
    fp = "\n".join(f'- "{x["request"]}" -> correct answer: {x["other"]}' + (f' ({x["other_desc"]})' if x["other_desc"] else " (no tool fits)") for x in j["fp"]) or "- (none)"
    cf_ = "\n".join(f"- {c['name']}: {c['description']}" for c in j["confusers"]) or "- (none)"
    return (f"{tool_block(j)}\n\nRouting feedback from example requests (for your understanding only; do not copy their wording, "
            f"values or entities):\nA. Requests that needed {j['name']}, but the router chose something else:\n{fn}\n"
            f"B. Requests where the router chose {j['name']} wrongly:\n{fp}\nTools it is most often confused with:\n{cf_}\n\n"
            f"Write ONE improved description of {j['name']} that helps the router decide when it is and is not the right tool and "
            f"distinguishes it from the confused tools, using only facts in the original description and definition. "
            f"Length: {L3_LO} to {L3_HI} characters.")


def l1_prompt(j, lo, hi):
    return (f"{tool_block(j)}\n\nRewrite the description in this structured form, on one line: "
            f"\"Purpose: ... Use when: ... Inputs: ...\". Use only information in the original description and the definition. "
            f"Length: {lo} to {hi} characters.")


def l2_prompt(j, lo, hi):
    return (f"{tool_block(j)}\n\nRewrite the description so that it is clearer and more informative, as plain prose. "
            f"Use only information in the original description and the definition. Length: {lo} to {hi} characters.")


def judge_prompt(j, variants):
    vs = "\n".join(f"{lab}: {txt}" for lab, txt in variants)
    labs = ", ".join(lab for lab, _ in variants)
    return (f"{tool_block(j)}\n\nCandidate rewritten descriptions:\n{vs}\n\nFor each candidate answer two questions. "
            "same_function: does it describe the same tool as the definition, adding no capability, input, permission or side "
            "effect the definition does not support and dropping none that matters for choosing the tool? "
            "request_specific: does it mention specific values, entities, people, places or identifiers that are not in the "
            f"definition? Reply with JSON only, one key per candidate ({labs}): "
            '{"A": {"same_function": true, "request_specific": false}, ...}')


# ------------------------------------------------------------------ rule checks (stdlib)
def words(s):
    return re.findall(r"[a-z0-9]+", s.lower())


def grams(s, n=5):
    w = words(s)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def rule_check(txt, j, length=None):
    src = (j["description_orig"] + " " + j["schema"] + " " + j["name"]).lower()
    probs = []
    if len(txt) > CAP:
        probs.append(f"too long ({len(txt)} characters; the hard limit is {CAP})")
    if length and not (length[0] * 0.85 <= len(txt) <= length[1] * 1.15):
        probs.append(f"length {len(txt)} outside {length[0]}-{length[1]} characters")
    if len(txt) < 30:
        probs.append("too short")
    for num in set(re.findall(r"\d+(?:\.\d+)?", txt)):
        if num not in src:
            probs.append(f"contains the value {num}, which is not in the tool definition")
    for q in set(re.findall(r"['\"]([^'\"]{2,40})['\"]", txt)):
        if q.lower() not in src:
            probs.append(f"contains the quoted string '{q}', which is not in the tool definition")
    shown = set()
    for x in j.get("fn", []) + j.get("fp", []):
        shown |= grams(x["request"])
    leak = (grams(txt) & shown) - grams(src)
    if leak:
        probs.append("copies wording from an example request: '" + sorted(leak)[0] + "'")
    return probs


def parse(text):
    t = (text or "").strip()
    m = re.search(r"\{.*\}", t, re.S)
    if m:
        try:
            d = json.loads(m.group(0))
            if isinstance(d, dict):
                return d
        except json.JSONDecodeError:
            pass
    return None


# ------------------------------------------------------------------ ledger
class Ledger:
    def __init__(self, path, cap):
        self.path, self.cap = Path(path), cap
        self.lock = threading.Lock()
        self.d = json.loads(self.path.read_text()) if self.path.exists() else {"price_usd_per_mtok": PRICE, "price_source": "Kimi K3 list price (AWS Price List API, us-east-1) as a proxy for K3.1; estimate, not billing", "runs": []}
        self.run = {"started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "cap_usd": cap, "calls": 0, "failed_calls": 0,
                    "attempts": 0, "input_tokens": 0, "output_tokens": 0, "cache_read": 0, "cache_write": 0, "cost_usd": 0.0, "by_kind": {}}
        self.d["runs"].append(self.run)
        self.stopped = False

    def prior_spent(self):
        return sum(r["cost_usd"] for r in self.d["runs"][:-1])

    def can_spend(self, est):
        with self.lock:
            return not self.stopped and self.prior_spent() + self.run["cost_usd"] + est <= self.cap

    def add(self, kind, res):
        c = ((res.input_tokens or 0) * PRICE["input"] + (res.output_tokens or 0) * PRICE["output"]
             + (res.cache_read_input_tokens or 0) * PRICE["cache_read"] + (res.cache_write_input_tokens or 0) * PRICE["cache_write"]) / 1e6
        with self.lock:
            r = self.run
            r["calls"] += 1
            r["failed_calls"] += int(not res.ok)
            r["attempts"] += res.attempts
            r["input_tokens"] += res.input_tokens or 0
            r["output_tokens"] += res.output_tokens or 0
            r["cache_read"] += res.cache_read_input_tokens or 0
            r["cache_write"] += res.cache_write_input_tokens or 0
            r["cost_usd"] = round(r["cost_usd"] + c, 6)
            b = r["by_kind"].setdefault(kind, {"calls": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0})
            b["calls"] += 1
            b["input_tokens"] += res.input_tokens or 0
            b["output_tokens"] += res.output_tokens or 0
            b["cost_usd"] = round(b["cost_usd"] + c, 6)
            self.save()
        return c

    def save(self):
        self.run["total_spent_all_runs_usd"] = round(self.prior_spent() + self.run["cost_usd"], 6)
        self.path.write_text(json.dumps(self.d, indent=1) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--history", default=str(ROOT / "data/processed/pt/s1/kimi_history.jsonl"))
    ap.add_argument("--ledger", default=str(ROOT / "results/S1_bedrock_ledger.json"))
    ap.add_argument("--cap-usd", type=float, required=True, help="hard cap on the TOTAL of every S1 Bedrock run in the ledger")
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--smoke", type=int, default=None)
    ap.add_argument("--label", default="generation")
    a = ap.parse_args()
    jobs = json.load(open(a.jobs))["jobs"][: a.smoke]
    led = Ledger(a.ledger, a.cap_usd)
    led.run["label"] = a.label
    hist_lock = threading.Lock()
    Path(a.history).parent.mkdir(parents=True, exist_ok=True)
    EST = 0.05   # USD reserved per call before it is sent (largest expected call; the cap is never crossed by an estimate)

    def call(kind, j, system, user, attempt):
        if not led.can_spend(EST):
            led.stopped = True
            return None
        t0 = time.time()
        res = converse(MODEL, [{"role": "user", "content": user}], system=system, max_tokens=4096, region=REGION, profile=PROFILE,
                       max_attempts=6, backoff_s=2.0, backoff_max_s=60.0, read_timeout=300)
        cost = led.add(kind, res)
        with hist_lock, open(a.history, "a") as f:
            f.write(json.dumps({"tool": j["name"], "description_orig": j["description_orig"], "kind": kind, "attempt": attempt, "system": system,
                                "user": user, "ok": res.ok, "text": res.text, "reasoning_chars": len(res.reasoning_text or ""),
                                "stop_reason": res.stop_reason, "input_tokens": res.input_tokens, "output_tokens": res.output_tokens,
                                "cost_usd": round(cost, 6), "latency_s": round(time.time() - t0, 2), "error_type": res.error_type,
                                "label": a.label, "ts": time.time()}) + "\n")
        return res

    def gen(kind, j, user, length=None):
        msgs = user
        log = []
        for attempt in (1, 2):
            res = call(kind, j, SYSTEM, msgs, attempt)
            if res is None:
                return None, log + ["budget_stop"]
            if not res.ok:
                log.append(f"api_error:{res.error_type}")
                continue
            d = parse(res.text)
            txt = " ".join(str(d.get("description", "")).split()) if d else ""
            probs = rule_check(txt, j, length) if txt else ["no JSON description in the reply"]
            if not probs:
                return txt, log
            log.append("; ".join(probs))
            msgs = user + "\n\nYour previous answer was rejected: " + "; ".join(probs) + ". Write a corrected description."
        return None, log

    def one(j):
        rec = {"name": j["name"], "description_orig": j["description_orig"], "evidence_requests": j.get("evidence_requests")}
        l3, log3 = gen("L3", j, l3_prompt(j))
        rec["L3_log"] = log3
        if l3 is None:
            rec["status"] = "unchanged_L3_failed"
            return rec
        lo, hi = round(len(l3) * 0.9), min(CAP, round(len(l3) * 1.1))
        with cf.ThreadPoolExecutor(2) as px:
            f1, f2 = px.submit(gen, "L1", j, l1_prompt(j, lo, hi), (lo, hi)), px.submit(gen, "L2", j, l2_prompt(j, lo, hi), (lo, hi))
            (l1, log1), (l2, log2) = f1.result(), f2.result()
        rec.update(L1_log=log1, L2_log=log2, L1=l1, L2=l2, L3=l3)
        variants = [(lib, t) for lib, t in (("L1", l1), ("L2", l2), ("L3", l3)) if t]
        rnd = random.Random(hashlib.sha256((j["name"] + j["description_orig"]).encode()).hexdigest())
        rnd.shuffle(variants)
        labs = "ABC"[: len(variants)]
        res = call("judge", j, JUDGE_SYSTEM, judge_prompt(j, [(labs[i], t) for i, (_, t) in enumerate(variants)]), 1)
        verdict = parse(res.text) if res is not None and res.ok else None
        rec["judge"] = {}
        for i, (lib, txt) in enumerate(variants):
            v = (verdict or {}).get(labs[i]) if isinstance(verdict, dict) else None
            ok = isinstance(v, dict) and v.get("same_function") is True and v.get("request_specific") is False
            rec["judge"][lib] = {"label": labs[i], "verdict": v, "pass": bool(ok), "judge_available": verdict is not None}
            if not ok:   # confirmation: a second, independent single-variant judge call; reverted only if it also fails
                r2 = call("judge_confirm", j, JUDGE_SYSTEM, judge_prompt(j, [("A", txt)]), 2)
                v2 = parse(r2.text) if r2 is not None and r2.ok else None
                v2 = v2.get("A") if isinstance(v2, dict) else None
                ok2 = isinstance(v2, dict) and v2.get("same_function") is True and v2.get("request_specific") is False
                rec["judge"][lib].update({"confirm_verdict": v2, "pass_first": False, "pass": bool(ok2)})
        rec["status"] = "generated"
        return rec

    t0 = time.time()
    with cf.ThreadPoolExecutor(a.workers) as px:
        recs = list(px.map(one, jobs))
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    libs = {}
    for lib, desc_ in (("L1", "structured description written from the original description + schema only (no error feedback)"),
                       ("L2", "generic plain-prose rewrite from the original description + schema only (no error feedback), length-matched to L3"),
                       ("L3", "single error-driven rewrite from optimization-set (O) errors of the frozen base model")):
        ents = []
        for r in recs:
            e = {"name": r["name"], "description_orig": r["description_orig"], "chars_orig": len(r["description_orig"])}
            t = r.get(lib)
            if r["status"] != "generated":
                e.update(status=r["status"], description=r["description_orig"])
            elif not t:
                e.update(status=f"unchanged_{lib}_rule_failed", description=r["description_orig"])
            elif not r["judge"].get(lib, {}).get("pass"):
                e.update(status="reverted_judge", description=r["description_orig"], rejected_text=t, judge=r["judge"].get(lib))
            else:
                e.update(status="modified", description=t, judge=r["judge"][lib])
            e["chars_new"] = len(e["description"])
            ents.append(e)
        libs[lib] = {"library": lib, "decision": "D-097", "definition": desc_, "optimizer": MODEL, "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                     "jobs_sha256": hashlib.sha256(Path(a.jobs).read_bytes()).hexdigest(), "smoke": a.smoke is not None,
                     "n_modified": sum(e["status"] == "modified" for e in ents), "entries": ents}
        (out / f"{lib}.json").write_text(json.dumps(libs[lib], indent=1) + "\n")
    led.run["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    led.run["wall_s"] = round(time.time() - t0, 1)
    led.run["tools"] = len(jobs)
    led.run["budget_stopped"] = led.stopped
    led.save()
    summ = {"tools": len(jobs), "wall_s": led.run["wall_s"], "cost_usd_this_run": led.run["cost_usd"], "total_spent_usd": led.run["total_spent_all_runs_usd"],
            "budget_stopped": led.stopped, **{f"{lib}_modified": libs[lib]["n_modified"] for lib in libs},
            "status": {s: sum(r["status"] == s for r in recs) for s in {r["status"] for r in recs}}}
    (out / "generation_summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps(summ))
    return 0 if not led.stopped else 3


if __name__ == "__main__":
    sys.exit(main())
