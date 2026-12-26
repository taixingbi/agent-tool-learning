"""S1-B (D-097): power of the registered primary contrast, from EXISTING UTRB-v1 predictions only (no new inference).

  .venv/bin/python paper1-post-training/skills/s1b_power.py   -> results/S1B_power.json

The variance of a paired, request-clustered difference in joint accuracy on UTRB-v1 is estimated from stored pairs of
closely related routers (the same base model with a modest change), as proxies for "same model, different
descriptions":
  base vs GRPO-from-base (step 150), SFT seed 42 vs seed 43, SFT seed 42 vs seed 44.
For each: request-level SD of the difference (item differences averaged within request), SE = SD / sqrt(568),
95% CI half-width (paired bootstrap, 4,000 resamples, seed 93001), and the minimum detectable effect at 80% power,
two-sided alpha 0.05 (MDE = 2.80 x SE). A skill edit can change only items whose prompt changed; the dilution by
coverage is reported after rendering (manifests/s1_items.json), not assumed here.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402

R = S.ROOT / "results/pt_runs"
PAIRS = {"base_vs_grpo_from_base": ("n4/sealed/final_eval.n3sft.R_name.eval", "n4/sealed/final_eval.grpoconv.R_name.eval"),
         "sft_s42_vs_s43": ("n4/sealed/final_eval.sftconv.R_name.eval", "utrb/sealed/utrb.s43_500.R_name.eval"),
         "sft_s42_vs_s44": ("n4/sealed/final_eval.sftconv.R_name.eval", "utrb/sealed/utrb.s44_500.R_name.eval"),
         "base_vs_sft_s42": ("n4/sealed/final_eval.n3sft.R_name.eval", "n4/sealed/final_eval.sftconv.R_name.eval")}
OK = ("correct_tool", "correct_no_call")


def load(p):
    return {r["id"]: float(r["outcome"] in OK) for r in S.rows(R / f"{p}.jsonl")}


def main():
    ids = [e["id"] for e in S.utrb_items()]
    pid = {e["id"]: e["provenance"]["pid"] for e in S.utrb_items()}
    out = {"decision": "D-097", "benchmark": "UTRB-v1 (2,840 items, 568 requests)", "method": __doc__.split("\n\n")[1].strip(), "pairs": {}}
    for name, (fa, fb) in PAIRS.items():
        a, b = load(fa), load(fb)
        cl = {}
        for i in ids:
            cl.setdefault(pid[i], []).append(a[i] - b[i])
        keys = sorted(cl)
        d = np.array([np.mean(cl[k]) for k in keys])
        s = np.array([sum(cl[k]) for k in keys])
        n = np.array([len(cl[k]) for k in keys])
        rng = np.random.default_rng(93001)
        idx = rng.integers(0, len(keys), size=(4000, len(keys)))
        bs = s[idx].sum(1) / n[idx].sum(1)
        se = d.std(ddof=1) / np.sqrt(len(keys))
        out["pairs"][name] = {"diff_pp": round(100 * float(s.sum() / n.sum()), 2),
                              "ci95_pp": [round(100 * float(np.quantile(bs, .025)), 2), round(100 * float(np.quantile(bs, .975)), 2)],
                              "request_sd_pp": round(100 * float(d.std(ddof=1)), 2), "se_pp": round(100 * float(se), 2),
                              "mde80_pp": round(100 * 2.80 * float(se), 2),
                              "share_requests_changed": round(float(np.mean(np.abs(d) > 0)), 3), "requests": len(keys)}
    near = [v["mde80_pp"] for k, v in out["pairs"].items() if k != "base_vs_sft_s42"]
    out["mde80_pp_range_close_pairs"] = [min(near), max(near)]
    p = S.ROOT / "results/S1B_power.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["pairs"], indent=1))


if __name__ == "__main__":
    main()
