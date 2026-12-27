"""S2 pilot (D-099): generation of the agent-side routing prompts with Kimi K3.1, content checks, error reports.

  .venv/bin/python paper1-post-training/skills/s2_gen.py p1p2                     # before the window (no model errors)
  .venv/bin/python paper1-post-training/skills/s2_gen.py p3 --preds <O2m P0 base rows>   # in the window
  .venv/bin/python paper1-post-training/skills/s2_gen.py smoke                    # N2-dev-based smoke test; discarded

Every Kimi call goes through s2_kimi_call.py (Bedrock venv; ledger + $25 cap). Outputs (tracked; agent-side text
only, no request text): paper1-post-training/skills/prompts/{P1,P2,P3}.txt, P1_skill.json, generation_log.json.
Error reports use ONLY the optimization subset O2m (never V2, UTRB-v1, confirm2 or confirm3).
Content checks (any failure -> retry with the failure named, at most 2 retries):
  system prompt within 300 +- 30 Qwen2.5 tokens; no identifier-like registry tool name (contains '_' or '.' or a digit);
  no tool name of any shown example; no word 5-gram from an O2 / V2 / UTRB-v1 request or a registry description
  (5-grams of P0 and of the format rule are allowed); no digit; no double-quoted string except NO_CALL; no positive instruction to
  explain or reason in the output (e.g. 'step by step', 'explain why'; negations such as 'do not explain' are allowed); the fixed output-format rule is appended last.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s2_prompt as P  # noqa: E402

ROOT = S.ROOT
S2D = S.PT / "s2"
PROMPTS = ROOT / "paper1-post-training/skills/prompts"
BEDROCK_PY = ROOT.parent.parent / "model-serving/bedrock-runtime/.venv/bin/python"
CAP = 25.0
BAND = (270, 330)
MODULES = [("M1", "Is a tool needed?", "decide whether any external tool is needed at all; requests answerable from general knowledge, chit-chat, or with no fitting tool get NO_CALL"),
           ("M2", "Understand the intent", "identify the requested action and its object: what must be done, to what"),
           ("M3", "Compare candidates", "compare each candidate's described capability with that action and object"),
           ("M4", "Similar tools", "separate functionally similar tools by scope, input type and granularity"),
           ("M5", "Reject poor fits", "reject tools that only share keywords, cover a different domain, or need inputs the request lacks"),
           ("M6", "Final check", "before answering, check that the chosen tool can do the whole request; otherwise answer NO_CALL")]
CAT_MODULE = {"unnecessary_call": "M1", "missed_call": "M6", "wrong_tool_similar": "M4", "wrong_tool_other": "M3"}
FILL = ["M5", "M2", "M3", "M4", "M1", "M6"]

GEN_SYSTEM = ("You write the agent-owned routing instructions (the system prompt) of a tool router. The router is a small "
              "1.5B-parameter language model. It receives a user request and a list of candidate tools (name: description) "
              "written by third parties, which you cannot change, and must answer with exactly one tool name or NO_CALL, in "
              "a single short answer with no explanation. Your instructions must be general decision rules that work for "
              "any catalogue: never mention specific tools, tool names, requests, people, places, numbers or quoted values; "
              "plain English; short sentences a small model can follow. Reply with JSON only.")


# ------------------------------------------------------------------ content checks
@lru_cache(None)
def _tok():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(str(ROOT / "data/raw/qwen25_1p5b_tokenizer"))


def ntok(text):
    return len(_tok()(text)["input_ids"])


@lru_cache(None)
def _forbidden():
    reg = [json.loads(l) for l in open(S.PROC / "registry.jsonl")]
    names = {t["name"].lower() for t in reg if re.search(r"[_.0-9]", t["name"])}
    g = set()
    for f in (S2D / "O2.jsonl", S2D / "V2.jsonl"):
        for e in S.rows(f):
            g |= S.ngrams(e["request"])
    for e in S.utrb_items():
        g |= S.ngrams(e["request"])
    for t in reg:
        g |= S.ngrams(t["description"])
    g -= S.ngrams(P.P0) | S.ngrams(P.FORMAT_RULE)
    return names, g


def check(system_text, shown_names=()):
    names, grams = _forbidden()
    probs = []
    n = ntok(system_text)
    if not BAND[0] <= n <= BAND[1]:
        probs.append(f"the whole prompt is {n} tokens; it must be between {BAND[0]} and {BAND[1]} tokens (about {round(len(system_text) * BAND[0] / n)}-{round(len(system_text) * BAND[1] / n)} characters)")
    low = system_text.lower()
    hit = [w for w in re.findall(r"[a-z0-9_.]+", low) if w in names] + [nm for nm in shown_names if nm.lower() in low]
    if hit:
        probs.append(f"mentions a specific tool name ('{hit[0]}')")
    lk = sorted(S.ngrams(system_text) & grams)
    if lk:
        probs.append(f"copies a phrase from a request or tool description ('{lk[0]}')")
    if re.search(r"\d", re.sub(r"(?m)^\d+\. ", "", system_text)):   # the modular layout's own section numbers are allowed
        probs.append("contains a digit")
    q = [x for x in re.findall(r"[\"“”]([^\"“”]{1,60})[\"“”]", system_text) if x != "NO_CALL"]
    if q:
        probs.append(f"contains a quoted value ('{q[0]}')")
    sents = [x for x in re.split(r"(?<=[.;:!?])\s+|\n+", low) if not re.search(r"\b(do not|don't|never|no|not|without|must not)\b", x)]
    if re.search(r"step by step|think aloud|think out loud|show your|explain (your|why|the reason)|justify (your|the)|your reasoning|reasoning:|first write|write (out|down) (your|the)", " ".join(sents)):
        probs.append("asks for explanation or reasoning in the answer (the answer must be only a tool name or NO_CALL)")
    return probs


# ------------------------------------------------------------------ Kimi
def kimi(kind, user, label):
    with tempfile.TemporaryDirectory() as d:
        rq, rs = Path(d) / "rq.json", Path(d) / "rs.json"
        rq.write_text(json.dumps({"kind": kind, "label": label, "system": GEN_SYSTEM, "user": user}))
        subprocess.run([str(BEDROCK_PY), str(ROOT / "paper1-post-training/skills/s2_kimi_call.py"), "--request", str(rq), "--response", str(rs),
                        "--cap-usd", str(CAP)], check=False)
        r = json.loads(rs.read_text()) if rs.exists() else {"ok": False, "error_type": "no_response"}
    if not r.get("ok"):
        return None, r.get("error_type")
    m = re.search(r"\{.*\}", r.get("text") or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None, None
    except json.JSONDecodeError:
        return None, "bad_json"


def generate(kind, user, build, label, shown_names=(), retries=2, log=None):
    """build(json_reply) -> full system text (or None); returns (system_text, attempts_log)"""
    msg, hist = user, []
    for att in range(retries + 1):
        d, err = kimi(kind, msg, label)
        if err == "budget_stop":
            hist.append("budget_stop")
            break
        text = build(d) if d else None
        probs = check(text, shown_names) if text else [f"no usable JSON ({err or 'missing fields'})"]
        hist.append({"attempt": att + 1, "problems": probs, "tokens": ntok(text) if text else None})
        if not probs:
            if log is not None:
                log.append({"kind": kind, "label": label, "attempts": hist})
            return text, hist
        msg = user + "\n\nYour previous answer was rejected: " + "; ".join(probs) + ". Write a corrected answer."
    if log is not None:
        log.append({"kind": kind, "label": label, "attempts": hist})
    return None, hist


# ------------------------------------------------------------------ error reports (O2m only)
@lru_cache(None)
def _emb():
    E = {}
    for f in (S.PROC / "embeddings.npz", S.PT / "n2_embeddings.npz"):
        d = np.load(f, allow_pickle=False)
        V = d["vectors"].astype(np.float32)
        V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
        E.update(zip(json.loads(str(d["texts"])), V))
    return E


def categorize(e, r):
    o = r["outcome"]
    if o in ("unnecessary_call", "missed_call", "invalid_output"):
        return o
    if o != "wrong_tool":
        return None
    E = _emb()
    by = {c["tool_id"]: c for c in e["candidates"]}
    g, c = by[e["gold"][0]], by.get(r["pred"])
    a, b = E.get(f"{g['name']}: {g['description']}"), E.get(f"{c['name']}: {c['description']}") if c else None
    return "wrong_tool_similar" if a is not None and b is not None and float(a @ b) >= 0.70 else "wrong_tool_other"


def error_report(items_file, preds, n_ex=8):
    items = {e["id"]: e for e in S.rows(items_file)}
    cats, ex = collections.Counter(), collections.defaultdict(list)
    lab = collections.Counter(e["label"] for e in items.values())
    shown = set()
    for r in sorted(preds, key=lambda r: hashlib.sha256(r["id"].encode()).hexdigest()):
        e = items[r["id"]]
        c = categorize(e, r)
        if c is None:
            continue
        cats[c] += 1
        if c != "invalid_output" and len(ex[c]) < n_ex:
            by = {x["tool_id"]: x for x in e["candidates"]}
            ch = by.get(r["pred"])
            g = by[e["gold"][0]] if e["label"] == "tool" else None
            ex[c].append({"request": e["request"][:300], "chosen": f"{ch['name']}: {ch['description'][:200]}" if ch else "NO_CALL",
                          "correct": f"{g['name']}: {g['description'][:200]}" if g else "NO_CALL (no listed tool fits)"})
            shown |= {x["name"] for x in (ch, g) if x}
    n_ok = sum(r["outcome"] in ("correct_tool", "correct_no_call") for r in preds)
    txt = [f"Evaluated items: {len(preds)} ({lab['tool']} need a tool, {lab['no_call']} need NO_CALL); correct: {n_ok}.",
           "Error counts: " + ", ".join(f"{k} {v}" for k, v in cats.most_common()) + "."]
    names = {"unnecessary_call": "Called a tool although no listed tool fits (should be NO_CALL)", "missed_call": "Answered NO_CALL although a listed tool fits",
             "wrong_tool_similar": "Chose a tool similar to the correct one", "wrong_tool_other": "Chose an unrelated tool"}
    for c, xs in ex.items():
        txt.append(f"\n{names[c]} ({cats[c]} items). Examples (for understanding only; never copy them):")
        txt += [f"- request: {x['request']}\n  router chose: {x['chosen']}\n  correct: {x['correct']}" for x in xs]
    summ = {"items": len(preds), "correct": n_ok, "categories": dict(cats)}
    return "\n".join(txt), summ, shown


# ------------------------------------------------------------------ the three one-shot arms
TASK = ("The router sees: 'Available tools: - name: description ...', then 'User request: ...', then 'Answer with one tool name "
        "from the list or NO_CALL.' A fixed final sentence will be appended to your text: \"" + P.FORMAT_RULE + "\"")
LEN = "Length: about 1,350 to 1,550 characters in total."


def skill_from(d):
    try:
        mods = [{"id": m["id"], "title": m["title"].strip(), "text": " ".join(m["text"].split())} for m in d["modules"]]
    except (KeyError, TypeError, AttributeError):
        return None
    if [m["id"] for m in mods] != [m[0] for m in MODULES]:
        return None
    return {"preamble": " ".join(str(d.get("preamble", "You route user requests to tools.")).split()), "modules": mods}


def p1_user():
    spec = "\n".join(f"- {i} \"{t}\": {p}" for i, t, p in MODULES)
    return (f"{TASK}\n\nWrite a routing skill made of exactly these six modules, in this order, each one to three short sentences "
            f"of general decision rules:\n{spec}\n{LEN}\nReply as JSON: "
            '{"preamble": "...", "modules": [{"id": "M1", "title": "...", "text": "..."}, ...]}')


def p2_user():
    return (f"{TASK}\n\nCurrent system prompt:\n{P.P0}\n\nRewrite it so that it is clearer and more detailed while keeping exactly "
            "the same decision policy. Do not add new decision criteria or rules that the current prompt does not contain. "
            f"{LEN}\nReply as JSON: " + '{"prompt": "..."}')


def p3_user(report):
    return (f"{TASK}\n\nCurrent system prompt:\n{P.P0}\n\nRouting errors of the router with this prompt on optimization data:\n{report}\n\n"
            "Write ONE improved system prompt: general decision rules that would prevent these kinds of errors without causing the "
            f"opposite error (for example, fewer unnecessary calls must not cause missed calls). {LEN}\nReply as JSON: " + '{"prompt": "..."}')


def whole(d):
    t = d.get("prompt") if isinstance(d, dict) else None
    return " ".join(str(t).split()) + "\n\n" + P.FORMAT_RULE if t else None


def save(name, text):
    PROMPTS.mkdir(parents=True, exist_ok=True)
    (PROMPTS / f"{name}.txt").write_text(text)
    return {"file": f"paper1-post-training/skills/prompts/{name}.txt", "sha256": hashlib.sha256(text.encode()).hexdigest(), "tokens": ntok(text), "chars": len(text)}


def log_update(key, val):
    p = PROMPTS / "generation_log.json"
    d = json.loads(p.read_text()) if p.exists() else {"decision": "D-099"}
    d[key] = val
    p.write_text(json.dumps(d, indent=1) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["p1p2", "p3", "smoke"])
    ap.add_argument("--preds")
    a = ap.parse_args()
    if a.cmd == "smoke":
        dev = S.PT / "n2/dev.jsonl"
        preds = [r for r in S.rows(ROOT / "results/pt_runs/n4/n2dev.n3sft.R_name.dev.jsonl")][:400]
        rep, summ, shown = error_report(dev, preds)
        text, hist = generate("smoke", p3_user(rep), whole, "smoke", shown)
        print(json.dumps({"ok": text is not None, "attempts": hist, "tokens": ntok(text) if text else None}, indent=1))
        return 0 if text else 1
    log = []
    if a.cmd == "p1p2":
        sk = {}

        def b1(d):
            s = skill_from(d)
            if s:
                sk["s"] = s
            return P.assemble(s, "modular") if s else None
        t1, _ = generate("P1", p1_user(), b1, "P1", log=log)
        t2, _ = generate("P2", p2_user(), whole, "P2", log=log)
        if not (t1 and t2):
            print(json.dumps(log, indent=1))
            return 1
        (PROMPTS / "P1_skill.json").parent.mkdir(parents=True, exist_ok=True)
        (PROMPTS / "P1_skill.json").write_text(json.dumps(dict(sk["s"], version="P1", parent=None), indent=1) + "\n")
        log_update("P1", dict(save("P1", t1), attempts=log[0]["attempts"]))
        log_update("P2", dict(save("P2", t2), attempts=log[1]["attempts"]))
        save("P0", P.P0)
        print(json.dumps({"P1_tokens": ntok(t1), "P2_tokens": ntok(t2)}))
        return 0
    preds = [r for r in S.rows(a.preds)]
    rep, summ, shown = error_report(S2D / "O2m.jsonl", preds)
    t3, hist = generate("P3", p3_user(rep), whole, "P3", shown, log=log)
    if not t3:
        print(json.dumps(log, indent=1))
        return 1
    log_update("P3", dict(save("P3", t3), attempts=hist, error_summary=summ))
    print(json.dumps({"P3_tokens": ntok(t3), "errors": summ}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
