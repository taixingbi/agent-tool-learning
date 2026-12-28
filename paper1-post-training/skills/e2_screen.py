"""E2-E (D-103): frozen screening of the new E2 arms on unchanged UTRB-v1 (shared 7B; inference only).

  .venv-gepa/bin/python paper1-post-training/skills/e2_screen.py        (via scripts/e2_run.sh screen)

Refuses to run unless every E2 prompt matches results/E2_prompts_freeze.json (committed and pushed before this runs).
New rows: GEPA, QC2 and (if it differs from GEPA) GEPAN. P0, Q1, Q2, Q3 (= P0), Q-Control and P3-Transfer are reused from
the S4 rows (same checkpoint, same serving, same scoring; P0 drift check in the preregistration). A prompt identical to an
arm that already has rows is not re-run. Rows go to results/pt_runs/e2/sealed/ with sha256 recorded at collection; nothing
about accuracy is printed. Then a concurrency-1 latency probe (the S3 subsample) for P0 and the new arms.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "eval"),
                str(Path(__file__).resolve().parents[2] / "paper1-tool-routing")]
import e2_common as E  # noqa: E402
import s1_common as S  # noqa: E402
import s3_latency as L  # noqa: E402
import s4_common as K  # noqa: E402
import s4_opt as O  # noqa: E402

FREEZE = K.ROOT / "results/E2_prompts_freeze.json"
ORDER = ("GEPA", "QC2", "GEPAN")


def arm_texts():
    return {a: (E.PR / f"{a}.txt").read_text() for a in ORDER if (E.PR / f"{a}.txt").exists()}


def reused_texts():
    t = {"P0": K.P0, "P3T": (K.ROOT / "paper1-post-training/skills/prompts/P3.txt").read_text()}
    for a in ("Q1", "Q2", "Q3", "QC"):
        t[a] = (K.PR / f"{a}.txt").read_text()
    return t


def main():
    fr = json.loads(FREEZE.read_text())
    texts = arm_texts()
    assert set(texts) == set(fr["prompts"]), (sorted(texts), sorted(fr["prompts"]))
    for a, t in texts.items():
        assert fr["prompts"][a]["sha256"] == K.sha(t), f"{a} differs from the frozen prompt"
    its = S.rows(K.UTRB)
    assert len(its) == 2840
    out = E.RUNS / "sealed"
    out.mkdir(parents=True, exist_ok=True)
    seal = out / "SEALED.json"
    st = {"evals": [], "aliases": {}}
    run = O.Runner(st)
    O.VAL = out
    old = reused_texts()
    t0 = time.time()
    done = {}
    for a in ORDER:
        if a not in texts:
            continue
        same = [b for b, t in {**old, **done}.items() if t == texts[a]]
        if same:
            st["aliases"][a] = same[0]          # identical prompt: rows of that arm are used, no re-run
            continue
        rows = run.run(f"{a}.utrb", its, texts[a])
        done[a] = texts[a]
        p = out / f"{a}.utrb.jsonl"
        reg = json.loads(seal.read_text()) if seal.exists() else {}
        reg[p.name] = {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "n": len(rows), "collected_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        seal.write_text(json.dumps(reg, indent=1) + "\n")
        print(json.dumps({"arm": a, "rows": len(rows), "wall_s": st["evals"][-1]["wall_s"], "workers": st["evals"][-1]["workers"],
                          "foreign_requests": st["evals"][-1]["foreign_requests"]}), flush=True)
    uniq = {"P0": K.P0, **done}
    sub = sorted(L.subsample(its), key=lambda e: e["id"])
    names = list(uniq)
    lp = E.RUNS / "latency_probe.jsonl"
    with open(lp, "w") as f:
        for n, ex in enumerate(sub):
            order = names[n % len(names):] + names[: n % len(names)]
            for pos, a in enumerate(order):
                p = K.render(ex, uniq[a])
                t1 = time.perf_counter()
                r = K.post(K.EP + "/v1/completions", {"model": K.MODEL, "prompt": p, "max_tokens": 32, "temperature": 0, "top_p": 1, "seed": 42, "logprobs": 20})
                lat = time.perf_counter() - t1
                u = r.get("usage") or {}
                f.write(json.dumps({"id": ex["id"], "arm": a, "pos": pos, "latency_s": round(lat, 4) if "error" not in r else None,
                                    "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                                    "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens")}) + "\n")
    st["probe"] = {"items": len(sub), "arms": names}
    st["screen_wall_s"] = round(time.time() - t0, 1)
    (K.ROOT / "results/E2_screen_meta.json").write_text(json.dumps(st, indent=1) + "\n")
    print(json.dumps({"wall_s": st["screen_wall_s"], "aliases": st["aliases"], "probe": st["probe"]}))


if __name__ == "__main__":
    main()
