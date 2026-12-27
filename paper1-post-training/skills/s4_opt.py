"""S4 (D-101): S4-A failure collection and S4-C model-specific optimization on the shared 7B (target = optimizer).

  .venv/bin/python paper1-post-training/skills/s4_opt.py a     # P0 on O2m (feedback) and V2g (validation) + failure analysis
  .venv/bin/python paper1-post-training/skills/s4_opt.py opt   # Q1, Q2, Q3 (gated, 3 rounds x 3 candidates), Q-Control; V2g evals

Registered in reports/S4_model_specific_preregistration.md and hashed in results/S4_freeze.json before any candidate
prompt existed. Feedback = O2m errors only; the gate = V2g (request-disjoint from O2m); UTRB-v1 / confirm3 are never read.
"""
from __future__ import annotations

import collections
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s4_common as K  # noqa: E402
import s1_common as S  # noqa: E402
import s2_gen as G  # noqa: E402

LOG = K.ROOT / "results/S4_optimization_log.json"
FAIL = K.ROOT / "results/S4A_failure_analysis.json"
VAL = K.RUNS / "val"
GATE = {"joint_min_gain": 0.5, "nocall_acc_max_drop": 1.0, "correct_tool_max_drop": 1.0, "forced_choice_max_drop": 1.0,
        "missed_call_max_rise": 1.0, "invalid_max_rise": 0.5}
ROUNDS, PER_ROUND = 3, 3
CATS = ("unnecessary_call", "missed_call", "wrong_tool_similar", "wrong_tool_other", "invalid_output")
CAT_TEXT = {"unnecessary_call": "the router called a tool although no listed tool fits the request (the answer should have been NO_CALL)",
            "missed_call": "the router answered NO_CALL although one listed tool does fit the request",
            "wrong_tool_similar": "the router chose a tool that is similar to the correct one but differs in scope, input or output",
            "wrong_tool_other": "the router chose an unrelated tool instead of the correct one",
            "invalid_output": "the router's answer was not exactly one listed tool name or NO_CALL (an invented or altered name)"}
TASK = ("The router sees: 'Available tools: - name: description ...', then 'User request: ...', then 'Answer with one tool name "
        "from the list or NO_CALL.' This fixed sentence always ends your instructions: \"" + K.PROTOCOL + "\"")
CAP_S = 210 * 60


def items(p):
    return S.rows(p)


def svc(endpoint=K.EP):
    try:
        with urllib.request.urlopen(endpoint + "/health", timeout=10) as r:
            h = r.status
    except Exception:  # noqa: BLE001
        h = None
    try:
        with urllib.request.urlopen(endpoint + "/metrics", timeout=10) as r:
            m = r.read().decode()
        ok = sum(float(l.split()[-1]) for l in m.splitlines() if l.startswith("vllm:request_success_total{"))
    except Exception:  # noqa: BLE001
        ok = None
    return h, ok


