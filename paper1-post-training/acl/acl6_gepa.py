"""Paper 1 ACL Tier 3 (D-109): corrected, model-specific GEPA (official gepa 0.1.4) for the 1.5B / 2B routers. Inference only.

  .venv-gepa/bin/python paper1-post-training/acl/acl6_gepa.py check                 # offline: render identity + validator unit checks
  .venv-gepa/bin/python paper1-post-training/acl/acl6_gepa.py smoke <fam>           # dev-only smoke test (<= 150 metric calls)
  .venv-gepa/bin/python paper1-post-training/acl/acl6_gepa.py run <fam> <seed>      # registered run (budget below)

fam: q = Qwen2.5-1.5B-Instruct (served as t3_q), g = Granite 3.1 2B Instruct (served as t3_g), both on the target endpoint
(tunnel 18100). Reflection LM: Qwen2.5-7B-Instruct, served by THIS project inside the maintenance window as "reflector"
(tunnel 18101; vLLM on-the-fly FP8 weight quantization so that the 2B target fits beside it on the 24 GB card).

Corrections relative to E2 (D-103; reports/ACL6_prompt_optimizer_audit.md):
  1. Reflection meta-prompt: the E2 paragraph's phrase "a fixed final sentence saying so is appended to the instruction
     automatically" (which led the 7B to tell the router to append "This is the selected tool.") is removed. The new
     paragraph says the answer is exactly one identifier or NO_CALL and that the instruction must not mention, add to or
     change the answer format at all; the fixed protocol sentence is appended by this code, never by the model.
  2. A format validator rejects any candidate that asks for additional output (append / followed by / add, include, write
     or output a sentence, phrase, explanation, reason, label, confidence ...; the E2 sentence itself).
  3. Model-specific: the target is the 1.5B / 2B router itself, rendered with its own chat template.
  4. Tie-breaking: E2's binary score made 76 % of proposals tie on GEPA's 3-item minibatch. The score here is
     0.9 * correct + 0.1 * P(correct call decision) from the first-token call / no-call probabilities, and the minibatch is 6.
  5. A larger reflection context (8,192 tokens instead of 4,096).
Feedback set = data/processed/pt/acl6/opt.jsonl; GEPA's D_pareto = pareto.jsonl. sel / cal / holdout are never read here.
"""
from __future__ import annotations

import json
import re
import sys
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "paper1-post-training/skills"), str(ROOT / "paper1-post-training/eval"), str(ROOT / "paper1-tool-routing")]
import e2_common as E  # noqa: E402
import s1_common as S  # noqa: E402
import s2_prompt as S2P  # noqa: E402
import s4_common as K  # noqa: E402
from pt_eval import post  # noqa: E402
from routing import conditions as C  # noqa: E402
from routing.core import outcome  # noqa: E402

D6 = ROOT / "data/processed/pt/acl6"
RUNS = ROOT / "results/pt_runs/acl6"
FAM = {"q": {"served": "t3_q", "tok": ROOT / "data/raw/qwen25_1p5b_tokenizer"},
       "g": {"served": "t3_g", "tok": ROOT / "data/raw/granite31_2b_tokenizer"}}
TARGET_EP, REFLECT_EP, REFLECT_MODEL = "http://127.0.0.1:18100", "http://127.0.0.1:18101", "reflector"
PROTOCOL, SEED_COMPONENT, P0 = E.PROTOCOL, E.SEED_COMPONENT, K.P0
COMPONENT = E.COMPONENT
BAND = (40, 400)                      # tokens of the whole rendered system message (P0 = 81)
BUDGET = {"max_metric_calls": 3000, "wall_s": 40 * 60}
SMOKE = {"max_metric_calls": 150, "wall_s": 12 * 60}
REFLECT = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "max_tokens": 1024, "context": 8192}
WORKERS = 16
CFG = {"candidate_selection_strategy": "pareto", "frontier_type": "instance", "reflection_minibatch_size": 6,
       "module_selector": "round_robin", "use_merge": False, "skip_perfect_score": True, "perfect_score": 1.0,
       "acceptance_criterion": "strict_improvement", "batch_sampler": "epoch_shuffled", "cache_evaluation": False,
       "raise_on_exception": False}

