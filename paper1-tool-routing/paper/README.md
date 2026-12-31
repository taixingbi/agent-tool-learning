# Paper 1: ACL-format manuscript

This folder holds the ACL-format manuscript of Paper 1. Each version is a self-contained folder; earlier versions are never edited.

| Version | Date | Status | Basis |
|---|---|---|---|
| [v3.4_acl_2026-12-31](v3.4_acl_2026-12-31/) | 2026-12-31 | **current ACL draft, for professor review** (review mode, anonymous); main text 8 pages; no human-checked labels; not submitted | v3.3 plus the D-116 literature review and exploratory analyses; changes in `reports/D116_final_report.md` |
| [v3.3_acl_2026-12-31](v3.3_acl_2026-12-31/) | 2026-12-31 | ACL draft (review mode, anonymous); main text 8 pages | v3.2 after the D-115 audit: new title, shortcut as the central claim, weaker claims; changes in `reports/D115_final_report.md` |
| [v3.2_acl_2026-12-31](v3.2_acl_2026-12-31/) | 2026-12-31 | ACL draft (review mode, anonymous); main text 8 pages | v3.1 plus the second Granite seed (D-114); changes in `reports/D114_final_report.md` |
| [v3.1_acl_2026-12-30](v3.1_acl_2026-12-30/) | 2026-12-30 | ACL draft (review mode, anonymous); main text 8 pages | v3.0 plus the D-113 list-cue intervention; changes in `reports/D113_manuscript_evidence_update.md` |
| [v3.0_acl_2026-12-30](v3.0_acl_2026-12-30/) | 2026-12-30 | ACL draft (review mode, anonymous); main text 8 pages | D-107 to D-112; claims from `reports/D112_claim_evidence_matrix.md`. Withdraws v2.0's near-miss discrimination claim |
| [v2.0_acl_2026-12-29](v2.0_acl_2026-12-29/) | 2026-12-29 | **first ACL draft** (review mode, anonymous); main text under 8 pages | Tiers 1–3 (D-107, D-108, D-109); claims from `reports/ACL_final_claim_matrix.md` |

**Earlier, non-ACL manuscripts** (Typst, v1.0–v1.2) are in `paper1-post-training/manuscript/` and stay unchanged.

## Conventions for new versions

- **Folder name:** `vMAJOR.MINOR_acl_YYYY-MM-DD/`.
  - Increment MINOR for revisions of the same evidence base.
  - Increment MAJOR when new results change the claims.
- **Start a new version by copying the latest folder.** Then edit the copy and add a row to the table above. Never edit an older version.
- **Style files:** the official ACL files (`acl.sty`, `acl_natbib.bst`, from github.com/acl-org/acl-style-files), unmodified.
- **Numbers:** every number comes from registered analysis outputs in `results/` through `scripts/make_numbers.py`. A missing value stops the build, and no number is typed by hand except the labelled Tier 1 / Tier 2 summary.
- **Claims:** each version records which claim-matrix rows it relies on (its `README.md`).

## Additional evidence materials (not a manuscript version)

- [`d111_materials/`](d111_materials/): manuscript-ready D-111 (GRPO) tables (`tables.md`) and figures (`fig_d111_prevalence.pdf`, `fig_d111_tradeoff.pdf`, `fig_d111_training.pdf`) with their generators. Claim revisions: `reports/D111_manuscript_evidence_update.md`.
- [`d110_materials/`](d110_materials/): manuscript-ready D-110 tables (`tables.md`) and figures (`fig_d110_prevalence.pdf`, `fig_d110_tradeoff.pdf`) with their generators. Claim revisions: `reports/D110_manuscript_evidence_update.md`. A revised draft should be a new version folder.
