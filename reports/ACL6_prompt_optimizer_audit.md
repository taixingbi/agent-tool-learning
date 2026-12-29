# ACL Tier 3 (ACL-6): audit of the earlier GEPA experiment and the corrected design

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**What this audits:** E2 (D-103; `paper1-post-training/skills/e2_gepa.py`, `e2_common.py`; reports `E2_GEPA_*.md`).

**The earlier result is preserved unchanged** as a scoped negative experiment:
- GEPA 0.1.4;
- Qwen2.5-7B as both target and reflector;
- one seed, 5,004 metric calls;
- UTRB-v1 screening;
- registered outcome NO-GO.

## 1. Exact cause of the extra-output instruction

**Where it is.** E2 replaced the fourth paragraph of GEPA's default reflection meta-prompt with `E2_PARAGRAPH` (`e2_common.py`). That paragraph ends:

> "The assistant's answer must remain exactly one tool name or NO_CALL, with no explanation; **a fixed final sentence saying so is appended to the instruction automatically.**"

**What the 7B did with it.** The phrase was meant to tell the reflection model that P0's protocol sentence is appended to the instruction. The 7B read it as an instruction to put into the router's prompt: that the router's *answer* should end with a fixed sentence. Its proposals then told the router to answer "…, followed by the fixed final sentence: 'This is the selected tool.'", which is exactly GEPA-native's text (`prompts/e2/GEPAN.txt`).

**Why nothing caught it.** The E2 content checks only rejected requests for reasoning:
- they looked for "step by step", "explain your …" and "justify";
- they skipped any sentence containing a negation.

"followed by …" is not a reasoning request. The paraphrased variant ('…, followed by "This is the final answer." Do not include any explanations') also contains a negation, so it passed as well.

**Verified here.** The corrected validator flags **all 11** non-seed E2 candidates (`results/pt_runs/e2/gepa/result.json`) and passes P0 and correctly negated wording (`tests/test_acl6.py`).

## 2. Review of the E2 implementation

| Area | E2 (D-103) | Problem | ACL-6 correction |
|---|---|---|---|
| Meta-prompt | GEPA default with paragraph 4 replaced; mentions the automatically appended sentence | caused the extra-output instruction (§1) | new paragraph: "the assistant's whole answer is exactly one tool identifier … or NO_CALL, and nothing else. Do not mention the answer format … do not ask the assistant to add, append or write any other word, sentence, label, explanation or punctuation; write only guidance on how to decide". No mention of an appended sentence; the code still appends P0's protocol sentence (asserted in code) |
| Candidate validation | names, copied 5-grams, digits, quoted values, reasoning requests, band 40–600 tokens | no output-format check; negation anywhere in a sentence exempted it | format validator: extra-output patterns (append, followed by, add / include / write / output … sentence / explanation / label / confidence …, the E2 sentence), negation only in the 30 characters before the match; split after closing quotes; band 40–400 tokens |
| Output-format enforcement | protocol sentence appended; greedy output parsed | an instruction to append text still produced invalid outputs (+0.4 to +1.2 pp) | as before, plus the validator; the invalid-output rate is a selection constraint (≤ P0 + 1 pp on the selection partition) |
| Training-example leakage | 5-grams of S2/UTRB requests and registry descriptions; shown tool names | did not cover the optimization examples actually shown in this run | adds 5-grams of the ACL-6 opt / Pareto requests and of their candidate descriptions; shown-name ban kept |
| Candidate selection | GEPA's Pareto set (300 V2g items), then a deployability check on V2g-H | Pareto gains reversed on V2g-H | selection on a **separate fresh** partition (`sel`, 220 requests) with registered constraints (invalid rate, missed-call tolerance, length); GEPA-native reported separately |
| Optimization budget | 5,004 metric calls, minibatch 3 | binary scores on 3 items: **76 %** of usable proposals tied and were rejected | minibatch 6; graded score 0.9 · correct + 0.1 · P(correct call decision) breaks ties without changing the objective's ordering of correct answers; 3,000 metric calls and 40 min per run (small targets, so the per-call cost is lower) |
| Reflection model | Qwen2.5-7B-Instruct (non-thinking), the same model as the target, 4,096-token context | weak reflector; target and reflector identical | Qwen2.5-7B-Instruct as reflector for **1.5B / 2B targets** (a model about 4× larger than the target), 8,192-token context. It is still a non-thinking 7B and still weaker than the GEPA paper's Qwen3-8B or frontier reflectors. Limitation: on-the-fly FP8 weight quantization (needed to fit beside the 2B target) |
| Optimization seeds | 1 | no estimate of optimizer variance | 2 seeds per family (0, 1), run concurrently |
| Model specificity | optimized for the 7B; never for the 1.5B / 2B routers | the D-107 routers never had a model-specific optimized prompt | separate runs for Qwen2.5-1.5B and Granite 3.1 2B, each rendered with its own chat template |
| Data | O2m feedback, V2g Pareto, UTRB screening (inspected many times) | screening only | feedback and Pareto from the D-107 SFT training pool (a development resource); selection, calibration and a **new sealed holdout** from fresh requests |

## 3. Why E2 cannot show that strong prompt optimization is generally ineffective

1. **The defect was in every candidate.** Its measured cost was small: +0.4 to +1.2 pp invalid outputs. But it also shaped what the reflection model wrote, so the search was not over clean instructions.
2. **Weak reflection signal.** With binary scores on a 3-item minibatch, most proposals tied. GEPA's acceptance rule had little to work with (76 % ties).
3. **Same model for both roles.** A 7B rewrote its own prompt, so there was no stronger reflector.
4. **One seed.** There is no estimate of optimizer variance.
5. **One target.** Only the 7B router was optimized. The 1.5B / 2B routers, where the SFT comparisons live, never were.
6. **Screening data.** UTRB-v1 was inspected repeatedly in S1–S4, so E2 cannot be confirmatory.

**What E2 does show:** in one configuration, a reflective optimizer with a 7B reflector found only a call-propensity shift on its own Pareto set, and that shift did not survive validation. This stays in the paper as a scoped negative result.

## 4. Remaining limitations of the corrected design (recorded before any run)

- **The reflector is still a local, non-thinking 7B.** No paid API or cloud model is authorized. A frontier reflector stays untested.
- **The FP8 reflector is not identical to the shared fp16 service.** Weight-only FP8 is close to lossless for 7B models, but it is not byte-identical.
- **Two seeds bound only part of optimizer variance.** Two seeds per family cannot establish optimizer robustness.
- **One optimizer only.** No P4 (JTPRO-style joint instruction + description optimization) is run. JTPRO rewrites tool descriptions, which Tier 3 keeps frozen by rule, so it is out of scope by construction.
- **GEPA sees the SFT training distribution** (ACL-1 train inputs). This matches the data SFT had, but not SFT's 4,000-request volume or compute.
