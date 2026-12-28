"""E1 (D-104): development vs confirmation comparison (descriptive; not part of the registered analysis).

  .venv/bin/python paper1-post-training/skills/e1_generalization.py   -> results/E1_generalization.json

For each registered E1 contrast, its counterpart estimate on UTRB-v1 (development-era screening, 568 requests) and,
where one exists, on confirm2 (sealed, 609 requests), copied from the stored analyses; plus the confirm3 estimate from
results/E1_analysis.json. Sets differ in NO_CALL construction (UTRB-v1: request-matched plausible tools; confirm2 and
confirm3: dataset irrelevance rows) and in composition, so levels are not comparable across sets; contrasts are.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def j(p):
    return json.loads((ROOT / p).read_text())


def ci(v):
    return {"diff_pp": v["diff_pp"], "ci95_pp": v["ci95_pp"]}


def main():
    s1, s2, s3, s4, e2 = (j("results/S1_analysis.json"), j("results/S2_analysis.json"), j("results/S3_analysis.json"),
                          j("results/S4_analysis.json"), j("results/E2_analysis.json"))
    c2 = {p["name"]: p for p in j("results/PT_confirm2_analysis.json")["primary"]}
    c2_c1 = next(v for k, v in c2.items() if k.startswith("C1 "))
    c2_c4 = next(v for k, v in c2.items() if k.startswith("C4 "))
    e1 = j("results/E1_analysis.json")
    neg = lambda v: {"diff_pp": round(-v["diff_pp"], 2), "ci95_pp": [round(-v["ci95_pp"][1], 2), round(-v["ci95_pp"][0], 2)]}  # noqa: E731
    utrb = {"C1_7B_Q2_vs_P0": ci(s4["contrasts"]["C5_Q2_vs_P0"]),
            "C2_7B_P3T_vs_P0": neg(e2["descriptive"]["D2_GEPA_vs_P3T"]),            # GEPA = P0 rows, so -(GEPA - P3T) = P3T - P0
            "C3_7B_P0Cal_vs_P0": ci(s4["contrasts"]["C6_P0Cal_vs_P0"]),
            "C4_7B_QC2_vs_P0": ci(e2["descriptive"]["D3_QC2_vs_P0"]),
            "C5_B_L3_vs_B_P0": ci(s1["contrasts"]["C4_PRIMARY_error_vs_orig_base"]),
            "C6_B_P3_vs_B_P0": ci(s2["contrasts"]["C4_P3_vs_P0_base"]),
            "C7_SFT_vs_B_P0": ci(s1["extra_contrasts_descriptive"]["D5_sft_vs_base_orig"]),
            "C8_SFT_vs_B_L3": neg(s1["contrasts"]["C6_base_opt_vs_sft_orig"]),
            "C9_SFT_vs_7B_P0": ci(s3["sft_gain_minus_q7_P0"])}
    conf2 = {"C7_SFT_vs_B_P0": ci(c2_c1), "C9_SFT_vs_7B_P0": ci(c2_c4)}
    rows = {}
    for cid, v in e1["contrasts"].items():
        rows[cid] = {"confirm3": {"diff_pp": v["diff_pp"], "ci95_pp": v["ci95_pp"], "p_holm": v["p_holm"], "verdict": v["verdict"]},
                     "utrb_v1": utrb.get(cid), "confirm2": conf2.get(cid)}
        u = utrb.get(cid)
        if u:
            same = (u["diff_pp"] > 0) == (v["diff_pp"] > 0) if abs(u["diff_pp"]) > 0.05 and abs(v["diff_pp"]) > 0.05 else None
            rows[cid]["sign_agrees_with_utrb"] = same
            rows[cid]["shift_pp"] = round(v["diff_pp"] - u["diff_pp"], 2)
    m = e1["metrics"]
    levels = {a: {k: (m[a][k]["pp"] if isinstance(m[a].get(k), dict) else None) for k in ("joint", "nocall_acc", "correct_tool", "forced_choice")}
              for a in m}
    out = {"decision": "D-104", "status": "descriptive comparison of development (UTRB-v1), confirm2 and confirm3 estimates",
           "note": "UTRB-v1 NO_CALL items offer request-matched plausible tools; confirm2 / confirm3 NO_CALL items are dataset irrelevance rows. "
                   "confirm3 is 50 % NO_CALL by request (UTRB-v1 26 %). Compare contrasts, not levels.",
           "contrasts": rows, "confirm3_levels": levels,
           "sources": {"utrb_v1": ["results/S1_analysis.json", "results/S2_analysis.json", "results/S3_analysis.json", "results/S4_analysis.json", "results/E2_analysis.json"],
                       "confirm2": "results/PT_confirm2_analysis.json", "confirm3": "results/E1_analysis.json"}}
    (ROOT / "results/E1_generalization.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: (v["utrb_v1"]["diff_pp"] if v["utrb_v1"] else None, (v["confirm2"] or {}).get("diff_pp"), v["confirm3"]["diff_pp"]) for k, v in rows.items()}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
