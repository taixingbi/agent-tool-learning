"""Paper 1 D-116, A12 (exploratory, data only): does the candidate list give away the label in a PUBLISHED tool-training set?
Plan: reports/D116_analysis_plan.md, third addition. ToolGrad (Zhou et al., Findings of ACL 2026), public release zhongyi-zhou/toolgrad-500, train split.

  OMP_NUM_THREADS=4 .venv-bfcl/bin/python -I paper1-post-training/acl/d116_toolgrad.py      # -> results/D116_toolgrad.json (about 1 minute)

Lists have 10 tools under both labels. Same embedding, list features and classifier as d113_shortcut_audit.py, without the registry-bound family and
name features. Folds and intervals are grouped by query (a no-call item reuses the query of a call item). Control: the correct tools are removed from
call lists, and as many random tools from no-call lists, so that only mined distractors can carry the cue. No model is trained or run.
"""
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
SEED = 116201
NAMES = ["k", "cos_mean", "cos_max", "nn_mean", "nn_sd", "nn_min", "hub_mean", "hub_top40", "hub_margin", "len_mean", "len_sd", "len_max"]
SIM = NAMES[:9]


def feats(I, M, LEN):
    n, S = len(I), M[I] @ M[I].T
    np.fill_diagonal(S, np.nan)
    nn = np.nanmax(S, 1)
    top = (-np.sort(-np.nan_to_num(S, nan=-1), 1))[:, : max(1, round(0.4 * (n - 1)))].mean(1)
    h, L = int(top.argmax()), LEN[I]
    return [n, np.nanmean(S), np.nanmax(S), nn.mean(), nn.std(), nn.min(), np.nanmean(S[h]), top[h], top[h] - np.median(top), L.mean(), L.std(), L.max()]


def main():
    import d113_common as C
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedGroupKFold
    C.CACHE = ROOT / "data/processed/pt/d116/_toolgrad_embeddings.npz"
    R = json.loads((ROOT / "data/raw/toolgrad/train.json").read_text())
    tx = lambda t: f"{t['name']}: {t['description']}"  # noqa: E731
    T = sorted({tx(t) for r in R for t in r["tools"]})
    ix = {t: i for i, t in enumerate(T)}
    M = np.asarray(C.embed(T), float)
    M /= np.linalg.norm(M, axis=1, keepdims=True)
    LEN = np.array([len(t) for t in T], float)
    y = np.array([r["assistant"].strip() != "[]" for r in R], int)
    g = np.unique([r["user"] for r in R], return_inverse=True)[1]
    L = [[ix[tx(t)] for t in r["tools"]] for r in R]
    gold = [[i for i, t in zip(I, r["tools"]) if re.search(r"(?<![\w-])" + re.escape(t["name"]) + r"\s*\(", r["assistant"])] for I, r in zip(L, R)]
    n_gold = np.array([len(x) for x in gold])
    rng = random.Random(SEED)
    pool = [n for n, c in zip(n_gold, y) if c]
    C2 = []
    for I, G, c in zip(L, gold, y):
        d = set(G) if c else set(rng.sample(I, min(rng.choice(pool), len(I) - 2)))
        C2.append([i for i in I if i not in d])
    keep = np.array([len(x) >= 3 for x in C2])
    npr = np.random.default_rng(SEED)
    W = [np.bincount(npr.integers(0, g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g].astype(float) for _ in range(2000)]

    def score(lists, m, cols):
        X = np.array([feats(I, M, LEN) for I, q in zip(lists, m) if q])[:, [NAMES.index(c) for c in cols]]
        yy, gg = y[m], g[m]
        S = []
        for rep in range(5):                                       # small set: average over five fold assignments
            s = np.zeros(len(yy))
            for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=rep).split(X, yy, gg):
                s[te] = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.06, max_leaf_nodes=15, min_samples_leaf=30, class_weight="balanced", random_state=0).fit(X[tr], yy[tr]).predict_proba(X[te])[:, 1]
            S.append(s)
        s = np.mean(S, 0)
        b = [roc_auc_score(yy, s, sample_weight=w[m]) for w in W]
        sp = np.zeros(len(yy))
        yp = npr.permutation(yy)
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, yy, gg):
            sp[te] = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.06, max_leaf_nodes=15, min_samples_leaf=30, class_weight="balanced", random_state=0).fit(X[tr], yp[tr]).predict_proba(X[te])[:, 1]
        return {"n": int(m.sum()), "auroc": round(100 * roc_auc_score(yy, s), 1), "ci95": [round(100 * float(v), 1) for v in np.percentile(b, [2.5, 97.5])], "permuted": round(100 * roc_auc_score(yp, sp), 1),
                "single_feature": {c: round(100 * roc_auc_score(yy, X[:, i]), 1) for i, c in enumerate(cols) if X[:, i].std() > 0}}
    allm = np.ones(len(y), bool)
    call_q = {r["user"]: set(I) for r, I, c in zip(R, L, y) if c}
    ov = [len(set(I) & call_q[r["user"]]) for r, I, c in zip(R, L, y) if not c and r["user"] in call_q]
    out = {"source": "zhongyi-zhou/toolgrad-500, train split", "call_items": int(y.sum()), "no_call_items": int((1 - y).sum()), "distinct_tools": len(T), "list_sizes": sorted({len(I) for I in L}),
           "correct_tools_per_call_item_mean": round(float(n_gold[y == 1].mean()), 2), "call_items_without_a_matched_correct_tool": int((n_gold[y == 1] == 0).sum()),
           "no_call_items_that_reuse_a_call_query": len(ov), "tools_shared_with_that_call_list": int(sum(ov)),
           "similarity": score(L, allm, SIM), "similarity_and_description_length": score(L, allm, NAMES),
           "without_correct_tools": score(C2, keep, SIM[1:])}
    (ROOT / "results/D116_toolgrad.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
