# P2-001 — Literature and novelty review: learning from verified self-correction

**Search date:** 2026-12-31. **Question:** is "collect verified runtime self-corrections, train on them, raise first-attempt accuracy on unseen requests" distinct from prior work?

## 1. Verdict

**The broad claim does not survive.** Every main part is published, and one paper (CLEANER) already joins most of them.

| Part of the idea | Already done by |
|---|---|
| Replace the failed tool call with the agent's own corrected call and train on it as if it had been right at once | **CLEANER** (Jan 2026), for Python-interpreter calls, inside RL |
| Execution feedback, self-refinement, then train request -> final API call | **STE** (Mar 2024), on imagined requests |
| Preference pair: corrected call over failed call, tool-call tokens only | **CLEANER, Appendix C** (negative result); step-wise pairs in **TP-LLaMA** |
| Turn deployment experience into verified corrections, update weights, test on unseen tasks | **Sleep-Time Training** (Nov 2026); also Self-Direction, DEAL, OpenClaw-RL |
| Filter self-generated tool calls without a gold label for each request, then SFT | **PBT** (Aug 2026), including BFCL, API-Bank and xLAM |
| Measure the precision of automatically relabelled agent data under several verifier rules | **AgentHER** (Mar 2026), by human audit |

**What survives (narrow, a measurement claim):** we did not find a paper that measures, against gold, the precision and yield of *first-action* labels harvested from a small agent's own self-corrections, under a graded set of gold-free verification rules, kept separate from task success. This is "not found in this search", not "does not exist".

**Decision suggested: CONDITIONAL GO**, as a measurement study. NO-GO as a new training method.

## 2. How the search was done

Web search, then the arXiv HTML (or PDF) text was downloaded and read or keyword-searched. Main queries:

- learn from runtime failures tool calling, first-attempt accuracy; distill error recovery into first attempt; corrected first action preference pairs
- verified self-correction trajectories, small model, no gold labels; self-corrected call as SFT target without the error; CLEANER follow-up
- online continual learning of tool-using agents from execution feedback; deployment-time learning from production traces; learning from user corrections
- hindsight relabeling of tool calls; hindsight trajectory rewriting; feedback-conditioned self-distillation (SDPO, OpenClaw-RL)
- label noise / pseudo-label precision in tool-calling self-training; precision of corrections mined from traces; round-trip label-free checks
- silent tool failures; wrong tool that executes successfully; LLM-judge false success; imperfect verifiers and self-training collapse
- continual tool learning with replay; retry logs to fine-tune a router
- targeted searches for November and December 2026; named searches for Agent-R, ETO, STeCa, TP-LLaMA, NAT, PALADIN, ToolReflect

**Evidence levels used below**

- **Full (main)**: full text downloaded; abstract and method read, plus the results parts relevant here.
- **Full (targeted)**: full text downloaded; abstract and/or passages found by keyword were read, not the whole paper.
- **Abstract**: only the arXiv abstract record (sometimes its opening part) was read.

For "label precision measured", **"not seen"** means we did not find it in the text read. It is not proof of absence. Cells marked * are from general knowledge of the paper, not from text read today.

## 3. Related-work table

Categories: **[A]** learns to recover; **[B]** stores recovery in external memory; **[C]** automatically collects verified training examples; **[D]** updates weights to prevent future first-attempt failures.