class Runner:
    """runs evaluations with health checks, foreign-traffic detection (8 -> 4 workers) and workload accounting"""

    def __init__(self, state):
        self.st = state
        self.workers = state.get("workers", 8)

    def run(self, tag, its, system_text):
        h, ok0 = svc()
        if h != 200:
            time.sleep(20)
            h, ok0 = svc()
        if h != 200:
            raise SystemExit(f"STOP: health {h} before {tag}")
        rows, wall = K.evaluate(its, system_text, self.workers)
        _, ok1 = svc()
        ours = 3 * len(its)
        foreign = (ok1 - ok0 - ours) if (ok0 is not None and ok1 is not None) else None
        sk = sum(r["outcome"] == "skipped" for r in rows)
        p = VAL / f"{tag}.jsonl"
        h_ = K.write_rows(p, rows)
        self.st.setdefault("evals", []).append({"tag": tag, "file": str(p.relative_to(K.ROOT)), "sha256": h_, "items": len(its), "requests": ours,
                                                "wall_s": wall, "workers": self.workers, "foreign_requests": foreign, "skipped": sk,
                                                "system_sha256": K.sha(system_text), "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        if foreign is not None and foreign > 0.02 * ours and self.workers > 4:
            self.workers = 4
            self.st["workers"] = 4
        if sk * 100 > len(its):
            raise SystemExit(f"STOP: {sk} skipped rows in {tag}")
        return rows


def load_state():
    return json.loads(LOG.read_text()) if LOG.exists() else {"decision": "D-101", "gate": GATE, "rounds": ROUNDS, "per_round": PER_ROUND}


def save_state(st):
    LOG.write_text(json.dumps(st, indent=1) + "\n")


def cat_of(e, r):
    return G.categorize(e, r)


def examples(its, rows, cat, n=6):
    by = {e["id"]: e for e in its}
    out, shown = [], set()
    for r in sorted(rows, key=lambda r: hashlib.sha256(r["id"].encode()).hexdigest()):
        e = by[r["id"]]
        if cat_of(e, r) != cat:
            continue
        cand = {c["tool_id"]: c for c in e["candidates"]}
        ch, g = cand.get(r["pred"]), (cand[e["gold"][0]] if e["label"] == "tool" else None)
        chosen = f"{ch['name']}: {ch['description'][:200]}" if ch else ("NO_CALL" if r["pred"] == "NO_CALL" else f"invalid answer '{r.get('raw', '')[:60]}'")
        out.append(f"- request: {e['request'][:300]}\n  router chose: {chosen}\n  correct: " + (f"{g['name']}: {g['description'][:200]}" if g else "NO_CALL (no listed tool fits)"))
        shown |= {x["name"] for x in (ch, g) if x}
        if len(out) >= n:
            break
    return "\n".join(out), shown


def counts(its, rows):
    by = {e["id"]: e for e in its}
    return collections.Counter(c for r in rows if (c := cat_of(by[r["id"]], r)))


# ------------------------------------------------------------------ S4-A
def stage_a():
    st = load_state()
    run = Runner(st)
    o, v = items(K.O2M), items(K.V2G)
    ro = run.run("P0.O2m", o, K.P0)
    rv = run.run("P0.V2g", v, K.P0)
    save_state(st)
    fa = failure_analysis(o, ro, v, rv)
    FAIL.write_text(json.dumps(fa, indent=1) + "\n")
    print(json.dumps({"O2m": fa["q7_O2m"]["summary"], "V2g": fa["q7_V2g_summary"]}, indent=1))


def failure_analysis(o, ro, v, rv):
    by = {e["id"]: e for e in o}

    def block(rows):
        c = counts(o, rows)
        tool = [r for r in rows if r["label"] == "tool"]
        err = lambda xs: round(100 * sum(r["outcome"] not in K.OK for r in xs) / max(1, len(xs)), 2)  # noqa: E731
        amb = [r for r in rows if by[r["id"]]["provenance"].get("flag_ambiguous")]
        nk = collections.defaultdict(list)
        for r in rows:
            if r["label"] == "no_call":
                nk[by[r["id"]]["provenance"].get("nocall_kind")].append(r)
        sim = [r for r in tool if (by[r["id"]]["provenance"].get("max_gold_distractor_cos") or 0) >= 0.70]
        inv = [r for r in rows if r["outcome"] == "invalid_output"]
        return {"summary": K.summary(rows, o), "categories": dict(c),
                "candidate_overload_tool_error_pct": {k: err([r for r in tool if r["k"] == k]) for k in (20, 100)},
                "ambiguous_error_pct": {"ambiguous": err(amb), "n_ambiguous": len(amb), "unambiguous": err([r for r in rows if r not in amb])},
                "similar_distractor_tool_error_pct": {"gold_distractor_cos_ge_0.70": err(sim), "n": len(sim),
                                                      "other": err([r for r in tool if r not in sim])},
                "nocall_error_pct_by_kind": {k: {"n": len(x), "unnecessary_call_pct": err(x)} for k, x in nk.items()},
                "instruction_following": {"invalid": len(inv), "invented_or_altered_name": sum(1 for r in inv if r.get("raw", "").strip() and " " not in r["raw"].strip()),
                                          "extra_text": sum(1 for r in inv if " " in r.get("raw", "").strip()), "examples": [r.get("raw", "")[:60] for r in inv[:10]]}}
    out = {"decision": "D-101", "data": "O2m (optimization feedback); V2g summary only", "q7_O2m": block(ro), "q7_V2g_summary": K.summary(rv, v)}
    h = S.RUNS.parent / "s2/s2P0m.n7sft.R_name.s1_opt.jsonl"
    if h.exists():
        hb = [r for r in S.rows(h) if r["id"] in by]
        out["base15_O2m_historical"] = block(hb)
        out["base15_O2m_historical"]["source"] = str(h.relative_to(K.ROOT))
        rq = {r["id"]: r for r in ro}
        ov = collections.Counter()
        for r in hb:
            w15, w7 = r["outcome"] not in K.OK, rq[r["id"]]["outcome"] not in K.OK
            ov["both_wrong" if w15 and w7 else "only_1.5B_wrong" if w15 else "only_7B_wrong" if w7 else "both_right"] += 1
        out["overlap_q7_vs_base15"] = dict(ov)
    return out


# ------------------------------------------------------------------ S4-C
def body(rules):
    return " ".join(K.P0_SENTS[:-1] + list(rules) + [K.PROTOCOL])


def whole(reply):
    t = K.parse_json(reply, "prompt")
    return (t.rstrip() + " " + K.PROTOCOL) if t else None


def report(o, rows, n_ex=6):
    c = counts(o, rows)
    lines = [f"Evaluated items: {len(rows)}; correct: {sum(r['outcome'] in K.OK for r in rows)}.",
             "Error counts: " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + "."]
    shown = set()
    for cat, _ in c.most_common():
        ex, sh = examples(o, rows, cat, n_ex)
        shown |= sh
        lines.append(f"\n{CAT_TEXT[cat]} ({c[cat]} items). Examples (for understanding only; never copy them):\n{ex}")
    return "\n".join(lines), shown, c


def gate(cand, cur):
    d = {k: round(cand[k] - cur[k], 3) for k in ("joint", "nocall_acc", "correct_tool", "forced_choice", "missed_call", "invalid")}
    ok = (d["joint"] >= GATE["joint_min_gain"] and d["nocall_acc"] >= -GATE["nocall_acc_max_drop"] and d["correct_tool"] >= -GATE["correct_tool_max_drop"]
          and d["forced_choice"] >= -GATE["forced_choice_max_drop"] and d["missed_call"] <= GATE["missed_call_max_rise"] and d["invalid"] <= GATE["invalid_max_rise"])
    return ok, d


def save_prompt(name, text):
    K.PR.mkdir(parents=True, exist_ok=True)
    (K.PR / f"{name}.txt").write_text(text)


def stage_opt():
    t_start = time.time()
    st = load_state()
    run = Runner(st)
    o, v = items(K.O2M), items(K.V2G)
    ro, rv = S.rows(VAL / "P0.O2m.jsonl"), S.rows(VAL / "P0.V2g.jsonl")
    p0v = K.summary(rv, v)
    st["P0_V2g"] = p0v
    gl, wl = st.setdefault("generation", []), st.setdefault("optimizer_calls", [])
    rep, shown, cnt = report(o, ro, 8)
    # ---------------- Q1: one whole-prompt rewrite from 7B P0's O2m errors (one pass, no gate)
    q1, _ = K.generate(f"{TASK}\n\nCurrent system prompt:\n{K.P0}\n\nRouting errors of the router with this prompt on optimization data:\n{rep}\n\n"
                       "Write ONE improved system prompt: general decision rules that would prevent these kinds of errors without causing "
                       "the opposite error (for example, fewer unnecessary calls must not cause missed calls). Be concise: at most about "
                       "seven short sentences. Do not include the fixed final sentence. Reply as JSON: {\"prompt\": \"...\"}",
                       whole, K.BUDGET["Q1"], "Q1", K.GEN["seed0"], shown, gl, wl)
    # ---------------- Q2: concise 7B-specific routing skill from the failure-category statistics only (no examples)
    stats = "; ".join(f"{CAT_TEXT[k]}: {cnt.get(k, 0)}" for k in CATS)
    q2, _ = K.generate(f"{TASK}\n\nOn optimization data ({len(ro)} items) this router's error counts were: {stats}.\n\n"
                       "Write a concise routing skill for this router: four to six short, general decision rules that address its most "
                       "frequent errors, as one paragraph. Do not include the fixed final sentence. Reply as JSON: {\"prompt\": \"...\"}",
                       whole, K.BUDGET["Q2"], "Q2", K.GEN["seed0"] + 100, (), gl, wl)
    for name, text in (("Q1", q1), ("Q2", q2)):
        st.setdefault("arms", {})[name] = {"system_text": text, "tokens": K.ntok(text) if text else None, "sha256": K.sha(text) if text else None}
        if text:
            save_prompt(name, text)
    save_state(st)
    # ---------------- Q3: validation-gated iterative optimization (start = P0; one added rule per candidate)
    rules, cur_text, cur_v, cur_o = [], K.P0, p0v, ro
    cur_vrows = {r["id"]: r for r in rv}
    hist = st.setdefault("q3_rounds", [])
    for rnd in range(1, ROUNDS + 1):
        if time.time() - t_start > CAP_S:
            hist.append({"round": rnd, "skipped": "time cap"})
            break
        _, _, c = report(o, cur_o, 6)
        targets = [k for k, _ in c.most_common() if k in CATS][:PER_ROUND]
        rr = {"round": rnd, "start_sha256": K.sha(cur_text), "start_tokens": K.ntok(cur_text), "start_V2g": cur_v, "targets": targets,
              "O2m_error_counts": dict(c), "candidates": []}
        best = None
        for j, cat in enumerate(targets):
            ex, sh = examples(o, cur_o, cat, 6)
            label = f"Q3.r{rnd}.c{j + 1}.{cat}"

            last_rule = {"text": None}

            def build(reply, rules=rules, last_rule=last_rule):
                rl = K.parse_json(reply, "rule")
                if not rl or not K.BUDGET["Q3_rule"][0] <= K.ntok(rl) <= K.BUDGET["Q3_rule"][1]:
                    return None
                last_rule["text"] = rl
                return body(rules + [rl])
            user = (f"{TASK}\n\nCurrent system prompt:\n{cur_text}\n\nOn optimization data, a frequent error type of the router with this "
                    f"prompt ({c[cat]} items): {CAT_TEXT[cat]}.\nExamples (for understanding only; never copy them):\n{ex}\n\n"
                    "Propose ONE additional general decision rule (one or two short sentences, at most about forty words) that would "
                    "prevent this kind of error without causing the opposite error. It will be inserted before the fixed final sentence. "
                    "Reply as JSON: {\"rule\": \"...\"}")
            text, h = K.generate(user, build, K.BUDGET["Q3"], label, K.GEN["seed0"] + 300 + 10 * rnd + j, sh, gl, wl)
            cd = {"label": label, "target": cat, "generated": text is not None, "attempts": len(h)}
            if text:
                rv_ = run.run(label, v, text)
                sv_ = K.summary(rv_, v)
                ok, d = gate(sv_, cur_v)
                ra = {r["id"]: r for r in rv_}
                cd.update(system_text=text, rule=last_rule["text"], tokens=K.ntok(text), sha256=K.sha(text), V2g=sv_, delta_vs_current=d,
                          passes_gate=ok, fixed_vs_current=sum(ra[i]["outcome"] in K.OK and cur_vrows[i]["outcome"] not in K.OK for i in ra),
                          broken_vs_current=sum(ra[i]["outcome"] not in K.OK and cur_vrows[i]["outcome"] in K.OK for i in ra))
                if ok and (best is None or sv_["joint"] > best[1]["joint"]):
                    best = (cd, sv_, text, rv_)
            rr["candidates"].append(cd)
            save_state(st)
        if best:
            cd, sv_, text, brows = best
            cd["accepted"] = True
            cur_vrows = {r["id"]: r for r in brows}
            rules = rules + [cd["rule"]]
            cur_text, cur_v = text, sv_
            rr["accepted"] = cd["label"]
            if rnd < ROUNDS:
                cur_o = run.run(f"Q3.v{rnd}.O2m", o, cur_text)   # feedback for the next round: the new version's O2m errors
        else:
            rr["accepted"] = None
        hist.append(rr)
        save_state(st)
    st["arms"]["Q3"] = {"system_text": cur_text, "tokens": K.ntok(cur_text), "sha256": K.sha(cur_text), "accepted_rules": rules,
                        "equals_P0": cur_text == K.P0}
    save_prompt("Q3", cur_text)
    # ---------------- Q-Control: generic rewrite of P0, length-matched to the final Q3
    n3 = K.ntok(cur_text)
    tol = max(12, round(0.10 * n3))
    band = (max(20, n3 - tol), n3 + tol)
    qc, _ = K.generate(f"{TASK}\n\nCurrent system prompt:\n{K.P0}\n\nRewrite it so that it is clearer while keeping exactly the same decision "
                       f"policy. Do not add new decision criteria or rules that the current prompt does not contain. Length: about "
                       f"{round(len(cur_text) * 0.95)} characters including the fixed final sentence. Do not include the fixed final sentence. "
                       "Reply as JSON: {\"prompt\": \"...\"}", whole, band, "Q-Control", K.GEN["seed0"] + 200, (), gl, wl)
    st["arms"]["QC"] = {"system_text": qc, "tokens": K.ntok(qc) if qc else None, "sha256": K.sha(qc) if qc else None, "band": band}
    if qc:
        save_prompt("QC", qc)
    save_state(st)
    # ---------------- validation results of the one-shot arms and the transfer arm (reported; no selection)
    p3 = (K.ROOT / "paper1-post-training/skills/prompts/P3.txt").read_text()
    for name, text in (("Q1", q1), ("Q2", q2), ("QC", qc), ("P3T", p3), ("Q3final", cur_text)):
        if text and not (name == "Q3final" and cur_text == K.P0):
            tag = f"{name}.V2g"
            prior = [e for e in st["evals"] if e["system_sha256"] == K.sha(text) and e["items"] == len(v)]
            rws = S.rows(K.ROOT / prior[0]["file"]) if prior else run.run(tag, v, text)
            st.setdefault("validation", {})[name] = K.summary(rws, v)
    st["validation"]["P0"] = p0v
    st["opt_wall_s"] = round(time.time() - t_start, 1)
    save_state(st)
    print(json.dumps({"Q3_rounds": [(r["round"], r.get("accepted"), [(c["label"], c.get("passes_gate")) for c in r.get("candidates", [])]) for r in hist],
                      "arms": {k: v_["tokens"] for k, v_ in st["arms"].items()}}, indent=1))


if __name__ == "__main__":
    {"a": stage_a, "opt": stage_opt}[sys.argv[1]]()
