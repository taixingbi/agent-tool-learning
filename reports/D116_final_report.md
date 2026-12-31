# D-116 final report

Date: 2026-12-31. CPU only. No training, model inference, paid service or GPU node was used. Nothing was submitted or published as an archive. `key.json` and the `ai_*` files were not opened.

## Decisions

| Question | Decision | Reason |
|---|---|---|
| **1. Research novelty** | **CONDITIONAL GO** | A narrow claim survives; the general mechanism is known. Conditions: keep the narrow wording, repeat the search before submission, follow the citations of NEI-CAP and Tools Inside-Out |
| **2. Professor review** | **GO** | v3.4 is complete, readable without project knowledge, and states its weaknesses |
| **3. Conference submission** | **NO-GO now** | No label has been checked by a human. After that check: Findings is realistic; Main needs external evidence |

## What was completed

| Phase | Result |
|---|---|
| A. Literature | [review](D116_deep_literature_review.md), [matrix](D116_related_work_matrix.md) |
| B. Novelty | [assessment](D116_novelty_assessment.md) with the six questions and a class for each contribution |
| C. Analysis | [twelve exploratory analyses](D116_additional_analysis.md); [plan with predictions](D116_analysis_plan.md) committed before each run |
| D. Manuscript | [v3.4 PDF](../paper1-tool-routing/paper/v3.4_acl_2026-12-31/main.pdf): 27 pages, main text ends on page 8 |
| E. Professor package | [summary](D116_professor_review_summary.md), [label-check protocol](D116_human_review_protocol.md) |

## New literature that matters

- **NEI-CAP** (Findings of EMNLP 2026): the same causal story in fact verification, with a controlled fine-tuning study. The strongest precedent, missing from v3.3.
- **FEVER** (2018), **White and Zammarelli** (1981), **Chao et al.** (2018): older forms of the idea.
- **Liu et al.** (2023), **Sun et al.** (2023), **Menon et al.** (2021): theory that predicts our criterion result.
- **Tools Inside-Out** (December 2026), read in full: closest in tool calling. One D-115 statement about it was wrong and is corrected in the review.
- **ToolGrad** (Findings of ACL 2026): a published recipe with our asymmetry.

## Did the novelty claim survive?

**In part.** Broad forms fail: first shortcut in tool training, first list-only cue, first evidence that negatives cause missed calls, first intervention on list construction. The narrow form survives: list *content* alone predicts the label, and reassigning kinds of list across both labels restores calls. "Not found" is weak evidence, because citation links could not be searched.

## New scientific findings (all exploratory)

1. After balancing, the call score no longer reacts to the kind of list (−0.1 to +0.1); with the shortcut it moves by +2.1 to +4.5.
2. The effect is a step between kinds of list, not a gradual one.
3. How much a list gives away depends on the construction rule: AUROC 49.8 to 98.8 over nine rules.
4. A threshold per detected kind of list recovers 5.7 to 8.7 points on our sets, and changes API-Bank by +0.3 to −6.6.
5. One login call carries about half of the API-Bank gap in the three runs that have one.
6. On BFCL and When2Call the extra missed calls also sit where the listed tools are least similar; the contrast is clear only for Qwen on BFCL.

## Failed or inconclusive

| Prediction | Outcome |
|---|---|
| Gradual effect of similarity within random lists | not found |
| Equal score shift in both classes | false; it differs by −2.8 to +1.6 |
| Linear correction closes most of the gap | about half |
| Thresholds per kind come within 3 points of balanced training | not always; up to 6.6 |
| The published recipe leaks above 75, also without its correct tools | 67.9, and 49.2 without them |
| Stricter matching explains the rest of the API-Bank gap | inconclusive |

## Manuscript changes, v3.3 to v3.4

- Four research questions structure the paper. Evaluation sets have descriptive names; internal identifiers are gone.
- New: an example figure, a figure of what the models react to, a table of construction rules, an appendix of exploratory analyses.
- Precedents credited in the introduction; the criterion result is presented as a test of a known prediction.
- Prompt and GRPO results shortened and moved to the appendix.
- Registered results and all negative findings are unchanged. v2.0 to v3.3 are untouched. The title is unchanged; the evidence gave no reason to revise it.

## Checks

- Full test suite: 367 passed, 6 skipped. Fifteen tests are new.
- All pages were inspected as images. No undefined references or overfull boxes.
- Anonymous archive for v3.4 rebuilt locally (not published). A full clean-room run of the archive with all analyses recomputed 94,632 stored values, 0 differences. After the last text edits it was rebuilt; the quick clean-room run found all generated files identical.
- A separate AI model instance read the finished PDF without our notes. This is not a human review. It found no wrong references and confirmed the headline numbers. It led to rewording of overstated or unclear sentences, one definition (*stand-in*, Table 3) and one disclosure: with call rates matched per kind of list, balanced training is 1.1 to 1.6 points better than standard SFT, below the 3 points we treat as meaningful.

## Remaining reviewer risks

1. No human validation.
2. "This is NEI-CAP for tool lists."
3. The leak was built by the authors; no public data set with a strong leak of this kind was found.
4. One test population; a total association; small models.
5. A competing paper may appear; the field moves by the week.

## For the author

1. Read v3.4 and approve or change the title, then pass the PDF and the summary to Professor Ding.
2. Decide on 60 more CALL items for the label check.
3. Decide whether the public repository should stay public: it carries the author's name and the AI labels.
4. Obtain the unread SIGIR 2026 paper (10.1145/3805712.3809979).
5. Before any submission: AI-use disclosure, archive hosting, repeated literature search.

## Commits

- `80f262a` D-116 exploratory analysis plan and list features, before any outcome
- `3d17a5f` D-116 exploratory analyses: list-type sensitivity, cue-aware correction, external sets, prerequisite calls on API-Bank, leaking construction rules
- `57b3515` D-116 additional analysis report and human-review protocol; fix a results path in the analysis script
- `3438742` D-116 manuscript v3.4: research questions, descriptive set names, mechanism figure, construction-rule table, stronger precedents; archive wrapper and tests
- `d050ab4` D-116 plan addition A11, before it was run
- `a504107` D-116 A11: one threshold per detected kind of list repairs our sets, not API-Bank; further precedents (White & Zammarelli, Menon et al.)
- `b5ab9f1` D-116 plan addition A12, before it was run
- `e52170c` D-116 literature review, related-work matrix, novelty assessment; A12: a published recipe leaks moderately and not through mined distractors
- `c831685` D-116 final report, summary for professor review, project docs
- The commit that adds this line: manuscript fixes after the cold read, report update

Start: `c510ccc`.
