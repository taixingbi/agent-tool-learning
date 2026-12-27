"""S1 (D-097): markdown tables for the S1 reports, generated from results/S1_analysis.json and S1_posthoc.json.

  .venv/bin/python paper1-post-training/skills/s1_tables.py  -> paper1-post-training/skills/tables/*.md
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = json.load(open(ROOT / "results/S1_analysis.json"))
P = json.load(open(ROOT / "results/S1_posthoc.json"))
OUT = ROOT / "paper1-post-training/skills/tables"
NAME = {"E0": "Base + L0 original", "E1": "Base + L1 structured", "E2": "Base + L2 generic", "E3": "Base + L3 error-driven",
        "E4": "SFT + L0 original", "E5": "SFT + L1 structured", "E6": "SFT + L2 generic", "E7": "SFT + L3 error-driven (transferred)"}


def ci(x):
    return f"{x['pp']:.2f} [{x['ci95_pp'][0]:.2f}, {x['ci95_pp'][1]:.2f}]"


def d(x):
    return f"{x['diff_pp']:+.2f} [{x['ci95_pp'][0]:+.2f}, {x['ci95_pp'][1]:+.2f}]"


def main():
    OUT.mkdir(exist_ok=True)
    M = A["metrics"]
    t = ["| Cell | Joint | Forced choice | NO_CALL acc. | Correct tool | Unnecessary call | Missed call | Wrong tool | Invalid | Prompt tokens | Latency p50 / p95 (s) |",
         "|---|---|---|---|---|---|---|---|---|---:|---|"]
    for c in sorted(M):
        a = M[c]["all"]
        t.append(f"| **{c}** {NAME[c]} | {ci(a['joint'])} | {ci(a['forced_choice'])} | {a['nocall_acc']['pp']:.2f} | {a['correct_tool']['pp']:.2f} | "
                 f"{a['unnecessary_call']['pp']:.2f} | {a['missed_call']['pp']:.2f} | {a['wrong_tool']['pp']:.2f} | {a['invalid']['pp']:.2f} | "
                 f"{a['prompt_tokens_mean']:.0f} | {a['latency_s']['p50']:.3f} / {a['latency_s']['p95']:.3f} |")
    (OUT / "s1_cells.md").write_text("\n".join(t) + "\n")
    t = ["| Cell | K = 5 | K = 10 | K = 20 | K = 50 | K = 100 | Direct (gold modified, 230) | Exposed (modified distractor, 1,371) | Untouched (1,239) | Ambiguous | Unambiguous |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for c in sorted(M):
        m = M[c]
        t.append(f"| {c} | " + " | ".join(f"{m[k]['joint']['pp']:.2f}" for k in ("k5", "k10", "k20", "k50", "k100", "direct_gold_modified",
                                                                                 "exposed_modified_distractor", "untouched", "ambiguous", "unambiguous")) + " |")
    (OUT / "s1_slices.md").write_text("\n".join(t) + "\n")
    t = ["| Contrast | Joint (pp) | Holm p | NO_CALL acc. | Correct tool | Forced choice | Call rate, tool items | Call rate, NO_CALL items | Direct | Exposed | Untouched |",
         "|---|---|---:|---|---|---|---:|---:|---|---|---|"]
    for k, v in A["contrasts"].items():
        bp = v["by_partition"]
        t.append(f"| {k} | {d(v)} | {v['p_holm']:.3f} | {d(v['nocall_acc'])} | {d(v['correct_tool'])} | {d(v['forced_choice'])} | "
                 f"{v['call_rate_tool_items']['diff_pp']:+.2f} | {v['call_rate_nocall_items']['diff_pp']:+.2f} | {d(bp['direct_gold_modified'])} | "
                 f"{d(bp['exposed_modified_distractor'])} | {d(bp['untouched'])} |")
    (OUT / "s1_contrasts.md").write_text("\n".join(t) + "\n")
    t = ["| Contrast | K = 5 | K = 10 | K = 20 | K = 50 | K = 100 |", "|---|---:|---:|---:|---:|---:|"]
    for k, v in A["contrasts"].items():
        t.append(f"| {k} | " + " | ".join(f"{v['by_k'][str(K)]['diff_pp']:+.2f}" for K in (5, 10, 20, 50, 100)) + " |")
    (OUT / "s1_contrasts_by_k.md").write_text("\n".join(t) + "\n")
    V = A["validation_V"]
    t = ["| Cell | V joint |", "|---|---|"] + [f"| {c} {NAME[c]} | {ci(V['joint'][c])} |" for c in sorted(V["joint"])]
    t += ["", "| Contrast (V) | Joint (pp) | Direct | Exposed | Untouched |", "|---|---|---|---|---|"]
    lib = {"C1_struct_vs_orig_base": "base:L1-L0", "C2_generic_vs_orig_base": "base:L2-L0", "C4_PRIMARY_error_vs_orig_base": "base:L3-L0", "C5_error_vs_orig_sft": "sft:L3-L0"}
    for k, v in V["contrasts"].items():
        pp = P["V_by_partition"].get(lib.get(k, ""), None)
        parts = " | ".join(f"{pp[p]['diff_pp']:+.2f} [{pp[p]['ci95_pp'][0]:+.2f}, {pp[p]['ci95_pp'][1]:+.2f}] (n={pp[p]['items']})" for p in
                           ("direct_gold_modified", "exposed_modified_distractor", "untouched")) if pp else "— | — | —"
        t.append(f"| {k} | {d(v)} | {parts} |")
    (OUT / "s1_validation.md").write_text("\n".join(t) + "\n")
    print("\n\n".join((OUT / f).read_text() for f in ("s1_cells.md", "s1_slices.md", "s1_contrasts.md", "s1_contrasts_by_k.md", "s1_validation.md")))


if __name__ == "__main__":
    main()
