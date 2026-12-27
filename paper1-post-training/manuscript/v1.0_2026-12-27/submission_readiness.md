# Submission-readiness assessment — manuscript v1.0 (D-102)

**Status:**

| | |
|---|---|
| Experimental phases S0–S4 and the post-training study | **complete** |
| Manuscript draft v1.0 | **complete as a full draft**: all 17 sections, 9 figures, 8 tables (7 in the main text), a verified bibliography and the audits |
| Submission readiness | **not yet** |

The manuscript is scientifically defensible as written, because every claim is scoped to its evidence class. However, its input-side conclusions — half of the paper's comparison — rest only on a repeatedly inspected development benchmark. Reviewers at a main venue will likely ask for independent confirmation and an established optimizer baseline.

## 1. Readiness by criterion

| Criterion | Status | Comment |
|---|---|---|
| Claims match evidence | **ready** | claim-to-evidence matrix; 58 machine-checked numbers; must-not-claim list honoured |
| Post-training evidence | **ready** | multi-seed, compute-matched, two independent sealed sets |
| Input-side evidence | **weak for a main venue** | four registered screening studies, but no sealed-set confirmation (confirm3 sealed); no established optimizer (GEPA / MIPRO) |
| Statistics | **ready** | request-clustered paired bootstrap, Holm, registration; equivalence language only where tested |
| Related work and novelty | **ready, conservatively framed** | verified bibliography; novelty phrased as controlled evidence (see the citation audit) |
| Labels | **gap** | all labels rule-derived; ambiguity and NO_CALL conventions are the crux of the abstention finding |
| Generality | **gap** | one model family, two sizes |
| Reproducibility artifacts | **mostly ready** | code, manifests, freezes, hashes and figure scripts released. Raw third-party text and predictions are not redistributable; a script to rebuild the datasets exists, but a public "one command" reproduction of UTRB-v1 predictions needs GPU access |
| Format | **gap** | Typst source and PDF; most venues require LaTeX templates. Conversion is mechanical |
| Authors and acknowledgements | **gap** | placeholders |

## 2. Venue fit (indicative)

| Venue type | Fit |
|---|---|
| Workshop, or empirical / negative-results track | **submittable now**, with the stated limitations |
| Main ML / NLP conference | probably needs E1 and E2 below, plus E3 |
| Journal (for example TMLR) | E1 + E2 + E3; E4 strengthens the paper |

## 3. Overall judgement

The strongest parts of the paper are already confirmed:
- SFT > base and SFT > GRPO at matched compute;
- the hard-negative reversal;
- no detectable 1.5B-vs-7B or 1.5B-vs-frontier difference on confirm2.

The weakest parts are the input-side nulls. They are carefully registered and powered, but they rest on development data and a limited set of optimizers. The essential gap is therefore **independent confirmation of the input-side conclusions (E1)**, ideally together with **one established optimizer (E2)**. Everything else is optional or presentational.

See `remaining_experiments_proposal.md` for the prioritized proposals. None has been executed.
