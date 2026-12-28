# Claim-to-evidence matrix — manuscript v1.2

The full matrix for v1.2 is `reports/F4_final_evidence_matrix.md` (repository root). It gives, for every major
claim:
- supporting experiment, dataset and n, checkpoint;
- registered or exploratory status;
- effect and CI;
- sensitivity results, limitations and final strength.

The v1.1 matrix (`../v1.1_2026-12-28/claim_evidence_matrix.md`) is unchanged and remains the record for v1.1.

## Changes relative to v1.1

| v1.1 item | v1.2 |
|---|---|
| F4 / B7: "SFT exceeded the 7B by +2.7 pp on confirm3 (small, seen tools)" | **Downgraded** to "at least matched". The registered result is not detected without familiar-gold tool requests (+0.32 [−1.60, +2.13]); 3 targeted requests break it. Secondary; not a headline (F3 Claim D) |
| B1 / F1: "every input-side contrast is a confirmed null" | **Kept and qualified.** No +3 pp gain and no discrimination gain at the evaluated 50 % NO_CALL mix. Joint effects are propensity effects and depend on the label mix (the 1.5B P3 prompt reaches +5.46 on an 88 % NO_CALL subset) |
| C4 / B4: "SFT gain replicated" | **Strengthened.** Robust to every feasible exclusion and to 20 % random label noise; oracle-thresholded base still −13.55 |
| D2: "frozen thresholds do not transfer" | **Explained** by documented score distributions (10.8 % vs 1.5 % of NO_CALL items above τ); the causal account is a hypothesis |
| Labels: "a targeted human audit is proposed" | **Replaced.** Human annotation was declined by the research owner. Automated audit and sensitivity analyses are reported; human validation remains an accepted limitation |
