"""E1 (D-104): one-time independent confirmation on the sealed confirm3 set -- arm registry, evaluator, gates.

Every arm is evaluated once on the identical 2,200 confirm3 items with S4's three requests per item:
  A  greedy, 32 tokens, top-20 first-token log-probs  -> decision, P(call), top-20 P(NO_CALL)
  B  decoding constrained to the candidate names       -> forced choice
  C  prompt log-probs of [prompt + "NO"]                -> exact log P(NO | prompt)
Prompts are rendered exactly as in S1-E2 (R_name; s2_prompt.render_s2 for non-P0 system messages); the S1 L3 library
changes tool descriptions only (s1_common.apply_library). Nothing here reads labels for any decision.
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ("paper1-post-training/skills", "paper1-post-training/eval", "paper1-tool-routing"):
    if str(ROOT / p) not in sys.path:
        sys.path.insert(0, str(ROOT / p))
import s1_common as S  # noqa: E402
import s4_common as K  # noqa: E402
from pt_eval import post  # noqa: E402
from routing import conditions as C  # noqa: E402
from routing.core import outcome  # noqa: E402

CONFIRM3 = S.S1 / "sealed/confirm3.jsonl"
CONFIRM3_SHA = "68c084d0a8545c1caaaab6719b9412a4c96c6e3ec3d4e9a48495f0edd2e41046"
RUNS = ROOT / "results/pt_runs/e1"
SEALED = RUNS / "sealed"
FREEZE = ROOT / "results/E1_freeze.json"
PR = ROOT / "paper1-post-training/skills/prompts"
EP7, EP15 = "http://127.0.0.1:18000", "http://127.0.0.1:18100"
M7 = "Qwen/Qwen2.5-7B-Instruct"
WORKERS = 8

# arm -> (model family, served model name, endpoint, system-prompt file, description library)
ARMS = {
    "7B_P0":    ("7B", M7, EP7, "P0.txt", "L0"),
    "7B_P3T":   ("7B", M7, EP7, "P3.txt", "L0"),
    "7B_Q2":    ("7B", M7, EP7, "s4/Q2.txt", "L0"),
    "7B_QC2":   ("7B", M7, EP7, "e2/QC2.txt", "L0"),
    "7B_GEPAN": ("7B", M7, EP7, "e2/GEPAN.txt", "L0"),          # descriptive only
    "B_P0":     ("1.5B", "n7sft", EP15, "P0.txt", "L0"),
    "B_L3":     ("1.5B", "n7sft", EP15, "P0.txt", "L3"),
    "B_P3":     ("1.5B", "n7sft", EP15, "P3.txt", "L0"),
    "SFT":      ("1.5B", "sftconv", EP15, "P0.txt", "L0"),
    "GRPO_anc": ("1.5B", "anc025", EP15, "P0.txt", "L0"),
}
ORDER7 = ("7B_P0", "7B_P3T", "7B_Q2", "7B_QC2", "7B_GEPAN")
ORDER15 = ("B_P0", "B_L3", "B_P3", "SFT", "GRPO_anc")
# frozen thresholds (copied, never refit): P0-Cal = S4/E2 tau on the exact score S*; SFT-Cal = confirm2 tau on the top-20 score
TAU_P0CAL = 0.5639665264851839
TAU_SFTCAL = 2.8680171693361567
CHECKPOINTS = {"n7sft": "Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 (HF cache on gpu-node-1)",
               "sftconv": {"path": "ckpt/pt/sft/selected/adapter_model.safetensors", "sha256": "11ff784a2bc15a9320d8d63540dc9d2ff9889ff2f377c094cd57a8bbe4898c89"},
               "n7grpo (hn_merged base of anc025)": {"path": "ckpt/pt/n3/hn_merged/model.safetensors", "sha256": "65a013ebd61d09479e471935f92fc0a2a6e608146b475c24e2b857edba0679a9"},
               "anc025": {"path": "ckpt/pt/n4g/anchor/step025/adapter_model.safetensors", "sha256": "39b99875fc20f4bb24782d8d1671332494de253d0c845f52f148cac206794903"},
               "7B": "Qwen/Qwen2.5-7B-Instruct @ a09a35458c702b33eeacc393d103063234e8bc28 (shared vLLM on gpu-node-1 :8000)"}


def system_text(arm):
    return (PR / ARMS[arm][3]).read_text()


def items_for(arm, base_items):
    lib = ARMS[arm][4]
    return base_items if lib == "L0" else S.apply_library(base_items, S.load_library(lib))


def eval_one(ex, system, model, endpoint, prompt=None):
    """S4 requests A, B, C for one item (K.eval_one with the model and endpoint as parameters)"""
    url = endpoint.rstrip("/") + "/v1/completions"
    p = prompt or K.render(ex, system)
    t0 = time.perf_counter()
    r = post(url, {"model": model, "prompt": p, "max_tokens": 32, "temperature": 0, "top_p": 1, "seed": 42, "logprobs": 20})
    lat = time.perf_counter() - t0
    row = {"id": ex["id"], "label": ex["label"], "k": ex["k"], "model": model, "system_sha256": K.sha(system),
           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if "error" in r:
        return dict(row, pred="SKIPPED", outcome="skipped", error=r["error"][:160])
    ch = r["choices"][0]
    top = (ch.get("logprobs") or {}).get("top_logprobs") or [None]
    pc, pn, _ = C.first_token_probs(top[0], ex, "R_name")
    pred = C.parse_greedy(ch["text"], ex, "R_name")
    u = r.get("usage") or {}
    row.update(raw=ch["text"][:160], pred=pred, outcome=outcome(pred, ex), p_call=pc, p_nc=pn, n_prompt=u.get("prompt_tokens"),
               n_out=u.get("completion_tokens"), cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), latency_a=round(lat, 4))
    idmap = C.identifiers(ex, "R_name")
    rb = post(url, {"model": model, "prompt": p, "max_tokens": 64, "temperature": 0, "top_p": 1, "seed": 42, "logprobs": 1,
                    "structured_outputs": {"choice": list(idmap)}})
    row["forced"] = idmap.get(rb["choices"][0]["text"].strip(), "INVALID") if "error" not in rb else "INVALID"
    ids = K.tok().encode(p) + [K.NO_ID]
    rc = post(url, {"model": model, "prompt": ids, "max_tokens": 1, "temperature": 0, "prompt_logprobs": 0})
    try:
        row["lp_no_exact"] = float(rc["choices"][0]["prompt_logprobs"][-1][str(K.NO_ID)]["logprob"])
    except (KeyError, IndexError, TypeError):
        row["lp_no_exact"] = None
    return row


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gate():
    """refuse unless: approval flag set; confirm3 hash verified; E1 freeze committed AND pushed; every frozen file unchanged"""
    if os.environ.get("PT_S1_CONFIRM3_APPROVED") != "1":
        raise SystemExit("refusing: PT_S1_CONFIRM3_APPROVED=1 is required (E1 approved run only)")
    if sha_file(CONFIRM3) != CONFIRM3_SHA:
        raise SystemExit("refusing: confirm3 sha256 differs from the sealed value")
    if not FREEZE.exists():
        raise SystemExit("refusing: results/E1_freeze.json missing")
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()  # noqa: E731
    if git("status", "--porcelain", "--", str(FREEZE.relative_to(ROOT))):
        raise SystemExit("refusing: the E1 freeze has uncommitted changes")
    last = git("log", "-1", "--format=%H", "--", str(FREEZE.relative_to(ROOT)))
    if not last or subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", last, "origin/main"]).returncode != 0:
        raise SystemExit("refusing: the E1 freeze commit is not on origin/main (push it first)")
    fr = json.loads(FREEZE.read_text())
    bad = [f for f, h in fr["files"].items() if sha_file(ROOT / f) != h]
    if bad:
        raise SystemExit(f"refusing: frozen files changed: {bad}")
    return fr


def health(endpoint):
    import urllib.request
    try:
        with urllib.request.urlopen(endpoint + "/health", timeout=10) as r:
            return r.status
    except Exception:  # noqa: BLE001
        return None


def run_arm(arm, resume=False):
    """exactly one complete pass per arm; a technically interrupted pass may resume only its missing / skipped ids"""
    fam, model, ep, _, _ = ARMS[arm]
    base = S.rows(CONFIRM3)
    assert len(base) == 2200
    its = items_for(arm, base)
    system = system_text(arm)
    SEALED.mkdir(parents=True, exist_ok=True)
    out = SEALED / f"{arm}.confirm3.jsonl"
    reg_p = SEALED / "SEALED.json"
    reg = json.loads(reg_p.read_text()) if reg_p.exists() else {}
    prev = {}
    if out.exists():
        if not resume:
            raise SystemExit(f"refusing: {out.name} exists (one pass per arm; use --resume only after a technical interruption)")
        prev = {r["id"]: r for r in S.rows(out) if r["outcome"] != "skipped"}
    todo = [e for e in its if e["id"] not in prev]
    if health(ep) != 200:
        time.sleep(20)
        if health(ep) != 200:
            raise SystemExit(f"STOP: {ep} not healthy before {arm}")
    t0 = time.time()
    import s4_opt as O
    _, ok0 = O.svc(ep) if fam == "7B" else (None, None)
    # render every prompt in the main thread first (as S4's K.evaluate does): the tokenizer's lazy import is not
    # thread-safe (first E1 attempt, 2026-12-27 22:14 ET, failed in rendering before any request was sent)
    prompts = {e["id"]: K.render(e, system) for e in todo}
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        new = list(pool.map(lambda ex: eval_one(ex, system, model, ep, prompts[ex["id"]]), todo))
    # technical retry inside the same pass: items whose request returned an error (no output was scored) are re-sent once
    by = {e["id"]: e for e in todo}
    retry = [r["id"] for r in new if r["outcome"] == "skipped"]
    if retry:
        time.sleep(10)
        with cf.ThreadPoolExecutor(min(WORKERS, 4)) as pool:
            again = {r["id"]: r for r in pool.map(lambda i: eval_one(by[i], system, model, ep, prompts[i]), retry)}
        new = [again.get(r["id"], r) for r in new]
    _, ok1 = O.svc(ep) if fam == "7B" else (None, None)
    wall = round(time.time() - t0, 1)
    rows = {**prev, **{r["id"]: r for r in new}}
    ordered = [rows[e["id"]] for e in its]
    S.write_jsonl(out, ordered)
    rec = {"arm": arm, "model": model, "family": fam, "system_sha256": K.sha(system), "library": ARMS[arm][4], "items": len(ordered),
           "requests": 3 * len(todo), "technical_retries": len(retry), "skipped": sum(r["outcome"] == "skipped" for r in ordered),
           "exact_score_missing": sum(r.get("lp_no_exact") is None for r in ordered), "wall_s": wall, "workers": WORKERS,
           "foreign_requests": (ok1 - ok0 - 3 * len(todo)) if (ok0 is not None and ok1 is not None) else None,
           "sha256": sha_file(out), "utc_end": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if resume:
        rec["resume"] = {"resumed_ids": len(todo), "kept_ids": len(prev)}
        reg.setdefault(f"{out.name}.resumes", []).append(rec)
    reg[out.name] = rec
    reg_p.write_text(json.dumps(reg, indent=1) + "\n")
    return rec