| # | Work | Year, ID / venue | What it does | Cat. | Verifier | First-attempt accuracy measured? | Label precision vs gold? | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | CLEANER (Xu et al.) | 2026, 2601.15141 | On an execution error, the model retries; the trajectory is rewritten with the corrected call in place of the failed one; RL on it | C, D | execution (no error) for the swap; task reward for RL | Partly: fewer erroneous calls; pass@1 is task-level | not seen | Full (main) |
| 2 | STE, LLMs in the Imaginarium (Wang et al.) | 2024, 2403.04746 | Model imagines requests, calls the API, refines from execution feedback; the **last** API call becomes the training example; replay for new tools | C, D | execution + GPT-4 filter | Yes: correctness of API and arguments | not seen | Full (targeted) |
| 3 | Sleep-Time Training (Liu et al.) | 2026, 2611.39784 | Deployment traces -> corrected, replayed, verified demonstrations -> SFT, then RL on original/repaired pairs | C, D | environment assertions from the visible prompt + model review | No: composite task score; unseen task families tested | not seen | Full (main) |
| 4 | PBT / ParamBench (Yu et al.) | 2026, 2608.03071 | Self-training on unlabelled requests; a linear probe keeps calls likely to be correct | C, D | probe trained on a small gold set | Yes: exact match, single call | not seen (probe AUC only) | Full (main) |
| 5 | AgentHER (Ding) | 2026, 2603.21357 | Relabels failed trajectories with the goal they did achieve; outputs SFT / DPO data | C | one or two LLM judges | No | **Yes, human audit** | Full (targeted) |
| 6 | Self-Direction (Kansal et al.) | 2026, 2610.31846 | Agent reflects on a failure and distils the lesson into a small adapter; library reused on unseen tasks | B, D | self-evaluation, grader or user | Task-level, on unseen tasks | not seen | Full (targeted) |
| 7 | SCoRe distillation (Lyu et al.) | 2025, 2509.14257, ICML 2026 | Student acts; teacher fixes only the earliest error; corrected trajectories used for SFT, then RL | C, D | task success after the fix | No | not seen | Full (targeted) |
| 8 | TP-LLaMA (Chen et al.) | 2024, 2406.07115, NeurIPS 2024 | Step-wise preference pairs from search trees: action on the success path over the failed branch; DPO | C, D | success of the expert tree path | No: pass rate and win rate | not seen | Full (targeted) |
| 9 | OpenClaw-RL (Wang et al.) | 2026, 2603.10165 | Uses the next state (user reply, tool output, error) as reward and as a hint for online self-distillation | C, D | LLM process reward model, majority vote | No | not seen | Full (targeted) |
| 10 | SDPO (Hübotter et al.) | 2026, 2601.20802 | Policy conditioned on feedback teaches the policy without feedback; includes single tool-call task (ToolAlpaca) | D | environment feedback / task reward | Yes in effect: single-call accuracy | n/a (no stored labels) | Full (targeted) |
| 11 | HinT-SD (Yeo et al.) | 2026, 2605.17873, EMNLP Findings | Hindsight picks the failed actions and distils corrections into those tokens; BFCL v3, AppWorld | D | self-generated hindsight | No: task accuracy | not seen | Full (targeted) |
| 12 | DEAL / SRE (Tan et al.) | 2026, 2611.35765 | Deployment-time learning with one feedback per task; extra rollouts scored by self-reward | C, D | self-reward anchored on user feedback | No: task utility, unseen tasks | Partly: self-reward vs reference scores | Full (targeted) |
| 13 | MetaClaw (Xia et al.) | 2026, 2603.17187 | Skill library plus LoRA updates in idle time | B, D | process reward model | not seen | not seen | Abstract |
| 14 | CLaaS (Fallah et al.) | 2026, 2606.05559 | Online continual learning service with a replay buffer | D | not checked | not seen | not seen | Abstract |
| 15 | Echo | 2026, 2605.21984 | Harvests user refinements of agent output as training data, in production code completion | C, D | user + LLM check | Acceptance rate (close to first attempt) | not seen | Full (targeted) |
| 16 | Fine-tuning from user edits (Misra et al.) | 2026, 2601.19055 | Theory and methods for deployment logs of response + user edit, as preference, SFT or reward | C, D | user edit | Edit cost | not seen | Full (targeted) |
| 17 | Fission-GRPO (Zhang et al.) | 2026, 2601.15625, ACL 2026 | Turns failed rollouts into recovery training with simulated diagnostics | A | gold-based reward | **Yes**: splits one-shot success from recovery | n/a | Full (targeted) |
| 18 | PRFC (Yu et al.) | 2026, EMNLP Findings, pp. 37685-37706 | RL reward only when a later attempt beats earlier failures | A | gold annotations | Yes: success by attempt (SR@k), and single-step benchmarks to check that first-attempt quality is preserved | n/a | Full (targeted) |
| 19 | Structured Reflection / Tool-Reflection-Bench (Su et al.) | 2025, 2509.18847, ACL | Trains error -> reflection -> corrected call on injected failures | A | gold | Partly: overall BFCL v3 multi-turn | n/a (synthetic from gold) | Full (targeted) |
| 20 | PALADIN (Vuddanti et al.) | 2025, 2509.25238 | Injected failures with GPT-5 recovery annotations; retrieves recovery exemplars at inference | A, B | LLM teacher / simulator | No: recovery rate | not seen | Full (targeted) |
| 21 | Tool-MVR (Ma et al.) | 2025, 2506.04625, KDD 2025 | Multi-agent data verification plus error -> reflection -> correction training | A, C | execution + GPT-4 agents | No | Partly: trajectory quality scored by GPT-4, not gold | Full (targeted) |
| 22 | CRITICTOOL (Huang et al.) | 2025, 2506.13977 | Benchmark of self-critique on tool-call errors | A (evaluation) | reference answers* | n/a | n/a | Abstract + targeted |
| 23 | LoopTool (Zhang et al.) | 2025, 2511.09148 | Closed data-training loop; a judge fixes wrong reference labels using model output | C, D | LLM judge vs reference label | Yes: BFCL, ACEBench | not seen | Full (targeted) |
| 24 | ToolACE-R (Zeng et al.) | 2025, 2504.01400, AAAI 2026 | Iterative training with self-refinement data | A, D | gold | Yes: before and after refinement* | n/a | Full (targeted) |
| 25 | PROOF-Gen (Ta et al.) | 2026, 2608.23911 | Guides a teacher to pass failed tasks, strips the guidance, then SFT | C, D | benchmark verifier | Task-level Pass^1 | not seen | Full (targeted) |
| 26 | Agent-R (Yuan et al.) | 2025, 2501.11425 | Tree search; splices the first error onto the correct path to teach reflection | A, C | environment reward | No | not seen | Full (targeted) |
| 27 | STeCa (Wang et al.) | 2025, 2502.14276, ACL Findings | Finds suboptimal steps by step reward; builds calibrated trajectories | A, C | step reward from expert data and sampling | No | not seen | Full (targeted) |
| 28 | ETO (Song et al.) | 2024, 2403.02502, ACL 2024 | Failure trajectories paired with successful ones; DPO | C, D | environment reward | No | not seen | Full (targeted) |
| 29 | NAT (Wang et al.) | 2024, 2402.11651 | Fine-tunes on failed trajectories marked as negative | D | gold answers | No | n/a | Full (targeted) |
| 30 | APIGen (Liu et al.) | 2024, 2406.18518 | Synthetic function-calling data with staged checks | C | format, execution, semantic (LLM) check* | Yes: BFCL* | not checked | Abstract |
| 31 | Toolformer (Schick et al.) | 2023, 2302.04761 | Model inserts API calls and keeps the useful ones | C, D | self (loss reduction)* | n/a | not checked | Abstract |
| 32 | SCoRe, RL self-correction (Kumar et al.) | 2024, 2409.12917 | Trains intrinsic self-correction with RL | A | gold reward* | Yes: first and second attempt* | n/a | Abstract |
| 33 | LLMs cannot self-correct reasoning yet (Huang et al.); survey (Kamoi et al.) | 2023, 2310.01798, ICLR 2024; 2024, 2406.01297, TACL | Without external feedback, self-correction is unreliable | limits A | none / external | n/a | n/a | Full text downloaded, abstract only |
| 34 | V-STaR (Hosseini et al.); ReST-EM (Singh et al.); LMSI (Huang et al.) | 2402.06457; 2312.06585; 2210.11610 | Self-training with learned verifier; gold check; majority vote | C, D | self / gold / vote | Task accuracy | not checked | Abstract |
| 35 | Reflexion (Shinn et al.); ExpeL (Zhao et al.) | 2303.11366; 2308.10144 | Lessons from failures kept as text | B | environment / self* | No | n/a | Abstract |

