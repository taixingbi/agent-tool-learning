"""Paper 1 ACL Tier 3 / ACL-6 (D-109): NEW evaluation data for prompt optimization, selection, calibration and a sealed holdout.

  PYTHONHASHSEED=0 .venv/bin/python -I paper1-post-training/acl/acl6_build.py

Built BEFORE any model, prompt or optimizer sees it. No model output is read.

Tool partition: the D-107 / ACL-1 partition, recomputed with acl1_build.tool_sets (H held-out families, B buffer, U unseen
tools, BU alias buffer, T trainable); the counts are asserted against data/manifests/derived/pt_acl1.json.

Requests: pool rows (public sources only, never a Paper 2 reserved pid or the Paper 2 region) that are
  - in NO earlier evaluation-like file and in NO ACL-1 file (train, GRPO pool, dev or eval) and in no Tier 2 file;
  - template-skeleton disjoint from every earlier evaluation-like file and every ACL-1 file;
  - not a near duplicate (pid, exact normalised text, skeleton, trigram Jaccard >= 0.5, TF-IDF >= 0.80) of any request in
    an earlier evaluation-like file, an ACL-1 file or a Tier 2 file (forward check), nor of another ACL-6 request;
  - FRESH first (in no earlier project file at all); requests that appeared only as training inputs of discontinued
    pre-ACL checkpoints (never evaluated, never used by a D-107 checkpoint) are a disclosed fallback.
Partitions (data/processed/pt/acl6/, gitignored):
  holdout  SEALED. 300 CALL requests (100 seen tool: gold is a D-107 training gold; 100 unseen tool: U; 100 unseen
           family: H, <= 12 per family) + 200 NO_CALL requests (dataset irrelevance: When2Call train, xLAM irrelevance,
           Glaive). Each request at K = 5, 20, 50 x distractor construction {rand, hard}: 6 items per request.
  cal      threshold calibration: 120 CALL (80 seen T, 40 U) + 120 NO_CALL; the holdout grid (6 items per request).
  sel      candidate selection (development): 140 CALL (100 T, 40 U) + 100 NO_CALL; one K per request, rand and hard.
  pareto   GEPA's own validation set (D_pareto): 150 items drawn from the D-107 SFT training inputs (ACL-1 train_std /
           train_hn, one construction per request), request-disjoint from opt.
  opt      GEPA's feedback set: 360 items drawn the same way. Rationale: fresh NO_CALL requests are scarce (about 420 survive
           the near-duplicate rules) and are reserved for holdout / cal / sel; the prompt optimizer sees the same data
           distribution as standard SFT (a development resource, never an evaluation set).
  Holdout gold names never appear as a gold or a candidate in cal / sel / pareto / opt; H tools appear only in the holdout.
Distractor constructions (candidate validity rules are the N2 / ACL-1 rules verbatim):
  rand  gold + random tools.
  hard  CALL: the N2 hard mix (40 % nearest by bge-m3 to the gold, 20 % BM25 to the request, rest random); items with a
        distractor at 0.80 <= cosine < 0.88 to the gold are FLAGGED as ambiguous (never relabelled).
        NO_CALL: the tools the source dataset itself offered with the request (dataset-certified irrelevant), then 20 %
        BM25 to the request, rest random.
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import random
import sys
from pathlib import Path

if __name__ == "__main__" and (os.environ.get("PYTHONHASHSEED") != "0" or sys.flags.ignore_environment):   # -I ignores it: re-exec
    os.execve(sys.executable, [sys.executable, "-s", "-P", __file__, *sys.argv[1:]], dict(os.environ, PYTHONHASHSEED="0"))

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark",
          "paper1-post-training/acl"):
    sys.path.insert(0, str(ROOT / p))
import acl1_build as A  # noqa: E402
import p1b_build as PB  # noqa: E402
from routing.core import norm_name, tokens  # noqa: E402
from scripts.p4g_audit import grams, norm as anorm, skeleton  # noqa: E402
from pt_build import region  # noqa: E402
from pt_n9_build import load_registry  # noqa: E402

PROC, PT = ROOT / "data/processed/paper1", ROOT / "data/processed/pt"
OUT = PT / "acl6"
MAN = ROOT / "data/manifests/derived/pt_acl6.json"
SEED = 109001
GRID_K, SEL_K, OPT_K = (5, 20, 50), (5, 20, 50), (5, 10, 20, 50)
QUOTA = {  # partition -> {track: n requests}
    "holdout": {"seen_tool": 100, "unseen_tool": 100, "unseen_family": 100, "nocall": 200},
    "cal": {"seen_tool": 80, "unseen_tool": 40, "nocall": 100},
    "sel": {"seen_tool": 100, "unseen_tool": 40, "nocall": 80},
}
NC_SOURCE_CAP = 100                     # holdout NO_CALL: natural shuffled mix, at most 100 requests from one source
N_OPT, N_PARETO = 360, 150
PER_FAMILY_MAX = 12
GOLD_CAP = 2
ACL1_COUNTS = {"H": 1784, "B": 1275, "U": 692, "BU": 521, "T": 1241}


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def prior_files():
    out = []
    for f in sorted(set(PROC.rglob("*.jsonl")) | set(PT.rglob("*.jsonl"))):
        if "acl6" in f.parts or f.name in ("pool.jsonl", "registry.jsonl") or "embed" in f.name or "rendered" in f.name \
                or "kimi_history" in f.name:
            continue
        out.append(f)
    return out


def main():
    reg, M = load_registry()
    S = A.tool_sets(reg, M)
    isH, isB, isT, isU, isBU, grp = S["isH"], S["isB"], S["isT"], S["isU"], S["isBU"], S["grp"]
    got = {"H": int(isH.sum()), "B": int(isB.sum()), "U": int(isU.sum()), "BU": int(isBU.sum()), "T": int(isT.sum())}
    assert got == ACL1_COUNTS, got
    name2idx = {}
    for i, t in enumerate(reg):
        name2idx.setdefault((t["name"], t["description"]), i)
    BM = PB.BM25([tokens(t["name"] + " " + t["description"]) for t in reg])
    DT = [frozenset(tokens(t["description"])) for t in reg]
    NT = [frozenset(tokens(t["name"])) for t in reg]
    NN = [norm_name(t["name"]) for t in reg]

    def valid(i, j, cos):
        if NN[i] == NN[j] or cos >= A.COS_MAX:
            return False
        return not (A.jac(DT[i], DT[j]) >= 0.25 or A.jac(NT[i], NT[j]) >= 0.34)

    # ---- prior project data
    evalp, trainp, prior_sk, prior_texts, prior_pids = set(), set(), set(), [], []
    acl1_train_golds, acl1_train_cands, acl1_eval_golds = set(), set(), set()
    pf = prior_files()
    for f in pf:
        rel = "/".join(f.parts[-2:])
        is_acl1 = "acl1" in f.parts
        trainlike = rel in A.TRAINLIKE
        for l in open(f):
            e = json.loads(l)
            p = (e.get("provenance") or {}).get("pid") or e.get("pid")
            if p:
                (trainp if (trainlike and not is_acl1) else evalp).add(p)
            if e.get("request") and (is_acl1 or not trainlike):
                prior_sk.add(skeleton(e["request"]))
                prior_texts.append(e["request"])
                prior_pids.append(p or "")
            if is_acl1 and f.name in ("train_std.jsonl", "train_hn.jsonl", "grpo_pool_hn.jsonl", "dev.jsonl"):
                for c in e.get("candidates", []):
                    acl1_train_cands.add(norm_name(c["name"]))
                if e.get("label") == "tool" and f.name != "dev.jsonl":
                    acl1_train_golds.add(norm_name(e["gold_name"]))
            if is_acl1 and f.name == "eval.jsonl" and e.get("label") == "tool":
                acl1_eval_golds.add(norm_name(e["gold_name"]))
    # Tier 2 request texts (external benchmarks; disjoint sources, checked anyway)
    for f in sorted((PT / "acl5").glob("*.jsonl")):
        for l in open(f):
            e = json.loads(l)
            if e.get("request"):
                prior_texts.append(e["request"])
                prior_pids.append("")
    from utrb_common import TextIndex
    PRIOR = TextIndex(prior_texts, [p for p in prior_pids if p])
    reserved = set(json.load(open(PROC / "bench/paper2_reserved_pids.json"))["pids"])
    stats = collections.Counter()
    cand = collections.defaultdict(list)
    for l in open(PROC / "pool.jsonl"):
        r = json.loads(l)
        if r["category"] not in ("single_tool", "no_call") or r["source"] not in PB.PUBLIC or r["pid"] in reserved or r["pid"] in evalp:
            continue
        if region(r["request"]) == "p2":
            continue
        if skeleton(r["request"]) in prior_sk:
            stats["reject_prior_skeleton"] += 1
            continue
        gi = None
        if r["category"] == "single_tool":
            g = next((t for t in r["offered"] if t["name"] == r["gold_name"]), None)
            gi = name2idx.get((g["name"], g["description"])) if g else None
            if gi is None or grp[gi] == "paper2":
                continue
            tr = "unseen_family" if isH[gi] else ("buffer" if (isB[gi] or isBU[gi]) else ("unseen_tool" if isU[gi] else
                                                                                         ("seen_tool" if isT[gi] else "other")))
            if tr in ("buffer", "other"):
                continue
        else:
            tr = "nocall"
        cand[tr].append(dict(r, _gi=gi, _track=tr, _fresh=r["pid"] not in trainp))
    for tr, v in cand.items():
        random.Random(f"{SEED}:{tr}").shuffle(v)
        v.sort(key=lambda r: not r["_fresh"])
        stats[f"available_{tr}"] = len(v)
        stats[f"available_{tr}_fresh"] = sum(r["_fresh"] for r in v)

    # ---- request selection: near-duplicate disjoint from prior data and within ACL-6
    from pt_n8_build import Tfidf
    allr = [r for v in cand.values() for r in v]
    TF = Tfidf([r["request"] for r in allr])
    pos = {r["pid"]: k for k, r in enumerate(allr)}
    kept_k, kept_gr, ginv, used_sk, used_pid = set(), [], collections.defaultdict(list), set(), set()
    prior_hit_cache = {}

    def prior_hit(r):
        if r["pid"] not in prior_hit_cache:
            h = PRIOR.hits(r["request"], r["pid"])
            prior_hit_cache[r["pid"]] = any(h.values())
        return prior_hit_cache[r["pid"]]

    def near_kept(r):
        g_ = grams(anorm(r["request"]))
        c = collections.Counter(kk for x in g_ for kk in ginv.get(x, ()))
        if any(len(g_ & kept_gr[kk]) / max(1, len(g_ | kept_gr[kk])) >= 0.5 for kk, _ in c.most_common(40)):
            return True
        q = TF.vecs[pos[r["pid"]]]
        cc = collections.Counter(k for t in q for k in TF.inv.get(t, ())[:3000] if k in kept_k)
        return any(sum(x * TF.vecs[k].get(t, 0.0) for t, x in q.items()) >= 0.80 for k, _ in cc.most_common(60))

    gold_count = collections.Counter()
    holdout_golds = set()

    def take(lst, n, accept, on_accept=None):
        out, per_f = [], collections.Counter()
        for r in lst:
            if len(out) >= n:
                break
            if r["pid"] in used_pid or skeleton(r["request"]) in used_sk:
                continue
            gname = NN[r["_gi"]] if r["_gi"] is not None else None
            if gname and gold_count[gname] >= GOLD_CAP:
                continue
            if not accept(r, gname, per_f):
                continue
            if prior_hit(r):
                stats["reject_near_prior"] += 1
                continue
            if near_kept(r):
                stats["reject_near_acl6"] += 1
                continue
            if gname:
                gold_count[gname] += 1
            if r["_track"] == "unseen_family":
                per_f[S["fam"][r["_gi"]]] += 1
            if on_accept:
                on_accept(r)
            used_pid.add(r["pid"])
            used_sk.add(skeleton(r["request"]))
            kept_k.add(pos[r["pid"]])
            kept_gr.append(grams(anorm(r["request"])))
            for x in kept_gr[-1]:
                ginv[x].append(len(kept_gr) - 1)
            out.append(r)
        return out

    sel_rows = {}
    # holdout first
    H_ = {}
    H_["seen_tool"] = take(cand["seen_tool"], QUOTA["holdout"]["seen_tool"], lambda r, g, pf_: g in acl1_train_golds)
    H_["unseen_tool"] = take(cand["unseen_tool"], QUOTA["holdout"]["unseen_tool"], lambda r, g, pf_: True)
    H_["unseen_family"] = take(cand["unseen_family"], QUOTA["holdout"]["unseen_family"],
                               lambda r, g, pf_: pf_[S["fam"][r["_gi"]]] < PER_FAMILY_MAX)
    src_n = collections.Counter()

    H_["nocall"] = take(cand["nocall"], QUOTA["holdout"]["nocall"], lambda r, g, pf_: src_n[r["source"]] < NC_SOURCE_CAP,
                        on_accept=lambda r: src_n.__setitem__(r["source"], src_n[r["source"]] + 1))
    sel_rows["holdout"] = H_
    for v in H_.values():
        for r in v:
            if r["_gi"] is not None:
                holdout_golds.add(NN[r["_gi"]])
    # the other partitions: golds name-disjoint from holdout golds
    for part in ("cal", "sel"):
        d = {}
        for tr, n in QUOTA[part].items():
            if tr == "nocall":
                d[tr] = take(cand["nocall"], n, lambda r, g, pf_: True)
            else:
                d[tr] = take(cand[tr], n, lambda r, g, pf_: g not in holdout_golds)
        sel_rows[part] = d
    for part, d in sel_rows.items():
        for tr, v in d.items():
            stats[f"{part}_{tr}"] = len(v)
            stats[f"{part}_{tr}_fresh"] = sum(r["_fresh"] for r in v)
            if len(v) < QUOTA[part][tr]:
                stats[f"SHORTFALL_{part}_{tr}"] = QUOTA[part][tr] - len(v)

    # ---- candidate lists
    hold_mask = grp != "paper2"
    other_mask = (grp != "paper2") & ~isH & np.array([n not in holdout_golds for n in NN])

    def build(req, gold, K, mask, irng, mode, offered):
        need = K - (1 if gold is not None else 0)
        pick, names, flag, n_off = [], set(), False, 0
        if gold is not None:
            names.add(NN[gold])

        def tk(i, cos):
            nonlocal flag
            if not mask[i] or NN[i] in names or i == gold:
                return False
            if gold is not None and not valid(i, gold, cos):
                return False
            if gold is not None and cos >= A.COS_FLAG:
                flag = True
            names.add(NN[i])
            pick.append(i)
            return True
        if mode == "hard" and gold is None:
            for i in offered:
                if len(pick) >= need:
                    break
                n_off += tk(i, 0.0)
        n_sem = round(0.4 * need) if (mode == "hard" and gold is not None) else 0
        n_lex = round(0.2 * need) if mode == "hard" else 0
        if gold is not None and n_sem:
            sims = M @ M[gold]
            for i in np.argsort(-sims)[:1500]:
                if len(pick) >= n_sem:
                    break
                tk(int(i), float(sims[i]))
        if n_lex:
            gotl = 0
            for i, _ in BM.top(tokens(req), 400):
                if gotl >= n_lex or len(pick) >= need:
                    break
                gotl += tk(i, float(M[i] @ M[gold]) if gold is not None else 0.0)
        pool_idx = np.flatnonzero(mask)
        tries = 0
        while len(pick) < need and tries < 50 * need:
            tries += 1
            i = int(pool_idx[irng.randrange(len(pool_idx))])
            tk(i, float(M[i] @ M[gold]) if gold is not None else 0.0)
        if len(pick) < need:
            return None
        maxcos = max((float(M[i] @ M[gold]) for i in pick), default=0.0) if gold is not None else None
        return ([reg[gold]] if gold is not None else []) + [reg[i] for i in pick], flag, n_off, maxcos

    def finalize(base, cands, gold, irng):
        ids, out = set(), []
        for t in cands:
            while True:
                tid = "t_" + "".join(irng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(5))
                if tid not in ids:
                    ids.add(tid)
                    break
            out.append({"tool_id": tid, "name": t["name"], "description": t["description"]})
        irng.shuffle(out)
        g = [c["tool_id"] for c in out if gold is not None and c["name"] == gold["name"] and c["description"] == gold["description"]]
        return dict(base, candidates=out, gold=g if gold is not None else ["NO_CALL"], label="tool" if gold is not None else "no_call",
                    gold_name=gold["name"] if gold is not None else None, k=len(out))

    SPLIT = {"holdout": "test", "cal": "dev", "sel": "dev"}   # pt_eval split names (test = sealed)
    files = {}
    for part, d in sel_rows.items():
        items = []
        mask = hold_mask if part == "holdout" else other_mask
        for tr in ("seen_tool", "unseen_tool", "unseen_family", "nocall"):
            for r in d.get(tr, []):
                gi = r["_gi"]
                offered = [name2idx[(t["name"], t["description"])] for t in r["offered"]
                           if (t["name"], t["description"]) in name2idx] if gi is None else []
                prng = random.Random(f"{SEED}:{part}:{r['pid']}")
                if part in ("holdout", "cal"):
                    grid = [(K, m) for K in GRID_K for m in ("rand", "hard")]
                elif part == "sel":
                    K = prng.choice(SEL_K)
                    grid = [(K, "rand"), (K, "hard")]
                else:
                    grid = [(prng.choice(OPT_K), prng.choice(("rand", "hard")))]
                for K, mode in grid:
                    b = build(r["request"], gi, K, mask, random.Random(f"{SEED}:{part}:{r['pid']}:{K}:{mode}"), mode, offered)
                    if not b:
                        stats[f"{part}_skip_build"] += 1
                        continue
                    base = {"id": f"acl6.{part}.{tr}.{mode}.k{K}.{r['pid']}", "request": r["request"], "split": SPLIT[part],
                            "track": tr, "subtype": mode, "partition": part,
                            "provenance": {"pid": r["pid"], "source": r["source"], "nocall_kind": r["nocall_kind"],
                                           "flag_ambiguous": b[1], "fresh": r["_fresh"], "n_dataset_offered": b[2],
                                           "max_cos_gold": None if b[3] is None else round(b[3], 4),
                                           "family": int(S["fam"][gi]) if (gi is not None and isH[gi]) else None}}
                    items.append(finalize(base, b[0], reg[gi] if gi is not None else None,
                                          random.Random(f"{SEED}:{part}:fin:{r['pid']}:{K}:{mode}")))
        OUT.mkdir(parents=True, exist_ok=True)
        p = OUT / f"{part}.jsonl"
        with open(p, "w") as f:
            for e in items:
                f.write(json.dumps(e) + "\n")
        files[part] = {"path": str(p.relative_to(ROOT)), "sha256": sha_file(p), "items": len(items),
                       "requests": len({e["provenance"]["pid"] for e in items}),
                       "by_track": dict(collections.Counter(e["track"] for e in items)),
                       "by_label": dict(collections.Counter(e["label"] for e in items)),
                       "by_k": {str(k): v for k, v in sorted(collections.Counter(e["k"] for e in items).items())},
                       "by_construction": dict(collections.Counter(e["subtype"] for e in items)),
                       "flagged_ambiguous": sum(e["provenance"]["flag_ambiguous"] for e in items),
                       "fresh_requests": len({e["provenance"]["pid"] for e in items if e["provenance"]["fresh"]})}
    # ---- opt / pareto: from the D-107 SFT training inputs (development resource), one construction per request
    tr_items = collections.defaultdict(dict)
    for arm in ("std", "hn"):
        for l in open(PT / "acl1" / f"train_{arm}.jsonl"):
            e = json.loads(l)
            tr_items[e["provenance"]["pid"]][arm] = e
    hg = holdout_golds
    ok_pids = sorted(p for p, d in tr_items.items() if len(d) == 2 and not any(
        norm_name(c["name"]) in hg for e in d.values() for c in e["candidates"]))
    random.Random(f"{SEED}:optpareto").shuffle(ok_pids)
    stats["opt_pareto_eligible_requests"] = len(ok_pids)
    for part, lo, hi in (("opt", 0, N_OPT), ("pareto", N_OPT, N_OPT + N_PARETO)):
        items = []
        for p_ in ok_pids[lo:hi]:
            arm = random.Random(f"{SEED}:{part}:{p_}").choice(("std", "hn"))
            e = dict(tr_items[p_][arm])
            e = dict(e, id=f"acl6.{part}.{e['track']}.{'rand' if arm == 'std' else 'hard'}.k{e['k']}.{p_}", split="dev",
                     subtype="rand" if arm == "std" else "hard", partition=part,
                     provenance=dict(e["provenance"], acl1_source_id=e["id"]))
            items.append(e)
        pth = OUT / f"{part}.jsonl"
        with open(pth, "w") as f:
            for e in items:
                f.write(json.dumps(e) + "\n")
        files[part] = {"path": str(pth.relative_to(ROOT)), "sha256": sha_file(pth), "items": len(items), "requests": len(items),
                       "source": "ACL-1 train_std / train_hn (D-107 SFT training inputs)",
                       "by_label": dict(collections.Counter(e["label"] for e in items)),
                       "by_k": {str(k): v for k, v in sorted(collections.Counter(e["k"] for e in items).items())},
                       "by_construction": dict(collections.Counter(e["subtype"] for e in items))}
    # holdout tool exposure (for the contamination audit; checkpoint training = ACL-1 train/GRPO pool inputs)
    hold = [json.loads(l) for l in open(OUT / "holdout.jsonl")]
    ex = collections.Counter()
    for e in hold:
        if e["label"] != "tool":
            continue
        g = norm_name(e["gold_name"])
        if e["subtype"] == "rand" and e["k"] == 5:
            ex[f"{e['track']}_requests"] += 1
            ex[f"{e['track']}_gold_is_acl1_training_gold"] += g in acl1_train_golds
            ex[f"{e['track']}_gold_in_acl1_training_or_dev_candidates"] += g in acl1_train_cands
            ex[f"{e['track']}_gold_was_acl1_eval_gold"] += g in acl1_eval_golds
    MAN.parent.mkdir(parents=True, exist_ok=True)
    man = {"decision": "D-109", "builder": "paper1-post-training/acl/acl6_build.py", "builder_sha256": sha_file(__file__),
           "seed": SEED, "registry_sha256": sha_file(PROC / "registry.jsonl"), "pool_sha256": sha_file(PROC / "pool.jsonl"),
           "prior_files_checked": len(pf), "prior_eval_like_pids": len(evalp), "prior_training_only_pids": len(trainp - evalp),
           "prior_texts_indexed": len(prior_texts), "tool_partition": got, "quota": QUOTA, "nocall_source_cap": NC_SOURCE_CAP,
           "holdout_nocall_by_source": dict(src_n),
           "files": files, "holdout_gold_exposure": dict(ex), "holdout_gold_names": len(holdout_golds),
           "stats": dict(sorted(stats.items()))}
    MAN.write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps({k: man[k] for k in ("files", "holdout_gold_exposure", "stats")}, indent=1))


if __name__ == "__main__":
    main()