ACL6_PARAGRAPH = ("Read all the assistant responses and the corresponding feedback. Identify the general decision rules that would "
                  "have produced the correct answers, and include them in the instruction. The instruction must work for any user "
                  "request and any list of tools: do not copy or paraphrase any example, request, tool name, tool description, "
                  "number or quoted value, and do not include examples. The assistant's whole answer is exactly one tool "
                  "identifier from the list, or the word NO_CALL, and nothing else. Do not mention the answer format in the "
                  "instruction and do not ask the assistant to add, append or write any other word, sentence, label, "
                  "explanation or punctuation; write only guidance on how to decide. Keep the instruction under about 250 words.")
assert "appended" not in ACL6_PARAGRAPH and "final sentence" not in ACL6_PARAGRAPH


def reflection_template():
    from gepa.strategies.instruction_proposal import InstructionProposalSignature as IPS
    d = IPS.default_prompt_template
    assert d.count(E.DEFAULT_PARAGRAPH) == 1
    return d.replace(E.DEFAULT_PARAGRAPH, ACL6_PARAGRAPH)


# ------------------------------------------------------------------ rendering
@lru_cache(None)
def tokenizer(fam):
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(str(FAM[fam]["tok"]))


def render(fam, ex, system_text):
    tok = tokenizer(fam)
    return C.render(tok, ex, "R_name") if system_text == P0 else S2P.render_s2(tok, ex, system_text)


def system_text(candidate):
    return E.normalize(candidate[COMPONENT]) + " " + PROTOCOL


# ------------------------------------------------------------------ validator (format + leakage + size)
_NEG = re.compile(r"\b(do not|don't|never|no|not|without|nothing|must not|avoid)\b")
_EXTRA = [re.compile(p) for p in (
    r"\bappend", r"\bfollowed by\b", r"this is the selected tool", r"\bfinal sentence\b",
    r"\b(add|include|write|output|state|provide|give|print|return|end with|finish with)\b[^.;:]{0,50}\b(sentence|phrase|explanation|"
    r"reason|reasoning|justification|label|confidence|note|comment|summary|rationale|word)s?\b",
    r"\b(answer|output|response|reply)\b[^.;:]{0,30}\b(and|plus|then|together with)\b[^.;:]{0,30}\b(sentence|explanation|reason|justification)")]


@lru_cache(None)
def _opt_grams():
    g = set()
    for f in ("opt.jsonl", "pareto.jsonl"):
        for e in S.rows(D6 / f):
            g |= S.ngrams(e["request"])
            for c in e["candidates"]:
                g |= S.ngrams(c["description"])
    return g - S.ngrams(P0)


def format_violations(component):
    """a sentence asks for extra output if an _EXTRA pattern matches and no negation occurs in the 30 characters before the
    match (so 'do not add an explanation' passes; 'answer X, followed by "..." Do not explain' does not)"""
    out = []
    for sent in re.split(r"(?<=[.;:!?])[\"”']?\s+|\n+", component.lower()):
        if not sent.strip():
            continue
        for p in _EXTRA:
            hit = next((m for m in p.finditer(sent) if not _NEG.search(sent[max(0, m.start() - 30):m.start()])), None)
            if hit:
                out.append(f"asks for output beyond one identifier or NO_CALL ('{sent.strip()[:80]}')")
                break
    return out


def check(text):
    """E2 checks (registry identifier names, 5-grams of S2 / UTRB requests and registry descriptions, digits, quoted values,
    reasoning requests, shown names, protocol once, duplicate sentences) with the ACL-6 band, plus 5-grams of the ACL-6
    opt / pareto requests and descriptions, plus the format validator on the agent-written part"""
    probs = E.check(text, BAND)
    lk = sorted(S.ngrams(text) & _opt_grams())
    if lk:
        probs.append(f"copies a phrase from an optimization example ('{lk[0]}')")
    comp = text.replace(PROTOCOL, " ")
    probs += format_violations(comp)
    return probs


# ------------------------------------------------------------------ target evaluation
def eval_item(fam, ex, text):
    p = render(fam, ex, text)
    t0 = time.perf_counter()
    r = post(TARGET_EP + "/v1/completions", {"model": FAM[fam]["served"], "prompt": p, "max_tokens": 32, "temperature": 0, "top_p": 1,
                                             "seed": 42, "logprobs": 20})
    lat = time.perf_counter() - t0
    row = {"id": ex["id"], "label": ex["label"], "k": ex["k"]}
    if "error" in r:
        return dict(row, pred="SKIPPED", outcome="skipped", raw="", latency_a=round(lat, 4))
    ch = r["choices"][0]
    top = (ch.get("logprobs") or {}).get("top_logprobs") or [None]
    pc, pn, _ = C.first_token_probs(top[0], ex, "R_name")
    pred = C.parse_greedy(ch["text"], ex, "R_name")
    u = r.get("usage") or {}
    return dict(row, raw=ch["text"][:120], pred=pred, outcome=outcome(pred, ex), p_call=pc, p_nc=pn, n_prompt=u.get("prompt_tokens"),
                n_out=u.get("completion_tokens"), latency_a=round(lat, 4))


