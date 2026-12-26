"""S1 (D-097): shared definitions for the minimum skill-optimization pilot (CPU).

- Paths of the S1 data (data/processed/pt/s1/, gitignored) and of the per-item outputs (results/pt_runs/s1/, gitignored).
- `CandidateBuilder`: the N2 / N8 (confirm2) candidate-set rule, copied verbatim from
  paper1-post-training/data/pt_n8_build.py (D-090) so that confirm3 and the optimization sets are built exactly like
  confirm2 (that file is left unchanged).
- Skill libraries: a library is {"library": id, "entries": [{"name", "description_orig", "description"}...]}. A library
  changes ONLY the description text of the listed tools, matched by (name, original description). Tool names,
  identifiers (tool_id), candidate order, candidate sets, labels and the prompt (R_name) are never changed.
- Text-overlap helpers for the leakage checks.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark"):
    if str(ROOT / p) not in sys.path:
        sys.path.insert(0, str(ROOT / p))

PROC, PT = ROOT / "data/processed/paper1", ROOT / "data/processed/pt"
S1 = PT / "s1"                                   # gitignored data
RUNS = ROOT / "results/pt_runs/s1"               # gitignored per-item outputs
LIBDIR = ROOT / "paper1-post-training/skills/libraries"   # tracked: the skill libraries (tool descriptions only)
KS = (5, 10, 20, 50, 100)
DESC_CAP = 400                                   # R_name renders c['description'][:400]; every library text must fit
LIBS = ("L0", "L1", "L2", "L3")


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rows(p):
    with open(p) as f:
        return [json.loads(l) for l in f]


def write_jsonl(p, rs):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        for r in rs:
            f.write(json.dumps(r, sort_keys=True) + "\n")


def wtok(s):
    return re.findall(r"[a-z0-9]+", s.lower())


def ngrams(s, n=5):
    w = wtok(s)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def jac(a, b):
    a, b = set(a), set(b)
    return len(a & b) / max(1, len(a | b))


# ------------------------------------------------------------------ candidate builder (verbatim N8 rule)
COS_MAX, COS_FLAG, COS_FINE = 0.88, 0.80, 0.75


class CandidateBuilder:
    """N2 distractor rule as in pt_n8_build.main (D-090): semantic 40% / lexical 20% / random for tool items;
    NO_CALL: the source's own offered (unsuitable) tools first, then neighbours of those (60%), no request-BM25 tools,
    then random. Excluded distractors: name-equal, cosine >= 0.88 to the gold, description Jaccard >= 0.25, name
    Jaccard >= 0.34. Baseline-shown tools are never candidates. `exclude` (S1 addition, NO_CALL rows whose gold was
    removed by the dataset): registry indices that must never be candidates (the removed tools and their aliases)."""

    def __init__(self):
        import p1b_build as PB
        from pt_build import BASELINE_FILES
        from routing.core import norm_name, tokens
        self.tokens = tokens
        reg = [json.loads(l) for l in open(PROC / "registry.jsonl")]
        tx = lambda t: f"{t['name']}: {t['description']}"  # noqa: E731
        E = {}
        for f in (PROC / "embeddings.npz", PT / "n2_embeddings.npz"):
            d = np.load(f, allow_pickle=False)
            V = d["vectors"].astype(np.float32)
            V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
            E.update(zip(json.loads(str(d["texts"])), V))
        reg = [t for t in reg if t["description"] and tx(t) in E]
        self.reg = reg
        self.M = np.stack([E[tx(t)] for t in reg])
        self.NN = [norm_name(t["name"]) for t in reg]
        trained = set()
        for f in [PT / "train_sft.jsonl", PT / "train_grpo.jsonl"] + [PT / "n2" / f"{s}.jsonl" for s in ("train_hn", "train_ctrl", "grpo_pool_hn")]:
            for l in open(f):
                for c in json.loads(l)["candidates"]:
                    trained.add(norm_name(c["name"]))
        exposed = set()
        for f in BASELINE_FILES:
            for l in open(f):
                for c in json.loads(l)["candidates"]:
                    exposed.add(norm_name(c["name"]))
        inT = np.array([n in trained for n in self.NN])
        M = self.M
        maxcos_T = (M @ M[inT].T).max(1)
        nbr5 = np.argsort(-(M @ M.T), axis=1)[:, 1:6]
        self.grp = np.where(inT, "seen", np.where(maxcos_T >= COS_MAX, "alias", np.where(~inT[nbr5].any(1), "unseen_family", "unseen_tool")))
        self.name2idx = {}
        for i, t in enumerate(reg):
            self.name2idx.setdefault((t["name"], t["description"]), i)
        self.BM = PB.BM25([tokens(t["name"] + " " + t["description"]) for t in reg])
        self.DT = [frozenset(tokens(t["description"])) for t in reg]
        self.NT = [frozenset(tokens(t["name"])) for t in reg]
        self.cand_mask = np.array([n not in exposed for n in self.NN])
        self.n_trained = len(trained)

    def valid(self, i, j, cos):
        if self.NN[i] == self.NN[j] or cos >= COS_MAX:
            return False
        return not (jac(self.DT[i], self.DT[j]) >= 0.25 or jac(self.NT[i], self.NT[j]) >= 0.34)

    def build(self, req, gold, K, irng, offered=(), exclude=frozenset()):
        M, NN, reg = self.M, self.NN, self.reg
        need = K - (1 if gold is not None else 0)
        pick, names, flag = [], set(), False
        maxc = 0.0
        if gold is not None:
            names.add(NN[gold])
        state = {"flag": False, "maxc": 0.0}

        def take(i, cos):
            if not self.cand_mask[i] or NN[i] in names or i == gold or i in exclude:
                return False
            if gold is not None:
                if not self.valid(i, gold, cos):
                    return False
                state["flag"] = state["flag"] or cos >= COS_FLAG
                state["maxc"] = max(state["maxc"], cos)
            names.add(NN[i])
            pick.append(i)
            return True
        for i in offered:
            if len(pick) < need:
                take(i, 0.0)
        anchors = [gold] if gold is not None else list(offered)
        n_sem, n_lex = (round(0.4 * need), round(0.2 * need)) if gold is not None else (round(0.6 * need), 0)
        if anchors:
            sims = np.max(np.stack([M @ M[a] for a in anchors]), 0)
            got = 0
            for i in np.argsort(-sims)[:1500]:
                if got >= n_sem or len(pick) >= need:
                    break
                got += take(int(i), float(M[i] @ M[gold]) if gold is not None else 0.0)
        got = 0
        for i, _ in self.BM.top(self.tokens(req), 400):
            if got >= n_lex or len(pick) >= need:
                break
            got += take(i, float(M[i] @ M[gold]) if gold is not None else 0.0)
        pool_idx = np.flatnonzero(self.cand_mask)
        tries = 0
        while len(pick) < need and tries < 60 * need:
            tries += 1
            i = int(pool_idx[irng.randrange(len(pool_idx))])
            take(i, float(M[i] @ M[gold]) if gold is not None else 0.0)
        if len(pick) < need:
            return None
        flag, maxc = state["flag"], state["maxc"]
        cands = ([reg[gold]] if gold is not None else []) + [reg[i] for i in pick]
        if gold is None:
            rq = set(wtok(req))
            off = {(reg[i]["name"], reg[i]["description"]) for i in offered}
            for t in cands:
                if (t["name"], t["description"]) in off:
                    continue
                ct = set(wtok(t["name"] + " " + t["description"]))
                nt = set(wtok(t["name"].replace("_", " ")))
                if jac(rq, ct) >= 0.30 or (len(nt) >= 2 and nt <= rq):
                    flag = True
                    break
        return cands, flag, maxc

    @staticmethod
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


# ------------------------------------------------------------------ skill libraries
def key(c):
    return (c["name"], c.get("description_orig", c.get("description")))


def load_library(lib):
    """L0 is the identity library (original descriptions)."""
    if lib == "L0":
        return {"library": "L0", "entries": []}
    return json.load(open(LIBDIR / f"{lib}.json"))


def library_map(libjson):
    m = {}
    for e in libjson["entries"]:
        if e.get("status", "modified") != "modified":
            continue
        assert len(e["description"]) <= DESC_CAP, (e["name"], len(e["description"]))
        m[(e["name"], e["description_orig"])] = e["description"]
    return m


def apply_library(items, libjson, tag=None):
    """Copy of the items with the descriptions of the library's tools replaced. Everything else is unchanged; each
    item records `skill_library` and the ids of its modified candidates (`skill_modified_ids`)."""
    m = library_map(libjson)
    out = []
    for e in items:
        cs, mod = [], []
        for c in e["candidates"]:
            d = m.get((c["name"], c["description"]))
            if d is not None:
                cs.append(dict(c, description=d))
                mod.append(c["tool_id"])
            else:
                cs.append(dict(c))
        out.append(dict(e, candidates=cs, skill_library=tag or libjson["library"], skill_modified_ids=mod))
    return out


def utrb_items():
    """UTRB-v1: the N2 eval file restricted to the manifest's 2,840 ids (hash verified)."""
    man = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))
    ids = set(man["item_ids"]) if "item_ids" in man else set(man["items"])
    its = [e for e in rows(PT / "n2/eval.jsonl") if e["id"] in ids]
    assert len(its) == len(ids) == 2840, (len(its), len(ids))
    return its
