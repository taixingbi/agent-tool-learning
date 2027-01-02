"""D-116: v3.4 is generated from the stored analyses, says what they say, and carries no internal names in its main text."""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper1-tool-routing/paper/v3.4_acl_2026-12-31"
RUNS = ("qwen_42", "qwen_43", "granite_42", "granite_43")
load = lambda f: json.loads((ROOT / "results" / f).read_text())  # noqa: E731
tex = lambda: "\n".join(p.read_text() for p in sorted(PAPER.rglob("*.tex")))  # noqa: E731


def test_numbers_and_tables_regenerate_byte_for_byte(tmp_path):
    d = tmp_path / PAPER.relative_to(ROOT)
    shutil.copytree(PAPER / "scripts", d / "scripts")
    (d / "generated").mkdir()
    for n in ("results", "paper1-post-training", "data", "src"):
        (tmp_path / n).symlink_to(ROOT / n)
    subprocess.run([sys.executable, "-I", str(d / "scripts/make_numbers.py")], check=True, capture_output=True)
    want = {p.name: p.read_bytes() for p in (PAPER / "generated").glob("*.tex")}
    assert {p.name: p.read_bytes() for p in (d / "generated").glob("*.tex")} == want


def test_every_number_macro_used_in_the_text_exists():
    have = set(re.findall(r"v@([^\\]+)\\endcsname", (PAPER / "generated/numbers.tex").read_text()))
    used = {k for p in (PAPER / "sections").glob("*.tex") for k in re.findall(r"\\val\{([^}]+)\}", p.read_text())}
    assert used and used <= have


def test_balanced_score_ignores_the_kind_of_list_and_cue_kept_does_not():
    D = load("D116_analysis.json")["dose"]
    for r in RUNS:
        a = D[r]["A3"]
        assert a["balanced"]["call"]["ci95"][0] < 0 < a["balanced"]["call"]["ci95"][1]
        assert a["cue_kept"]["call"]["ci95"][0] > 0


def test_negative_findings_stay_in_the_manuscript():
    D = load("D116_analysis.json")
    assert all(D["dose"][r]["A1"]["call_random"]["hub_top40"]["ci95"][0] < 0 < D["dose"][r]["A1"]["call_random"]["hub_top40"]["ci95"][1] for r in RUNS)
    app = " ".join((PAPER / "sections/09_appendix.tex").read_text().split())
    assert "were predicted and not found" in app and "was inconclusive" in app
    res = " ".join((PAPER / "sections/05_results.tex").read_text().split())
    assert "The rest we cannot explain" in res and "It is not (they differ by" in res


def test_api_bank_gap_remains_without_the_login_call():
    P = {r: load("D116_analysis.json")["apibank"][r]["prerequisite_call"]["balanced_minus_standard"]["other_apis"] for r in RUNS}
    assert all(P[r]["ci95"][0] > 0 for r in RUNS if r != "granite_42") and P["granite_42"]["ci95"][1] < 0


def test_no_internal_names_in_the_manuscript():
    t = re.sub(r"(?m)^%.*$", "", "\n".join(p.read_text() for d in ("sections", "generated") for p in (PAPER / d).glob("*.tex") if p.name != "numbers.tex"))
    t = re.sub(r"\\(val|ref|label|input|includegraphics)(\[[^\]]*\])?\{[^}]*\}", "", t)
    assert not re.findall(r"\bI[1-5]\b|\bD-1\d\d\b|\bacl\d\b|\bS[0-5]b?\b", t)


def test_anonymous_and_every_citation_exists():
    t = tex()
    assert not re.search(r"taixing|taihang|kingston|gpu-node|platform7|agent-tool-(?:learning|lab)", t, re.I)
    keys = set(re.findall(r"@\w+\{([^,\s]+),", (PAPER / "references.bib").read_text()))
    cited = {k.strip() for g in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]+)\}", t) for k in g.split(",")}
    assert cited and cited <= keys


def test_labels_are_not_presented_as_human_checked():
    t = " ".join((PAPER / "sections/08_limitations.tex").read_text().split())
    assert "No labels were checked by human annotators" in t


def test_archive_wrapper_adds_only_public_material():
    spec = importlib.util.spec_from_file_location("d116_bundle", ROOT / "scripts/d116/make_bundle.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    names = m.B.READ + m.B.RESULTS + m.B.REPORTS + m.B.PAPER_FILES
    assert not [n for n in names if m.B.FORBIDDEN.search(n) or "/review/" in n]
    assert not [n for n in names if not (ROOT / n).exists()]
    assert "v3.4" in m.B.PAPER


@pytest.mark.parametrize("v", ["v2.0_acl_2026-12-29", "v3.0_acl_2026-12-30", "v3.1_acl_2026-12-30", "v3.2_acl_2026-12-31", "v3.3_acl_2026-12-31"])
def test_earlier_versions_are_kept(v):
    assert (ROOT / "paper1-tool-routing/paper" / v / "main.tex").exists()


def test_failed_public_data_prediction_is_reported():
    t = load("D116_toolgrad.json")
    lo, hi = t["without_correct_tools"]["ci95"]
    assert lo < 50 < hi and t["similarity"]["auroc"] < 75
    app = " ".join((PAPER / "sections/09_appendix.tex").read_text().split())
    assert "against our prediction" in app and "We had predicted more than 75" in app