Also seen and useful as context (abstract only):

- **Self-correction and self-training roots:** STaR 2203.14465, Self-Refine 2303.17651, CRITIC 2305.11738, RISE 2407.18219, RFT 2308.01825.
- **Tool learning:** Gorilla 2305.15334, ToolLLM 2307.16789, ToolACE 2409.00920, xLAM 2409.03215, StepTool 2410.07745.
- **Agent learning:** DMPO 2406.14868, Agent Q 2408.07199, Agent-Pro 2402.17574, AgentGym 2406.04151, SWE-Gym 2412.21139, Voyager 2305.16291, Agent Workflow Memory 2409.07429, continual tool usage 2404.09339, FRESH 2609.28003 (memory for small tool agents, frozen weights).

## 4. Closest papers in detail

### 4.1 CLEANER (2601.15141): the strongest threat

- **Same:** the model fails a tool call, sees the error, corrects itself, and the corrected call is checked by execution. The failed turn is then removed, giving what the authors call "a coherent, counterfactual history of immediate success". The goal is to learn correct patterns "rather than error-recovery loops". This is our mechanism and our stated aim.
- **Same, preference form:** Appendix C pairs the failed call with the corrected one, masks everything except the tool call, and applies online DPO. The authors report it "failed to improve the overall success rate on complex reasoning tasks and even triggered training collapse in the later stages". **Our DPO arm must cite this and expect it may fail.**
- **Different:** Python code for maths and coding, not choosing among candidate tools; 4B and 7B models; RL on training tasks with a task reward, not harvesting from deployment; the swap is triggered only by execution *errors*, so a call that runs but is wrong is never corrected.
- **Gap left open:** the paper accepts a correction when it executes. We saw no measurement of how often such a correction is actually right.

