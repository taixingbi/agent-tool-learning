"""Paper 1 D-116: build the LOCAL anonymized archive for manuscript v3.4 (nothing is uploaded). Reuses scripts/d115/make_bundle.py unchanged.

  .venv/bin/python -I scripts/d116/make_bundle.py      # -> data/processed/release/d116_bundle{,.tar}

New against the D-115 archive: the v3.4 generator and tables, the exploratory D-116 analyses (plan, code, results), and the descriptive set names in the README.
The review folder (key, packet, AI files) is never opened. The build stops if a file contains an identifying string or a forbidden name.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("d115_bundle", ROOT / "scripts/d115/make_bundle.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

B.OUT = ROOT / "data/processed/release/d116_bundle"
B.PAPER = "paper1-tool-routing/paper/v3.4_acl_2026-12-31/"
B.PAPER_FILES = [B.PAPER + "scripts/make_numbers.py", B.PAPER + "scripts/make_figures.py"]
B.READ = B.READ + ["paper1-post-training/acl/" + f for f in ("d116_features.py", "d116_analysis.py", "d116_kind.py", "d116_rules.py", "d116_toolgrad.py")]
B.RESULTS = B.RESULTS + ["results/D116_analysis.json", "results/D116_kind.json", "results/D116_toolgrad.json", "results/D116_rules.json"]
B.REPORTS = B.REPORTS + ["reports/D116_analysis_plan.md"]
R = B.README
for a, b in (
    ("(Qwen and Granite, seeds 42 and 43; I5, I3, API-Bank)", "(Qwen and Granite, seeds 42 and 43; Paired, Removed-A, API-Bank)"),
    ("Registered API-Bank and I3 tests", "Registered API-Bank and Removed-A tests"),
    ("| I2 and I4 results, GRPO,", "| Irrelevant and Removed-B results, GRPO,"),
    ("| Training and inference |", "| Exploratory analyses (list similarity, construction rules, correction, login call) | `d116_features.py`, `d116_analysis.py`, `d116_kind.py`, `d116_rules.py`, `d116_toolgrad.py` | need texts that are not redistributed; plan, code and results included |\n| Training and inference |"),
    ("| I1 | `acl1` |", "| Pilot (I1 in code and plans) | `acl1` |"),
    ("| I2 | `acl6` |", "| Irrelevant (I2) | `acl6` |"),
    ("| I3 | `acl7` |", "| Removed-A (I3) | `acl7` |"),
    ("| I4 | `acl8` |", "| Removed-B (I4) | `acl8` |"),
    ("| I5 | `acl9` |", "| Paired (I5) | `acl9` |"),
    ("D-110, D-111, D-113, D-114 | registered plans for I3 + API-Bank, I4, the intervention, its second Granite seed", "D-110, D-111, D-113, D-114, D-116 | registered plans for Removed-A + API-Bank, Removed-B, the intervention, its second Granite seed; plan of the exploratory analyses"),
):
    assert R.count(a) == 1, a
    R = R.replace(a, b)
B.README = R
B.LIC = B.LIC.replace("| API-Bank (Li", "| zhongyi-zhou/toolgrad-500 (Zhou et al., 2026) | public-data audit | see the dataset card | sha256 d3307903 |\n| API-Bank (Li")

if __name__ == "__main__":
    B.main()
