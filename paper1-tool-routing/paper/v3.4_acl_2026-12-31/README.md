# Paper 1, ACL draft v3.4 (2026-12-31)

**Title:** *The Candidate List Gives Away the Label: Shortcut Learning in Fine-Tuned Tool Routers* (author approval pending)

**Status:** complete anonymous ACL-format draft for Professor Xiaoning Ding's review (decision D-116). Not submitted. No label has been checked by a human.

**Changes against v3.3:** the paper is organised by four research questions; evaluation sets have descriptive names; an example figure explains the shortcut; NEI-CAP, FEVER and the label-shift account of spurious correlation are credited, and the criterion result is presented as a test of a known prediction; Tools Inside-Out is distinguished in the introduction. New exploratory results: which construction rules leak, how the call score reacts to the list, a correction without retraining, the pattern on public sets, and the login call behind half of the API-Bank gap. The prompt and GRPO material is shortened. Registered results are unchanged. v3.3 and all earlier versions are untouched.

## Build (from the repository root, CPU only)

```bash
sh scripts/d116_build_paper.sh        # numbers, tables, PDF and checks
uv run --with matplotlib --with numpy python -I paper1-tool-routing/paper/v3.4_acl_2026-12-31/scripts/make_figures.py
.venv/bin/python -m pytest -q tests/test_acl_d116.py
.venv/bin/python -I scripts/d116/make_bundle.py     # local anonymous archive; nothing is uploaded
```

The D-116 analyses: `d116_features.py`, `d116_analysis.py` and `d116_rules.py` in `paper1-post-training/acl/`.

## Names

| Paper | Project | Files | Decision |
|---|---|---|---|
| Pilot | I1, ACL-1 | `acl1` | D-107 |
| Irrelevant | I2, ACL-6 | `acl6` | D-109 |
| Removed-A | I3, ACL-7 | `acl7` | D-110 |
| Removed-B | I4, ACL-8 | `acl8` | D-111 |
| Paired | I5, ACL-9 | `acl9` | D-113, D-114 |
| Cue kept / Balanced / No near-misses | S4 / S3 / S5 | | D-113 |
| Public | BFCL, MetaTool, When2Call | `acl5` | D-108 |

## Provenance of numbers

- Tables and `\val{key}` values come from the JSON files in `results/` that `scripts/make_numbers.py` lists in its header.
- The table "Earlier evidence" is copied by hand from `reports/ACL4_unified_results.md` and `reports/ACL5_external_benchmark_results.md`. Some ranges in the text are typed; `reports/D112_claim_evidence_matrix.md` gives their sources.
- Registered: the primary tests in D109 to D114. Exploratory: everything from `D112_*`, `D115_*` and `D116_*`; the paper says so.
