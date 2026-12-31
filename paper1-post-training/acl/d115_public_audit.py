"""Paper 1 D-115 (post hoc, data only): does the candidate list alone predict CALL vs NO_CALL in PUBLIC tool-calling training data?

  .venv-bfcl/bin/python -I paper1-post-training/acl/d115_public_audit.py      # -> results/D115_public_audit.json (about 1 minute)

Two public sources as distributed: xLAM-60k calls mixed with xLAM-irrelevance (the Hammer recipe), and the When2Call preference split (its SFT split has no calls). Our two D-107 training
sets are run through the same features as controls. Features are lexical (TF-IDF cosine between tool texts), because the embedding cache covers our own
registry only, so values differ from D113_shortcut_audit.json. Requests are never used. Lists with at least two tools; 5 folds grouped by request; list
length is reported alone, and the similarity features are scored within equal list length, so length cannot explain them. No model output is read.
"""
import collections
import json
import os
import random
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "2"      # four processes; more threads only contend
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW, PT = ROOT / "data/raw", ROOT / "data/processed/pt"
NMAX, SEED = 7500, 115003
SIM = ["cos_mean", "cos_max", "nn_mean", "nn_sd", "nn_min", "hub_mean", "hub_top40", "hub_margin"]
LEN = ["len_mean", "len_sd", "len_max"]
text = lambda t: re.sub(r"[_\W]+", " ", re.sub(r"([a-z])([A-Z])", r"\1 \2", f"{t.get('name', '')} {t.get('description', '')}")).lower()  # noqa: E731


def source(name):
    """(tool texts, is_call, request) rows"""
    js = lambda x: json.loads(x) if isinstance(x, str) else x  # noqa: E731
    if name == "xlam_plus_irrelevance":
        a = [([text(t) for t in js(r["tools"])], 1, r["query"]) for r in json.loads((RAW / "xlam60k/xlam_function_calling_60k.json").read_text())]
        b = [([text(t) for t in js(r["tools"])], 0, r["query"]) for r in json.loads((RAW / "xlam_irrelevance/xlam-7.5k-irrelevancek.json").read_text())]
        return a + b
    if name == "when2call_pref":                                 # label = the preferred response; the SFT split has no tool calls
        return [([text(js(t)) for t in js(r["tools"])], int("<TOOLCALL>" in str(r["chosen_response"])), str(r["messages"])) for r in map(json.loads, open(RAW / "when2call/train/when2call_train_pref.jsonl"))]
    return [([text(c) for c in r["candidates"]], int(r["label"] == "tool"), r["request"]) for r in map(json.loads, open(PT / f"acl1/{name}.jsonl"))]


def feats(S, L):
    n = len(L)
    S = S.copy()
    np.fill_diagonal(S, np.nan)
    nn = np.nanmax(S, 1)
    top = -np.sort(-np.nan_to_num(S, nan=-1), 1)[:, : max(1, round(0.4 * (n - 1)))].mean(1)
    h = int(top.argmax())
    return [n, np.nanmean(S), np.nanmax(S), nn.mean(), nn.std(), nn.min(), np.nanmean(S[h]), top[h], top[h] - np.median(top), L.mean(), L.std(), L.max()]


def within_k(y, s, k, w=None):
    """AUROC over call / no-call pairs with equal list length, pair-weighted"""
    from sklearn.metrics import roc_auc_score
    w, num, den = np.ones(len(y)) if w is None else w, 0.0, 0.0
    for v in np.unique(k):
        m = k == v
        p, q = w[m & (y == 1)].sum(), w[m & (y == 0)].sum()
        if p and q:
            num, den = num + p * q * roc_auc_score(y[m], s[m], sample_weight=w[m]), den + p * q
    return num / den


def run(name):
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedGroupKFold
    R, rng = source(name), random.Random(SEED)
    raw = collections.Counter((c, len(t) >= 2) for t, c, _ in R)
    R = [r for r in R if len(r[0]) >= 2]
    R = [r for c in (1, 0) for r in rng.sample([x for x in R if x[1] == c], min(NMAX, sum(x[1] == c for x in R)))]
    V = TfidfVectorizer(sublinear_tf=True).fit([t for r in R for t in r[0]])
    X = []
    for t, _, _ in R:
        M = V.transform(t)
        X.append(feats((M @ M.T).toarray(), np.array([len(x) for x in t], float)))
    X, y, k = np.array(X), np.array([r[1] for r in R]), np.array([len(r[0]) for r in R])
    g = np.unique([r[2] for r in R], return_inverse=True)[1]
    assert len(set(y)) == 2, name
    npr, out = np.random.default_rng(SEED), {}
    W = [np.bincount(npr.integers(0, g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g].astype(float) for _ in range(200)]
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, y, g))
    names = ["k", *SIM, *LEN]
    for lab, cols in (("list_length_only", ["k"]), ("similarity", ["k", *SIM]), ("similarity_and_description_length", names)):
        XX, s, sp = X[:, [names.index(c) for c in cols]], np.zeros(len(y)), np.zeros(len(y))
        for tr, te in folds:
            mk = lambda: HistGradientBoostingClassifier(max_iter=150, learning_rate=0.06, max_leaf_nodes=15, min_samples_leaf=30, class_weight="balanced", random_state=0)  # noqa: E731
            s[te] = mk().fit(XX[tr], y[tr]).predict_proba(XX[te])[:, 1]
            sp[te] = mk().fit(XX[tr], npr.permutation(y[tr])).predict_proba(XX[te])[:, 1]
        o = {"auroc": round(100 * roc_auc_score(y, s), 1), "auroc_ci95": [round(100 * float(q), 1) for q in np.percentile([roc_auc_score(y, s, sample_weight=w) for w in W], [2.5, 97.5])], "permuted": round(100 * roc_auc_score(y, sp), 1)}
        if lab != "list_length_only":
            o |= {"within_equal_length": round(100 * within_k(y, s, k), 1), "within_equal_length_ci95": [round(100 * float(q), 1) for q in np.percentile([within_k(y, s, k, w) for w in W], [2.5, 97.5])]}
        out[lab] = o
    return name, {"rows_as_distributed": {f"{'call' if c else 'no_call'}_{'2plus' if m else 'under2'}_tools": n for (c, m), n in sorted(raw.items())}, "used": {"call": int(y.sum()), "no_call": int((1 - y).sum())},
                  "mean_list_length": {"call": round(float(k[y == 1].mean()), 2), "no_call": round(float(k[y == 0].mean()), 2)}, **out}


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        res = dict(ex.map(run, ["xlam_plus_irrelevance", "when2call_pref", "train_std", "train_hn"]))
    (ROOT / "results/D115_public_audit.json").write_text(json.dumps({"decision": "D-115", "status": "post hoc, data only", "sources": res}, indent=1) + "\n")
    for n, r in res.items():
        print(n, json.dumps(r))
