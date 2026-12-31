"""Paper 1 D-116 (exploratory): which ways of building candidate lists give away the label? Plan A8, A9. No model is trained or run except small list-only
classifiers (CPU).

  OMP_NUM_THREADS=1 PYTHONHASHSEED=0 .venv-bfcl/bin/python -s -P paper1-post-training/acl/d116_rules.py      # -> results/D116_rules.json

All rules use the same 4,000 requests as the balanced set (2,280 CALL, 684 tool removed, 800 irrelevant, 236 need no tool), the same list sizes and the
same validity filter. They differ only in how distractors are chosen. A classifier that sees list features, but not the request or the gold, is then
asked for the label (5 folds grouped by request).
"""
import collections
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark", "paper1-post-training/acl"):
    sys.path.insert(0, str(ROOT / p))
SEED = 116101
# rule -> (source of near-misses for CALL, for NO_CALL, share of slots)
RULES = {"gold_mined_all": ("gold", None, .4), "gold_mined_20": ("gold", None, .2), "gold_mined_10": ("gold", None, .1), "gold_mined_half_of_calls": ("gold_half", None, .4),
         "gold_mined_plus_removed": ("gold", "removed", .4), "gold_mined_stand_in": ("gold", "stand_in", .4), "independent_of_label": ("gold_57", "stand_in_57", .4),
         "request_mined": ("request", "request", .4), "retriever_top_k": ("topk", "topk", 1.0), "random": (None, None, 0.0)}


def setup():
    import acl1_build as A
    import d113_common as C13
    from pt_n9_build import load_registry
    from routing.core import norm_name
    reg, M = load_registry()
    T = np.flatnonzero(A.tool_sets(reg, M)["isT"])
    NN = [norm_name(t["name"]) for t in reg]
    z = {}
    for f in (ROOT / "data/processed/pt/acl5/_embeddings.npz", ROOT / "data/processed/pt/d113/_req_embeddings.npz", ROOT / "data/processed/pt/d116/_embeddings.npz"):
        d = np.load(f, allow_pickle=False)
        z.update(zip(json.loads(str(d["texts"])), d["vectors"].astype(np.float32)))
    R = [json.loads(x) for x in open(ROOT / "data/processed/pt/d113/train_s3.jsonl")]
    ix, by = {(t["name"], t["description"]): i for i, t in enumerate(reg)}, {}
    for i in T:
        by.setdefault(reg[i]["name"], i)
    Q = np.stack([z[r["request"]] for r in R])
    Q /= np.linalg.norm(Q, axis=1, keepdims=True)
    gold = [ix[next((c["name"], c["description"]) for c in r["candidates"] if c["tool_id"] in r["gold"])] if r["label"] == "tool" else None for r in R]
    return reg, M, T, NN, R, Q, gold, by


def build(rule, env, seed=0):
    reg, M, T, NN, R, Q, gold, by = env
    src_c, src_n, share = RULES[rule]
    MT = M[T]
    lists, y = [], []
    for j, r in enumerate(R):
        rng = random.Random(f"{SEED}:{rule}:{seed}:{r['provenance']['pid']}")
        K, call = r["k"], r["label"] == "tool"
        a = gold[j] if call else by.get(r["provenance"].get("anchor") or "", None)
        if a is None:                                             # nearest tool to the request
            a = int(T[np.argmax(MT @ Q[j])])
        src = src_c if call else src_n
        if src == "gold_half":
            src = "gold" if rng.random() < .5 else None
        if src in ("gold_57", "stand_in_57"):
            src = src[:-3] if rng.random() < .57 else None
        ban = set() if call else {NN[a]}                          # the removed or best-matching tool is never offered in a NO_CALL list
        head = [a] if call else []
        used = {NN[i] for i in head} | ban
        out = []

        def take(i, ref):
            i = int(i)
            if NN[i] in used or (ref is not None and i != ref and float(M[i] @ M[ref]) >= 0.88):
                return
            used.add(NN[i])
            out.append(i)
        if src == "stand_in":
            c = next(int(i) for i in T[np.argsort(-(MT @ M[a]))[:200]] if NN[i] not in used and float(M[i] @ M[a]) < 0.88)
            head, centre = [c], c
            used.add(NN[c])
        else:
            centre = a
        need = K - len(head)
        if src in ("gold", "removed", "stand_in"):
            n = round(share * need)
            for i in T[np.argsort(-(MT @ M[centre]))[:400]]:
                if len(out) >= n:
                    break
                take(i, a)
        elif src == "request":
            n = round(share * need)
            for i in T[np.argsort(-(MT @ Q[j]))[:400]]:
                if len(out) >= n:
                    break
                take(i, a)
        elif src == "topk":                      # nearest tools to the request; the gold tool of a CALL item is always kept in the list
            for i in T[np.argsort(-(MT @ Q[j]))[:800]]:
                if len(out) >= need:
                    break
                take(i, a)
        while len(out) < need:
            take(T[rng.randrange(len(T))], a)
        L = head + out[:need]
        rng.shuffle(L)
        lists.append(L)
        y.append(call)
    return lists, np.array(y, int)


