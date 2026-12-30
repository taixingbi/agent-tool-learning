# D-112 mock peer review of manuscript v3.0

**These are simulated reviews written by an AI system. They are not human reviews, and nothing here predicts an acceptance outcome.**

**How they were made.** A separate model instance read only the PDF, checked its numbers against its tables and reported weaknesses. The three reviews below organize that report by perspective and add the novelty comparison from `D112_literature_review.md`. They describe the draft **before** the fixes in the last section.

## Reviewer A: novelty and positioning

**Summary.** The paper splits tool-routing accuracy into selection, call discrimination and propensity. It applies this to five interventions and finds that hard-negative SFT hides missed calls.

**Strengths**
- Honest about what is borrowed; the closest papers are named.
- The same-request distractor swap (122–148 against 1–2 of 414) is striking and, to my knowledge, new.

**Major weaknesses**
1. The decomposition is prior work (Dong et al.), and the overall-up, live-call-down pattern is already in Tools Inside-Out. What is left is measurement.
2. The most novel idea, the list-label cue, is post hoc, untested causally, and contradicted by MetaTool.
3. "Usual" or "common" is asserted for the mining recipe without evidence. Tools Inside-Out mines for the other class.

**Minor.** No comparison with a method that targets over-refusal.

**Questions.** Does mining symmetrically for both classes remove the effect?

**Assessment.** Borderline Findings. **Confidence:** 4 / 5.

**Requested changes.** Lead with list dependence; drop "usual"; run the symmetric-mining experiment.

## Reviewer B: methodology and statistics

**Summary.** A preregistered comparison with bootstrap intervals on four internal sets and API-Bank.

**Strengths**
- Registered contrasts with Holm correction; nulls and a pipeline error are disclosed.
- Nearly every number can be traced to a table.

**Major weaknesses**
1. The text says rate matching "closes most of the gap on I2". That is false for Granite (−5.0 to −3.2), and on I3 and I4 matching *widens* the gap. Two different matching procedures share one name.
2. Headline ranges use seed 42. On API-Bank, Granite's extra missed calls are +8.9 with one seed and +23.3 with the other. The intervals ignore this.
3. "Our regression belongs to the gold-mined recipe, not to hard negatives in general" is a causal conclusion without the experiment.
4. Favourable GRPO contrasts are left out: AUROC +2.1 and matched rate +2.2 from the base, and +3.0 over the calibrated hard-negative model.

**Minor.** GRPO results on I3 and API-Bank are quoted but not tabulated. Joint and Joint.5 are mixed. "Cell" and "criterion" are undefined.

**Questions.** What share of rollout groups gave GRPO a learning signal?

**Assessment.** Sound core; the matched-rate and GRPO text must be corrected. **Confidence:** 4 / 5.

**Requested changes.** Both seeds in the main table; unmatched and matched gaps side by side; a GRPO table for the other sets.

## Reviewer C: practical relevance and reproducibility

**Summary.** Practitioners are told to report both error types, matched rates and list construction.

**Strengths**
- Recommendations are concrete and cheap, especially the list-only label check.
- "SFT, then a threshold" is useful advice.

**Major weaknesses**
1. NO_CALL items are mostly requests with the tool removed. Real traffic includes requests that need no tool.
2. No human checked the labels. On hard lists some "false calls" may be valid, which matters for the GRPO claim.
3. Models are small (1.5B–7B), and the CALL data come largely from one synthetic source.

**Minor.** No code link or archive was available to the reviewer.

**Questions.** Would results hold for larger models that rarely over-call?

**Assessment.** Useful for Findings. **Confidence:** 3 / 5.

**Requested changes.** Audit a sample of hard NO_CALL items; state the label risk next to the GRPO result or in Limitations.

## Area Chair synthesis

The reviewers agree that the evidence is careful and the list-swap result memorable. They also agree that novelty is moderate and that the mechanism needs a causal test. **Simulated recommendation:** Findings, borderline; below the bar for Main without the symmetric-mining experiment.

| Category | Issue | Status |
|---|---|---|
| **1. Editing** | Causal sentence about the recipe | fixed: "whether symmetric mining avoids it is untested" |
| | "Usual recipe" | fixed; the contrast with Tools Inside-Out is stated in §5.3 |
| | Matched-rate description | fixed; both gaps are given, including the widening |
| | Omitted GRPO contrasts | fixed; all are in §5.4 |
| | "Improves discrimination … by 6.4–13.8" mixed two metrics | fixed |
| | Undefined "cell" and "criterion"; "five interventions improved" | fixed |
| | Label validity of false calls | added to Limitations |
| **2. CPU analysis** | Seed 43 in the main table and the paired-list table | done |
| | GRPO by list type and on I3 and API-Bank | done (`tab:grpoother`) |
| | Missing intervals on I2 and I4; matched rate against the base | done (`D112_intervals.json`) |
| | Paired list swap | done (`D112_flips.json`) |
| **3. New data or experiments** | Symmetric hard-negative training | **open; most valuable** |
| | Human audit of hard NO_CALL items | **open** |
| | More seeds; OLMo seed 43; GRPO on a second family | open |
| | Natural no-tool requests; larger models | open |
| **4. Fundamental** | The decomposition is not new; the overall pattern was partly reported first elsewhere | stated in the paper; cannot be fixed |
