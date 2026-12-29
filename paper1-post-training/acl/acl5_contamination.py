"""Paper 1 ACL Tier 2 / ACL5-B (D-108): contamination and leakage audit of the external benchmark items (CPU; no model output).

  .venv/bin/python -I paper1-post-training/acl/acl5_contamination.py   -> results/ACL5_contamination.json

Three forms of exposure are separated:
  1. checkpoint  - the D-107 checkpoints' own training inputs: ACL-1 train_std, train_hn and dev (validation loss and the
                   dev-fitted threshold). Requests: exact normalised text, template skeleton, word-trigram Jaccard >= 0.5,
                   TF-IDF >= 0.80 (utrb_common.TextIndex, as ACL-3) and bge-m3 cosine >= 0.90 (semantic, the S1 rule).
                   Tools: name / alias (bge >= 0.88) / near (>= 0.80) / description / name-token Jaccard / provider
                   (acl3_leakage.ToolIndex) against every tool shown in those inputs.
  2. history     - any other project file under data/processed (training pools, evaluation, development, prompt-
                   optimization and confirmatory sets; UTRB-v1, confirm2, confirm3, the spent ACL-1 holdout) and the
                   frozen D-016 BFCL split (every BFCL single-turn item was in its dev or holdout). Requests: exact
                   normalised, template skeleton, trigram Jaccard >= 0.5. Split into history_train and history_eval.
  3. foundation  - pre-training exposure of Qwen2.5 / Granite 3.1: unknown, not measurable here (dates recorded only).

Registered subsets (preregistration section 4), per benchmark, of the eligible items:
  official_eligible     all eligible items
  ckpt_clean            no request flag of form 1
  history_clean         ckpt_clean, no request flag of form 2, and not in the D-016 BFCL split
  strict_unseen_tool    ckpt_clean; tool items: the gold passes the ACL-3 unseen_tool rule (no name / alias / desc /
                        name_tok hit); no_call and rfi items: every candidate passes it
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark",
          "paper1-post-training/acl"):
    sys.path.insert(0, str(ROOT / p))
from acl3_leakage import ToolIndex, gold_of, providers, tools_of  # noqa: E402
from pt_n9_build import load_registry  # noqa: E402
from routing.core import norm_name  # noqa: E402
from scripts.p4g_audit import grams, norm as anorm, skeleton  # noqa: E402
from utrb_common import TextIndex  # noqa: E402

PT = ROOT / "data/processed/pt"
A1, A5 = PT / "acl1", PT / "acl5"
OUT = ROOT / "results/ACL5_contamination.json"
SEM = 0.90
TRAIN_RE = re.compile(r"train|grpo|demo_pool|\.val\.jsonl$")
SKIP_RE = re.compile(r"/acl5/|removed\.jsonl$|embed_texts|kimi_history|/paper1/pool\.jsonl$|registry\.jsonl$|_rendered\.jsonl$")


def rows(p):
    return [json.loads(l) for l in open(p)]


def history_texts():
    """(text, kind, file) from every project jsonl with request-like text"""
    out = []
    for p in sorted((ROOT / "data/processed").rglob("*.jsonl")):
        sp = str(p.relative_to(ROOT))
        if SKIP_RE.search(sp) or "/inputs/" in sp:
            continue
        kind = "history_train" if TRAIN_RE.search(p.name) or "/p2/" in sp else "history_eval"
        for l in open(p):
            r = json.loads(l)
            ts = []
            if isinstance(r.get("request"), str):
                ts.append(r["request"])
            elif isinstance(r.get("messages"), list):
                ts += [m["content"] for m in r["messages"] if m.get("role") == "user" and isinstance(m.get("content"), str)]
            elif isinstance(r.get("prompt"), str) and "p1_prompts" not in sp:
                ts.append(r["prompt"])
            out += [(t, kind, sp) for t in ts if t and t.strip()]
    # the frozen D-016 BFCL split: every single-turn item in it was evaluated in project history
    sp = json.load(open(ROOT / "data/splits/bfcl_v4_p1_splits.json"))
    ids = set(sp["splits"]["dev"]) | set(sp["splits"]["holdout"])
    for f in sorted((ROOT / "data/raw/bfcl_v4").glob("BFCL_v4_*.json")):
        for l in open(f):
            q = json.loads(l)
            if f"bfcl_v4-{q['id']}" in ids:
                out += [(m["content"], "history_eval", "data/splits/bfcl_v4_p1_splits.json (D-016)") for m in q["question"][0]
                        if m["role"] == "user"]
    return out


class HistIndex:
    def __init__(self, texts):
        self.norm, self.skel = {}, {}
        self.gr, self.meta = [], []
        self.inv = collections.defaultdict(list)
        for t, kind, f in texts:
            n = anorm(t)
            self.norm.setdefault(n, set()).add(kind)
            self.skel.setdefault(skeleton(t), set()).add(kind)
            k = len(self.gr)
            g = grams(n)
            self.gr.append(g)
            self.meta.append(kind)
            for x in g:
                self.inv[x].append(k)
        self.files = collections.Counter(f for _, _, f in texts)

    def hits(self, text):
        n = anorm(text)
        g = grams(n)
        out = {"history_train": set(), "history_eval": set()}
        for kind in self.norm.get(n, ()):
            out[kind].add("exact_normalised")
        for kind in self.skel.get(skeleton(text), ()):
            out[kind].add("template")
        cand = collections.Counter(k for x in g for k in self.inv.get(x, ())[:4000])
        for k, _ in cand.most_common(40):
            if len(g & self.gr[k]) / max(1, len(g | self.gr[k])) >= 0.5:
                out[self.meta[k]].add("trigram_j50")
        return out


def main() -> int:
    items = {b: rows(A5 / f"{b}.jsonl") for b in ("bfcl", "w2c", "mt")}
    d = np.load(A5 / "_embeddings.npz")
    EX = dict(zip(json.loads(str(d["texts"])), d["vectors"].astype(np.float32)))
    reg, M = load_registry()
    E = {(t["name"], t["description"]): M[i] for i, t in enumerate(reg)}
    # external tool texts: their own bge-m3 vectors (same model; CPU) keyed as ToolIndex expects
    for es in items.values():
        for e in es:
            for c in e["candidates"]:
                E.setdefault((c["name"], c["description"]), EX[f"{c['name']}: {c['description']}"])
    ck_items = rows(A1 / "train_std.jsonl") + rows(A1 / "train_hn.jsonl") + rows(A1 / "dev.jsonl")
    ck_tools = tools_of(ck_items)
    TI = ToolIndex(ck_tools, E)
    ck_req = sorted({e["request"] for e in ck_items})
    TX = TextIndex(ck_req, [])
    R = np.stack([EX[t] for t in ck_req])
    H = HistIndex(history_texts())
    res = {"decision": "D-108", "semantic_request_threshold": SEM,
           "checkpoint_inputs": {"files": ["data/processed/pt/acl1/train_std.jsonl", "data/processed/pt/acl1/train_hn.jsonl",
                                           "data/processed/pt/acl1/dev.jsonl"], "requests": len(ck_req), "tools": len(ck_tools),
                                 "tools_with_embedding": int(TI.V.shape[0])},
           "history_files": dict(sorted(H.files.items())), "benchmarks": {}, "subsets": {}, "per_item": {}}
    for b, es in items.items():
        per = {}
        for e in es:
            h = TX.hits(e["request"], None)
            req_ck = sorted(k for k, v in h.items() if v and k != "pid")
            cos = float((R @ EX[e["request"]]).max())
            if cos >= SEM:
                req_ck.append("semantic_090")
            hh = H.hits(e["request"])
            in_d016 = b == "bfcl"
            tool_rows = [TI.check(c["name"], c["description"], E) for c in e["candidates"]]
            g = gold_of(e) if e["label"] in ("tool", "rfi") else None
            gr = TI.check(*g, E) if g else None
            strict_ok = (lambda r: not (r["name"] or r["alias"] or r["desc"] or r["name_tok"]))
            per[e["id"]] = {"split": e["split"], "track": e["track"], "label": e["label"], "k": e["k"],
                            "req_ckpt": req_ck, "req_ckpt_max_cos": round(cos, 4),
                            "req_history_train": sorted(hh["history_train"]), "req_history_eval": sorted(hh["history_eval"]),
                            "in_d016_split": in_d016,
                            "gold_tool": ({k: (round(v, 4) if isinstance(v, float) else v) for k, v in gr.items()} if gr else None),
                            "cands_name_hits": sum(r["name"] for r in tool_rows), "cands_alias_hits": sum(r["alias"] for r in tool_rows),
                            "strict_unseen_tool": (strict_ok(gr) if gr else all(strict_ok(r) for r in tool_rows))}
        ckc = {i for i, r in per.items() if not r["req_ckpt"]}
        hic = {i for i in ckc if not per[i]["req_history_train"] and not per[i]["req_history_eval"] and not per[i]["in_d016_split"]}
        su = {i for i in ckc if per[i]["strict_unseen_tool"]}
        res["subsets"][b] = {"official_eligible": sorted(per), "ckpt_clean": sorted(ckc), "history_clean": sorted(hic),
                             "strict_unseen_tool": sorted(su)}
        S = {}
        for name, ids in res["subsets"][b].items():
            c = collections.Counter((per[i]["split"], per[i]["label"]) for i in ids)
            S[name] = {f"{s}|{l}": n for (s, l), n in sorted(c.items())}
        flags = collections.Counter()
        for r in per.values():
            if r["split"] != "test":
                continue
            for f in r["req_ckpt"]:
                flags[f"req_ckpt:{f}"] += 1
            for f in r["req_history_train"]:
                flags[f"req_history_train:{f}"] += 1
            for f in r["req_history_eval"]:
                flags[f"req_history_eval:{f}"] += 1
            if r["gold_tool"]:
                for f in ("name", "alias", "near", "desc", "name_tok", "provider"):
                    flags[f"gold_tool:{f}"] += bool(r["gold_tool"][f])
            flags["any_candidate_name_in_ckpt_training"] += r["cands_name_hits"] > 0
        cs = [r["req_ckpt_max_cos"] for r in per.values() if r["split"] == "test"]
        res["benchmarks"][b] = {"subset_counts": S, "test_flag_counts": dict(sorted(flags.items())),
                                "test_req_max_cos_quantiles": {q: round(float(np.quantile(cs, q)), 3) for q in (0.5, 0.9, 0.99, 1.0)}}
        res["per_item"][b] = per
    # cross-benchmark: When2Call test is derived from BFCL v2 live items
    bf = {e["provenance"]["source_id"]: e for e in items["bfcl"]}
    w = items["w2c"]
    same_src = sum(e["provenance"]["bfcl_v2_source_id"] in bf for e in w)
    same_text = sum(anorm(e["request"]) in {anorm(x["request"]) for x in items["bfcl"]} for e in w)
    res["cross_benchmark"] = {"w2c_items_whose_bfcl_v2_source_id_is_an_eligible_bfcl_v4_item": same_src,
                              "w2c_items_with_identical_normalised_request_in_bfcl": same_text, "w2c_items": len(w),
                              "mt_vs_bfcl_w2c_exact_request": sum(anorm(e["request"]) in {anorm(x["request"]) for x in items["bfcl"] + w}
                                                                  for e in items["mt"])}
    res["foundation_exposure"] = {"note": "unknown; not measurable. Public release: MetaTool Oct 2023, BFCL v1/v2 2024 (live data "
                                          "Aug 2024), When2Call Feb 2025 (derived from BFCL v2 live). Qwen2.5 released Sep 2024, "
                                          "Granite 3.1 Dec 2024. Pre-training exposure to MetaTool and BFCL text cannot be excluded."}
    # per-item flags -> gitignored file (hash recorded); the committed record keeps each subset as the ids it EXCLUDES
    # from official_eligible, plus counts
    import hashlib
    PI = A5 / "_contamination_per_item.json"
    PI.write_text(json.dumps(res.pop("per_item"), sort_keys=True) + "\n")
    res["per_item_file"] = {"path": str(PI.relative_to(ROOT)) + " (gitignored)", "sha256": hashlib.sha256(PI.read_bytes()).hexdigest()}
    for b, ss in res["subsets"].items():
        off = set(ss["official_eligible"])
        res["subsets"][b] = {"official_eligible_n": len(off), "official_sha256": hashlib.sha256("\n".join(sorted(off)).encode()).hexdigest(),
                             **{k: {"n": len(v), "excluded_from_official": sorted(off - set(v)) if len(off - set(v)) <= 1500 else None,
                                    "included": sorted(v) if len(off - set(v)) > 1500 else None,
                                    "sha256": hashlib.sha256("\n".join(sorted(v)).encode()).hexdigest()}
                                for k, v in ss.items() if k != "official_eligible"}}
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("subsets", "history_files")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
