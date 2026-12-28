"""Paper 1 ACL extension / ACL-1 (D-106): family-disjoint training data and a NEW sealed holdout (CPU, deterministic).

  PYTHONHASHSEED=0 .venv/bin/python -I paper1-post-training/acl/acl1_build.py

Built BEFORE any model is trained or evaluated on it. No model output is read.

Tools (registry, bge-m3; the N2 k-means families, k = 40, seed 85001):
  H   held-out families: the 4 N2 held-out clusters + 6 further clusters (40-200 seen tools; seed 106001),
      extended by normalised name (every registry entry with a held-out name is held out)
  B   buffer: any other tool with bge-m3 cosine >= 0.80, name-token Jaccard >= 0.5 or an identical description to
      some H tool (name-extended). Never trained, never an eval gold.
  U   unseen tools (outside H and B): the never-trained Paper 1 "unseen" hash group + a random 12% of the remaining
      seen-group names (U2, seed 106001), excluded from all training inputs
  BU  alias buffer around U: any other tool with cosine >= 0.88, name-token Jaccard >= 0.5 or an identical description
      to some U tool (name-extended); never trained, never an eval gold
  T   trainable tools: seen hash group minus H, B, U and BU
  Paper 2 hash-group tools and Paper 2 reserved requests are never used.

Requests (data/processed/paper1/pool.jsonl, public sources only, never a Paper 2 reserved pid):
  eval / dev: pid in no earlier evaluation-like file and skeleton-disjoint from all of them; FRESH requests (in no
              earlier project file at all) first, never-evaluated earlier-training requests only as a fallback
  training:   training-region requests whose pid was never in an earlier evaluation-like file, skeleton- and
              near-duplicate-disjoint (trigram Jaccard >= 0.5, TF-IDF >= 0.80 both ways) from eval and dev
Sets (gitignored data/processed/pt/acl1/):
  train_std  4,000 requests; K mix {5:.2,10:.3,20:.25,50:.15,100:.1}; RANDOM distractors from T      (arm M3)
  train_hn   the same requests, labels and K; N2 hard mix (40% semantic, 20% lexical, rest random) (arm M4)
  grpo_pool  1,200 further requests, hard mix (optional arm M5)
  dev        80 seen-tool + 80 NO_CALL requests x K = 5, 20, 100; candidates from T only (calibration and
             checkpoint selection never see an H, B or U tool)
  eval       SEALED: 150 requests per track (seen_tool / unseen_tool / unseen_family / nocall) x K = 5, 10,
             20, 50, 100; unseen_family balanced at 15 requests per held-out family; <= 2 requests per gold
Candidate rules are the N2 rules verbatim (pt_n2_build.py): not name-equal, description Jaccard < 0.25, name
Jaccard < 0.34, cosine < 0.88; 0.80-0.88 flags the item (never relabelled); fresh random Tool IDs, shuffled.
"""
from __future__ import annotations

import collections
import hashlib
import json
import random
import sys
from pathlib import Path

import os

if __name__ == "__main__" and (os.environ.get("PYTHONHASHSEED") != "0" or sys.flags.ignore_environment):   # -I ignores it: re-exec
    os.execve(sys.executable, [sys.executable, "-s", "-P", __file__, *sys.argv[1:]], dict(os.environ, PYTHONHASHSEED="0"))

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark"):
    sys.path.insert(0, str(ROOT / p))
import p1b_build as PB  # noqa: E402
from routing.core import norm_name, tokens  # noqa: E402
from scripts.p4g_audit import grams, norm as anorm, skeleton  # noqa: E402
from pt_build import region  # noqa: E402
from pt_n9_build import load_registry  # noqa: E402