### 4.2 STE, LLMs in the Imaginarium (2403.04746)

- **Same:** execution feedback corrects the model's API calls; the example keeps the request and the *last* API call, so error history is dropped; evaluation is on tool and argument correctness. It also shows forgetting when tools arrive in batches and that replay largely fixes it.
- **Different:** requests are imagined by ChatGPT for known APIs, not taken from runtime traffic; the explorer (ChatGPT) is not the model that gets trained; GPT-4 filters the examples.
- **Gap left open:** we saw no precision figure for the filtered examples.

### 4.3 Sleep-Time Training (2611.39784)

- **Same:** deployment experience, corrected demonstrations, verification without the benchmark grader or hidden rubrics, weight updates, tests on later days and on unseen task families. It occupies the "deployment failures to weights" story.
- **Different:** an *auxiliary model* repairs the traces, so this is not self-correction. The metric is a composite task score, not first-call accuracy. Models are 4B to 30B.
- **Warning for us:** SFT on corrected demonstrations alone was much weaker than the full method: the full method scored 40.8 on average and beat SFT-only by 16.5 points.

### 4.4 PBT / ParamBench (2608.03071)

- **Same:** unlabelled requests, self-generated calls, a filter that does not see the request's gold answer, SFT, and single-call exact match on BFCL, API-Bank and xLAM. It states our core difficulty: "schema checks pass nearly all wrong calls".
- **Different:** no failure or self-correction is involved; the filter is a probe that needs a small gold-labelled set; the focus is parameters, not tool choice.
- **Consequence:** PBT-style filtering, keep-everything self-training and majority vote are **required baselines**. In their averages over models and datasets, exact match was 51.6 (seed SFT), 53.9 (keep everything), 48.9 (majority vote), 44.2 (log-probability) and 59.6 (PBT). So a poor filter can be worse than no extra data.

### 4.5 AgentHER (2603.21357)

- **Same:** it treats the accuracy of automatically produced agent training data as a result in itself, and compares verifier rules. Human annotators found 94.1% (WebArena) and 92.3% (ToolBench) of single-judge labels valid, rising to 97.1% and 96.0% with two different judge models. About a third of *rejected* pairs were also valid (38.7% and 35.8%), which is a yield cost.
- **Different:** it changes the *request* to fit the trajectory; it does not correct the action. Samples were audited by people, not compared with benchmark gold. Verifiers are LLM judges, not runtime evidence.
- **Consequence:** we cannot claim to be first to measure label precision of automatically collected agent data.

### 4.6 Self-Direction (2610.31846)

- **Same:** the agent's own mistakes go into weights, with reported transfer to unseen tasks. On GAIA, lessons from Level 1 raised accuracy on 86 unseen Level 2 tasks from 40.7% to 51.2%.
- **Different:** it trains adapters from reflections and routes between them; the trigger is self-evaluation, a grader or a user; no corrected-first-action dataset and no label-precision study was seen.

### 4.7 TP-LLaMA (2406.07115) and Fission-GRPO (2601.15625)

- **TP-LLaMA** already builds "right action over failed action at the same step" pairs for tool calls (69,393 pairs), but from existing expert trees, not the agent's own runtime corrections.
- **Fission-GRPO** already separates one-shot success from recovery. Recovery training raised recovery by 5.7% on average and one-shot success by only 1.75%. This supports our motivation (recovery training is not first-attempt training) but means the *metric split* is not new.

## 5. Evidence that the data may be unreliable

