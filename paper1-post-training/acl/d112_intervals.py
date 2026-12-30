"""Paper 1 D-112: intervals and seed-43 checks that the manuscript needed and no earlier output stored (CPU; no inference).

  .venv/bin/python -I paper1-post-training/acl/d112_intervals.py      # -> results/D112_intervals.json

POST HOC, EXPLORATORY: nothing here was registered. Same estimators, designs and bootstrap as the registered analyses.
  I2  (ACL-6)      hard-negative - standard SFT by list construction, seeds 42 and 43, with the two rate matchings of d112_posthoc
  I3, API-Bank     the same for seed 43, and hard-negative SFT - base by list construction
  I4  (ACL-8)      intervals for differences between thresholded arms (cal tau; matched rate)
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl6_analyze as A6  # noqa: E402
import d110_analyze as D10  # noqa: E402
import d111_analyze as D11  # noqa: E402
from d112_posthoc import study  # noqa: E402


def prep(D, items, test, arms):
    J = {a: {r["id"]: r for r in test[a]} for a in arms}
    J = {a: {i: j[i] for i in D.ids} for a, j in J.items()}
    F = {a: {i: (None if j[i].get("forced") is None else j[i]["forced"] in items[i]["gold"]) for i in D.ids} for a, j in J.items()}
    return J, F


def i2():
    out = {}
    cfg, items, _ = A6.load_cfg()
    flagged = A6.semantic_flagged()
    items = {i: e for i, e in items.items() if e["provenance"]["pid"] not in flagged}
    D = A6.Design(items)
    for fam, c in cfg.items():
        test = {a: o["holdout"] for a, o in c["observed"].items()}
        J, F = prep(D, items, test, ["R0", "R4", "R5", "R4b", "R5b"])
        for nm, x, y in (("HN-SFT", "R4", "R5"), ("HNb-SFTb", "R4b", "R5b"), ("HN-R0", "R0", "R5")):
            out[f"acl6.{fam}.{nm}"] = study(D, items, J, F, x, y, ("rand", "hard"))
    return "studies", out


def d110(ds, constr):
    out = {}
    cfg, items, _, _, _ = D10.load_cfg(ds)
    D = D10.Design(items)
    for fam, obs in cfg.items():
        test = {a: o["test"] for a, o in obs.items()}
        pairs = [("HN-R0", "R0", "HN")] + ([("HNb-SFTb", "SFTb", "HNb")] if "HNb" in obs else [])
        J, F = prep(D, items, test, sorted({a for p in pairs for a in p[1:]}))
        for nm, x, y in pairs:
            out[f"{ds}.{fam}.{nm}"] = study(D, items, J, F, x, y, constr)
    return "studies", out


def i4():
    obs, items, cal, _ = D11.load("acl8", False)
    D, _, _, V, _ = D11.build("acl8", {a: obs[a] for a in ("G0", "G1", "G2")}, items, cal)
    return "i4_thresholded", {f"{y}-{x}": A6.contrast(D, V[x], V[y], "joint") for x, y in
                              (("G0+t", "G1+t"), ("G0_mr", "G1_mr"), ("G1_mr", "G2_mr"), ("G0_mr", "G2_mr"))}


def main():
    res = {"decision": "D-112", "status": "POST HOC, EXPLORATORY (not registered)", "studies": {}, "i4_thresholded": {}}
    with ProcessPoolExecutor(4) as ex:
        jobs = [ex.submit(i2), ex.submit(d110, "acl7", ("rand", "hard")), ex.submit(d110, "apibank", ("k5", "k10")), ex.submit(i4)]
        for j in jobs:
            k, o = j.result()
            res[k].update(o)
    (ROOT / "results/D112_intervals.json").write_text(json.dumps(res, indent=1) + "\n")
    s = lambda c: f"{c['diff_pp']:+.1f} [{c['ci95'][0]:+.1f},{c['ci95'][1]:+.1f}]"  # noqa: E731
    for k, r in res["studies"].items():
        print(k, "miss", s(r["native"]["miss"]), {c: (s(b["miss"]), s(b["auroc"])) for c, b in r["by_construction"].items()},
              "shared", s(r["shared_rate_match"]["joint@0.5"]), "per", s(r["per_construction_rate_match"]["joint@0.5"]))
    for k, c in res["i4_thresholded"].items():
        print(k, s(c))


if __name__ == "__main__":
    main()