def score(row):
    ok = 1.0 if row["outcome"] in K.OK else 0.0
    pc, pn = row.get("p_call"), row.get("p_nc")
    pd = 0.0
    if pc is not None and pn is not None and (pc + pn) > 0:
        pd = (pn if row["label"] == "no_call" else pc) / (pc + pn)
    return 0.9 * ok + 0.1 * pd


class Adapter:
    propose_new_texts = None

    def __init__(self, fam, ledger, rows_ledger):
        self.fam, self.ledger, self.rows_ledger, self.n, self.stop_reason = fam, ledger, rows_ledger, 0, None

    def evaluate(self, batch, candidate, capture_traces=False):
        import concurrent.futures as cf
        from gepa.core.adapter import EvaluationBatch
        text = system_text(candidate)
        sh = K.sha(text)
        probs = check(text)
        t0 = time.time()
        if probs:
            rows = [{"id": ex["id"], "pred": "REJECTED", "outcome": "constraint_violation", "label": ex["label"]} for ex in batch]
            scores = [0.0] * len(batch)
        else:
            with cf.ThreadPoolExecutor(min(WORKERS, len(batch))) as pool:
                rows = list(pool.map(lambda ex: eval_item(self.fam, ex, text), batch))
            scores = [score(r) for r in rows]
        self.n += 1
        for r in rows:
            self.rows_ledger.write(dict(r, system_sha256=sh, call=self.n))
        sk = sum(r["outcome"] == "skipped" for r in rows)
        self.ledger.write({"kind": "evaluate", "call": self.n, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "system_sha256": sh,
                           "n": len(batch), "capture_traces": capture_traces, "score_sum": round(sum(scores), 4),
                           "correct": sum(r["outcome"] in K.OK for r in rows), "violations": probs, "skipped": sk,
                           "target_requests": 0 if probs else len(batch), "prompt_tokens": sum(r.get("n_prompt") or 0 for r in rows),
                           "completion_tokens": sum(r.get("n_out") or 0 for r in rows), "wall_s": round(time.time() - t0, 2),
                           "system_tokens": K.ntok(text)})
        if sk * 20 > len(batch) and len(batch) >= 20:
            self.stop_reason = f"{sk} skipped rows in one evaluation"
        traj = list(zip(batch, rows)) if capture_traces else None
        return EvaluationBatch(outputs=rows, scores=scores, trajectories=traj)

    def make_reflective_dataset(self, candidate, eval_batch, components_to_update):
        recs, shown = [], set()
        for ex, r in eval_batch.trajectories:
            if r["outcome"] == "constraint_violation":
                continue
            rec, s = E.feedback(ex, r)
            recs.append(rec)
            shown |= s
        E.SHOWN.add(shown)
        return {c: recs for c in components_to_update}


class Reflector:
    def __init__(self, ledger, seed0):
        import threading
        self.ledger, self.seed0, self.n, self.lock = ledger, seed0, 0, threading.Lock()

    def __call__(self, prompt):
        msgs = prompt if isinstance(prompt, list) else [{"role": "user", "content": prompt}]
        with self.lock:
            self.n += 1
            n = self.n
        ntok_in = sum(K.ntok(m["content"]) if isinstance(m["content"], str) else 0 for m in msgs) + 30
        mx = min(REFLECT["max_tokens"], REFLECT["context"] - ntok_in - 16)
        rec = {"kind": "reflect", "n": n, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seed": self.seed0 + n,
               "prompt": msgs[-1]["content"] if isinstance(msgs[-1]["content"], str) else "(non-text)", "est_prompt_tokens": ntok_in}
        if mx < 200:
            self.ledger.write(dict(rec, error="reflection prompt too long", response=""))
            return ""
        t0 = time.perf_counter()
        r = post(REFLECT_EP + "/v1/chat/completions", {"model": REFLECT_MODEL, "messages": msgs, "temperature": REFLECT["temperature"],
                                                       "top_p": REFLECT["top_p"], "top_k": REFLECT["top_k"], "max_tokens": mx,
                                                       "seed": self.seed0 + n})
        lat = round(time.perf_counter() - t0, 3)
        if "error" in r:
            self.ledger.write(dict(rec, error=r["error"][:300], response="", latency_s=lat))
            return ""
        u = r.get("usage") or {}
        txt = r["choices"][0]["message"]["content"] or ""
        self.ledger.write(dict(rec, response=txt, prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                               finish_reason=r["choices"][0].get("finish_reason"), latency_s=lat, max_tokens=mx))
        return txt


