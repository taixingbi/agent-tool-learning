"""F1 (D-105): automated data-quality audit of the three Paper 1 evaluation sets and their stored predictions (CPU only).

  .venv/bin/python paper1-post-training/skills/f1_audit.py   -> results/F1_data_quality_audit.json

No model inference, no API call, no label is changed. Reads the frozen item files, the sealed per-item predictions and
the stored embeddings (bge-m3, computed in earlier phases). Every count below is a structural or heuristic check; none
of them establishes that a rule-derived label matches human intent (no human review was performed: the research owner
declined human annotation).

Four kinds of evidence are kept apart:
  structural   labels, gold-in-candidates, ids, names, K sets, hashes (can be verified exactly)
  semantic     heuristics that can only *flag* possible label problems (embedding / lexical ambiguity); not validation
  independence overlap of evaluation requests with the training data of the evaluated checkpoints
  exposure     historical exposure of requests or tools in earlier project phases / public sources
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import sys
from pathlib import Path

if __name__ == "__main__" and os.environ.get("PYTHONHASHSEED") != "0":
    os.execve(sys.executable, [sys.executable] + sys.argv, dict(os.environ, PYTHONHASHSEED="0"))

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("paper1-post-training/skills", "paper1-post-training/benchmark", "paper1-tool-routing", "paper1-post-training/data"):
    sys.path.insert(0, str(ROOT / p))
import s1_common as S  # noqa: E402
import utrb_common as U  # noqa: E402
from routing.core import norm_name, tokens  # noqa: E402

PT = ROOT / "data/processed/pt"
OUT = ROOT / "results/F1_data_quality_audit.json"
SETS = {"utrb_v1": None, "confirm2": PT / "n8/confirm2.jsonl", "confirm3": PT / "s1/sealed/confirm3.jsonl"}
RECORDED_SHA = {"confirm2": None, "confirm3": "68c084d0a8545c1caaaab6719b9412a4c96c6e3ec3d4e9a48495f0edd2e41046"}
TRAIN = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))["training_sets_audited"]
CKPT_TRAIN = {"SFT (sftconv)": ["pt_sft"], "GRPO-anchoring (hn_merged + anc025)": ["n2_hn", "n2_grpo_pool"]}
EMB_REQ = [PT / "utrb/utrb_embeddings.npz", PT / "utrb/confirm2_embeddings.npz", PT / "s1/_request_embeddings.npz"]
EMB_TOOL = [ROOT / "data/processed/paper1/embeddings.npz", PT / "n2_embeddings.npz"]
NEAR_COS = 0.95            # near-duplicate request pair (bge-m3 cosine); also reported at 0.90
PRED_DIRS = {"utrb_v1": ["s1", "s2", "s3", "s4", "e2", "utrb", "utrb7b", "n4", "n4g", "n7b"], "confirm2": ["confirm2", "confirm2_7b"], "confirm3": ["e1"]}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_emb(files):
    E = {}
    for f in files:
        d = np.load(f, allow_pickle=False)
        V = d["vectors"].astype(np.float32)
        V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
        E.update(zip(json.loads(str(d["texts"])), V))
    return E


def items_of(name):
    return S.utrb_items() if name == "utrb_v1" else S.rows(SETS[name])


def structural(its):
    c = collections.Counter()
    by_req = collections.defaultdict(list)
    for e in its:
        by_req[e["provenance"]["pid"]].append(e)
        cand = e["candidates"]
        ids = [x["tool_id"] for x in cand]
        nn = [norm_name(x["name"]) for x in cand]
        c["items"] += 1
        c["label_valid"] += e["label"] in ("tool", "no_call")
        c["k_equals_n_candidates"] += e["k"] == len(cand)
        c["tool_ids_unique_in_item"] += len(set(ids)) == len(ids)
        c["names_unique_in_item(normalised)"] += len(set(nn)) == len(nn)
        c["empty_description"] += sum(not (x.get("description") or "").strip() for x in cand)
        c["description_over_400_chars_truncated_in_prompt"] += sum(len(x.get("description") or "") > S.DESC_CAP for x in cand)
        if e["label"] == "tool":
            g = e["gold"]
            c["tool_items"] += 1
            c["tool_single_gold"] += len(g) == 1
            c["tool_gold_in_candidates"] += all(x in ids for x in g)
            c["tool_gold_name_matches_candidate"] += any(x["tool_id"] in g and x["name"] == e["gold_name"] for x in cand)
            c["tool_gold_name_shared_by_distractor"] += sum(norm_name(x["name"]) == norm_name(e["gold_name"]) for x in cand) > 1
        else:
            c["nocall_items"] += 1
            c["nocall_gold_is_NO_CALL"] += e["gold"] == ["NO_CALL"] and e.get("gold_name") is None
            c["nocall_with_source_offered_tools_in_candidates"] += (e["provenance"].get("n_source_offered_in_candidates") or 0) > 0
    r = collections.Counter()
    for p, xs in by_req.items():
        r["requests"] += 1
        r["requests_with_all_5_K"] += sorted(x["k"] for x in xs) == list(S.KS)
        r["label_constant_across_K"] += len({x["label"] for x in xs}) == 1
        r["request_text_constant_across_K"] += len({x["request"] for x in xs}) == 1
        r["gold_name_constant_across_K"] += len({x.get("gold_name") for x in xs}) == 1
        if xs[0]["label"] == "tool":
            ks = sorted(xs, key=lambda x: x["k"])
            names = [{norm_name(c_["name"]) for c_ in x["candidates"]} for x in ks]
            r["tool_requests"] += 1
            r["tool_candidate_sets_nested_across_K"] += all(names[i] <= names[i + 1] for i in range(len(names) - 1))
    return dict(c), dict(r), by_req


def ordering(its):
    """gold position: relative rank (0 = first, 1 = last) per item; quintile counts and chi-square vs uniform"""
    rel, first, last = [], 0, 0
    byk = collections.defaultdict(list)
    for e in its:
        if e["label"] != "tool":
            continue
        ids = [x["tool_id"] for x in e["candidates"]]
        pos = ids.index(e["gold"][0])
        rr = pos / max(1, len(ids) - 1)
        rel.append(rr)
        byk[e["k"]].append(rr)
        first += pos == 0
        last += pos == len(ids) - 1
    q = np.histogram(rel, bins=5, range=(0, 1.0000001))[0]
    exp = len(rel) / 5
    chi2 = float(((q - exp) ** 2 / exp).sum())
    # name-alphabetical order of candidates (a sorted list would leak nothing, but would be a systematic ordering)
    sorted_items = sum([x["name"] for x in e["candidates"]] == sorted(x["name"] for x in e["candidates"]) for e in its if e["k"] >= 10)
    return {"tool_items": len(rel), "mean_relative_gold_position": round(float(np.mean(rel)), 4),
            "by_k_mean": {k: round(float(np.mean(v)), 4) for k, v in sorted(byk.items())},
            "quintile_counts": q.tolist(), "chi2_vs_uniform_df4": round(chi2, 2), "chi2_crit_0.05_df4": 9.49,
            "gold_first": first, "gold_last": last, "k>=10_items_alphabetically_sorted": sorted_items}


def description_consistency(all_sets):
    """one tool name with more than one description, within a set and across the three sets"""
    out = {}
    glob = collections.defaultdict(set)
    for name, its in all_sets.items():
        d = collections.defaultdict(set)
        for e in its:
            for x in e["candidates"]:
                d[norm_name(x["name"])].add(x["description"])
                glob[norm_name(x["name"])].add(x["description"])
        out[name] = {"distinct_tool_names": len(d), "names_with_multiple_descriptions": sum(len(v) > 1 for v in d.values())}
    out["across_sets"] = {"distinct_tool_names": len(glob), "names_with_multiple_descriptions": sum(len(v) > 1 for v in glob.values())}
    return out


def semantic(its, ER, ET):
    """embedding and lexical heuristics; flags only"""
    c = collections.Counter()
    nc_maxcos, rank_hist, miss = [], collections.Counter(), 0
    lex_nc = 0
    per_req_flag = collections.defaultdict(lambda: {"emb_gold_not_top1_all_k": True, "emb_gold_not_top1_any_k": False})
    for e in its:
        q = ER.get(e["request"])
        tv = [ET.get(f"{x['name']}: {x['description']}") for x in e["candidates"]]
        if q is None or any(v is None for v in tv):
            miss += 1
            continue
        sims = np.array([float(q @ v) for v in tv])
        rt = set(tokens(e["request"]))
        if e["label"] == "tool":
            gi = [x["tool_id"] for x in e["candidates"]].index(e["gold"][0])
            rank = int((sims > sims[gi]).sum())
            rank_hist[min(rank, 5)] += 1
            p = e["provenance"]["pid"]
            per_req_flag[p]["emb_gold_not_top1_any_k"] |= rank > 0
            per_req_flag[p]["emb_gold_not_top1_all_k"] &= rank > 0
            # lexical: a distractor whose name tokens are all in the request while the gold's are not
            gtok = set(tokens(e["gold_name"]))
            c["tool_lexical_distractor_beats_gold"] += any(set(tokens(x["name"])) and set(tokens(x["name"])) <= rt and not gtok <= rt
                                                         for j, x in enumerate(e["candidates"]) if j != gi)
        else:
            nc_maxcos.append(float(sims.max()))
            lex_nc += any(set(tokens(x["name"])) and set(tokens(x["name"])) <= rt for x in e["candidates"])
    tr = [v for v in per_req_flag.values()]
    return {"items_without_embedding": miss,
            "tool_gold_embedding_rank_hist(0=top1,5=>=5)": {str(k): v for k, v in sorted(rank_hist.items())},
            "tool_requests_gold_not_embedding_top1_at_any_k": sum(v["emb_gold_not_top1_any_k"] for v in tr),
            "tool_requests_gold_not_embedding_top1_at_every_k": sum(v["emb_gold_not_top1_all_k"] for v in tr),
            "tool_items_lexical_distractor_beats_gold": c["tool_lexical_distractor_beats_gold"],
            "nocall_items_max_request_candidate_cos_quantiles(50,90,99,max)": [round(float(x), 4) for x in np.quantile(nc_maxcos, [.5, .9, .99, 1])] if nc_maxcos else None,
            "nocall_items_max_cos_ge_0.70": int(sum(x >= 0.70 for x in nc_maxcos)),
            "nocall_items_candidate_name_tokens_all_in_request": lex_nc}, per_req_flag


def unorm(t):
    """Unicode-aware normalisation (lowercase, punctuation removed, whitespace collapsed); keeps non-Latin text"""
    import re
    return " ".join(re.sub(r"[^\w\s]", " ", t.lower()).split())


def duplicates(by_req, ER):
    reqs = {p: xs[0]["request"] for p, xs in by_req.items()}
    norm = collections.Counter(unorm(t) for t in reqs.values())
    ps = [p for p in reqs if reqs[p] in ER]
    V = np.stack([ER[reqs[p]] for p in ps]) if ps else np.zeros((0, 1024))
    Sm = V @ V.T
    np.fill_diagonal(Sm, -1)
    pairs95 = [(ps[i], ps[j]) for i, j in zip(*np.where(np.triu(Sm >= NEAR_COS, 1)))]
    pairs90 = int(np.triu(Sm >= 0.90, 1).sum())
    ng = {p: S.ngrams(t, 5) for p, t in reqs.items()}
    jac = 0
    pl = list(ng)
    inv = collections.defaultdict(set)
    for p in pl:
        for g in ng[p]:
            inv[g].add(p)
    seen = set()
    jpairs = []
    for p in pl:
        cand = collections.Counter(q for g in ng[p] for q in inv[g] if q != p)
        for q, _ in cand.most_common(20):
            key = tuple(sorted((p, q)))
            if key in seen:
                continue
            seen.add(key)
            if S.jac(ng[p], ng[q]) >= 0.5:
                jpairs.append(key)
    return {"requests": len(reqs), "exact_duplicate_texts(normalised)": sum(v - 1 for v in norm.values() if v > 1),
            "requests_without_embedding": len(reqs) - len(ps), f"near_duplicate_pairs_cos_ge_{NEAR_COS}": len(pairs95),
            "near_duplicate_pairs_cos_ge_0.90": pairs90, "near_duplicate_pairs_5gram_jaccard_ge_0.5": len(jpairs),
            "requests_in_any_near_duplicate_pair": len({x for pr in pairs95 + jpairs for x in pr})}, sorted({x for pr in pairs95 + jpairs for x in pr})


def cross_set(by, ER):
    out = {}
    names = list(by)
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            A, B = by[names[a]], by[names[b]]
            ta = {p: xs[0]["request"] for p, xs in A.items()}
            tb = {p: xs[0]["request"] for p, xs in B.items()}
            na = {unorm(t) for t in ta.values()}
            nb = {unorm(t) for t in tb.values()}
            va = np.stack([ER[t] for t in ta.values() if t in ER])
            vb = np.stack([ER[t] for t in tb.values() if t in ER])
            m = (va @ vb.T).max(1)
            out[f"{names[a]}~{names[b]}"] = {"shared_pids": len(set(ta) & set(tb)), "exact_normalised_text": len(na & nb),
                                              "requests_of_first_with_cos_ge_0.95_in_second": int((m >= 0.95).sum()),
                                              "requests_of_first_with_cos_ge_0.90_in_second": int((m >= 0.90).sum())}
    return out


def train_overlap(by_req, idx, train_golds):
    out = {}
    for g, ix in idx.items():
        h = collections.Counter()
        for p, xs in by_req.items():
            r = ix.hits(xs[0]["request"], p)
            for k, v in r.items():
                h[k] += bool(v)
            h["any"] += any(r.values())
            if any(r.values()):
                h.setdefault("hit_pids", []).append(p)
        out[g] = {k: v for k, v in h.items()}
    tool_req = [xs[0] for xs in by_req.values() if xs[0]["label"] == "tool"]
    out["tool_requests_gold_name_in_training_golds"] = {g: sum(norm_name(e["gold_name"]) in gs for e in tool_req) for g, gs in train_golds.items()}
    out["tool_requests"] = len(tool_req)
    out["tool_requests_gold_name_in_training_golds_exact_unnormalised"] = {
        g: sum(e["gold_name"] in {x for f in [ROOT / f for gg in CKPT_TRAIN[g] for f in TRAIN[gg]] for x in _raw_golds(f)} for e in tool_req) for g in CKPT_TRAIN}
    return out


def _raw_golds(f):
    out = set()
    for e in S.rows(f):
        if e.get("label") == "tool" and e.get("gold_name"):
            out.add(e["gold_name"])
    return out


def predictions(name, its):
    ids = {e["id"] for e in its}
    tids = {e["id"] for e in its if e["label"] == "tool"}
    out = {}
    for d in PRED_DIRS[name]:
        sd = ROOT / "results/pt_runs" / d / "sealed"
        seal = json.loads((sd / "SEALED.json").read_text())
        for f in sorted(sd.glob("*.jsonl")):
            if name == "utrb_v1" and not (".eval." in f.name or ".utrb." in f.name):
                continue                       # other-set files kept in the same directory
            rs = S.rows(f)
            rid = [r["id"] for r in rs]
            sub = [r for r in rs if r["id"] in ids]
            oc = collections.Counter(r["outcome"] for r in sub)
            out[f"{d}/{f.name}"] = {"rows": len(rs), "unique": len(set(rid)) == len(rid), "covers_set": ids <= set(rid), "covers_tool_items(forced-only files)": tids <= set(rid),
                                    "extra_rows_outside_set": len(set(rid) - ids), "sha_matches_SEALED": seal.get(f.name, {}).get("sha256") == sha(f),
                                    "skipped": oc.get("skipped", 0), "invalid": oc.get("invalid", 0)}
    return out


def hashes():
    out = {"confirm3": {"sha256": sha(SETS["confirm3"]), "recorded": RECORDED_SHA["confirm3"]}}
    out["confirm3"]["match"] = out["confirm3"]["sha256"] == out["confirm3"]["recorded"]
    man = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))
    out["utrb_v1_source(n2/eval.jsonl)"] = {"sha256": sha(PT / "n2/eval.jsonl"), "recorded": man["source_sha256"]}
    out["utrb_v1_source(n2/eval.jsonl)"]["match"] = out["utrb_v1_source(n2/eval.jsonl)"]["sha256"] == man["source_sha256"]
    rec = json.load(open(ROOT / "results/PT_confirm2_freeze.json"))["dataset"]["sha256"]
    out["confirm2"] = {"sha256": sha(SETS["confirm2"]), "recorded_in_PT_confirm2_freeze": rec, "match": rec == sha(SETS["confirm2"])}
    fr = json.load(open(ROOT / "results/E1_freeze.json"))
    files = fr.get("files") or fr.get("hashes") or {}
    ok = bad = 0
    for k, v in files.items():
        h = v if isinstance(v, str) else v.get("sha256")
        p = ROOT / k
        if p.exists():
            ok += sha(p) == h
            bad += sha(p) != h
    out["E1_freeze_files"] = {"listed": len(files), "match": ok, "mismatch": bad,
                              "note": "files changed by registered amendments are listed with their amended hash" if bad == 0 else "see mismatches"}
    # checkpoint hashes: weights are not stored locally; compare the recorded values across freeze records
    rec_ck = {}
    for f in sorted((ROOT / "results").glob("*.json")):
        t = f.read_text()
        for k, h in (("sftconv adapter", "11ff784a2bc15a9320d8d63540dc9d2ff9889ff2f377c094cd57a8bbe4898c89"),
                     ("hn_merged", "65a013ebd61d09479e471935f92fc0a2a6e608146b475c24e2b857edba0679a9"),
                     ("anc025 adapter", "39b99875fc20f4bb24782d8d1671332494de253d0c845f52f148cac206794903")):
            if h in t:
                rec_ck.setdefault(k, []).append(f.name)
    out["checkpoints"] = {"weights_available_locally": (ROOT / "ckpt/pt/sft/selected").exists(), "recorded_sha256_found_in": rec_ck,
                          "note": "weights live on the training node and are not in the repository; hashes are compared across stored records only"}
    return out


def main():
    ER, ET = load_emb(EMB_REQ), load_emb(EMB_TOOL)
    data = {n: items_of(n) for n in SETS}
    train_texts = {}
    for g, fs in TRAIN.items():
        t, p = [], set()
        for f in fs:
            for e in S.rows(ROOT / f):
                if "request" in e:
                    t.append(e["request"])
                    p.add(U.pid(e))
        train_texts[g] = (t, p)
    ck_idx = {}
    for ck, gs in CKPT_TRAIN.items():
        t = [x for g in gs for x in train_texts[g][0]]
        p = set().union(*[train_texts[g][1] for g in gs])
        ck_idx[ck] = U.TextIndex(t, p)
    allt = [x for g in train_texts for x in train_texts[g][0]]
    allp = set().union(*[train_texts[g][1] for g in train_texts])
    ck_idx["any of the 8 audited training sets"] = U.TextIndex(allt, allp)
    train_golds = {}
    for ck, gs in CKPT_TRAIN.items():
        gl, _ = U.tool_sets([ROOT / f for g in gs for f in TRAIN[g]])
        train_golds[ck] = gl
    out = {"decision": "D-105", "phase": "F1 automated data-quality audit (CPU; no inference; no labels changed)",
           "human_review": "none (declined by the research owner); annotation packets exist but every annotator field is empty",
           "near_duplicate_threshold_cos": NEAR_COS, "sets": {}}
    by_all, flags = {}, {}
    for n, its in data.items():
        st, rq, by = structural(its)
        by_all[n] = by
        sem, prf = semantic(its, ER, ET)
        dup, dup_pids = duplicates(by, ER)
        flags[n] = {"near_duplicate_pids": dup_pids,
                    "embedding_gold_not_top1_every_k_pids": sorted(p for p, v in prf.items() if v["emb_gold_not_top1_all_k"])}
        prov = collections.Counter()
        for p, xs in by.items():
            pv = xs[0]["provenance"]
            prov[f"label={xs[0]['label']}"] += 1
            prov[f"gold_group={pv.get('gold_group')}"] += 1
            prov[f"source={pv.get('source')}"] += 1
            prov["requests_with_any_flag_ambiguous_item"] += any(x["provenance"].get("flag_ambiguous") for x in xs)
            for f in ("archived_sft_row", "archived_eval_exposure", "semantic_flag", "gold_family_held_out"):
                if f in pv:
                    prov[f"{f}=True"] += bool(pv[f])
            if pv.get("nocall_kind"):
                prov[f"nocall_kind={pv['nocall_kind']}"] += 1
        out["sets"][n] = {"structural_items": st, "structural_requests": rq, "candidate_ordering": ordering(its),
                          "semantic_heuristics": sem, "duplicates_within_set": dup, "provenance_requests": dict(sorted(prov.items())),
                          "flag_ambiguous_items": sum(e["provenance"].get("flag_ambiguous", False) for e in its),
                          "training_overlap_requests": train_overlap(by, ck_idx, train_golds),
                          "predictions": predictions(n, its)}
    out["description_consistency"] = description_consistency(data)
    out["cross_set_overlap_requests"] = cross_set(by_all, ER)
    out["hashes"] = hashes()
    out["flag_lists_for_F2"] = flags
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({n: {"struct": v["structural_items"], "dup": v["duplicates_within_set"], "sem": v["semantic_heuristics"],
                          "train": v["training_overlap_requests"]} for n, v in out["sets"].items()}, indent=1, default=str)[:9000])
    print(json.dumps({"desc": out["description_consistency"], "cross": out["cross_set_overlap_requests"], "hash": out["hashes"]}, indent=1)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
