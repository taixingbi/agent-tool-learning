"""E2-D (D-103): after GEPA -- final-prompt selection on validation data only, development rows for GEPA-Cal, the clean
length-matched generic control QC2. Shared 7B, inference only; UTRB-v1 and confirm3 are not read.

  .venv-gepa/bin/python paper1-post-training/skills/e2_post.py          (via scripts/e2_run.sh post)

1. GEPA-native = GEPA's own returned candidate (best aggregate score on D_pareto; GEPA ranks ties by index).
2. Deployability (protected-metric regression check; NOT GEPA's objective): candidates in GEPA's D_pareto order (top 5)
   are evaluated in full (requests A, B, C) on V2g-H (974 items, request-disjoint from D_pareto and O2m) against P0's
   S4 rows on the same items. The first that keeps NO_CALL accuracy, correct-tool accuracy and forced choice within
   -2 pp, the missed-call rate within +2 pp and the invalid rate within +1 pp is the GEPA arm. If none of the five
   passes, GEPA = GEPA-native, flagged "no deployable candidate".
3. GEPA rows (A, B, C) on O2m and D_pareto -> with V2g-H, the development data for GEPA-Cal's threshold.
4. QC2: a generic rewrite of P0 by the same 7B ("clearer; same decision policy; no new criteria"), length-matched to the
   GEPA arm (+/- max(12 tokens, 10 %)); the protocol sentence is appended exactly once and duplicated sentences are
   rejected (the S4 Q-Control defect). <= 5 attempts (seeds 4501..4505). Its V2g rows are reported (no selection).
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "eval"),
                str(Path(__file__).resolve().parents[2] / "paper1-tool-routing")]
import e2_common as E  # noqa: E402
import s1_common as S  # noqa: E402
import s4_common as K  # noqa: E402
import s4_opt as O  # noqa: E402
from pt_eval import post  # noqa: E402

LOG = K.ROOT / "results/E2_post_log.json"
TOL = {"nocall_acc": -2.0, "correct_tool": -2.0, "forced_choice": -2.0, "missed_call": 2.0, "invalid": 1.0}
TOP = 5
QC_SEED, QC_ATTEMPTS = 4501, 5


def protected(sm, base):
    d = {k: round(sm[k] - base[k], 3) for k in ("joint", *TOL)}
    ok = all((d[k] >= t) if t < 0 else (d[k] <= t) for k, t in TOL.items())
    return ok, d


def qc_user(target_chars):
    return (f"{O.TASK}\n\nCurrent system prompt:\n{K.P0}\n\nRewrite it so that it is clearer while keeping exactly the same decision "
            f"policy. Do not add new decision criteria or rules that the current prompt does not contain. Length: about "
            f"{target_chars} characters, not counting the fixed final sentence. Do not include the fixed final sentence; it is "
            "appended automatically. Reply as JSON: {\"prompt\": \"...\"}")


def make_qc2(target_text, log, workload):
    n = K.ntok(target_text)
    tol = max(12, round(0.10 * n))
    band = (max(20, n - tol), n + tol)
    target_chars = max(40, len(target_text) - len(E.PROTOCOL) - 1)
    user, att = qc_user(target_chars), []
    for a in range(QC_ATTEMPTS):
        r = post(K.EP + "/v1/chat/completions", {"model": K.MODEL, "messages": [{"role": "system", "content": K.GEN_SYSTEM}, {"role": "user", "content": user}],
                                               "temperature": K.GEN["temperature"], "top_p": K.GEN["top_p"], "max_tokens": min(1500, 2 * n + 150), "seed": QC_SEED + a})
        txt = None if "error" in r else r["choices"][0]["message"]["content"]
        u = r.get("usage") or {}
        workload.append({"label": "QC2", "attempt": a + 1, "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens")})
        body = K.parse_json(txt, "prompt")
        text = (E.normalize(body) + " " + E.PROTOCOL) if body else None
        probs = E.check(text, band) if text else ["no usable JSON reply"]
        att.append({"attempt": a + 1, "seed": QC_SEED + a, "raw_reply": (txt or "")[:3000], "system_text": text, "tokens": K.ntok(text) if text else None, "problems": probs})
        if not probs:
            break
        user = qc_user(target_chars) + "\n\nYour previous answer was rejected: " + "; ".join(probs) + ". Write a corrected answer."
    ok = [x for x in att if not x["problems"]]
    if ok:
        pick, status = ok[0], "in band, all checks passed"
    else:
        clean = [x for x in att if x["system_text"] and all(p.startswith("the whole prompt is") for p in x["problems"])]
        pick = min(clean, key=lambda x: abs(x["tokens"] - n)) if clean else None
        status = "closest-length content-clean attempt (band missed)" if pick else "failed"
    log["QC2"] = {"band": band, "target_tokens": n, "attempts": att, "status": status, "system_text": pick["system_text"] if pick else None}
    return pick["system_text"] if pick else None


def main():
    res = json.loads((E.RUNS / "gepa/result.json").read_text())
    cands, agg, disc = res["candidates"], res["val_aggregate_scores"], res["discovery_eval_counts"]
    native = res["best_idx"]
    order = [native] + sorted((i for i in range(len(cands)) if i != native), key=lambda i: (-agg[i], disc[i], i))
    o, (dp, dh) = S.rows(K.O2M), E.split_v2g()
    p0v = {r["id"]: r for r in S.rows(K.RUNS / "val/P0.V2g.jsonl")}
    base = K.summary([p0v[e["id"]] for e in dh], dh)
    st = {"evals": []}
    run = O.Runner(st)
    O.VAL = E.RUNS / "val"
    O.VAL.mkdir(parents=True, exist_ok=True)
    log = {"decision": "D-103", "native_idx": native, "ranking": order[:TOP], "P0_V2gH": base, "deploy_checks": [], "evals": st["evals"]}
    rows_by_idx, chosen = {}, None
    for i in order[:TOP]:
        text = E.system_text(cands[i])
        rows = [p0v[e["id"]] for e in dh] if text == K.P0 else run.run(f"cand{i}.V2gH", dh, text)
        rows_by_idx[i] = rows
        sm = K.summary(rows, dh)
        ok, d = protected(sm, base)
        log["deploy_checks"].append({"idx": i, "dpareto_score": agg[i], "system_sha256": K.sha(text), "tokens": K.ntok(text), "V2gH": sm, "delta_vs_P0": d, "passes": ok})
        LOG.write_text(json.dumps(log, indent=1) + "\n")
        if ok:
            chosen = i
            break
    gi = chosen if chosen is not None else native
    log["gepa_idx"], log["deployable"] = gi, chosen is not None
    texts = {"GEPA": E.system_text(cands[gi])}
    if gi != native:
        texts["GEPAN"] = E.system_text(cands[native])
    E.PR.mkdir(parents=True, exist_ok=True)
    for a, t in texts.items():
        (E.PR / f"{a}.txt").write_text(t)
    # development rows of the GEPA arm for GEPA-Cal (A, B, C) and its full-V2g call rate (matched-call-rate analysis)
    g = texts["GEPA"]
    if g != K.P0:
        run.run("GEPA.O2m", o, g)
        run.run("GEPA.Dpareto", dp, g)
        S.write_jsonl(O.VAL / "GEPA.V2gH.jsonl", rows_by_idx[gi])
    # clean generic control, length-matched to the GEPA arm
    wl = []
    qc2 = make_qc2(g, log, wl)
    log["QC2_workload"] = wl
    if qc2:
        (E.PR / "QC2.txt").write_text(qc2)
        run.run("QC2.V2g", S.rows(K.V2G), qc2)
    log["texts"] = {a: {"sha256": K.sha(t), "tokens": K.ntok(t), "text": t} for a, t in {**texts, **({"QC2": qc2} if qc2 else {})}.items()}
    log["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    LOG.write_text(json.dumps(log, indent=1) + "\n")
    print(json.dumps({"gepa_idx": gi, "native": native, "deployable": log["deployable"], "qc2": log["QC2"]["status"],
                      "tokens": {a: v["tokens"] for a, v in log["texts"].items()}}, indent=1))


if __name__ == "__main__":
    main()
