"""S2 pilot (D-099): the P4 modular-routing-skill optimization loop (runs inside the approved window; base target).

  .venv/bin/python paper1-post-training/skills/s2_loop.py [--rounds 2] [--deadline-min 24]

Registered (reports/S2_pilot_run_registration.md):
  start      v0 = the P1 skill (modules M1-M6, written without error information)
  round r    1. errors of the current version on O2m (base, joint; O2m only)
             2. categories: unnecessary_call -> M1, missed_call -> M6, wrong_tool_similar -> M4, wrong_tool_other -> M3
                (invalid outputs excluded); the 3 largest categories choose the 3 target modules (fill order M5, M2, ...)
             3. Kimi rewrites ONLY the target module (one candidate per target); content checks on the assembled prompt
             4. each passing candidate is evaluated on V2g (base, joint)
             5. accept the best candidate (by V2g joint) iff  joint >= current + 0.5 pp  AND  NO_CALL accuracy and
                correct-tool accuracy each >= current - 1.0 pp  AND  invalid rate <= current + 0.5 pp
             6. version it (parent, module, error counts, V2g metrics, fixed / broken vs parent, prompt sha256)
  stop       after --rounds rounds (2 in the one-window pilot), after 2 consecutive rejections, or when
             --deadline-min minutes have passed since the window t0 (the accepted version is kept)
  (Forced choice is not part of the gate: the gate is joint-only to fit one window; deviation from the S2 design.)
-> paper1-post-training/skills/prompts/P4_skill.json, P4.txt (modular), P4flat.txt (flat), P4_versions.json
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import copy
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s2_gen as G  # noqa: E402
import s2_prompt as P  # noqa: E402

ROOT = S.ROOT
RUNS = ROOT / "results/pt_runs/s2"
OK = ("correct_tool", "correct_no_call")


def evaluate(system_text, items_file, tag, model="n7sft"):
    RUNS.mkdir(parents=True, exist_ok=True)
    sf = RUNS / f"{tag}.system.txt"
    sf.write_text(system_text)
    subprocess.run([str(ROOT / ".venv/bin/python"), "-I", str(ROOT / "paper1-post-training/eval/pt_eval.py"), "--out-dir", str(RUNS), "--cond", "R_name",
                    "--items", str(items_file), "--models", model, "--tag", tag, "--system-file", str(sf)], check=True, cwd=ROOT)
    split = S.rows(items_file)[0]["split"]
    return S.rows(RUNS / f"{tag}.{model}.R_name.{split}.jsonl")


def metrics(rows, items):
    tool = [r for r in rows if items[r["id"]]["label"] == "tool"]
    nc = [r for r in rows if items[r["id"]]["label"] == "no_call"]
    f = lambda rs, o: 100 * sum(r["outcome"] in o for r in rs) / max(1, len(rs))  # noqa: E731
    return {"joint": round(f(rows, OK), 3), "nocall_acc": round(f(nc, ("correct_no_call",)), 3), "correct_tool": round(f(tool, ("correct_tool",)), 3),
            "invalid": round(f(rows, ("invalid_output",)), 3), "missed_call": round(f(tool, ("missed_call",)), 3), "n": len(rows)}


def flips(a, b):
    A, Bm = {r["id"]: r["outcome"] in OK for r in a}, {r["id"]: r["outcome"] in OK for r in b}
    return {"fixed": sum(not A[i] and Bm[i] for i in A), "broken": sum(A[i] and not Bm[i] for i in A)}


def edit_user(skill, report, mid):
    title, purpose = next((t, p) for i, t, p in G.MODULES if i == mid)
    cur = next(m for m in skill["modules"] if m["id"] == mid)
    body = "\n".join(f"- {m['id']} {m['title']}: {m['text']}" for m in skill["modules"])
    return (f"{G.TASK}\n\nCurrent routing skill (preamble: {skill['preamble']}):\n{body}\n\nRouting errors of the router with this skill on "
            f"optimization data:\n{report}\n\nRewrite ONLY module {mid} (\"{title}\": {purpose}) so that it prevents the errors it is "
            "responsible for without causing the opposite error. Keep it general (no tools, requests, numbers or quoted values) and "
            f"about the same length as now ({len(cur['text'])} characters, within plus or minus 30%). Reply as JSON: " + '{"text": "..."}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--deadline-min", type=float, default=24)
    a = ap.parse_args()
    t0 = float((RUNS / "window_t0").read_text())
    O2m, V2g = G.S2D / "O2m.jsonl", G.S2D / "V2g.jsonl"
    oi, vi = {e["id"]: e for e in S.rows(O2m)}, {e["id"]: e for e in S.rows(V2g)}
    skill = json.load(open(G.PROMPTS / "P1_skill.json"))
    skill = {"preamble": skill["preamble"], "modules": skill["modules"], "version": "v0 (=P1)", "parent": None}
    text = P.assemble(skill, "modular")
    with cf.ThreadPoolExecutor(2) as px:
        fo, fv = px.submit(evaluate, text, O2m, "s2p4v0m"), px.submit(evaluate, text, V2g, "s2p4v0g")
        cur_o, cur_v = fo.result(), fv.result()
    cur_m = metrics(cur_v, vi)
    log = {"decision": "D-099", "start": {"version": "v0 (=P1)", "sha256": hashlib.sha256(text.encode()).hexdigest(), "V2g": cur_m,
                                          "O2m": metrics(cur_o, oi)}, "rounds": []}
    rej = 0
    for r in range(1, a.rounds + 1):
        if (time.time() - t0) / 60 > a.deadline_min:
            log["stopped"] = f"deadline before round {r}"
            break
        report, summ, shown = G.error_report(O2m, cur_o)
        cats = [c for c, _ in sorted(((c, n) for c, n in summ["categories"].items() if c in G.CAT_MODULE), key=lambda x: -x[1])]
        targets = []
        for c in cats:
            if G.CAT_MODULE[c] not in targets:
                targets.append(G.CAT_MODULE[c])
        for m in G.FILL:
            if len(targets) >= 3:
                break
            if m not in targets:
                targets.append(m)
        targets = targets[:3]

        def propose(mid):
            holder = {}

            def build(d):
                t = d.get("text") if isinstance(d, dict) else None
                if not t:
                    return None
                s2 = copy.deepcopy(skill)
                next(m for m in s2["modules"] if m["id"] == mid)["text"] = " ".join(str(t).split())
                holder["skill"] = s2
                return P.assemble(s2, "modular")
            t, hist = G.generate("P4_edit", edit_user(skill, report, mid), build, f"P4 r{r} {mid}", shown)
            return mid, t, holder.get("skill"), hist
        with cf.ThreadPoolExecutor(3) as px:
            props = list(px.map(propose, targets))
        cands = [(mid, t, s) for mid, t, s, _ in props if t]

        def gate(c):
            mid, t, s = c
            rows = evaluate(t, V2g, f"s2p4r{r}{mid}g")
            return mid, t, s, rows
        with cf.ThreadPoolExecutor(3) as px:
            evals = list(px.map(gate, cands))
        rec = {"round": r, "error_summary": summ, "targets": targets,
               "proposals": [{"module": mid, "generated": t is not None, "attempts": h} for mid, t, _, h in props], "candidates": []}
        best = None
        for mid, t, s, rows in evals:
            m = metrics(rows, vi)
            ok = (m["joint"] >= cur_m["joint"] + 0.5 and m["nocall_acc"] >= cur_m["nocall_acc"] - 1.0 and m["correct_tool"] >= cur_m["correct_tool"] - 1.0
                  and m["invalid"] <= cur_m["invalid"] + 0.5)
            rec["candidates"].append({"module": mid, "sha256": hashlib.sha256(t.encode()).hexdigest(), "V2g": m, "passes_gate": ok, **flips(cur_v, rows)})
            if ok and (best is None or m["joint"] > best[3]["joint"]):
                best = (mid, t, s, m, rows)
        if best:
            mid, t, s, m, rows = best
            skill = dict(s, version=f"v{r}", parent=skill.get("version"), edited_module=mid)
            cur_v, cur_m, rej = rows, m, 0
            rec["accepted"] = {"module": mid, "version": f"v{r}", "V2g": m}
            if r < a.rounds and (time.time() - t0) / 60 <= a.deadline_min:
                cur_o = evaluate(t, O2m, f"s2p4v{r}m")
        else:
            rec["accepted"] = None
            rej += 1
        log["rounds"].append(rec)
        if rej >= 2:
            log["stopped"] = "2 consecutive rejections"
            break
    final_mod, final_flat = P.assemble(skill, "modular"), P.assemble(skill, "flat")
    (G.PROMPTS / "P4_skill.json").write_text(json.dumps(skill, indent=1) + "\n")
    log["final"] = {"version": skill.get("version"), "P4": G.save("P4", final_mod), "P4flat": G.save("P4flat", final_flat),
                    "V2g": cur_m, "elapsed_min": round((time.time() - t0) / 60, 1)}
    (G.PROMPTS / "P4_versions.json").write_text(json.dumps(log, indent=1) + "\n")
    print(json.dumps(log["final"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