PROC, PT = ROOT / "data/processed/paper1", ROOT / "data/processed/pt"
OUT = PT / "acl1"
MAN = ROOT / "data/manifests/derived/pt_acl1.json"
SEED, N2_SEED = 106001, 85001
KW = {5: .20, 10: .30, 20: .25, 50: .15, 100: .10}
N_TRAIN, N_POOL, NC_SHARE = 4000, 1200, 0.43
N_EVAL, N_DEV, PER_FAMILY = 150, 80, 15
EVAL_K, DEV_K = (5, 10, 20, 50, 100), (5, 20, 100)
COS_MAX, COS_FLAG, BUFFER, ALIAS = 0.88, 0.80, 0.80, 0.88
N_EXTRA_HELD = 6
U2_SHARE = 0.12
TRAINLIKE = {"bench/train.jsonl", "pt/train_grpo.jsonl", "pt/train_sft.jsonl", "n2/train_ctrl.jsonl", "n2/train_hn.jsonl",
             "n2/train_hn_cur.jsonl", "n2/grpo_pool_hn.jsonl", "n9/train.jsonl"}


def jac(a, b):
    a, b = set(a), set(b)
    return len(a & b) / max(1, len(a | b))


def prior_files():
    out = []
    for f in sorted(set(PROC.rglob("*.jsonl")) | set(PT.rglob("*.jsonl"))):
        if "acl1" in f.parts or f.name in ("pool.jsonl", "registry.jsonl") or "embed" in f.name or "rendered" in f.name \
                or "kimi_history" in f.name:
            continue
        out.append(f)
    return out


