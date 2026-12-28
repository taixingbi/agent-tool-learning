# Submission readiness — manuscript v1.2 (D-105)

The full decision record is `reports/PAPER1_FINAL_RESEARCH_DECISION.md`. This file summarizes it for the manuscript
directory. The v1.1 assessment (`../v1.1_2026-12-28/submission_readiness.md`, CONDITIONAL) is unchanged.

| Dimension | Assessment |
|---|---|
| **Experimental completion** | **Complete.** All authorized Paper 1 experiments are done, and confirm3 is spent. Human annotation was intentionally declined by the research owner: it is an accepted limitation, not an unfinished task |
| **Manuscript completion** | **Complete.** Full Typst source and PDF. 120 / 120 numbers machine-checked against result files. All citations resolve. Figures and tables were reviewed visually |
| **Scientific defensibility** | **Defensible, with qualified claims.** The central claims (input-side methods gave no discrimination gain and no +3 pp joint gain at the evaluated mix; SFT gave a large discrimination gain; SFT > GRPO in this setting) survive every feasible sensitivity analysis. One registered result (SFT − 7B) is downgraded to secondary. Limitations are disclosed prominently |
| **Venue-specific readiness** | **Not assessed.** No venue was selected, and none may be without approval. Typst only; the LaTeX port is blocked by the missing toolchain. The format, page limit, anonymization policy and artifact policy of a venue remain to be checked |

**Remaining risks a reviewer may raise:**
- rule-derived labels without human validation;
- one model family and two sizes;
- seen-tool composition of confirm3;
- GEPA in one defective configuration;
- repeated inspection of UTRB-v1.

All of these are stated in the paper. None can be fixed without new experiments, which are out of scope.
