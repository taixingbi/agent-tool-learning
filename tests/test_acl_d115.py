"""D-115: the audit agrees with the stored analyses, v3.3 is generated from them, and the archive builder keeps review material out."""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper1-tool-routing/paper/v3.3_acl_2026-12-31"
load = lambda f: json.loads((ROOT / "results" / f).read_text())  # noqa: E731


@pytest.fixture(scope="module")
def builder():
    spec = importlib.util.spec_from_file_location("d115_bundle", ROOT / "scripts/d115/make_bundle.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_audit_found_no_rescoring_difference():
    r = load("D115_audit.json")["rescoring"]
    assert r["generations"] == 24384 and not r["outcomes_that_differ_from_stored"]


def test_audit_does_not_claim_significance_over_runs():
    t = load("D115_audit.json")["training_runs"]
    assert t["same_sign"] and t["sign_test_two_sided_p"] == pytest.approx(0.125)


def test_tool_clusters_keep_the_registered_point_estimates_and_report_the_two_changes():
    P = load("D115_tool_clusters.json")["registered"]["apibank"]["primary"]
    assert len(P) == 12
    changed = {k for k, v in P.items() if v["class_registered"] != v["class_tool_clusters"]}
    assert changed == {"apibank.g.H2_miss", "apibank.o.H3_p09"}
    want = load("D110_analysis.json")
    flat = json.dumps(want)
    assert all(str(round(P[k]["diff_pp"], 1))[:3] in flat for k in changed)


@pytest.mark.parametrize("name", ["data/x/key.json", "review/ai_labels.jsonl", "ai_reader.json", "review/packet.md", "results/D113_ai_labels.json"])
def test_archive_refuses_review_material(builder, name):
    assert builder.FORBIDDEN.search(name)


def test_archive_sources_hold_no_review_material(builder):
    names = builder.RUN + builder.READ + builder.RESULTS + builder.REPORTS + builder.ITEMS + builder.TRAIN + builder.CONFIGS + builder.TRAIN_CODE
    assert not [n for n in names if builder.FORBIDDEN.search(n) or "/review/" in n]
    assert not [n for n in names if not (ROOT / n).exists() and not n.startswith("data/processed/")]


def test_scrub_removes_identifying_strings(builder):
    t = builder.scrub("/Volumes/kingston/a/b /Users/x/y gpu-node-1 taixingbi/agent-tool-learning taixingbi/agent-tool-lab")
    assert not builder.IDENT.search(t)


def test_numbers_and_tables_regenerate_byte_for_byte(tmp_path):
    # in a copy, so that a failing generator never touches the manuscript
    d = tmp_path / PAPER.relative_to(ROOT)
    shutil.copytree(PAPER / "scripts", d / "scripts")
    (d / "generated").mkdir()
    (tmp_path / "results").symlink_to(ROOT / "results")
    for n in ("paper1-post-training", "data", "src"):
        (tmp_path / n).symlink_to(ROOT / n)
    subprocess.run([sys.executable, "-I", str(d / "scripts/make_numbers.py")], check=True, capture_output=True)
    want = {p.name: p.read_bytes() for p in (PAPER / "generated").glob("*.tex")}
    assert {p.name: p.read_bytes() for p in (d / "generated").glob("*.tex")} == want


def test_manuscript_is_anonymous_and_every_citation_exists():
    tex = "\n".join(p.read_text() for p in sorted(PAPER.rglob("*.tex")))
    assert not re.search(r"taixing|taihang|kingston|gpu-node|platform7|agent-tool-(?:learning|lab)", tex, re.I)
    bib = (PAPER / "references.bib").read_text()
    keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    cited = {k.strip() for g in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]+)\}", tex) for k in g.split(",")}
    assert cited and cited <= keys


def test_manuscript_says_labels_are_not_human_checked():
    t = " ".join((PAPER / "sections/08_limitations.tex").read_text().split())
    assert "No labels were checked by human annotators" in t
