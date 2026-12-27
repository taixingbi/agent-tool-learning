"""S4-D (D-101): frozen screening evaluation of all S4 arms on unchanged UTRB-v1 (shared 7B; inference only).

  .venv/bin/python paper1-post-training/skills/s4_screen.py

Runs only after the final prompt artifacts are frozen (results/S4_prompts_freeze.json, committed and pushed): it refuses
to run if any arm's prompt hash differs from that freeze. Rows go to results/pt_runs/s4/sealed/ with their sha256 recorded
at collection (SEALED.json); nothing about accuracy is printed. Then a concurrency-1 latency probe (the S3 subsample).
P0-Cal needs no inference (it is derived from the P0 rows in s4_analyze.py).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s4_common as K  # noqa: E402
import s4_opt as O  # noqa: E402
import s1_common as S  # noqa: E402
import s3_latency as L  # noqa: E402

FREEZE = K.ROOT / "results/S4_prompts_freeze.json"
ORDER = ("P0", "Q3", "QC", "Q1", "Q2", "P3T")


def arm_texts():
    t = {"P0": K.P0, "P3T": (K.ROOT / "paper1-post-training/skills/prompts/P3.txt").read_text()}
    for a in ("Q1", "Q2", "Q3", "QC"):
        p = K.PR / f"{a}.txt"
        if p.exists():
            t[a] = p.read_text()
    return t


def main():
    fr = json.loads(FREEZE.read_text())
    texts = arm_texts()
    for a, t in texts.items():
        assert fr["prompts"][a]["sha256"] == K.sha(t), f"{a} differs from the frozen prompt"
    its = S.rows(K.UTRB)
    assert len(its) == 2840
    out = K.RUNS / "sealed"
    out.mkdir(parents=True, exist_ok=True)
    seal = out / "SEALED.json"
    st = {"evals": []}
    run = O.Runner(st)
    run_dir = O.VAL
    O.VAL = out                       # the Runner writes rows here
    t0 = time.time()
    for a in ORDER:
        if a not in texts:
            continue
        rows = run.run(f"{a}.utrb", its, texts[a])
        p = out / f"{a}.utrb.jsonl"
        reg = json.loads(seal.read_text()) if seal.exists() else {}
        reg[p.name] = {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "n": len(rows), "collected_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        seal.write_text(json.dumps(reg, indent=1) + "\n")
        print(json.dumps({"arm": a, "rows": len(rows), "wall_s": st["evals"][-1]["wall_s"], "workers": st["evals"][-1]["workers"],
                          "foreign_requests": st["evals"][-1]["foreign_requests"]}), flush=True)
    O.VAL = run_dir
    # concurrency-1 latency probe: request A only, S3 subsample, distinct prompt texts only, order rotated per item
    uniq = {}
    for a in ORDER:
        if a in texts and texts[a] not in uniq.values():
            uniq[a] = texts[a]
    sub = sorted(L.subsample(its), key=lambda e: e["id"])
    names = list(uniq)
    lp = K.RUNS / "latency_probe.jsonl"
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
    st["probe"] = {"items": len(sub), "arms": names, "duplicates_skipped": [a for a in ORDER if a in texts and a not in uniq]}
    st["screen_wall_s"] = round(time.time() - t0, 1)
    (K.ROOT / "results/S4_screen_meta.json").write_text(json.dumps(st, indent=1) + "\n")
    print(json.dumps({"wall_s": st["screen_wall_s"], "probe": st["probe"]}))


if __name__ == "__main__":
    main()
