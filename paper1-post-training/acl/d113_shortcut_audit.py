"""Paper 1 D-113: can the candidate list ALONE (no request, no gold) predict CALL vs NO_CALL? (CPU; no model output is read)

  .venv-bfcl/bin/python -I paper1-post-training/acl/d113_shortcut_audit.py      # -> results/D113_shortcut_audit.json   (about 1 min)

Numeric list features (similarity structure, family composition, lexical overlap, description length, K, position statistics) in a
gradient-boosting and a logistic classifier; plus a bag-of-tool-names logistic classifier. 5-fold CV grouped by connected components
of request id and gold / anchor tool name, so neither a request nor its gold tool is in both folds. Baselines: majority class, and
the same classifier trained on permuted labels. Intervals: 2,000 bootstrap resamples of groups on the out-of-fold scores.
"""
import collections
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PT = ROOT / "data/processed/pt"
sys.path.insert(0, str(Path(__file__).resolve().parent))
SETS = {"S1_train_std": "acl1/train_std", "S2_train_hn": "acl1/train_hn", "S4_cue_kept": "d113/train_s4", "S3_balanced": "d113/train_s3",
        "S5_no_near_miss": "d113/train_s5", "holdout_acl9": "acl9/holdout"}
FEATS = ["k", "cos_mean", "cos_max", "nn_mean", "nn_sd", "nn_min", "hub_mean", "hub_top40", "hub_margin", "hub_pos", "jac_nn", "fam_frac", "fam_top",
         "fam_entropy", "len_mean", "len_sd", "len_max", "pos_corr"]


def load():
    for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data"):
        sys.path.insert(0, str(ROOT / p))
    import re
    from pt_n9_build import load_registry
    reg, M = load_registry()
    ix = {(t["name"], t["description"]): i for i, t in enumerate(reg)}
    r0 = np.random.default_rng(85001)                       # the N2 k-means families (k = 40)
    C = M[r0.choice(len(M), 40, replace=False)]
    for _ in range(25):
        lab = (M @ C.T).argmax(1)
        C = np.stack([M[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(40)])
        C /= np.linalg.norm(C, axis=1, keepdims=True) + 1e-9
    lab = (M @ C.T).argmax(1)
    TK = [frozenset(re.findall(r"[a-z]+", f"{t['name']} {t['description']}".lower().replace("_", " "))) for t in reg]
    return ix, M, lab, TK


def feats(cands, ix, M, lab, TK):
    I = [ix[(c["name"], c["description"])] for c in cands]
    n = len(I)
    S = M[I] @ M[I].T
    np.fill_diagonal(S, np.nan)
    nn = np.nanmax(S, 1)
    srt = -np.sort(-np.nan_to_num(S, nan=-1), 1)
    m40 = max(1, round(0.4 * (n - 1)))
    top = srt[:, :m40].mean(1)
    hub = int(top.argmax())
    jac = [max(len(TK[a] & TK[b]) / max(1, len(TK[a] | TK[b])) for b in I if b != a) for a in I]
    fc = np.array(list(collections.Counter(lab[I]).values())) / n
    L = np.array([len(c["description"][:400]) for c in cands], float)
    pc = np.corrcoef(np.arange(n), nn)[0, 1] if nn.std() > 0 else 0.0
    return [n, np.nanmean(S), np.nanmax(S), nn.mean(), nn.std(), nn.min(), np.nanmean(S[hub]), top[hub], top[hub] - np.median(top), hub / n, np.mean(jac),
            len(fc) / n, fc.max(), -(fc * np.log(fc)).sum(), L.mean(), L.std(), L.max(), pc]


def groups(rows):
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for r in rows:
        a = "p:" + str(r["provenance"]["pid"])
        g = r.get("gold_name") or r["provenance"].get("removed_gold") or r["provenance"].get("anchor") or r["provenance"].get("removed_anchor")
        find(a)
        if g:
            par[find(a)] = find("g:" + g.lower())
    ids = {}
    return np.array([ids.setdefault(find("p:" + str(r["provenance"]["pid"])), len(ids)) for r in rows])


def auc(y, s, w=None):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(y, s, sample_weight=w))


