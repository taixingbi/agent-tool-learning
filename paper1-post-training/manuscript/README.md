# Paper 1 manuscript

- **Archived:** [`archive/paper1_draft_v0.1_2026-12-25.md`](archive/paper1_draft_v0.1_2026-12-25.md) is draft v0.1, the empirical milestone (SFT vs GRPO vs Kimi; D-079 to D-083). It is kept unchanged.
- **Current research:** phases N1–N5 (difficulty-aware RL / hard-negative training), reported in `reports/PT_N*`.
- **Research update v0.2:** [`paper1_research_update_v0.2_2026-12-26.md`](paper1_research_update_v0.2_2026-12-26.md) (D-091) gives the revised framing and abstract. Every statement maps to the claim-to-evidence table in `reports/PT_manuscript_evidence_update.md`. It is not a submission draft.
- **Next draft:** written only after the evidence table has been reviewed, and after the approved confirmation on N2-confirm2 (if any).

- `paper1_evidence_update_v0.3_2026-12-26.md`: evidence update after the completed unified benchmark UTRB-v1 (D-094). A claim-to-evidence table and a must-not-claim list; development-era evidence, not a draft. v0.1 and v0.2 unchanged.
- `paper1_evidence_update_v0.4_2026-12-26.md`: evidence update after the final confirmation on confirm2 (D-095): confirmed / refuted / no-difference claims. v0.1–v0.3 unchanged.
- **`v1.0_2026-12-27/`: manuscript v1.0 (D-102), the first complete draft.** *Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical Study* (provisional title). Integrates the Baseline, the post-training study (SFT, GRPO, replication, compute matching, hard negatives, calibration, forced choice, UTRB-v1, confirm2) and S1–S4. Typst source and compiled PDF, 9 figures, a verified bibliography, a claim-to-evidence matrix, a statistical consistency audit, a submission-readiness assessment and a remaining-experiment proposal. **Experiments complete; manuscript drafted; not yet submission-ready.** v0.1–v0.4 unchanged.
- **`v1.1_E2_supplement_2026-12-27/`: E2 evidence supplement (D-103).** Adds the established prompt-optimizer baseline (GEPA, official implementation, local 7B reflector): registered NO-GO for the tested configuration (screening). It lists the required changes for a v1.1 revision of the full manuscript. v1.0 unchanged.
- **`v1.1_2026-12-28/`: manuscript v1.1 (D-104).** v1.0 revised to integrate E2 (GEPA) and E1, the one-time confirm3 confirmation: input-side null confirmed for six arms; SFT − base +16.2 pp; a small SFT − 7B difference on seen tools. 11 figures, an extended claim matrix, a number audit (89 checks) and a submission-readiness assessment (**CONDITIONAL**: targeted label audit proposed). v1.0 and the E2 supplement unchanged.
- **`v1.2_2026-12-28/`: manuscript v1.2 (D-105), the final pre-submission draft.** It is restructured and adds:
  - the automated data-quality audit (§4.3);
  - a robustness and sensitivity section (§12, post hoc, frozen first);
  - the mandatory limitations;
  - configurations in the appendix.

  SFT − 7B is downgraded to "at least matched", and the input-side null is qualified by label mix. Number audit: 120 checks, 0 mismatches. **Experiments complete; manuscript complete.** Human annotation was declined by the owner. No venue has been selected, and the LaTeX port is blocked. v1.0, v1.1 and the E2 supplement are unchanged.
