"""S1 (D-097): EXPLORATORY post-hoc analysis (NOT registered; written after the registered results were seen).

  .venv/bin/python paper1-post-training/skills/s1_posthoc.py   -> results/S1_posthoc.json

1. V by partition (direct = gold modified / exposed = a modified tool among the candidates / untouched), L0 -> L1..L3.
2. Serving nondeterminism floor: items whose prompt is byte-identical between two cells (UTRB-v1 'untouched' items,
   L0 vs L3) still change prediction because of batched bf16 inference; the share of changed items there bounds the
   noise any per-item transition count contains. Also the L0 re-run vs the stored D-094 rows.
3. Attraction: on tool items whose gold is NOT modified, picks of a modified tool, L0 vs each library.
Nothing here changes a registered result or the decision rule.
"""
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s1_analyze as A  # noqa: E402

OK = A.OK


def part(e, ms):
    keys = {(c["name"], c["description"]) for c in e["candidates"]}
    gold = next(((c["name"], c["description"]) for c in e["candidates"] if c["tool_id"] in e["gold"]), None)
    if gold is not None and gold in ms:
        return "direct_gold_modified"
    return "exposed_modified_distractor" if keys & ms else "untouched"


def main():
    libs = {l: S.library_map(S.load_library(l)) for l in ("L1", "L2", "L3")}
    out = {"decision": "D-097", "status": "EXPLORATORY post-hoc; not registered", "V_by_partition": {}, "attraction": {}}
    vitems = {e["id"]: e for e in S.rows(S.S1 / "s1_val.jsonl")}
    vb = A.Boot({i: vitems[i]["provenance"]["pid"] for i in vitems})
    for m in ("base", "sft"):
        r0 = {r["id"]: r for r in S.rows(A.path("L0", m, "val"))}
        for lib in ("L1", "L2", "L3"):
            r1 = {r["id"]: r for r in S.rows(A.path(lib, m, "val"))}
            P = {i: part(vitems[i], set(libs[lib])) for i in vitems}
            out["V_by_partition"][f"{m}:{lib}-L0"] = {
                p: dict(vb.diff(lambda i: float(r1[i]["outcome"] in OK), lambda i: float(r0[i]["outcome"] in OK), [i for i in vitems if P[i] == p]),
                        items=sum(P[i] == p for i in vitems)) for p in ("direct_gold_modified", "exposed_modified_distractor", "untouched")}
    items = {e["id"]: e for e in S.utrb_items()}
    l3 = set(libs["L3"])
    floor = {}
    for m in ("base", "sft"):
        a = {r["id"]: r for r in S.rows(A.path("L0", m, "eval"))}
        b = {r["id"]: r for r in S.rows(A.path("L3", m, "eval"))}
        un = [i for i in items if part(items[i], l3) == "untouched"]
        floor[m] = {"untouched_items": len(un), "pred_changed_L0_vs_L3_identical_prompt": round(sum(a[i]["pred"] != b[i]["pred"] for i in un) / len(un), 4),
                    "outcome_changed": round(sum(a[i]["outcome"] != b[i]["outcome"] for i in un) / len(un), 4)}
        for lib in ("L1", "L2", "L3"):
            r = {x["id"]: x for x in S.rows(A.path(lib, m, "eval"))}
            ms = set(libs[lib])
            cnt = collections.Counter()
            for i, e in items.items():
                if e["label"] != "tool" or part(e, ms) == "direct_gold_modified":
                    continue
                for tag, rr in (("L0", a), (lib, r)):
                    c = next((c for c in e["candidates"] if c["tool_id"] == rr[i]["pred"]), None)
                    if c is not None and (c["name"], c["description"]) in ms and rr[i]["outcome"] == "wrong_tool":
                        cnt[tag] += 1
                    if rr[i]["outcome"] == "correct_tool":
                        cnt[f"{tag}_correct"] += 1
            out["attraction"][f"{m}:{lib}"] = {"wrong_picks_of_modified_tool_L0": cnt["L0"], f"wrong_picks_of_modified_tool_{lib}": cnt[lib],
                                               "correct_L0": cnt["L0_correct"], f"correct_{lib}": cnt[f"{lib}_correct"]}
    out["nondeterminism_floor_utrb_untouched"] = floor
    # 4. forced choice (pure discrimination) and call rate by partition, UTRB-v1, L0 -> each library
    bt = A.Boot({i: items[i]["provenance"]["pid"] for i in items})
    fc = {}
    for m in ("base", "sft"):
        a = {r["id"]: r for r in S.rows(A.path("L0", m, "eval"))}
        for lib in ("L1", "L2", "L3"):
            b = {r["id"]: r for r in S.rows(A.path(lib, m, "eval"))}
            ms = set(libs[lib])
            P = {i: part(items[i], ms) for i in items}
            fc[f"{m}:{lib}-L0"] = {p: {"forced_choice": bt.diff(lambda i: float(b[i]["forced"] in items[i]["gold"]), lambda i: float(a[i]["forced"] in items[i]["gold"]),
                                                                [i for i in items if P[i] == p and items[i]["label"] == "tool"]),
                                       "called": bt.diff(lambda i: float(b[i]["pred"] != "NO_CALL" and b[i]["outcome"] != "invalid_output"),
                                                         lambda i: float(a[i]["pred"] != "NO_CALL" and a[i]["outcome"] != "invalid_output"),
                                                         [i for i in items if P[i] == p and items[i]["label"] == "tool"])}
                                   for p in ("direct_gold_modified", "exposed_modified_distractor")}
    out["forced_choice_by_partition_utrb"] = fc
    out["l0_rerun_vs_stored"] = json.load(open(S.ROOT / "results/S1_analysis.json"))["l0_compatibility_vs_stored"]
    p = S.ROOT / "results/S1_posthoc.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