class Stopper:
    def __init__(self, adapter):
        self.adapter, self.reason = adapter, None

    def __call__(self, state):
        if self.adapter.stop_reason:
            self.reason = self.adapter.stop_reason
            return True
        return False


def run(fam, seed, trainset, valset, budget, tag):
    import gepa
    from gepa.utils import TimeoutStopCondition
    rd = RUNS / f"gepa_{fam}_{tag}"
    assert not (rd / "result.json").exists(), f"{rd} already has a result (runs are not repeated)"
    rd.mkdir(parents=True, exist_ok=True)
    led = E.Ledger(rd / "ledger.jsonl")
    ad = Adapter(fam, led, E.Ledger(rd / "metric_rows.jsonl"))
    refl = Reflector(E.Ledger(rd / "reflections.jsonl"), seed0=109500 + 1000 * seed)
    st = Stopper(ad)
    t0 = time.time()
    led.write({"kind": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "fam": fam, "seed": seed, "budget": budget,
               "train_n": len(trainset), "val_n": len(valset), "cfg": CFG, "reflect": REFLECT, "band": BAND,
               "template_sha256": K.sha(reflection_template())})
    res = gepa.optimize(seed_candidate={COMPONENT: SEED_COMPONENT}, trainset=trainset, valset=valset, adapter=ad, reflection_lm=refl,
                        max_metric_calls=budget["max_metric_calls"], stop_callbacks=[TimeoutStopCondition(budget["wall_s"]), st],
                        reflection_prompt_template=reflection_template(), run_dir=str(rd), seed=seed, **CFG)
    wall = round(time.time() - t0, 1)
    d = res.to_dict()
    cands = [system_text(c) for c in res.candidates]
    d["acl6"] = {"wall_s": wall, "reflections": refl.n, "stop": st.reason, "system_texts": cands,
                 "violations": [check(t) for t in cands], "system_sha256": [K.sha(t) for t in cands]}
    (rd / "result.json").write_text(json.dumps(d, indent=1, default=str) + "\n")
    led.write({"kind": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "wall_s": wall, "candidates": res.num_candidates,
               "best_idx": res.best_idx, "total_metric_calls": d.get("total_metric_calls"), "stop": st.reason})
    print(json.dumps({"fam": fam, "tag": tag, "wall_s": wall, "candidates": res.num_candidates, "best_idx": res.best_idx,
                      "val_aggregate": [round(x, 4) for x in res.val_aggregate_scores]}, indent=1), flush=True)


def offline_check():
    ex = S.rows(D6 / "opt.jsonl")[0]
    for fam in FAM:
        a = C.render(tokenizer(fam), ex, "R_name")
        b = S2P.render_s2(tokenizer(fam), ex, P0)
        assert a == b, f"{fam}: render_s2(P0) differs from the R_name render"
    assert SEED_COMPONENT + " " + PROTOCOL == P0
    assert not check(P0), check(P0)
    gepan = (ROOT / "paper1-post-training/skills/prompts/e2/GEPAN.txt").read_text()
    assert format_violations(gepan.replace(PROTOCOL, " ")), "the E2 defect must be caught"
    assert not format_violations("Do not add any explanation. Answer NO_CALL when no listed tool fits.")
    print(json.dumps({"render_identity": True, "p0_passes": True, "e2_defect_caught": format_violations(gepan.replace(PROTOCOL, " "))[:2],
                      "template_sha256": K.sha(reflection_template())}, indent=1))


def main():
    mode = sys.argv[1]
    if mode == "check":
        return offline_check()
    fam = sys.argv[2]
    assert fam in FAM
    opt, par = S.rows(D6 / "opt.jsonl"), S.rows(D6 / "pareto.jsonl")
    if mode == "smoke":
        run(fam, 0, opt, par[:24], SMOKE, "smoke")
    elif mode == "run":
        seed = int(sys.argv[3])
        assert seed in (0, 1)
        run(fam, seed, opt, par, BUDGET, f"s{seed}")
    else:
        raise SystemExit(mode)


if __name__ == "__main__":
    main()
