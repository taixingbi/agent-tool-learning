# D-112 remaining issues (Paper 1, v3.0)

**Date:** 2026-12-30.

## Must be done before any submission

| # | Issue | Who | Kind |
|---|---|---|---|
| 1 | All authors read and approve the text. It was drafted with AI assistance | authors | review |
| 2 | **Build the anonymous supplementary archive.** Appendix E says code, plans and stored outputs are supplied, and no such archive exists yet. Repository files contain internal paths and must be scrubbed. If it is not supplied, change that paragraph | authors, or a CPU session | editing |
| 3 | Fill in the ARR form: Responsible NLP checklist (AI use is disclosed there), OpenReview profiles, the reviewing or service requirement | authors | administration |
| 4 | Choose the cycle. ARR lists 4 January 2027, with commitment to ACL 2027 by 15 March; recheck on the ARR page | owner | decision |
| 5 | Confirm that citing Granite 3.0's report for the Granite 3.1 model is acceptable, or find the 3.1 reference | authors | editing |

## Would materially strengthen the paper (each needs approval)

| # | Experiment | Question it answers | Need |
|---|---|---|---|
| 6 | **Symmetric hard negatives:** retrain with near-miss clusters in both CALL and NO_CALL lists | Is the training-list cue the cause? | desirable for Findings, close to necessary for Main |
| 7 | **Human audit** of about 100–200 hard NO_CALL items | Are the "false calls" on hard lists really wrong? | strongly desirable; no GPU |
| 8 | Third seed; OLMo seed 43 | Size of the missed-call cost | desirable |
| 9 | GRPO on a second family | Does the trade generalize? | desirable |

## Known weaknesses that stay

- API-Bank shows a real discrimination loss that we cannot explain.
- MetaTool carries a strong list cue but shows little gain.
- NO_CALL items are mostly gold-removed requests.
- The key list-dependence results are post hoc. A registered replication would need a fresh set, because I2–I4 are spent.
- The main text ends at the bottom of page 8. **Any added text must be offset by a cut.**
- Literature discovery relied on search engines, so a close paper may be missing.
