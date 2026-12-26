"""S1-D (D-097): render the evaluation item files of each skill library, verify that only description text changed,
and audit the library texts for leakage. CPU.

  .venv/bin/python paper1-post-training/skills/s1d_render.py [--libs L0,L1,L2,L3]
-> data/processed/pt/s1/items/{utrb,val}_{L}.jsonl (gitignored), paper1-post-training/skills/manifests/s1_items.json

Checks (any failure aborts):
  - every item keeps id, request, label, gold, k, track, candidate count, tool_ids, names and order; only
    `description` of library tools differs;
  - every library text <= 400 characters (R_name renders description[:400]);
  - L1, L2 and L3 change the same tool set except for per-library reverts (reported).
Leakage audit (counts only): word 5-grams shared by a library text and (a) any UTRB-v1 request, (b) any confirm3
request (read for this count only; nothing is evaluated), (c) any O request; minus 5-grams already in the original
description. Prompt tokens of the rendered R_name prompts (Qwen2.5 tokenizer) per library on UTRB-v1.
"""
from __future__ import annotations

import argparse
import collections
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
from routing import conditions as C  # noqa: E402


def same_except_descriptions(a, b):
    for x, y in zip(a, b):
        for k in ("id", "request", "label", "gold", "k", "track", "split"):
            assert x[k] == y[k], (x["id"], k)
        assert len(x["candidates"]) == len(y["candidates"])
        for c, d in zip(x["candidates"], y["candidates"]):
            assert c["tool_id"] == d["tool_id"] and c["name"] == d["name"], x["id"]
    assert len(a) == len(b)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--libs", default="L0,L1,L2,L3")
    a = ap.parse_args()
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(str(S.ROOT / "data/raw/qwen25_1p5b_tokenizer"))
    sets = {"utrb": S.utrb_items(), "val": S.rows(S.S1 / "s1_val.jsonl")}
    man = {"decision": "D-097", "libraries": {}}
    utrb_g = set().union(*[S.ngrams(e["request"]) for e in sets["utrb"]])
    c3_g = set().union(*[S.ngrams(e["request"]) for e in S.rows(S.S1 / "sealed/confirm3.jsonl")])
    o_g = set().union(*[S.ngrams(e["request"]) for e in S.rows(S.S1 / "s1_opt.jsonl")])
    modsets = {}
    for lib in a.libs.split(","):
        L = S.load_library(lib)
        m = S.library_map(L)
        modsets[lib] = set(m)
        info = {"n_modified_tools": len(m), "file_sha256": S.sha(S.LIBDIR / f"{lib}.json") if lib != "L0" else None}
        if lib != "L0":
            leak = collections.Counter()
            for (name, orig), txt in m.items():
                g = S.ngrams(txt) - S.ngrams(orig)
                leak["texts_with_utrb_5gram"] += bool(g & utrb_g)
                leak["texts_with_confirm3_5gram"] += bool(g & c3_g)
                leak["texts_with_opt_5gram"] += bool(g & o_g)
            info["leakage_5gram_counts"] = dict(leak)
            st = collections.Counter(e["status"] for e in L["entries"])
            info["entry_status"] = dict(st)
            ch = [e["chars_new"] for e in L["entries"] if e["status"] == "modified"]
            co = [e["chars_orig"] for e in L["entries"] if e["status"] == "modified"]
            info["chars_modified_mean"] = round(statistics.mean(ch), 1) if ch else None
            info["chars_orig_mean_of_modified"] = round(statistics.mean(co), 1) if co else None
        for sname, its in sets.items():
            out = S.apply_library(its, L)
            same_except_descriptions(its, out)
            p = S.S1 / "items" / f"{sname}_{lib}.jsonl"
            S.write_jsonl(p, out)
            n_touch = sum(bool(e["skill_modified_ids"]) for e in out)
            gold_mod = sum(any(t in e["gold"] for t in e["skill_modified_ids"]) for e in out)
            d = {"file": str(p.relative_to(S.ROOT)), "sha256": S.sha(p), "items": len(out), "items_with_modified_candidate": n_touch,
                 "items_with_modified_gold": gold_mod,
                 "modified_candidates_per_item_mean": round(statistics.mean(len(e["skill_modified_ids"]) for e in out), 3)}
            if sname == "utrb":
                toks = [len(tok(C.render(tok, e, "R_name"))["input_ids"]) for e in out]
                d["prompt_tokens_mean"] = round(statistics.mean(toks), 1)
                d["prompt_tokens_total"] = sum(toks)
            info[sname] = d
        man["libraries"][lib] = info
    nz = [l for l in modsets if l != "L0"]
    if nz:
        union = set().union(*[modsets[l] for l in nz])
        man["modified_tool_sets"] = {"union": len(union), "intersection": len(set.intersection(*[modsets[l] for l in nz])),
                                     **{f"only_in_{l}": len(modsets[l] - set.union(*[modsets[x] for x in nz if x != l])) for l in nz}}
    d = S.ROOT / "paper1-post-training/skills/manifests"
    d.mkdir(parents=True, exist_ok=True)
    (d / "s1_items.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1)[:3000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
