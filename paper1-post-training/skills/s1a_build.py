"""S1-A (D-097): build and seal confirm3; build the disjoint optimization (O) and validation (V) sets. CPU only.

  .venv/bin/python paper1-post-training/skills/s1a_build.py prep        # candidates + texts to embed
  <torch venv>/bin/python paper1-post-training/skills/s1a_embed.py      # bge-m3 request embeddings (CPU)
  .venv/bin/python paper1-post-training/skills/s1a_build.py build       # confirm3 (sealed), O, V, manifest, audit

Order (registered in reports/S1A_confirm3_dataset_audit.md): genuine NO_CALL requests are reserved for confirm3 FIRST;
then confirm3 tool requests (eval request region); then O / V from the train request region, excluding anything
near confirm3. confirm3 is written under data/processed/pt/s1/sealed/ and is refused by pt_eval.py unless
PT_S1_CONFIRM3_APPROVED=1 (separate approval). Nothing in S1 evaluates it.

Independence of a pool request (every check is a rejection):
  Paper 1-era files (every processed jsonl under data/processed/paper1/bench* and data/processed/pt/**: all training
  data of the current checkpoints, dev, UTRB-v1 / N2 eval, confirm2, N9, Baseline): pid, exact normalised text,
  template skeleton, trigram Jaccard >= 0.5, TF-IDF cosine >= 0.80 (utrb_common.TextIndex, as S0 / confirm2), and
  bge-m3 cosine >= 0.90 (semantic near-duplicate; new in S1, stricter than confirm2);
  Paper 2 reserved pids and the p2 request region; template and semantic duplicates within the new sets.
Archived early-project data (Phase 2 SFT pools, Phase 3 / 4 environment tasks, Phase 1 BFCL prompts) is audited with
the same lexical checks plus the pool's `used_in_project_sft` flag and BFCL sample ids, and FLAGGED (not excluded):
no checkpoint evaluated in S1 (Qwen2.5-1.5B base, the original SFT) was trained on it.
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import random
import sys
from pathlib import Path

# Reproducibility: the lexical helpers (BM25 / trigram candidate ordering) iterate over Python sets of strings, so
# tie-breaking depends on the string-hash seed. Every S1 build runs with PYTHONHASHSEED=0 (re-executed if needed).
if __name__ == "__main__" and os.environ.get("PYTHONHASHSEED") != "0":
    os.execve(sys.executable, [sys.executable] + sys.argv, dict(os.environ, PYTHONHASHSEED="0"))

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import utrb_common as U  # noqa: E402
from pt_build import region  # noqa: E402
from routing.core import norm_name  # noqa: E402
from scripts.p4g_audit import skeleton  # noqa: E402

ROOT = S.ROOT
SEED = 97001
SEM_REJECT, SEM_FLAG = 0.90, 0.85
TARGET_NOCALL = 320           # confirm3: every independent genuine NO_CALL request, up to 320 (S0 plan)
MAX_PER_GOLD_C3 = 2           # as confirm2
VAL_SHARE = 0.30              # V = 30% of the train-region requests (by pid hash); O = the rest
N_NC_OPTVAL = 300             # NO_CALL requests for O + V, from the N2 training splits' dataset no-call rows
PREP = S.S1 / "_prep.json"
EMB = S.S1 / "_request_embeddings.npz"
ARCHIVED_GLOBS = ["p2/*.train.jsonl", "p2/*.val.jsonl", "p3/tasks_*.jsonl", "p3/general_prompts.jsonl", "p3/bfcl_mt_entries.jsonl",
                  "p4/*.jsonl", "p4e/*.jsonl", "p4f/*.jsonl", "p4g/*.jsonl", "p4h/*.jsonl"]


def paper1_files():
    fs = sorted((ROOT / "data/processed/paper1").glob("bench*/**/*.jsonl")) + sorted((ROOT / "data/processed/pt").glob("**/*.jsonl"))
    return [f for f in fs if f.name not in ("pool.jsonl", "registry.jsonl") and "/pt/s1/" not in str(f)]


def text_of(e):
    if "request" in e:
        return e["request"]
    for k in ("messages", "prompt", "question"):
        v = e.get(k)
        if isinstance(v, str):
            return v
        if isinstance(v, list):
            flat = v[0] if v and isinstance(v[0], list) else v
            for m in flat:
                if isinstance(m, dict) and m.get("role") == "user":
                    return m.get("content") if isinstance(m.get("content"), str) else None
    return None


def load_prior():
    texts, pids, per_file = [], set(), {}
    for f in paper1_files():
        n = 0
        for l in open(f):
            e = json.loads(l)
            if "request" not in e:
                continue
            texts.append(e["request"])
            pids.add(U.pid(e))
            n += 1
        if n:
            per_file[str(f.relative_to(ROOT))] = n
    arch, arch_files = [], {}
    for g in ARCHIVED_GLOBS:
        for f in sorted((ROOT / "data/processed").glob(g)):
            if f.name.endswith(".removed.jsonl"):
                continue
            n = 0
            for l in open(f):
                t = text_of(json.loads(l))
                if t:
                    arch.append(t)
                    n += 1
            if n:
                arch_files[str(f.relative_to(ROOT))] = n
    p1_bfcl = {json.loads(l)["sample_id"].split("-", 1)[1] for l in open(ROOT / "data/processed/p1_prompts_bfcl.jsonl")}
    return texts, pids, per_file, arch, arch_files, p1_bfcl


def prep() -> int:
    texts, pids, per_file, arch, arch_files, p1_bfcl = load_prior()
    reserved = set(json.load(open(S.PROC / "bench/paper2_reserved_pids.json"))["pids"])
    idx = U.TextIndex(texts, pids)
    aidx = U.TextIndex(arch, [])
    st = collections.Counter()
    new_sk = set()
    cands = []
    for l in open(S.PROC / "pool.jsonl"):
        r = json.loads(l)
        if r["category"] not in ("single_tool", "no_call"):
            continue
        reg = region(r["request"])
        st[f"eligible_{reg}"] += 1
        if reg == "p2":
            continue
        if r["pid"] in pids:
            st[f"{reg}_reject_pid_used"] += 1
            continue
        if r["pid"] in reserved:
            st[f"{reg}_reject_paper2_reserved"] += 1
            continue
        h = idx.hits(r["request"], r["pid"])
        bad = next((k for k in ("exact_normalised", "template", "trigram_j50", "tfidf_80") if h[k]), None)
        if bad:
            st[f"{reg}_reject_{bad}"] += 1
            continue
        sk = skeleton(r["request"])
        if sk in new_sk:
            st[f"{reg}_reject_template_within_new"] += 1
            continue
        new_sk.add(sk)
        ah = aidx.hits(r["request"], None)
        arch_text = next((k for k in ("exact_normalised", "template", "trigram_j50", "tfidf_80") if ah[k]), None)
        sid = r.get("source_id") or ""
        cands.append({"pid": r["pid"], "region": reg, "row": r, "archived_sft_row": bool(r.get("used_in_project_sft")),
                      "archived_text_overlap": arch_text, "archived_eval_exposure": sid in p1_bfcl})
    need = sorted({c["row"]["request"] for c in cands} | set(texts))
    S.S1.mkdir(parents=True, exist_ok=True)
    PREP.write_text(json.dumps({"stats": dict(st), "per_file": per_file, "archived_files": arch_files, "n_prior_texts": len(texts),
                                "n_prior_pids": len(pids), "n_archived_texts": len(arch), "candidates": cands,
                                "embed_texts": need, "prior_texts": sorted(set(texts))}))
    print(json.dumps({"stats": dict(st), "candidates": len(cands), "embed_texts": len(need)}, indent=1))
    return 0


def build() -> int:
    P = json.loads(PREP.read_text())
    d = np.load(EMB, allow_pickle=False)
    V = d["vectors"].astype(np.float32)
    V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
    E = dict(zip(json.loads(str(d["texts"])), V))
    prior = np.stack([E[t] for t in P["prior_texts"]])
    B = S.CandidateBuilder()
    rng = random.Random(SEED)
    cands = P["candidates"]
    rng.shuffle(cands)
    st = collections.Counter(P["stats"])
    pool_by_sid = {}
    for l in open(S.PROC / "pool.jsonl"):
        r = json.loads(l)
        if r.get("source_id"):
            pool_by_sid.setdefault(r["source_id"], r)
    # semantic near-duplicates of a Paper 1-era request
    Q = np.stack([E[c["row"]["request"]] for c in cands])
    best = np.zeros(len(cands), dtype=np.float32)
    for s in range(0, len(cands), 512):
        best[s:s + 512] = (Q[s:s + 512] @ prior.T).max(1)
    for c, b in zip(cands, best):
        c["max_cos_prior"] = float(b)
    class Acc:                                   # accepted request vectors (within-new semantic check)
        A = np.zeros((len(cands) + 1, V.shape[1]), dtype=np.float32)
        n = 0

        @classmethod
        def pop(cls):
            cls.n -= 1
    accepted_vecs = Acc

    def sem_ok(c, tag):
        if c["max_cos_prior"] >= SEM_REJECT:
            st[f"{c['region']}_reject_semantic_prior_{tag}"] += 1
            return False
        v = E[c["row"]["request"]]
        if Acc.n and float(np.max(Acc.A[:Acc.n] @ v)) >= SEM_REJECT:
            st[f"{c['region']}_reject_semantic_within_new_{tag}"] += 1
            return False
        Acc.A[Acc.n] = v
        Acc.n += 1
        return True

    def gold_idx(r):
        g = next((t for t in r["offered"] if t["name"] == r["gold_name"]), None)
        return B.name2idx.get((g["name"], g["description"])) if g else None

    def removed_tools(r):
        """registry indices of the tools a dataset removed to create a NO_CALL row (When2Call test / BFCL live), and
        their aliases (cosine >= 0.80); never offered as candidates"""
        src = pool_by_sid.get(r.get("bfcl_live_id") or "")
        if not src:
            return frozenset(), 0
        off = {(t["name"], t["description"]) for t in r["offered"]}
        rem = [B.name2idx[(t["name"], t["description"])] for t in src["offered"] if (t["name"], t["description"]) not in off
               and (t["name"], t["description"]) in B.name2idx]
        ex = set(rem)
        names = {norm_name(t["name"]) for t in src["offered"] if (t["name"], t["description"]) not in off}
        if rem:
            sims = np.max(np.stack([B.M @ B.M[i] for i in rem]), 0)
            ex |= set(np.flatnonzero(sims >= 0.80).tolist())
        ex |= {i for i, n in enumerate(B.NN) if n in names}
        return frozenset(ex), len(rem)

    def make_items(c, split, tr, gi, offered, exclude=frozenset()):
        r = c["row"]
        items = []
        for K in S.KS:
            irng = random.Random(f"{SEED}:{r['pid']}:{K}")
            b = B.build(r["request"], gi, K, irng, offered=offered[:max(0, K - 1)], exclude=exclude)
            if not b:
                return None
            base = {"id": f"s1.{split}.{tr}.{r['pid']}.k{K}", "request": r["request"], "split": split, "track": tr,
                    "provenance": {"pid": r["pid"], "source": r["source"], "source_id": r.get("source_id"), "license": U.licence(r["source"]),
                                   "source_category": r["category"], "nocall_kind": r.get("nocall_kind"), "request_region": c["region"],
                                   "flag_ambiguous": b[1], "fine_grained": bool(gi is not None and b[2] >= S.COS_FINE),
                                   "max_gold_distractor_cos": round(b[2], 4) if gi is not None else None,
                                   "gold_group": B.grp[gi] if gi is not None else None,
                                   "n_source_offered_in_candidates": len(offered[:max(0, K - 1)]),
                                   "archived_sft_row": c["archived_sft_row"], "archived_text_overlap": c["archived_text_overlap"],
                                   "archived_eval_exposure": c["archived_eval_exposure"], "max_cos_prior_request": round(c["max_cos_prior"], 4),
                                   "semantic_flag": c["max_cos_prior"] >= SEM_FLAG, "n_removed_tools_excluded": len(exclude)}}
            items.append(B.finalize(base, b[0], B.reg[gi] if gi is not None else None, irng))
        return items

    # ---------------------------------------------------------------- 1. confirm3 NO_CALL (reserved first)
    c3 = collections.defaultdict(list)
    nc_kinds = {"dataset_irrelevant", "gold_removed_by_dataset", "env_no_tool"}
    for c in cands:
        r = c["row"]
        if r["category"] != "no_call" or r.get("nocall_kind") not in nc_kinds:
            continue
        if len(c3["nocall"]) >= TARGET_NOCALL:
            st["nocall_beyond_target"] += 1
            continue
        if not sem_ok(c, "c3_nocall"):
            continue
        offered = [B.name2idx[(t["name"], t["description"])] for t in r.get("offered") or [] if (t["name"], t["description"]) in B.name2idx]
        ex, nrem = removed_tools(r) if r.get("nocall_kind") == "gold_removed_by_dataset" else (frozenset(), 0)
        if r.get("nocall_kind") == "gold_removed_by_dataset" and nrem == 0:
            st["skip_nocall_removed_tool_unknown"] += 1
            accepted_vecs.pop()
            continue
        its = make_items(c, "confirm3", "nocall", None, offered, exclude=ex)
        if its is None:
            st["skip_build_nocall"] += 1
            accepted_vecs.pop()
            continue
        c3["nocall"].append(its)
    n_nc = len(c3["nocall"])
    reserved_nc_pids = {its[0]["provenance"]["pid"] for its in c3["nocall"]}
    # ---------------------------------------------------------------- 2. confirm3 tool requests (eval region; confirm2 rule)
    used_gold = collections.Counter()
    for c in cands:
        r = c["row"]
        if c["region"] != "eval" or r["category"] != "single_tool":
            continue
        gi = gold_idx(r)
        if gi is None:
            st["skip_c3_gold_not_in_registry"] += 1
            continue
        tr = {"seen": "seen_tool", "unseen_tool": "unseen_tool", "unseen_family": "unseen_family"}.get(B.grp[gi])
        if tr is None:
            st[f"skip_c3_gold_{B.grp[gi]}"] += 1
            continue
        if used_gold[gi] >= MAX_PER_GOLD_C3:
            st["skip_c3_gold_cap"] += 1
            continue
        if not sem_ok(c, "c3_tool"):
            continue
        its = make_items(c, "confirm3", tr, gi, [])
        if its is None:
            st["skip_build_c3_tool"] += 1
            accepted_vecs.pop()
            continue
        c3[tr].append(its)
        used_gold[gi] += 1
    collected = {t: len(c3[t]) for t in ("seen_tool", "unseen_tool", "unseen_family", "nocall")}
    n_tool = collected["seen_tool"] + collected["unseen_tool"] + collected["unseen_family"]
    n_bal = min(n_tool, n_nc)
    keep_seen = max(0, n_bal - collected["unseen_tool"] - collected["unseen_family"])   # confirm2 BALANCE rule
    unused_c3_tool = c3["seen_tool"][keep_seen:]
    c3["seen_tool"] = c3["seen_tool"][:keep_seen]
    if collected["unseen_tool"] + collected["unseen_family"] > n_bal:
        raise SystemExit("unexpected: more unseen tool requests than NO_CALL requests; register a rule first")
    c3["nocall"] = c3["nocall"][:n_bal]
    c3_rows = [e for t in ("seen_tool", "unseen_tool", "unseen_family", "nocall") for its in c3[t] for e in its]
    c3_vecs = np.stack([E[its[0]["request"]] for t in c3 for its in c3[t]])
    # ---------------------------------------------------------------- 3. O / V tool requests (train region)
    ov = {"s1_opt": [], "s1_val": []}
    c3_index = U.TextIndex([its[0]["request"] for t in c3 for its in c3[t]], [])   # O / V must not be lexical near-duplicates of confirm3
    for c in cands:
        r = c["row"]
        if c["region"] != "train" or r["category"] != "single_tool":
            continue
        gi = gold_idx(r)
        if gi is None:
            st["skip_ov_gold_not_in_registry"] += 1
            continue
        if float((c3_vecs @ E[r["request"]]).max()) >= SEM_REJECT:
            st["reject_ov_semantic_near_confirm3"] += 1
            continue
        hc = c3_index.hits(r["request"], None)
        if any(hc[k] for k in ("exact_normalised", "template", "trigram_j50", "tfidf_80")):
            st["reject_ov_lexical_near_confirm3"] += 1
            continue
        if not sem_ok(c, "ov_tool"):
            continue
        tr = {"seen": "seen_tool", "unseen_tool": "unseen_tool", "unseen_family": "unseen_family", "alias": "alias_tool"}[B.grp[gi]]
        split = "s1_val" if int(hashlib.sha256(f"s1v:{r['pid']}".encode()).hexdigest(), 16) % 100 < VAL_SHARE * 100 else "s1_opt"
        its = make_items(c, split, tr, gi, [])
        if its is None:
            st["skip_build_ov_tool"] += 1
            accepted_vecs.pop()
            continue
        ov[split].append(its)
    # NO_CALL for O / V: dataset no-call rows of the N2 training splits (already built items, one K each; used by the
    # SFT-ctrl / SFT-hn checkpoints, never by the base model or the original SFT; not part of any evaluation set)
    nc_rows = [e for e in S.rows(S.PT / "n2/train_ctrl.jsonl") if e["label"] == "no_call" and e["provenance"].get("nocall_kind") == "dataset_irrelevant"]
    random.Random(SEED + 1).shuffle(nc_rows)
    used_texts = {e["request"].strip().lower() for e in c3_rows} | {its[0]["request"].strip().lower() for sp in ov.values() for its in sp}
    k_nc = 0
    for e in nc_rows:
        if k_nc >= N_NC_OPTVAL:
            break
        if e["request"].strip().lower() in used_texts:
            st["skip_ov_nocall_duplicate_text"] += 1
            continue
        hc = c3_index.hits(e["request"], None)
        if any(hc[k] for k in ("exact_normalised", "template", "trigram_j50", "tfidf_80")):
            st["reject_ov_nocall_lexical_near_confirm3"] += 1
            continue
        used_texts.add(e["request"].strip().lower())
        pid_ = e["provenance"]["pid"]
        split = "s1_val" if int(hashlib.sha256(f"s1v:{pid_}".encode()).hexdigest(), 16) % 100 < VAL_SHARE * 100 else "s1_opt"
        ov[split].append([dict(e, id=f"s1.{split}.nocall_n2train.{pid_}.k{e['k']}", split=split, track="nocall_n2train",
                               provenance=dict(e["provenance"], origin="n2/train_ctrl.jsonl", origin_id=e["id"]))])
        k_nc += 1
    # ---------------------------------------------------------------- write
    sealed = S.S1 / "sealed"
    sealed.mkdir(parents=True, exist_ok=True)
    p3 = sealed / "confirm3.jsonl"
    S.write_jsonl(p3, c3_rows)
    (sealed / "SEALED_DO_NOT_EVALUATE.txt").write_text(
        "confirm3 (S1-A, D-097): independent confirmation data for the skill-optimization study. Built and sealed before any "
        "skill description was generated. Not to be evaluated, inspected or used for optimization, selection or tuning without "
        "explicit approval and a registered freeze. pt_eval.py refuses this directory unless PT_S1_CONFIRM3_APPROVED=1.\n")
    files = {}
    for split, reqs in ov.items():
        p = S.S1 / f"{split}.jsonl"
        S.write_jsonl(p, [e for its in reqs for e in its])
        files[split] = {"file": str(p.relative_to(ROOT)), "sha256": S.sha(p), "requests": len(reqs), "items": sum(len(x) for x in reqs),
                        "by_track_requests": dict(collections.Counter(its[0]["track"] for its in reqs))}
    files["confirm3"] = {"file": str(p3.relative_to(ROOT)), "sha256": S.sha(p3), "requests": sum(len(c3[t]) for t in c3), "items": len(c3_rows),
                         "by_track_requests": {t: len(c3[t]) for t in c3}}
    # pairwise disjointness (pid and normalised text) of confirm3 / O / V
    sets = {"confirm3": c3_rows, "s1_opt": [e for its in ov["s1_opt"] for e in its], "s1_val": [e for its in ov["s1_val"] for e in its]}
    pidsets = {k: {e["provenance"]["pid"] for e in v} for k, v in sets.items()}
    txtsets = {k: {e["request"].strip().lower() for e in v} for k, v in sets.items()}
    disj = {f"{a}|{b}": {"pid_overlap": len(pidsets[a] & pidsets[b]), "text_overlap": len(txtsets[a] & txtsets[b])}
            for a in sets for b in sets if a < b}
    assert all(v["pid_overlap"] == 0 and v["text_overlap"] == 0 for v in disj.values()), disj
    c5 = [e for e in c3_rows if e["k"] == 5]
    strata = collections.Counter((e["track"], e["provenance"]["source"], e["provenance"]["nocall_kind"], e["provenance"]["request_region"]) for e in c5)
    man = {"decision": "D-097", "seed": SEED, "status": "SEALED (built before any skill text; evaluation needs separate approval)",
           "files": files, "k": list(S.KS), "filters": {"near_dup_jaccard": 0.5, "tfidf_max": 0.80, "semantic_bge_m3_reject": SEM_REJECT,
                                                         "semantic_flag": SEM_FLAG, "max_requests_per_gold_confirm3": MAX_PER_GOLD_C3},
           "prior_paper1_files": P["per_file"], "n_prior_paper1_texts": P["n_prior_texts"], "n_prior_pids": P["n_prior_pids"],
           "archived_files": P["archived_files"], "n_archived_texts": P["n_archived_texts"],
           "build_stats": dict(st), "confirm3_collected_before_balance": collected, "confirm3_balanced_requests": n_bal,
           "confirm3_tool_requests_unused_after_balance": len(unused_c3_tool), "reserved_nocall_pids": len(reserved_nc_pids),
           "confirm3_strata_requests": [{"track": a, "source": b, "nocall_kind": c, "request_region": d, "n": n} for (a, b, c, d), n in sorted(strata.items(), key=lambda kv: -kv[1])],
           "confirm3_flags_requests": {
               "flag_ambiguous_any_k": sum(any(e["provenance"]["flag_ambiguous"] for e in its) for t in c3 for its in c3[t]),
               "archived_sft_row": sum(e["provenance"]["archived_sft_row"] for e in c5),
               "archived_text_overlap": sum(bool(e["provenance"]["archived_text_overlap"]) for e in c5),
               "archived_eval_exposure_phase1_bfcl": sum(e["provenance"]["archived_eval_exposure"] for e in c5),
               "semantic_flag_0p85_0p90": sum(e["provenance"]["semantic_flag"] for e in c5)},
           "max_cos_prior_quantiles_confirm3": [round(float(q), 4) for q in np.quantile([e["provenance"]["max_cos_prior_request"] for e in c5], [0.5, 0.9, 0.99, 1.0])],
           "disjointness": disj, "registry_tools": len(B.reg), "trained_names": B.n_trained,
           "licenses_confirm3": dict(collections.Counter(e["provenance"]["license"] for e in c5))}
    (ROOT / "data/manifests/derived/pt_s1.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps({k: man[k] for k in ("files", "build_stats", "confirm3_collected_before_balance", "confirm3_strata_requests", "confirm3_flags_requests")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit({"prep": prep, "build": build}[sys.argv[1]]())