def tool_sets(reg, M):
    k = 40
    r0 = np.random.default_rng(N2_SEED)
    C = M[r0.choice(len(M), k, replace=False)]
    for _ in range(25):
        lab = (M @ C.T).argmax(1)
        C = np.stack([M[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        C /= np.linalg.norm(C, axis=1, keepdims=True) + 1e-9
    lab = (M @ C.T).argmax(1)
    grp = np.array([PB.tool_group(t["name"]) for t in reg])          # seen / unseen / paper2
    sizes = collections.Counter(lab[grp == "seen"].tolist())
    elig = sorted(j for j, n in sizes.items() if 40 <= n <= 200)
    n2held = sorted(random.Random(N2_SEED).sample(elig, 4))
    extra = sorted(random.Random(SEED).sample([j for j in elig if j not in n2held], N_EXTRA_HELD))
    held = sorted(n2held + extra)
    hnames = {norm_name(reg[i]["name"]) for i in range(len(reg)) if lab[i] in set(held)}
    isH = np.array([norm_name(t["name"]) in hnames for t in reg]) & (grp != "paper2")
    NT = [frozenset(tokens(t["name"])) for t in reg]
    DESC = [" ".join(t["description"].lower().split()) for t in reg]

    def near_mask(ref, cos_thr):
        """tools near some ref tool: cosine >= cos_thr, name-token Jaccard >= 0.5 or identical description"""
        Ri = np.flatnonzero(ref)
        sim = (M @ M[Ri].T).max(1)
        rdesc = {DESC[i] for i in Ri}
        inv = collections.defaultdict(list)
        for i in Ri:
            for w in NT[i]:
                inv[w].append(i)

        def near(i):
            if sim[i] >= cos_thr or DESC[i] in rdesc:
                return True
            c = collections.Counter(j for w in NT[i] for j in inv.get(w, ()))
            return any(len(NT[i] & NT[j]) / max(1, len(NT[i] | NT[j])) >= 0.5 for j, _ in c.most_common(50))
        return np.array([(not ref[i]) and near(i) for i in range(len(reg))]), sim
    nearH, simH = near_mask(isH, BUFFER)
    bnames = {norm_name(reg[i]["name"]) for i in np.flatnonzero(nearH)}
    isB = np.array([norm_name(t["name"]) in bnames for t in reg]) & ~isH & (grp != "paper2")   # name-extended, as H
    # U: the never-trained Paper 1 "unseen" hash group + a random U2_SHARE of seen-group names (outside H and B)
    seen_names = sorted({norm_name(reg[i]["name"]) for i in np.flatnonzero((grp == "seen") & ~isH & ~isB)})
    u2 = set(random.Random(f"{SEED}:u2").sample(seen_names, round(U2_SHARE * len(seen_names))))
    isU = ((grp == "unseen") | np.array([norm_name(t["name"]) in u2 for t in reg])) & ~isH & ~isB & (grp != "paper2")
    # alias buffer BU around U: cosine >= 0.88, name-token Jaccard >= 0.5 or identical description (name-extended)
    rest = np.flatnonzero((grp == "seen") & ~isH & ~isB & ~isU)
    nearU, _ = near_mask(isU, ALIAS)
    bu_names = {norm_name(reg[i]["name"]) for i in rest if nearU[i]}
    isBU = np.array([norm_name(t["name"]) in bu_names for t in reg]) & ~isH & ~isB & ~isU & (grp != "paper2")
    isT = (grp == "seen") & ~isH & ~isB & ~isU & ~isBU
    # family of a held-out tool: its own cluster if held, else the held cluster of a same-name entry
    fam = {}
    for i in np.flatnonzero(isH):
        fam[i] = int(lab[i]) if lab[i] in set(held) else None
    by_name = collections.defaultdict(set)
    for i in np.flatnonzero(isH):
        if fam[i] is not None:
            by_name[norm_name(reg[i]["name"])].add(fam[i])
    for i in np.flatnonzero(isH):
        if fam[i] is None:
            fam[i] = min(by_name[norm_name(reg[i]["name"])])
    return dict(lab=lab, grp=grp, held=held, n2held=n2held, extra=extra, isH=isH, isB=isB, isT=isT, isU=isU, isBU=isBU, fam=fam, simH=simH,
                n_u2=len(u2))


def build_all(excl: frozenset, write: bool) -> list:
    reg, M = load_registry()
    S = tool_sets(reg, M)
    isH, isB, isT, isU, isBU, grp = S["isH"], S["isB"], S["isT"], S["isU"], S["isBU"], S["grp"]
    name2idx = {}
    for i, t in enumerate(reg):
        name2idx.setdefault((t["name"], t["description"]), i)
    BM = PB.BM25([tokens(t["name"] + " " + t["description"]) for t in reg])
    DT = [frozenset(tokens(t["description"])) for t in reg]
    NT = [frozenset(tokens(t["name"])) for t in reg]
    NN = [norm_name(t["name"]) for t in reg]
    DESC = [" ".join(t["description"].lower().split()) for t in reg]
    isUe = isU                                   # alias-free by construction (BU removed from T)
    def valid(i, j, cos):
        if NN[i] == NN[j] or cos >= COS_MAX:
            return False
        return not (jac(DT[i], DT[j]) >= 0.25 or jac(NT[i], NT[j]) >= 0.34)

    def build(req, gold, K, mask, irng, mode):
        need = K - (1 if gold is not None else 0)
        pick, names, flag = [], set(), False
        if gold is not None:
            names.add(NN[gold])

        def take(i, cos):
            nonlocal flag
            if not mask[i] or NN[i] in names or i == gold:
                return False
            if gold is not None and not valid(i, gold, cos):
                return False
            if gold is not None and cos >= COS_FLAG:
                flag = True
            names.add(NN[i])
            pick.append(i)
            return True
        n_sem = round(0.4 * need) if mode == "hard" else 0
        n_lex = round(0.2 * need) if mode == "hard" else 0
        if gold is not None and n_sem:
            sims = M @ M[gold]
            for i in np.argsort(-sims)[:1500]:
                if len(pick) >= n_sem:
                    break
                take(int(i), float(sims[i]))
        if n_lex:
            got = 0
            for i, _ in BM.top(tokens(req), 400):
                if got >= n_lex:
                    break
                got += take(i, float(M[i] @ M[gold]) if gold is not None else 0.0)
        pool_idx = np.flatnonzero(mask)
        tries = 0
        while len(pick) < need and tries < 50 * need:
            tries += 1
            i = int(pool_idx[irng.randrange(len(pool_idx))])
            take(i, float(M[i] @ M[gold]) if gold is not None else 0.0)
        if len(pick) < need:
            return None
        return ([reg[gold]] if gold is not None else []) + [reg[i] for i in pick], flag, pick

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

    # ---- prior project data: pids (evaluation-like vs training-only) and skeletons
    evalp, trainp, prior_sk = set(), set(), set()
    pf = prior_files()
    for f in pf:
        rel = "/".join(f.parts[-2:])
        for l in open(f):
            e = json.loads(l)
            p = (e.get("provenance") or {}).get("pid") or e.get("pid")
            if p:
                (trainp if rel in TRAINLIKE else evalp).add(p)
            if e.get("request") and rel not in TRAINLIKE:
                prior_sk.add(skeleton(e["request"]))          # skeletons of every evaluation-like file
    reserved = set(json.load(open(PROC / "bench/paper2_reserved_pids.json"))["pids"])
    pool = [json.loads(l) for l in open(PROC / "pool.jsonl")]

    def gold_idx(r):
        g = next((t for t in r["offered"] if t["name"] == r["gold_name"]), None)
        return name2idx.get((g["name"], g["description"])) if g else None
    stats = collections.Counter()
    cand = collections.defaultdict(list)          # (use, track) -> rows
    for r in pool:
        if r["category"] not in ("single_tool", "no_call") or r["source"] not in PB.PUBLIC or r["pid"] in reserved or r["pid"] in evalp \
                or r["pid"] in excl:
            continue
        rg = region(r["request"])
        if rg == "p2":
            continue
        gi = gold_idx(r) if r["category"] == "single_tool" else None
        if r["category"] == "single_tool":
            if gi is None or grp[gi] == "paper2":
                continue
            tr = "unseen_family" if isH[gi] else ("buffer" if (isB[gi] or isBU[gi]) else ("unseen_tool" if isU[gi] else "seen_tool"))
        else:
            tr = "nocall"
        fresh = r["pid"] not in trainp
        r = dict(r, _gi=gi, _track=tr, _region=rg, _fresh=fresh)
        if skeleton(r["request"]) not in prior_sk:
            cand[("heldout", tr)].append(r)
        if rg == "train" and tr in ("seen_tool", "nocall"):
            cand[("train", tr)].append(r)
        stats[f"pool_{tr}_{'fresh' if fresh else 'trained_before'}"] += 1
    for key, v in cand.items():
        random.Random(SEED).shuffle(v)
        if key[0] == "heldout":
            v.sort(key=lambda r: not r["_fresh"])      # fresh requests first; never-evaluated trained-before ones as fallback
    # ---- eval and dev requests (seen-tool eval needs the training golds: chosen after training)
    used_sk = set()
    hold_pids = set()
    from pt_n8_build import Tfidf
    all_held = [r for key, v in sorted(cand.items()) if key[0] == "heldout" for r in v]
    TFH = Tfidf([r["request"] for r in all_held])
    hpos = {r["pid"]: k for k, r in enumerate(all_held)}
    kept_k, kept_gr, ginv = set(), [], collections.defaultdict(list)

    def near_kept(r):
        """trigram Jaccard >= 0.5 or TF-IDF >= 0.80 to an already-held request (both directions are symmetric here)"""
        g_ = grams(anorm(r["request"]))
        c = collections.Counter(kk for x in g_ for kk in ginv.get(x, ()))
        if any(len(g_ & kept_gr[kk]) / max(1, len(g_ | kept_gr[kk])) >= 0.5 for kk, _ in c.most_common(40)):
            return True
        q = TFH.vecs[hpos[r["pid"]]]
        cc = collections.Counter(k for t in q for k in TFH.inv.get(t, ())[:3000] if k in kept_k)
        return any(sum(x * TFH.vecs[k].get(t, 0.0) for t, x in q.items()) >= 0.80 for k, _ in cc.most_common(60))

    def take_unique(lst, n, cap_gold=2, per_family=None):
        out, per_g, per_f = [], collections.Counter(), collections.Counter()
        for r in lst:
            if len(out) >= n:
                break
            sk = skeleton(r["request"])
            if sk in used_sk or r["pid"] in hold_pids:
                continue
            gname = norm_name(r["gold_name"]) if r["_gi"] is not None else None
            if gname and per_g[gname] >= cap_gold:
                continue
            if per_family is not None and per_f[S["fam"][r["_gi"]]] >= per_family:
                continue
            if near_kept(r):
                stats["held_reject_near_duplicate"] += 1
                continue
            if per_family is not None:
                per_f[S["fam"][r["_gi"]]] += 1
            if gname:
                per_g[gname] += 1
            used_sk.add(sk)
            hold_pids.add(r["pid"])
            kept_k.add(hpos[r["pid"]])
            kept_gr.append(grams(anorm(r["request"])))
            for x in kept_gr[-1]:
                ginv[x].append(len(kept_gr) - 1)
            out.append(r)
        return out
    OVER = 1.4                                   # oversample; trimmed after the reverse check against training
    split_rows = {"eval": {}, "dev": {}}
    split_rows["eval"]["nocall"] = take_unique(cand[("heldout", "nocall")], round(OVER * N_EVAL))
    split_rows["dev"]["nocall"] = take_unique(cand[("heldout", "nocall")], round(OVER * N_DEV))
    split_rows["eval"]["unseen_tool"] = take_unique([r for r in cand[("heldout", "unseen_tool")] if isUe[r["_gi"]]], round(OVER * N_EVAL))
    split_rows["eval"]["unseen_family"] = take_unique(cand[("heldout", "unseen_family")], 10 * (PER_FAMILY + 5), per_family=PER_FAMILY + 5)
    seen_pool = list(cand[("heldout", "seen_tool")])
    # provisional seen-tool reservation (filtered to trained golds below)
    seen_res = take_unique(seen_pool, 6 * (N_EVAL + N_DEV), cap_gold=2)
    # ---- training requests: disjoint from every held request
    from utrb_common import TextIndex
    held_rows = [r for d in split_rows.values() for v in d.values() for r in v] + seen_res
    HI = TextIndex([r["request"] for r in held_rows], [r["pid"] for r in held_rows])

    def train_ok_row(r):
        if r["pid"] in hold_pids or skeleton(r["request"]) in used_sk:
            return False
        h = HI.hits(r["request"], r["pid"])
        return not any(h.values())
    tr_tool = [r for r in cand[("train", "seen_tool")] if isT[r["_gi"]]]
    tr_nc = list(cand[("train", "nocall")])
    n_nc = round(NC_SHARE * N_TRAIN)
    n_nc_pool = round(NC_SHARE * N_POOL)
    out = collections.defaultdict(list)
    train_sk = set()

    def fill(lst, n):
        got = []
        for r in lst:
            if len(got) >= n:
                break
            sk = skeleton(r["request"])
            if sk in train_sk or not train_ok_row(r):
                stats["train_reject_overlap_or_template"] += 1
                continue
            train_sk.add(sk)
            got.append(r)
        return got
    tr_rows = fill(tr_tool, N_TRAIN - n_nc) + fill(tr_nc, n_nc)
    pool_rows = fill(tr_tool, N_POOL - n_nc_pool) + fill(tr_nc, n_nc_pool)
    random.Random(f"{SEED}:order").shuffle(tr_rows)
    random.Random(f"{SEED}:order:pool").shuffle(pool_rows)
    for name, rows_, arms in (("train", tr_rows, ("hn", "std")), ("grpo_pool", pool_rows, ("hn",))):
        for r in rows_:
            irng = random.Random(f"{SEED}:{name}:{r['pid']}")
            K = irng.choices(list(KW), weights=list(KW.values()))[0]
            gi = r["_gi"]
            builds = {a: build(r["request"], gi, K, isT, random.Random(f"{SEED}:{name}:{a}:{r['pid']}"), "hard" if a == "hn" else "random")
                      for a in arms}
            if not all(builds.values()):
                stats[f"{name}_skip_build"] += 1
                continue
            for a, b in builds.items():
                base = {"id": f"acl1.{name}_{a}.{r['_track']}.{r['pid']}", "request": r["request"], "split": f"{name}_{a}",
                        "track": r["_track"], "provenance": {"pid": r["pid"], "source": r["source"], "nocall_kind": r["nocall_kind"],
                                                             "flag_ambiguous": b[1], "fresh": r["_fresh"]}}
                out[f"{name}_{a}"].append(finalize(base, b[0], reg[gi] if gi is not None else None,
                                                   random.Random(f"{SEED}:{name}:{a}:fin:{r['pid']}")))
    # reverse direction: index the training requests, query every held request; drop hits, then trim
    TRI = TextIndex([r["request"] for r in tr_rows + pool_rows], [r["pid"] for r in tr_rows + pool_rows])

    def clean(lst):
        keep = []
        for r in lst:
            if any(TRI.hits(r["request"], r["pid"]).values()):
                stats["held_reject_reverse_vs_training"] += 1
                continue
            keep.append(r)
        return keep

    def trim_family(lst):
        out_, c = [], collections.Counter()
        for r in lst:
            f = S["fam"][r["_gi"]]
            if c[f] < PER_FAMILY:
                c[f] += 1
                out_.append(r)
        return out_
    split_rows["eval"]["nocall"] = clean(split_rows["eval"]["nocall"])[:N_EVAL]
    split_rows["dev"]["nocall"] = clean(split_rows["dev"]["nocall"])[:N_DEV]
    split_rows["eval"]["unseen_tool"] = clean(split_rows["eval"]["unseen_tool"])[:N_EVAL]
    split_rows["eval"]["unseen_family"] = trim_family(clean(split_rows["eval"]["unseen_family"]))
    seen_res = clean(seen_res)
    train_golds = {NN[r["_gi"]] for r in tr_rows if r["_gi"] is not None}
    train_cands = {norm_name(c["name"]) for e in out["train_hn"] + out["train_std"] + out["grpo_pool_hn"] for c in e["candidates"]}
    seen_ok = [r for r in seen_res if NN[r["_gi"]] in train_golds]
    stats["seen_reserved"] = len(seen_res)
    stats["seen_reserved_with_trained_gold"] = len(seen_ok)
    split_rows["eval"]["seen_tool"] = seen_ok[:N_EVAL]
    split_rows["dev"]["seen_tool"] = seen_ok[N_EVAL:N_EVAL + N_DEV]
    # ---- build held-out items
    eval_mask = grp != "paper2"
    for split, Ks in (("eval", EVAL_K), ("dev", DEV_K)):
        mask = eval_mask if split == "eval" else isT
        for tr in ("seen_tool", "unseen_tool", "unseen_family", "nocall"):
            for r in split_rows[split].get(tr, []):
                gi = r["_gi"]
                for K in Ks:
                    irng = random.Random(f"{SEED}:{split}:{r['pid']}:{K}")
                    b = build(r["request"], gi, K, mask, irng, "hard")
                    if not b:
                        stats[f"{split}_skip_build"] += 1
                        continue
                    base = {"id": f"acl1.{split}.{tr}.{r['pid']}.k{K}", "request": r["request"], "split": split, "track": tr,
                            "provenance": {"pid": r["pid"], "source": r["source"], "nocall_kind": r["nocall_kind"], "flag_ambiguous": b[1],
                                           "fresh": r["_fresh"], "gold_family": S["fam"].get(gi) if gi is not None and isH[gi] else None,
                                           "gold_cluster": int(S["lab"][gi]) if gi is not None else None}}
                    out[split].append(finalize(base, b[0], reg[gi] if gi is not None else None, irng))
    # ---- invariants (fail closed)
    held_tool_names = {NN[i] for i in np.flatnonzero(isH | isB | isU | isBU)}
    assert not (train_cands & held_tool_names), "a held-out / buffer / unseen tool appears in training"
    dev_c = {norm_name(c["name"]) for e in out["dev"] for c in e["candidates"]}
    assert not (dev_c & held_tool_names), "a held-out / buffer / unseen tool appears in dev"
    ev_p = {e["provenance"]["pid"] for e in out["eval"]}
    dv_p = {e["provenance"]["pid"] for e in out["dev"]}
    tr_p = {e["provenance"]["pid"] for k_ in ("train_hn", "train_std", "grpo_pool_hn") for e in out[k_]}
    assert not (ev_p & dv_p) and not (ev_p & tr_p) and not (dv_p & tr_p), "request overlap between splits"
    assert {e["provenance"]["pid"] for e in out["train_hn"]} == {e["provenance"]["pid"] for e in out["train_std"]}
    from utrb_common import TextIndex as _TI
    evq = {e["provenance"]["pid"]: e["request"] for e in out["eval"]}
    rev = _TI(list(evq.values()), list(evq))
    others = {e["provenance"]["pid"]: e["request"] for k_ in ("train_hn", "train_std", "grpo_pool_hn", "dev") for e in out[k_]}
    rev_hits = sorted(p for p, t in others.items() if rev.tf.best(t) >= 0.80)
    if not write:
        return rev_hits
    assert not rev_hits
    OUT.mkdir(parents=True, exist_ok=True)
    man = {"decision": "D-106", "seed": SEED, "built_before_any_model_output": True, "k_weights": KW,
           "reverse_tfidf_excluded_pids": sorted(excl),
           "rules": {"cos_max": COS_MAX, "cos_flag": COS_FLAG, "buffer_cos": BUFFER, "unseen_alias_cos": ALIAS,
                     "unseen_alias_name_jaccard": 0.5, "per_family_eval_requests": PER_FAMILY, "max_requests_per_gold": 2},
           "tools": {"registry": len(reg), "held_out_clusters": S["held"], "n2_held_out_clusters": S["n2held"], "new_held_out_clusters": S["extra"],
                     "H_held_out_family_tools": int(isH.sum()), "B_buffer_tools": int(isB.sum()), "U_unseen_tools": int(isU.sum()),
                     "U_alias_free": int(isUe.sum()), "T_trainable_tools": int(isT.sum()), "BU_unseen_alias_buffer_tools": int(isBU.sum()), "U2_seen_group_names_held": S["n_u2"], "paper2_group_excluded": int((grp == "paper2").sum()),
                     "train_gold_tools": len(train_golds), "train_candidate_names": len(train_cands)},
           "prior_files_checked": len(pf), "prior_eval_like_pids": len(evalp), "prior_train_only_pids": len(trainp - evalp),
           "build_stats": dict(sorted(stats.items())), "files": {}}
    for key, fn in (("train_hn", "train_hn.jsonl"), ("train_std", "train_std.jsonl"), ("grpo_pool_hn", "grpo_pool_hn.jsonl"),
                    ("dev", "dev.jsonl"), ("eval", "eval.jsonl")):
        p = OUT / fn
        with open(p, "w") as f:
            for e in out[key]:
                f.write(json.dumps(e, sort_keys=True) + "\n")
        rs = out[key]
        man["files"][fn] = {"n": len(rs), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "requests": len({e["provenance"]["pid"] for e in rs}),
                            "by_track_label": dict(sorted(collections.Counter(f"{e['track']}:{e['label']}" for e in rs).items())),
                            "k": dict(sorted(collections.Counter(e["k"] for e in rs).items())),
                            "flag_ambiguous": sum(e["provenance"]["flag_ambiguous"] for e in rs),
                            "fresh_requests": len({e["provenance"]["pid"] for e in rs if e["provenance"]["fresh"]}),
                            "sources": dict(sorted(collections.Counter(e["provenance"]["source"] for e in rs).items()))}
    fams = collections.Counter(e["provenance"]["gold_family"] for e in out["eval"] if e["track"] == "unseen_family" and e["k"] == 5)
    man["eval_family_requests"] = {str(k_): v for k_, v in sorted(fams.items())}
    man["eval_distinct_golds"] = {tr: len({e["gold_name"] for e in out["eval"] if e["track"] == tr}) for tr in ("seen_tool", "unseen_tool", "unseen_family")}
    MAN.write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps({k_: man[k_] for k_ in ("tools", "build_stats", "eval_family_requests", "eval_distinct_golds")}, indent=1))
    print({fn: (v["n"], v["requests"], v["sha256"][:12]) for fn, v in man["files"].items()})
    return []


def main() -> int:
    """iterate: training / dev requests whose TF-IDF best match in the final eval index is >= 0.80 are excluded, rebuild"""
    excl = frozenset()
    for it in range(8):
        hits = build_all(excl, write=False)
        print(f"iteration {it}: reverse TF-IDF hits {len(hits)}", file=sys.stderr)
        if not hits:
            build_all(excl, write=True)
            return 0
        excl = excl | set(hits)
    raise SystemExit("reverse TF-IDF check did not converge")


if __name__ == "__main__":
    sys.exit(main())