def run(args):
    name, f = args
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import balanced_accuracy_score
    from sklearn.model_selection import StratifiedGroupKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    rows = [json.loads(x) for x in open(PT / f"{f}.jsonl")]
    env = load()
    X = np.array([feats(r["candidates"], *env) for r in rows])
    y = np.array([r["label"] == "tool" for r in rows], int)
    g = groups(rows)
    names = [" ".join("n_" + c["name"].lower() for c in r["candidates"]) for r in rows]
    rng = np.random.default_rng(113)
    mk = {"gbm": lambda: HistGradientBoostingClassifier(max_iter=150, learning_rate=0.06, max_leaf_nodes=15, min_samples_leaf=30, class_weight="balanced", random_state=0),
          "logistic": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")),
          "tool_names": lambda: make_pipeline(CountVectorizer(token_pattern=r"\S+", min_df=3), LogisticRegression(max_iter=500, C=0.1, class_weight="balanced"))}
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, y, g))
    typ = np.array([str(r.get("subtype")) for r in rows])
    kind = np.array([str(r["track"]) if r["label"] == "no_call" and not (r["provenance"].get("nocall_kind") == "gold_removed") else ("unavailable" if r["label"] == "no_call" else "call") for r in rows])
    out = {"n": len(rows), "groups": int(g.max() + 1), "call_share": round(float(y.mean()), 4), "majority_accuracy": round(100 * float(max(y.mean(), 1 - y.mean())), 1)}
    W = np.stack([np.bincount(rng.integers(0, g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g] for _ in range(2000)]) if name else None
    for m, f_ in mk.items():
        XX = names if m == "tool_names" else X
        tk = lambda ix_: [XX[i] for i in ix_] if m == "tool_names" else XX[ix_]  # noqa: E731,B023
        s, sp = np.zeros(len(y)), np.zeros(len(y))
        for tr, te in folds:
            s[te] = f_().fit(tk(tr), y[tr]).predict_proba(tk(te))[:, 1]
            if m != "logistic":
                sp[te] = f_().fit(tk(tr), rng.permutation(y[tr])).predict_proba(tk(te))[:, 1]
        bs = [auc(y, s, w) for w in W[:(500 if m != "gbm" else 2000)]]
        o = {"auroc": round(100 * auc(y, s), 1), "auroc_ci95": [round(100 * float(q), 1) for q in np.percentile(bs, [2.5, 97.5])],
             "accuracy": round(100 * float(((s > .5) == y).mean()), 1), "balanced_accuracy": round(100 * balanced_accuracy_score(y, s > .5), 1)}
        if m != "logistic":
            o["permuted_label_auroc"] = round(100 * auc(y, sp), 1)
        if m == "gbm":
            o["by_list_type"] = {t: {"n": int((typ == t).sum()), "auroc": round(100 * auc(y[typ == t], s[typ == t]), 1)} for t in sorted(set(typ)) if len(set(y[typ == t])) == 2}
            o["call_vs_kind"] = {t: round(100 * auc(y[(kind == t) | (y == 1)], s[(kind == t) | (y == 1)]), 1) for t in sorted(set(kind)) if t != "call"}
            o["by_k"] = {int(k): round(100 * auc(y[X[:, 0] == k], s[X[:, 0] == k]), 1) for k in sorted(set(X[:, 0]))}
        out[m] = o
    out["single_feature_auroc"] = {c: round(100 * auc(y, X[:, j]), 1) for j, c in enumerate(FEATS)}
    out["feature_means"] = {c: [round(float(X[y == 1, j].mean()), 4), round(float(X[y == 0, j].mean()), 4)] for j, c in enumerate(FEATS)}
    out["gold_position_mean_frac"] = round(float(np.mean([next(i for i, c in enumerate(r["candidates"]) if c["tool_id"] in r["gold"]) / max(1, r["k"] - 1) for r in rows if r["label"] == "tool"])), 3)
    return name, out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        res = dict(ex.map(run, SETS.items()))
    (ROOT / "results/D113_shortcut_audit.json").write_text(json.dumps({"decision": "D-113", "features": FEATS, "sets": res}, indent=1) + "\n")
    for k, v in res.items():
        print(k, "maj", v["majority_accuracy"], {m: (v[m]["auroc"], v[m]["auroc_ci95"], v[m]["accuracy"], v[m]["balanced_accuracy"], v[m].get("permuted_label_auroc")) for m in ("gbm", "logistic", "tool_names")})
        print("    ", v["gbm"]["by_list_type"], v["gbm"]["call_vs_kind"], v["gbm"]["by_k"])
