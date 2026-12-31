# D-115 simulated reviews of manuscript v3.2 and what v3.3 does about them

> **These are not human reviews.** Three AI agents with separate instructions read v3.2, its tables and stored results. The scores are not predictions of acceptance. No human has reviewed the paper.

**Result: no BLOCKER from any reviewer. The MAJOR concerns were mostly about claims stronger than the evidence, and v3.3 fixes those. Three MAJOR concerns need human labels or new training and stay open.**

## 1. Scores for v3.2 (scale 1 to 5)

| | A: NLP, tool learning | B: design, statistics | C: novelty, reproducibility |
|---|---:|---:|---:|
| Soundness | 3.5 | 3.5 | 3.5 |
| Novelty | 3 | 3 | 2.5 |
| Significance | 3 | 3.5 | 3 |
| Generalizability | 2.5 | 2.5 | 2.5 |
| Reproducibility | 4 | 4 | 3 |
| Clarity | 3.5 | 3.5 | 2.5 |
| **Overall** | **3** | **3** | **3** |

Reviewer A would move to 3.5 if the MAJOR wording points were fixed. v3.3 was not scored again, so no improvement is claimed.

## 2. Concerns and resolution

**Status:** *Fixed* = changed in v3.3. *Disclosed* = cannot be resolved with stored data; now stated in the paper. *Open* = needs the author, people or training.

| # | Concern | From | Class | Status | What was done |
|---|---|---|---|---|---|
| 1 | The cue is said to explain the original regression; it explains a part | A, B | MAJOR | Fixed | §5.3: 30 to 34 % (Qwen), 50 to 80 % (Granite); 59 to 86 % of the control's excess |
| 2 | API-Bank contradiction missing from the abstract; Granite seed 43 against 42 underplayed | A, B, C | MAJOR | Fixed | Abstract: "−1 to +16 points". §5.3: both seeds, joint −4.2, and that the reference model moved most |
| 3 | Balanced training misses more calls than standard SFT | A, B | MAJOR | Fixed | Abstract, introduction, §5.3 and conclusion: "a repair, not a better training method" |
| 4 | Gains disappear at matched call rates | A, B | MAJOR | Fixed | §5.3 separates one rate from one rate per list type, and calls the matching a diagnostic |
| 5 | Test items share few APIs on API-Bank | B | MAJOR | Fixed | Appendix table with APIs as the unit. Two of twelve tests become inconclusive and are named in the text |
| 6 | Intervals describe test items, not training runs | B | MAJOR | Fixed | Paragraph "How precise is this?" with the spread between seeds and a rough interval over runs |
| 7 | Conclusions about "no near-misses" rest on Qwen | A | MAJOR | Fixed in wording; **open** in evidence | Named as Qwen only wherever used. A Granite arm needs training |
| 8 | Shortcut, or a combination never seen? | A | MAJOR | Disclosed; **open** | "What is and is not identified". Needs an arm with a weaker association |
| 9 | False-call labels not validated | A, C | MAJOR | Disclosed; **open** | Effect of doubtful labels stated in §5.3 and Limitations. Human check of 100 items pending |
| 10 | Too many messages; title does not name the finding | C | MAJOR | Fixed | New title; the shortcut is the first contribution; decomposition figure moved to the appendix |
| 11 | Perhaps the data are simply badly built | C | MAJOR | Fixed in part | Public-data check: weak or no cue in two public sources. The paper now says the cue comes from mining |
| 12 | I5 has its own list cue | C | MAJOR | Fixed | Disclosed: 54.0 on random, 80.2 on hard lists; which metrics it can affect |
| 13 | Archive does not cover the claims | C | MAJOR | Fixed | New archive; see the [artifact audit](D115_artifact_audit.md) |
| 14 | Same test requests for all seeds | A, B, C | MINOR | Fixed | "Replicates the training run, not the test"; abstract says "the same test requests" |
| 15 | Hard-list cost of balancing missing from the abstract | A | MINOR | Fixed | Abstract and §5.3: +3 to +5 points |
| 16 | "Cause" stated too generally | B | MINOR | Fixed | "For this recipe" |
| 17 | Cut-offs of the hidden-regression rule | B | MINOR | Disclosed | Stated in Limitations; no table of all cut-offs |
| 18 | Residual cue of 60 not explained | A | MINOR | Disclosed | Appendix B |
| 19 | Pooled AUROC misleads across list types | B | MINOR | Fixed | Reported by list type |
| 20 | "Evaluated once" is wrong for some sets | B | MINOR | Fixed | Set table and API-Bank deviation |
| 21 | Practical value unclear | C | MINOR | Fixed | Discussion: test the lists, then what to do |
| 22 | Dense: many tables, set names I1 to I5 | C | MINOR | **Partly open** | Set names kept; 26 numbered tables, most in the appendix |
| 23 | Ties and output format in call scoring unclear | A | MINOR | **Partly open** | Prompt and format are in the appendix; tie handling is not described |
| 24 | How p-values below 2/B are reported; Holm family per plan | B | OPTIONAL | Partly | Holm family stated in the table notes |
| 25 | Word list for the archive; cite the workshop paper | C | OPTIONAL | Fixed | Archive README; Tang et al. cited |

## 3. Objections to expect from human reviewers

1. **"An artefact of your own recipe."** Fair. The strong cue was found only in lists mined around the gold tool. The paper says so, and that it did not search all public data.
2. **"Two families, two seeds, one test set."** Fair. The direction is stable in four of four runs; the size is not.
3. **"If standard SFT is better, why does this matter?"** Because joint accuracy would have picked the hard-negative model in six of nine cells against the base.
4. **"The labels are not validated."** The missed-call result does not depend on the doubtful labels. The false-call result does.
5. **"Close to Tools Inside-Out."** See the [novelty review](D115_novelty_review.md), §1.