def feats(L, M, LEN):
    K = len(L)
    S = M[L] @ M[L].T
    np.fill_diagonal(S, np.nan)
    m = max(1, round(.4 * (K - 1)))
    top = (-np.sort(-np.nan_to_num(S, nan=-1), 1))[:, :m].mean(1)
    nn = np.nanmax(S, 1)
    return [K, np.nanmean(S), np.nanmax(S), nn.mean(), nn.std(), nn.min(), top.max(), top.max() - np.median(top), top.min(), LEN[L].mean(), LEN[L].std()]


def score(X, y, g, clf_seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.model_selection import StratifiedGroupKFold
    s = np.zeros(len(y))
    for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=clf_seed).split(X, y, g):
        s[te] = HistGradientBoostingClassifier(max_iter=150, learning_rate=.06, max_leaf_nodes=15, min_samples_leaf=min(30, max(5, len(tr) // 20)), class_weight="balanced", random_state=0).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return s


def one(rule):
    from sklearn.metrics import roc_auc_score
    env = setup()
    lists, y = build(rule, env)
    LEN = np.array([len(t["description"]) for t in env[0]], float)
    X = np.array([feats(L, env[1], LEN) for L in lists])
    kind = np.array([r["track"] for r in env[4]])
    g = np.array([r["provenance"]["pid"] for r in env[4]])
    s = score(X, y, g)
    rng = np.random.default_rng(SEED)
    bs = [roc_auc_score(y[i], s[i]) for i in (rng.integers(0, len(y), len(y)) for _ in range(500))]
    r = {"auroc": round(100 * roc_auc_score(y, s), 1), "ci95": [round(100 * float(q), 1) for q in np.percentile(bs, [2.5, 97.5])], "single_feature_centre_similarity": round(100 * roc_auc_score(y, X[:, 6]), 1),
         "call_against": {k: round(100 * roc_auc_score(y[(kind == k) | (y == 1)], s[(kind == k) | (y == 1)]), 1) for k in sorted(set(kind)) if k != "call"}}
    if rule in ("gold_mined_all", "gold_mined_10", "gold_mined_plus_removed", "random"):                         # A9
        r["by_sample_size"] = {}
        for n in (50, 100, 200, 400, 800):
            v = []
            for rep in range(20):
                i = np.random.default_rng(SEED + rep).choice(len(y), n, replace=False)
                v.append(100 * roc_auc_score(y[i], score(X[i], y[i], g[i], rep)))
            r["by_sample_size"][n] = {"median": round(float(np.median(v)), 1), "p05": round(float(np.percentile(v, 5)), 1), "p95": round(float(np.percentile(v, 95)), 1)}
    return rule, r


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        res = dict(ex.map(one, RULES))
    (ROOT / "results/D116_rules.json").write_text(json.dumps({"decision": "D-116", "status": "exploratory", "requests": 4000, "rules": res}, indent=1) + "\n")
    for k, v in res.items():
        print(k, json.dumps(v))
