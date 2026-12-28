"""Paper 1 ACL extension / ACL-3 (D-106): leakage audit of unseen-tool and unseen-family tracks (CPU; no model output read).

  .venv/bin/python -I paper1-post-training/acl/acl3_leakage.py      -> results/ACL3_leakage_audit.json

Part A re-verifies the NEW split (data/processed/pt/acl1) independently of the builder.
Part B applies the same strict rules to the EXISTING UTRB-v1 tracks (N2 eval; trained arms: original SFT on PT train_sft,
N3 SFT arms on N2 train_hn / train_ctrl) and writes the strict-subset request lists used by acl3_posthoc.py.

Per evaluation gold, against every tool shown in the relevant training inputs (gold or distractor):
  name       normalised-name equality
  alias      max bge-m3 cosine (>= 0.88 alias; >= 0.80 near)
  desc       identical normalised description
  name_tok   name-token Jaccard >= 0.5 (related endpoints such as get_x / get_x_details)
  provider   the description names the same API / service ("... API", "RapidAPI ...") as some training tool
Per evaluation request: pid, exact text, template skeleton, trigram Jaccard >= 0.5, TF-IDF >= 0.80 in both directions.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark"):
    sys.path.insert(0, str(ROOT / p))
from routing.core import norm_name, tokens  # noqa: E402
from pt_n9_build import load_registry  # noqa: E402
from utrb_common import TextIndex  # noqa: E402

PT = ROOT / "data/processed/pt"
A1 = PT / "acl1"
OUT = ROOT / "results/ACL3_leakage_audit.json"
PROV = re.compile(r"(?:rapidapi\s+)?([a-z0-9][a-z0-9 .&'-]{1,40}?)\s+api\b|rapidapi\s+([a-z0-9][a-z0-9 .&'-]{1,40}?)(?:\s+service|\s*[,.]|$)")
STOPPROV = {"the", "a", "an", "this", "given", "specified", "provided", "external", "rest", "web", "public", "an external", "the rapidapi"}


def rows(p):
    return [json.loads(l) for l in open(p)]


def providers(desc):
    out = set()
    for m in PROV.finditer(desc.lower()):
        v = (m.group(1) or m.group(2) or "").strip()
        v = re.sub(r"^(the|a|an|using|via|from|of|by)\s+", "", v).strip()
        if v and v not in STOPPROV and len(v) > 2:
            out.add(v)
    return out


class ToolIndex:
    def __init__(self, tools, E):
        self.tools = sorted(tools)
        self.names = {norm_name(n) for n, _ in self.tools}
        self.desc = {" ".join(d.lower().split()) for _, d in self.tools}
        self.V = np.stack([E[t] for t in self.tools if t in E])
        self.ntok = [frozenset(tokens(n)) for n, _ in self.tools]
        self.inv = collections.defaultdict(list)
        for k, s in enumerate(self.ntok):
            for w in s:
                self.inv[w].append(k)
        self.prov = set().union(*(providers(d) for _, d in self.tools))

    def check(self, name, desc, E):
        v = E.get((name, desc))
        cos = float((self.V @ v).max()) if v is not None else None
        nt = frozenset(tokens(name))
        c = collections.Counter(k for w in nt for k in self.inv.get(w, ()))
        ntj = max([len(nt & self.ntok[k]) / max(1, len(nt | self.ntok[k])) for k, _ in c.most_common(50)] or [0.0])
        pv = providers(desc)
        return {"name": norm_name(name) in self.names, "cos": cos, "alias": cos is not None and cos >= 0.88, "near": cos is not None and cos >= 0.80,
                "desc": " ".join(desc.lower().split()) in self.desc, "name_tok": ntj >= 0.5, "provider": bool(pv & self.prov), "has_provider": bool(pv)}


def tools_of(items):
    return {(c["name"], c["description"]) for e in items for c in e["candidates"]}


def gold_of(e):
    return next(((c["name"], c["description"]) for c in e["candidates"] if c["tool_id"] in e["gold"]), None)


def summarise(per_req, keys=("name", "alias", "near", "desc", "name_tok", "provider")):
    n = len(per_req)
    out = {"requests": n}
    for k in keys:
        out[k] = sum(bool(r[k]) for r in per_req.values())
    cs = [r["cos"] for r in per_req.values() if r["cos"] is not None]
    if cs:
        out["max_cos_quantiles"] = {q: round(float(np.quantile(cs, q)), 3) for q in (0.5, 0.9, 0.99, 1.0)}
    out["with_provider_mention"] = sum(r["has_provider"] for r in per_req.values())
    return out


def req_overlap(eval_items, train_items):
    ev = {e["provenance"]["pid"]: e["request"] for e in eval_items}
    tr = {e["provenance"]["pid"]: e["request"] for e in train_items}
    fwd = TextIndex(list(tr.values()), list(tr))
    rev = TextIndex(list(ev.values()), list(ev))
    hits = collections.Counter()
    bad = set()
    for p, t in ev.items():
        h = fwd.hits(t, p)
        for k, v in h.items():
            if v:
                hits[k] += 1
                bad.add(p)
    rev_bad = 0
    for p, t in tr.items():
        if rev.tf.best(t) >= 0.80:
            rev_bad += 1
    return {"eval_requests": len(ev), "hits": dict(hits), "eval_requests_with_any_hit": len(bad), "train_requests_tfidf_reverse_hits": rev_bad}, bad


def main() -> int:
    reg, M = load_registry()
    E = {(t["name"], t["description"]): M[i] for i, t in enumerate(reg)}
    res = {"decision": "D-106", "part_A_new_split": {}, "part_B_utrb_v1": {}}
    # ---------------- Part A
    tr = rows(A1 / "train_hn.jsonl") + rows(A1 / "train_std.jsonl") + rows(A1 / "grpo_pool_hn.jsonl")
    dev, ev = rows(A1 / "dev.jsonl"), rows(A1 / "eval.jsonl")
    TI = ToolIndex(tools_of(tr), E)
    TD = ToolIndex(tools_of(tr + dev), E)
    A = res["part_A_new_split"]
    for tr_name in ("seen_tool", "unseen_tool", "unseen_family"):
        per = {}
        for e in ev:
            if e["track"] == tr_name and e["k"] == 5:
                n, d = gold_of(e)
                per[e["provenance"]["pid"]] = TD.check(n, d, E)
        A[tr_name] = summarise(per)
    ov, bad = req_overlap(ev, tr + dev)
    A["request_overlap_eval_vs_train_and_dev"] = ov
    held_names = {norm_name(gold_of(e)[0]) for e in ev if e["track"] in ("unseen_tool", "unseen_family")}
    A["heldout_golds_in_dev_candidates"] = len(held_names & {norm_name(n) for n, _ in tools_of(dev)})
    A["heldout_golds_in_train_candidates"] = len(held_names & TI.names)
    p3 = (ROOT / "paper1-post-training/skills/prompts/P3.txt").read_text().lower()
    A["transferred_prompt_P3_mentions_heldout_gold_names"] = sum(1 for n in held_names if len(n) > 4 and n in re.sub(r"[^a-z0-9]", "", p3))
    # per-family request counts (independent unit for the family track)
    A["family_requests"] = dict(sorted(collections.Counter(str(e["provenance"]["gold_family"]) for e in ev
                                                           if e["track"] == "unseen_family" and e["k"] == 5).items()))
    # strict pass criteria (registered): unseen tracks need 0 name / alias / desc / name_tok hits and 0 request hits
    A["pass"] = {t: A[t]["name"] == 0 and A[t]["alias"] == 0 and A[t]["desc"] == 0 and A[t]["name_tok"] == 0
                 for t in ("unseen_tool", "unseen_family")}
    A["pass"]["family_near_cos_080"] = A["unseen_family"]["near"] == 0
    A["pass"]["requests"] = ov["eval_requests_with_any_hit"] == 0 and ov["train_requests_tfidf_reverse_hits"] == 0
    A["pass"]["dev_and_train_candidates"] = A["heldout_golds_in_dev_candidates"] == 0 and A["heldout_golds_in_train_candidates"] == 0
    # ---------------- Part B: UTRB-v1 under the same rules
    man = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))
    ids = set(man["item_ids"])
    items = [e for e in rows(PT / "n2/eval.jsonl") if e["id"] in ids]
    trainsets = {"pt_train_sft (original SFT)": rows(PT / "train_sft.jsonl"),
                 "n2_train (N3 hard-negative / control SFT)": rows(PT / "n2/train_hn.jsonl") + rows(PT / "n2/train_ctrl.jsonl")}
    B = res["part_B_utrb_v1"]
    strict = {}
    for tname, trs in trainsets.items():
        TIx = ToolIndex(tools_of(trs), E)
        B[tname] = {}
        for tr_name in ("unseen_tool", "unseen_family", "seen_tool"):
            per = {}
            for e in items:
                if e["track"] == tr_name and e["k"] == 5:
                    n, d = gold_of(e)
                    per[e["provenance"]["pid"]] = TIx.check(n, d, E)
            B[tname][tr_name] = summarise(per)
            if tr_name != "seen_tool":
                rule = (lambda r: not (r["name"] or r["alias"] or r["desc"] or r["name_tok"])) if tr_name == "unseen_tool" else \
                       (lambda r: not (r["name"] or r["near"] or r["desc"] or r["name_tok"]))
                strict[f"{tname}|{tr_name}"] = sorted(p for p, r in per.items() if rule(r))
                B[tname][tr_name]["strict_pass_requests"] = len(strict[f"{tname}|{tr_name}"])
        ovx, _ = req_overlap(items, trs)
        B[tname]["request_overlap"] = ovx
    B["note"] = ("UTRB-v1 already excludes request overlap with all training sets (D-093). Here the tool-level rules of the new "
                 "split are applied post hoc; strict lists feed the exploratory reanalysis only.")
    res["strict_subsets_utrb_v1"] = strict
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "strict_subsets_utrb_v1"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