- **Running without error is weak evidence.** In PBT's audit of frontier models, only 2.1% of failed calls broke the schema. The rest were valid but wrong.
- **Agents miss quiet failures.** In 2610.10062, agents treated a failure as a problem in 91.3% of trials with an explicit error, but 58.8% with a plausible wrong value. They also reported problems in 26.8% of trials when nothing was wrong.
- **Claimed success is not success.** 2606.09863 studies agents that claim completion while the environment state says otherwise. Use state, not the agent's words.
- **Retries can break correct answers.** In 2610.30200, targeted retries turned some correct first answers wrong. Record correct -> wrong changes, not only wrong -> correct.
- **Small agents may not self-correct.** 2612.08648 (0.36B to 8B models) finds wrong exact repetition from 0% to 70% depending on the model. Yield at 1.5-2B could be very low.
- **Imperfect verifiers can damage training.** 2612.10167 finds that matched models under the same biased verifier can collapse in 0% or 100% of runs (arithmetic RL, not agents).

**Selection bias is the deepest problem.** Only failures that are visible *and* fixable by the same model enter the dataset. These are likely the easy format and argument errors, not the silent wrong-tool errors that dominate first-attempt loss. Precision can therefore look high while the data teaches little. This is our inference, not a cited result.

## 6. What can and cannot be claimed

**Do not claim:** first to train on self-corrections; first to turn recovery into first-attempt behaviour; first to learn from deployment failures; first gold-free filtering of tool calls; first to measure label precision of collected agent data; first to separate one-shot from recovery success.

**Narrowest defensible claim:**

> For a small (1.5-2B) tool-calling agent, we measure against held-out gold how often a self-corrected first action accepted by a gold-free runtime verifier is the correct first action, and how many such labels each verification rule yields, separately from task success. We then test whether label precision predicts first-attempt gain on unseen requests.

The last sentence is the most valuable part and needs Stage 2. Without it, the work is a data-quality audit.

**To keep the claim, the study needs:**

1. Precision *and* yield for each rule: no error; state check; independent judge; agreement of several rules.
2. Results split by error type, especially wrong tool that runs without error.
3. Gold used only for scoring, never in the agent, the verifier or threshold choice.
4. "Task succeeded" kept apart from "first action is the gold action"; several valid first actions may exist.
5. Baselines: keep-everything self-training, majority vote, probe filter (PBT), CLEANER-style swap with the no-error rule, and the same number of ordinary correct examples.
6. Correct -> wrong changes after retry reported.

**Strongest counter-argument:** "This is CLEANER moved from Python to function calling, with AgentHER's label audit added." The reply holds only if the study shows something neither could: for example, that the no-error rule CLEANER uses gives poor first-action labels for tool *routing*, and that a better verifier changes the training outcome.

**Time risk:** high. Sleep-Time Training, DEAL and Self-Direction all appeared between October and November 2026. Search again before submission.

**Second check (same day, separate reader).** CLEANER Sections 1 to 5 and STE Sections 2 to 4.4 were read again in full. Confirmed: CLEANER's only gate for replacing a failed call is that the correction runs without an error; no comparison of replaced calls with a reference was found; its tool is a Python interpreter. STE reports a filter *pass rate* (78.3%), not precision. **Not confirmed:** that CLEANER's Appendix C experiment used DPO; the second reader saw the negative result only in a summary that did not name the method.

## 7. Not verified, or only partly verified

- **JetBrains, Step Rejection Fine-Tuning (June 2026 blog):** seen only in a search result; the page refused access. It reportedly masks loss on wrong steps found by a critic. Relevant; find the paper.
- **ToolReflect (Polyakov et al., 2025):** seen only as a citation inside PALADIN and PRFC. Not opened.
- **Agent "Early Experience" (Zhang et al., 2025):** seen only as a citation in PRFC, which says it samples alternative actions from intermediate states to add training data. Not opened; potentially close.
- **CARE 2611.02839, CASTER 2601.19793, SynAct 2610.12651, ToolLoop 2609.09072, ECHO 2510.10304, ToolMaster 2601.12762, "Where Should LLM Agents Adapt" 2611.19700:** found in search, and some were downloaded, but not read closely enough to classify. CASTER is worth a look: it flips a model-router label after task failure, a close relative of outcome-based relabelling for routing.
- **Self-training collapse 2606.21090; noisy rewards 2510.00915:** only the opening text or a search summary was read.
- **Cells marked \*** in the table need checking before they are used in a manuscript.
- All "not seen" cells for CLEANER, STE, Sleep-Time Training and PBT should be confirmed by a complete read before any novelty sentence is written, because the surviving claim rests on them.
- Most 2026 items are preprints. Venues are given only where the arXiv record or the proceedings PDF states them.
