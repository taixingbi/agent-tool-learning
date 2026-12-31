# D-116 deep literature review

Date: 2026-12-31. Purpose: test, not defend, the novelty claim of Paper 1. Companion files: [matrix](D116_related_work_matrix.md), [novelty assessment](D116_novelty_assessment.md).

## 1. Result in brief

1. **The general mechanism is known.** When no-answer items get their context from another source than answerable items, models learn the source. Documented for fact verification (FEVER 2018; NEI-CAP, Findings of EMNLP 2026), question answering (SQuAD 2.0 2018; Abdumalikov et al. 2024) and, for cues among answer options, psychometrics (White and Zammarelli 1981), visual QA (Chao et al. 2018) and multi-hop QA (MuSiQue 2022).
2. **In tool routing the parts are known, the whole was not found.** Nobody we read shows that list *content* alone predicts the call label in training data, or reassigns the kinds of list across both labels with everything else fixed.
3. **The criterion result is what theory predicts** (Liu et al. 2023; Sun et al. 2023; Menon et al. 2021).
4. **The asymmetry exists in a published recipe.** ToolGrad (Findings of ACL 2026) fills call lists with the APIs most similar to the correct ones and gives no-call items unrelated tools. Its paper does not show that this harms calling, and its public sample leaks only moderately (AUROC 67.9), through its correct tools and not through mined distractors. Most recipes do not document how such lists are built.
5. **"Not found" is weak evidence.** Citation graphs could not be searched, and three of the closest papers are less than ten weeks old.

## 2. Method

**Reading depth.** *Full*: main text read. *Partial*: named sections or passages. *Abstract*: abstract only. *Metadata*: title only. Each record states its depth. *Inferred* marks our reading of a paper's construction, which its authors do not state.

**Sources.** arXiv API and PDFs; ACL Anthology, including a title sweep over about 10,700 titles from 2026 venues; OpenReview search; web search; Crossref. Three searches ran independently (closest papers; tool bias and training recipes; precedents outside tools) with AI assistance, and the main session checked the quotations that carry the argument (NEI-CAP, ToolGrad) against the paper texts, and the bibliographic data of White and Zammarelli (1981) at Crossref.

**Gaps.**
- Semantic Scholar refused all queries, so papers *citing* NEI-CAP, FEVER or Menon et al. were not followed.
- OpenReview full texts were not accessible; ICLR 2027 submissions are abstract only. For Menon et al. we read the authors' slides and the abstract.
- One SIGIR 2026 paper, *Teaching Small Models When Not to Call Functions* (10.1145/3805712.3809979), is **unread** and should be obtained by hand.
- Thin coverage: out-of-scope intent, relation extraction, knowledge graphs, visual grounding, industry reports, work not in English.

## 3. Changes to earlier project statements

The D-115 novelty review called NEI-type precedents absent and made some statements that full reading does not support. The D-115 file is unchanged; use this list instead.

1. **"TIO's full-data arm shows no live-call drop" is too strong.** It holds for Llama accuracy against ordinary refusals (66.3 to 66.7, itself below the SFT checkpoint's 68.1). In App. E, with the added instruction, the full-data arm with hard refusals does raise empty answers on live calls: Qwen-3B 10 to 33/20/30, Qwen-7B 12 to 28/30/23. Qwen-3B live accuracy also falls, 70.81 to 69.31, against ordinary refusals (Table E.1). Do not use this sentence as a defence.
2. **Small agents: "medium" should be high-medium.** It states the training-data association and tests a near-miss fix.
3. **Spurious Tool Use: "low-medium" should be medium.** Table 5 varies the association itself.
4. **Billah et al.: "only described" undersells it.** They count the training association, test the rule on development sets, and propose the list-fixed experiment. Their near-miss tools also sit only in CALL selection items.
5. **TwIntent: the control's 94.4% hides the relevant part.** On unable items with a twin it is 85.4 against 97.4. Look-alikes in training did matter there, with no loss of calls.
6. **When2Call: "6.2%" is 6.2 points** (57.9 to 51.7), for the 4B model only. The random-negative run has no numbers, so it cannot be cited as measured.
7. **Zhang et al.: the ranking gain is not universal.** Some layer/estimator pairs reverse.
8. **Confirmed:** Dong et al. mention GRPO only as an untested conjecture and have no hits for hard negatives, prompt optimisation or tool lists; Hammer's inverse relation; the 3-to-42 count; the Zhang AUROC values.
9. **The recommended novelty sentence survives**, but should also say that the list *content* is what predicts the label, to separate it from Billah et al.

## 4. The closest tool-calling papers

Records list problem, data, method, controls, metrics, findings, limitations, overlap, what stays distinct, and the degree of conflict.

### 4.1 Tools Inside-Out: Improving Post-Training of Large Language Models for Function Calling
Kaisheng Liang (HK PolyU). arXiv 2612.35696v1, 2026-12-21. Preprint, 18 pp. **Full.**

- **Problem.** Models post-trained for function calling call a look-alike tool when none fits.
- **Data.** ToolACE, 2,500 train and 1,000 test, five balanced categories, 20% refusals. "Refusal examples pair a request with another example's tool set, excluding sets containing a reference tool or a general-purpose tool that could fulfill the request" (App. A.1). Stage 2 adds 500 refusals of four tools: three unrelated tools plus either a look-alike ("hard") or a length-matched unrelated tool ("ordinary"). The target is always an empty list.
- **Label/list confound in their data.**
  - Base set: refusal lists are other examples' real lists, so list *content* is roughly exchangeable across labels and the list-only leak should be weak (INFERENCE). List *length* may leak, since Simple and Parallel examples have one tool (INFERENCE).
  - Stage 2: four-tool patchwork lists occur only with an empty target (INFERENCE from the recipe). This is a list-type/label confound in the opposite direction to the study's. The author does not test for it.
- **Method.** LoRA r=16 SFT for 2 epochs, then continued SFT for 2 epochs on replayed examples plus 500 hard refusals. DPO and GRPO are separate comparison arms. Llama-3.2-3B, Qwen2.5-3B, Qwen2.5-7B; three continuation seeds from one shared SFT checkpoint.
- **Controls.** The matched hard/ordinary swap; full-data and replay arms; full-parameter fine-tuning; an added-instruction prompt.
- **Metrics.** BFCL overall, live calls, refusal; failure-to-abstain; counts of empty lists.
- **Findings.**
  - Failure to abstain rises from 1.0% (four unrelated tools) to 25.5% (one similar, three unrelated) (Fig. 3c).
  - SFT to final method, live calls: 68.1 to 64.4, 70.9 to 70.9, 77.8 to 73.1. Refusal: 54.1 to 73.7, 63.4 to 74.9, 72.7 to 81.9 (Tables 2-4).
  - Matched swap, Llama (Table 8). Full-data arm: live 66.3 to 66.7, refusal 50.6 to 60.4. Replay arm: live 66.4 to 64.4, refusal 58.8 to 73.7.
  - "TIO returns an empty call list on an average of about 42 of the 1,351 live questions that require a call, compared with one for the SFT checkpoint and about three for RFR combined with ordinary refusals" (Sec. 6.4).
  - Table E.2, added instruction, empty lists on live calls. Qwen-3B: SFT 10, full data plus hard refusals 33/20/30, final method 45/46/45. Qwen-7B: SFT 12, 28/30/23, 42/36/40. Under the official prompt the Qwen LoRA checkpoints give at most two.
- **Limitations stated.** Single-turn only.
- **Overlap.** A controlled change of list type in negatives, with missed calls as an outcome.
- **Distinct.** One label only; adds near-misses to refusals and never unrelated lists to calls; no list-only audit; no test on unrelated lists; no sensitivity/criterion analysis; no cause offered for the over-refusal.
- **Conflict: high-medium.** Closest controlled manipulation of negative-list type with the same outcome variable.

### 4.2 Spurious Tool Use: When RL Agents Learn the Wrong Reason to Act
Yang, Zhang, Wen, Lu, Wu, Zhang, McAuley, Lu, Howe. arXiv 2609.16268v1, 2026-09-14. Preprint, 14 pp. **Full.**

- **Problem.** RL agents can learn to call a tool because of a cue, not because of need.
- **Data.** 500 NQ and 500 DeepMath questions, with a text cue injected into one subset. Two fixed tools (search, python). No candidate lists and no NO_CALL label. The confound is planted on purpose.
- **Method.** GRPO, Qwen2.5-7B-Instruct, 30 steps, one seed.
- **Controls.** Same question with and without the cue; swapped cue (at most 3.5 points, Table 3); correlation strength varied (Table 5).
- **Metrics.** Change in spurious tool-call rate.
- **Findings.** Up to +39.2 points on GSM8K (Table 1). Correlation 100/90/80/70/60/50% gives +21.7/+12.1/+11.7/0.0/+1.4/+2.1 (Table 5). "strong correlations (80–100%) induce substantial spurious tool use, while weaker correlations largely eliminate it". A necessity reward removes the effect. Code cues have no effect (Table 2).
- **Limitations stated.** Synthetic cues, one seed, small scale.
- **Overlap.** Varies a cue-label association in training and measures tool behaviour. This is a genuine association intervention.
- **Distinct.** Artificial prompt cue; RL; wrong tool, not a missed call; no candidate lists; no naturally occurring data artefact.
- **Conflict: medium.** Takes away any general "first causal test of a shortcut in tool training".

### 4.3 When2Call: When (not) to Call Tools
Ross, Mahabaleshwarkar, Suhara. arXiv 2504.18851v1, 2025-04-26. NAACL 2025 long, pp. 3391-3409. **Full.**

- **Problem.** Evaluating and training the choice between calling, asking, and declining.
- **Data.** Built from BFCL v2 Live (test) and APIGen (train). One source question yields up to three items with the **same tools**: the original, one missing a parameter, one related but unanswerable. "We ask for a related question in order to generate close and thus more difficult mismatches".
- **Confound.** Inside this set, list content should carry almost no label information, because the request changes and the list does not (INFERENCE). Exception: items with zero tools (258 test, 617 train), where a call is never right. It is the mirror design of the study's. The full SFT blend adds other public tool data in which offered tools are nearly always called.
- **Method.** SFT and reward-aware preference optimisation, 4B and 8B models.
- **Controls.** Baseline, SFT, RPO; random-negative blend (text only).
- **Metrics.** Macro F1, BFCL AST, irrelevance.
- **Findings.**
  - Sec. 5: "simply adding negative examples of tool-calling to the instruction-tuning blend of our 4B model by randomly pairing tool specifications with unrelated instruction-following questions in the SFT blend increases performance on When2Call but decreases performance on BFCL AST, as the model becomes too conservative and does not call tools often enough." No numbers are given for this run.
  - Table 3, 4B baseline/SFT/RPO: F1 29.7/48.1/51.0; AST 57.9/51.7/54.0; irrelevance 41.1/67.5/77.4. 8B AST: 62.2/57.5/62.5.
- **Limitations stated.** Synthetic data quality, English only, direct answers always count as wrong.
- **Overlap.** Earliest report here of the harm (too few calls after unrelated-tool negatives), and unrelated-tool negatives are half of the study's confound.
- **Distinct.** One sentence, no numbers, no cause tested. The effect is put down to conservatism, not to what the lists look like.
- **Conflict: medium.** Prior report of the harm.

### 4.4 Sensitivity or Criterion? Measuring and Moving When Language Models Act
Dong, Hu, Yin, Chen, Liu, Chen. arXiv 2610.15415v1, 2026-10-11. Preprint, 42 pp. **Full.**

- **Problem.** When-to-act accuracy mixes two failures: not recognising a warranted action, and reluctance to act.
- **Data.** FlipAct: 1,880 Yes/No questions about one physical tool in one state, with answers computed by rule. No candidate lists. Leak control is explicit: "Every situation has as many Yes as No questions, so the description of the world does not predict the answer", and a text-only probe has AUC 0.498 on held-out situations (App. A.5). No list confound is possible.
- **Method.** Logistic fit of Yes-rate on the evidence score. Then activation steering, distillation from a steered copy, and supervised training on the computed labels (LoRA, three seeds, four models).
- **Controls.** Random direction of equal norm; margin-matched random directions; Yes-bias teacher; reversed wordings; labels shuffled within matched strata.
- **Metrics.** Slope a and crossing point tau; d' and c externally; criterion-free AUC.
- **Findings.**
  - 44 open models; 18 of 21 with a well-determined criterion are conservative.
  - Distillation moves tau by -4.44, -1.02, -1.86 and -3.29 with no significant change in a (Table 29). External AUC changes are equivalent to zero within 0.02 (Table 4).
  - Supervised training on labels raises a by 0.48 to 1.19 and moves tau too (Table 29): "labels move both coordinates, whereas distillation moves the criterion alone".
  - GRPO appears once, as a conjecture: "Testing it is left to future work" (App. D.5).
- **Limitations stated.** One template and domain; equivalence undecided on two models; much of the shift is a preference for "Yes"; FlipAct's criterion does not reliably predict a benchmark's c.
- **Overlap.** The method: separating sensitivity from criterion for call decisions, and training changes that move only the criterion.
- **Distinct.** No tool lists, no hard negatives, no data-construction cause.
- **Risk to the study.** Two points. Supervised labels move *both* coordinates here, so "SFT data changes only the criterion" needs care, especially as the study's own API-Bank result shows a discrimination change. And equal-variance d' can move along an unequal-variance ROC with no AUC change (App. D.4), so the study should rest the claim on AUROC, not on d' alone.
- **Conflict: medium.** Owns the framing; not the cause.

### 4.5 Tool Calling and Abstention in Bangla, English, and Banglish: Prompting and Parameter-Efficient Fine-Tuning
Billah, Sarker, Masud, Bhuiyan, Islam. arXiv 2612.47968v1, 2026-12-30. Preprint, 28 pp. **Full.**

- **Problem.** Tool calling and abstention in three registers.
- **Data.** RWB-500: 250 scenarios in seven types. Selection items (CALL) have 4-8 tools "including same-site tools and up to 2 similarly named tools from other sites". Irrelevant items (NO_CALL) have no such near-misses: "It does not test near-miss tools".
- **Confound, SHOWN (length).** "Tool-list length predicts the decision." Calling if K=1 or K>=7 gives 92.8% pooled (218/235) without the request. For training: "Could the adapters have learned the cue? Partly: in v4's training pool 74% of the A and C rows offer one tool, but so do 24% of the E and 28% of the F rows." On the v4 development set the rule falls to 67.5.
- **Confound, INFERENCE (similarity).** Similarly named tools are placed around the target only in CALL items. That is the study's confound, in a benchmark. The authors do not name it.
- **Method.** QLoRA on Qwen3.8-27B, successive data versions, one run each.
- **Controls.** The length audit; no controlled data intervention, since several things change between versions.
- **Metrics.** Type-mean accuracy, BFCL live and irrelevance.
- **Findings.** v4 declines 17 live calls against 8 for the base: "v4 shows how learned caution can turn into missed calls". v5 scores 84.4 on BFCL against 77.6 (p=0.009), while irrelevance falls from 85.0 (v4) to 77.5. They suspect too few hard negatives next to added distractors raised calling: "this is a hypothesis for the next generation, not a result".
- **Limitations stated.** The benchmark "cannot exclude a contribution of the cue, and a future version must hold the list fixed and change only the request". That experiment is proposed, not run.
- **Overlap.** A request-blind list predictor of the call decision, carried back to training data.
- **Distinct.** Length, not content; strong in the test set, weak in training; no intervention.
- **Conflict: medium-high for the audit, low for the intervention.** First list-only audit here, and one day old.

### 4.6 Training Negatives Still Matter After Calibrating Answerability Readouts
Zhang, Liu, Zhu, Jiang. arXiv 2610.26461v1, 2026-10-19. Preprint, 20 pp. **Full.**

- **Problem.** Does the choice of training negatives matter once thresholds are calibrated?
- **Data.** SQuAD 2.0 and RepLiQA. Unanswerable items keep their passage (native) or lose it (empty). In the empty condition, passage presence perfectly marks the label (INFERENCE from the design; the authors say "Deletion changes content, length, and text presence together").
- **Method.** Linear readouts on frozen Qwen2.5-7B and Gemma-2-9B. "We hold questions, labels, positive examples, and model weights fixed to isolate the effect of retaining negative passages".
- **Controls.** Question-only (AUROC .982 on RepLiQA, .558 on SQuAD), word count, common calibration.
- **Metrics.** AUROC, Brier, F1.
- **Findings.** Empty to native AUROC: SQuAD .923 to .947 and .904 to .934; RepLiQA .984 to .996 and .978 to .992 (Table 2). "Threshold adjustment alone cannot remove this ranking difference". Empty-trained readouts reach .998-1.000 against empty negatives but .534-.924 against native ones (App. A.5), which is what a context-only shortcut looks like. Some layer/estimator pairs reverse.
- **Limitations stated.** Two models, two English datasets; the comparison "does not isolate their separate effects" (content, length, text presence); linear readouts at one position; lexical shortcuts in RepLiQA.
- **Overlap.** Closest match in experimental logic: fix questions, labels and positives, change the negatives' context, separate threshold from ranking.
- **Distinct.** QA; probes, not fine-tuning; no naturally arising leak. Outcome is mostly discrimination, opposite to the study's internal result.
- **Conflict: medium.** Design precedent; contradicts any general "negatives move only the criterion".

### 4.7 Small agents should know what their tools do
Kovalenko, Redchych (CTU Prague). arXiv 2610.35981v1, 2026-10-26. Preprint, 25 pp. **Full.**

- **Problem.** Small agents choose tools by topic, not by what the tool does.
- **Data.** Simulated tasks plus 15k public trajectories (Nemotron-Agentic, Hermes, ToolACE). "Every one of the 14,999 public trajectories in the clean mix contains a call."
- **Confound, SHOWN for request + list.** "A request that matches a tool's topic but not its function is therefore always answered by a call in training, and the base model's calibration on such prompts, presumably learnt from data of this kind, is overwritten" (Sec. 6.2). A list-only leak is not tested.
- **Method.** LoRA r=16 SFT, Qwen3-4B and three other models, one seed.
- **Controls.** Clean mix; near-miss arm that "changes exactly one thing relative to" it; needed-tool-removed arm; raw mix.
- **Metrics.** BFCL irrelevance and call accuracy.
- **Findings.** Near-miss declines (1,500 rows whose tools are replaced by topic-similar ones): irrelevance 75.0 to 89.6 (+14.6 [10.0, 19.2]); live calls 76.5 to 77.9. Needed-tool-removed declines: 75.0 to 75.0, and live irrelevance 74.4 to 66.4. "Positives transfer along their cue rather than their label". Calls answered without a call: live-simple 4 to 7, live-multiple 25 to 12 (Table 7).
- **Limitations stated.** One seed for the SFT models; at most 4B parameters; detailed analysis on one backbone; small simulated domain.
- **Overlap.** Names the mechanism (what negatives contain sets which cue is learned) and tests a near-miss fix.
- **Distinct.** Mirror-image harm (false calls on near-misses, not missed calls on unrelated lists). The arm changes requests, no-call share and lists together. No list-only predictor.
- **Conflict: high-medium.** The mechanism is already in print for tool-training data.

### 4.8 Benchmarking Tool-Grounded Intent Classification of Multimodal Agents with Everyday Requests and Twin Tools
Wi, Byun, Kim. arXiv 2612.39366v1, 2026-12-23. Preprint, 25 pp. "TwIntent-Bench" is the benchmark's name, not the title. **Full.**

- **Problem.** Do agents pick the right action when a look-alike ("twin") tool is present?
- **Data.** 742 test intents: 377 call (correct tool plus twin), 172 unable (128 keep the twin, 44 have no related tool), 148 direct, 45 follow-up; about 66 tools per list. Near-misses appear under both labels by design. The *pair* could still mark CALL, since only call lists hold both twins (INFERENCE).
- **Method.** 17 models evaluated. Post-training of Qwen3.8-27B: SFT, control SFT with twin servers replaced by unrelated ones, and GRPO.
- **Controls.** Test-time twin swap with positions fixed (Table 3); training-time server replacement; BM25 baseline.
- **Metrics.** First-decision accuracy, TPR and FPR by type.
- **Findings.** SFT 97.7 and control 94.4 intent accuracy, from 72.9 (Table 11). The control is weaker mainly where it should be: unable items with a twin 85.4 against 97.4 (App. C); false calls on unable items 8.3 against 1.4 (Table 7). Call rate on call items is about equal, 96.8 and 97.3. BFCL irrelevance 86.1 and 85.9; multi-turn 57.8 and 46.6.
- **Limitations stated.** Simulated tools, English, generated and judged by models.
- **Overlap.** A training-side change of list type with TPR reported.
- **Distinct.** Changes lists for every label alike, so the association is not varied. No missed-call effect, no list-only audit.
- **Conflict: low-medium.** Symmetric near-miss lists already exist.

### 4.9 Hammer: Robust Function-Calling for On-Device Language Models via Function Masking
Lin, Wen, Peng, et al. arXiv 2410.04587, v1 2024-10-06 (v2 read, 2024-10-10). ICLR 2025 under a slightly different title (venue taken from other papers' citations). 17 pp. **Full.**

- **Problem.** Models over-rely on function names; call training harms irrelevance detection.
- **Data.** xLAM-60k plus 7,500 examples "in which the correct functions are deliberately excluded from the candidate list, and the labels are replaced with empty lists".
- **Confound.** Negative lists are call lists minus gold, so near-misses remain under NO_CALL and content is partly balanced (INFERENCE). But negative lists are shorter by the number of removed tools, and one-tool lists would become empty unless filtered; the paper does not say (INFERENCE: length leak). No check is reported.
- **Method.** SFT with names replaced by random strings, defaults randomised.
- **Controls.** Masking ratio; base models; share of irrelevance data at 10,000 total examples, Qwen2-1.5B (Fig. 6).
- **Metrics.** BFCL AST, irrelevance; F1 elsewhere.
- **Findings.** "an inverse relationship between the model's performance in irrelevance detection and its function-calling capabilities". Read off Fig. 6: irrelevance about 0.62 (5%) to 0.78 (50%); AST about 0.585 (0%) to 0.52 (50%). Best overall near 10%.
- **Limitations stated.** The ratio may not carry over; there is no limitations section.
- **Overlap.** The call/decline trade-off as a function of negatives.
- **Distinct.** Varies *how many* negatives, not what their lists look like. AST accuracy, not missed calls.
- **Conflict: medium-low.** Prior trade-off result. Its gold-removal recipe also shows that the study's leak is a property of one recipe, not of hard-negative training in general.

### 4.10 Answerability in Retrieval-Augmented Open-Domain Question Answering
Abdumalikov, Minervini, Kementchedjhieva. arXiv 2403.01461v1, 2024-03-03. Preprint, 6 pp. **Full.**

- **Problem.** Do QA models abstain when the retrieved text is related but useless?
- **Data.** NQ. Answerable = gold passage; unanswerable = random passage. Relevance is therefore tied to the label.
- **Confound, SHOWN by behaviour.** "we raise the concern that this approach likely results in a simple heuristic being learned by models trained in this way, wherein abstaining from an answer amounts to recognizing that the text excerpt bears no relevance to the question, for example, based on the lack of semantic overlap."
- **Method.** T5-Large and T5-XL fine-tuning; then SQuAD 2.0 unanswerables added.
- **Controls.** Random, question-related and answer-related excerpts.
- **Metrics.** Abstention rate.
- **Findings.** T5-XL abstention on random/question-related/answer-related: 98.0/1.1/68.1, and with SQuAD 2.0 98.3/99.9/100.0 (Table 2). T5-Large: 98.3/0.8/78.2, then 98.5/99.9/100.0 (Table 4).
- **Limitations stated.** None found beyond scope.
- **Overlap.** Same structure: random context for the abstain label, related context for the answer label, shortcut learned, fixed by related negatives.
- **Distinct.** QA. The cue needs the question. Harm is a false answer. The fix adds data, so it is not matched. No effect on answerable questions is reported.
- **Conflict: medium-high on mechanism in QA, low for tools.** Must be credited as the mechanism's ancestor.

## 5. Tool-selection bias, and other tool papers

### 5.1 The Answer Is Always First
- **Title:** The Answer Is Always First, and That Is Where Small Models Are Weakest: Position Bias in LLM Tool Selection on MetaTool Task2
- **Author / date / venue:** Janghoon Lee (Redrob); arXiv 2612.17348; API date 2026-08-25 although the id prefix is 2612 (we could not explain the mismatch; cite the id). Preprint, no venue found.
- **Depth:** FULL.
- **Problem:** does MetaTool Task2's fixed gold position inflate scores, and do models exploit it?
- **Dataset:** MetaTool Task2; 200 English items; ten candidates.
- **Training:** none. Evaluation only.
- **Controls:** gold moved through all 10 positions with distractor order fixed; 2 shuffle seeds; 4 models (Qwen3-0.6B/1.7B/4B, granite-4.0-h-1b) x 2 decoding conditions; paired bootstrap; query-blind baseline policies.
- **Metrics:** tool-selection and abstention accuracy.
- **Findings:** gold is first in 995/995 rows (Table 1). A query-blind "name the first tool" policy scores 100 on tool-needed items as shipped, 10.0 when shuffled, 0 on abstention (Table 2). Models do not use it: with gold last they name slot 1 at most 7.5% of the time. Accuracy is *lowest* with gold first in 7 of 8 cells, up to 23.3 points [17.9, 28.6] for Qwen3-0.6B (Table 3). Abstention moves at most 8.5 points under shuffling (Table 4).
- **Quote:** "A positional heuristic can therefore inflate a tool-selection score without limit and cannot touch an abstention score at all."
- **Limits:** one benchmark, small models, English; the "None" option was not moved.
- **Overlap:** a query-blind policy as an audit of a tool-list artefact.
- **Distinct:** benchmark position, not list content; which tool, not whether to call; no fine-tuning; the artefact is available but *not* exploited.
- **Conflict: LOW** (LOW-MEDIUM only for "query-blind audit" as a method).

### 5.2 BiasBusters
- **Title:** BiasBusters: Uncovering and Mitigating Tool Selection Bias in Large Language Models
- **Authors / date / venue:** Thierry Blankenstein, Jialin Yu, Zixuan Li, Vassilis Plachouras, Sunando Sengupta, Philip Torr, Yarin Gal, Alasdair Paren, Adel Bibi; arXiv 2510.00307; 2025-09-30; ICLR 2026 poster.
- **Depth:** FULL main text; appendix not read in full.
- **Problem:** do models favour some of several functionally equivalent tools?
- **Dataset:** 10 clusters x 5 equivalent APIs x 100 queries.
- **Training:** a probe only: continued pre-training of Qwen3-8B on about 3.5M tokens saturated with one API's metadata.
- **Controls:** cyclic rotation of list order; metadata perturbations; 7 models.
- **Metrics:** total-variation bias over API choice and over position.
- **Findings:** model bias 0.25-0.38 (Table 1). Query-metadata similarity is the strongest predictor, with R^2 below 0.4; description edits shift choices most. Biased pre-training raises the target API's share from 0.006 to 0.122-0.128. Mitigation (filter to capable tools, then sample uniformly): micro-precision 0.9964, recall 0.8856.
- **Limits:** no no-call option; API choice among correct tools only.
- **Overlap:** training exposure can bias tool behaviour; order and metadata effects.
- **Distinct:** which equivalent tool, not whether to call; no label association with the list.
- **Conflict: LOW.** It says "We are not aware of prior work on bias in the tool-use paradigm", so avoid similar priority wording.

**A List a Model May Read Is Not a Lookup: In-Context Tool Registries Fix Over-Refusal but Not Fabrication.** Ganggang Liu, Fei Ding. 2612.15508, API date 2026-08-22, preprint. **FULL to s.7.4.**
- Problem: does fine-tuning a domain agent erode refusal of non-existent tools? Data: 41-tool registry; 109 hard fake-entity probes, 14 hand-made, 43 obvious fakes, 66 real-entity controls. Training: Qwen3-4B, four SFT rounds with contrastive refusals, then DPO (194 pairs). Controls: second independent 14B pair, judge validated against humans (kappa 0.73), specificity check.
- Findings: refusal 43% base vs 4-14% fine-tuned (Table 1, p at most 2.2e-6); 46% vs 0/109 at 14B (Table 4). "Recursive surface-pattern trap": each contrastive fix moves the model to a new cue (phrasing, then morphology, then name texture; s.6). A partial list of 12 names makes models deny 71-76% of real tools; the full list cuts that to 0-5% (s.7.4).
- Limits: small probe sets; its few-shot protocol did not reproduce the trap on two other models (s.6.4.2).
- Overlap: shortcut learning in tool-abstention SFT, with contrastive data that breaks one cue. Distinct: the cue is in the request or name; the harm is fabrication; no candidate-list composition; no fixed-everything intervention. **Conflict MEDIUM-LOW. Must cite.**

**Repair, Not Improvement: Decomposing Constrained Decoding in Tool-Call Abstention.** Janghoon Lee. 2608.13959, 2026-08-14. **FULL main text.** Preregistered, evaluation only; 200 pairs, Qwen3-0.6B/1.7B/4B, English and Korean, three decoding conditions, 36,000 requests. Constrained vs free decoding changes abstention by -29.5 to +1.5 points, negative in four of six cells. It separates "a decision threshold moving toward naming a tool" from repair of unreadable output. Overlap: threshold vs judgement language; unmatched distractors noted. Distinct: decoder intervention, no training. **LOW-MEDIUM. Must cite.**

**Do LLMs Know Tool Irrelevance? Demystifying Structural Alignment Bias in Tool Invocations.** Yilong Liu, Xixun Lin, Pengfei Cao, Ge Zhang, Fang Fang, Yanan Cao. 2604.11322, 2026-04-13, ACL 2026 long 1473. **FULL.** SABEval, 5,050 single-tool instances; structural counterfactuals cut false calls by 58% (Qwen3-8B) and 83% (Watt-Tool), relative; attention rebalancing as mitigation. Useful gap: "we do not distinguish whether it originates from general pre-training or is specifically introduced during tool-use fine-tuning." Distinct: request-dependent cue, single tool, opposite error. **LOW-MEDIUM.**

**To Call or Not to Call: Diagnosing Intrinsic Over-Calling Bias in LLM Agents.** Wei Shi, Ziheng Peng, Sihang Li, Xiting Wang, Xiang Wang, Mengnan Du, Na Zou. 2605.18882, 2026-05-16, **NeurIPS 2026 poster**. **FULL main text.** Sparse-autoencoder margin model Pr(call) = sigmoid(beta m + beta0), with a positive offset in all six models. Transfer to 100 ACEBench items: no-call accuracy 58.5 to 71.5, call 97.5 to 96.0 (Table 2). Prior art for an additive offset separate from evidence. Distinct: over-calling, no data-side cause, no list. **LOW-MEDIUM.**

**Selection Is Retrieval, Abstention Is Not: On-Device Tool Routing over 70 Korean-English Actions.** Janghoon Lee. 2609.18672, 2026-09-16. **FULL.** Platt scaling moves ECE 0.101 to 0.041 with AUC unchanged (0.697 to 0.696): calibration vs discrimination in tool routing. Query length alone gives AUC 0.741 and is flagged as a construction artefact, i.e. a label leak in the *request*. No LLM fine-tuning; random distractors. **LOW.**

**Enhancing Function-Calling Capabilities in LLMs: Strategies for Prompt Formats, Data Integration, and Multilingual Translation.** Yi-Chang Chen, Po-Chun Hsu, Chan-Jan Hsu, Da-shan Shiu. 2412.01130, 2024-12-02. **FULL.** Breeze-7B LoRA; 1k gold-removed no-call items; numbers in section 3. The same query with and without its gold is a counterfactual training pair in effect, though not described as removing a confound. **LOW-MEDIUM.**

**ToolGrad: Efficient Tool-use Dataset Generation with Textual "Gradients".** Zhongyi Zhou, Kohei Uehara, Haoyu Zhang, Jingtao Zhou, Lin Gu, Ruofei Du, Zheng Xu, Tatsuya Harada. 2508.04086, 2025-08-06, Findings of ACL 2026 (950). Main text mostly read. See 2, 2.1, 2.2. No conflict; best evidence that the construction occurs.

**Magnet: Multi-turn Tool-use Data Synthesis and Distillation via Graph Translation.** Fan Yin et al. 2503.07826, 2025-03-10. PARTIAL. Irrelevance share swept 6.7-26.3%, optimum 15-17%, "performance trade-off between multi-turn success and irrelevance detection" (4.4, Fig. 3). Label ratio, not association. **LOW.**

**Linguistic and Argument Diversity in Synthetic Data for Function-Calling Agents.** Dan Greenstein, Zohar Karnin, Chen Amiraz, Oren Somekh. 2601.17829, 2026-01-25. PARTIAL. Irrelevance 92.9 vs 95.4 ToolACE, 97.5 APIGen, 1.3 without fine-tuning (Table 4); remaining errors occur where "The offered tool overlaps the query in its name or parameters" (B.5). **LOW.**

Abstract or snippet only, all **LOW**:

| Paper | Id, date, venue | Point |
|---|---|---|
| Tool Preferences in Agentic LLMs are Unreliable (Faghih et al.) | 2505.18135, 2025-05-23, EMNLP 2025 | Description edits give over 10x usage |
| ToolTweak: An Attack on Tool Selection in LLM-based Agents (Sneh et al.) | 2510.02554, 2025-10-02 | Selection 20% to 81% |
| Which Metadata Matters for LLM Tool Selection in MCP? Evidence from Controlled Factor-Level Interventions (Li, Qiao, Gao) | 2610.14334, 2026-10-09 | Single-factor edits; parameter schema largest |
| When Tools Get in the Way: The Effect of Unnecessary Tool Availability on LLM Answering (Paturi et al.) | 2609.14157, 2026-09-12, NeurIPS 2026 workshop | Answer rate 98.2% to 63.5% with a related unneeded tool |
| LLM Agents Already Know When to Call Tools -- Even Without Reasoning (Sun et al.) | 2605.09252, 2026-05-10, NeurIPS 2026 poster | Need for a tool decodable at AUROC 0.89-0.96 but not acted on |
| How Do Agentic LLMs Decide to Call Tools? A Tool-Call Vector Shaped by Suppression (Gong et al.) | OpenReview vBXDOH5EqA, NeurIPS 2026 poster | Minimal verb pairs; one causal direction; the scaffold sets a calling prior |
| Tool Selection Bias Amplifies in Multi-turn User-Agent Interactions (Yang, Kim, Jung) | OpenReview a48agpdinD, ICML 2026 workshop | Earlier tool choices bias later ones |
| When Tool Retrieval Fails: Calibrating Tool Existence in Noisy Open Registries (Zhuang et al.) | OpenReview kPFYJ6XxE9, DAI 2026 | **Candidate-set evidence** ("substitute evidence") lifts tool-existence AUROC 0.64 to 0.82 under leakage-controlled splits. List content as *legitimate* evidence; worth a sentence |
| ToolNeed: Selective Verification with Matched No-Tool Behavior | OpenReview UFROCKqhUR, ICLR 2027 submission | "Matched" means matched answering without tools, not matched lists |
| To Call or Not to Call: Mastering Tool Admission in Language Agents | OpenReview DxBO6imjuO, ICLR 2027 submission | Harmful requests; near-duplicate title of 2605.18882, do not confuse |
| Diagnosing Refusal Failures Under Tool Schemas | OpenReview 6OAEXc8Amg, ICLR 2027 submission | Safety: harm recognised but not acted on |
| CAFTBench | OpenReview OSjVF63CMn, ICLR 2027 submission | Continual tool SFT; no-tool abstention and "over-reliance" measured |
| Factual Fine-Tuning Separates Abstention Frequency from Score Selectivity | OpenReview KcAC7CBxd2, ICLR 2027, **withdrawn** | Same frequency vs selectivity distinction, in question answering |
| Silent Failures in Tool-Using LLM Agents (Malkani) | 2612.26750, 2026-12-16 | Gold evidence removed, distractors kept: 33.9% still answer |
| Don't Start What You Can't Finish: A Counterfactual Audit of Support-State Triage in LLM Agents (Unlu) | 2604.16752, 2026-04-17 (search snippet only) | Minimal counterfactual edits, 41.7% overcommitment |
| Teaching Small Models When Not to Call Functions (Vo, Tran, Semwal) | SIGIR 2026, 10.1145/3805712.3809979 (METADATA) | **Unread; should be checked by hand** |

Do not cite: Looking Is Not Picking (2606.16364), withdrawn by its author.

## 6. How public recipes build candidate lists

"Mined around gold" = are call-item distractors selected for similarity to the gold tool?

| Recipe (depth) | Call-item distractors | Mined around gold? | No-call-item lists | List type confounded with label? |
|---|---|---|---|---|
| **ToolGrad** 2508.04086, Findings ACL 2026 (main text mostly read; App. B.2) | "given a ground truth set {W}n of n positive APIs, we sample the top-(p−n) APIs most similar to these positives as our negative samples" (4.4; p=10) | **Yes** | "we also add 20% more negative samples where we replace all the positive tools in the selection pool with unrelated tools, and the corresponding output is '[]'" (B.2) | **Yes. Documented**, and confirmed in the release (section 6.1): the whole list is replaced. The authors do not discuss it. |
| **DiaFORGE** 2507.03336, Findings ACL 2026 (PARTIAL) | "We retrieve the k = 5 semantic nearest neighbors of τ⋆" | **Yes** | None. "Future work will incorporate hard negatives and explicit 'no-tool' dialogues" | Near-miss lists occur only with calls: *documented*. Becomes a confound if mixed with random-list no-call data: *inferred*. |
| **Hammer / xlam-irrelevance-7.5k** 2410.04587, ICLR 2025 (PARTIAL + data) | Inherited from xLAM-60k | Unknown | "the correct functions are deliberately excluded from the candidate list, and the labels are replaced with empty lists" | Type: no, *inferred* (same leftovers). **Length: yes**, from the release (section 6.1): 19.3% of no-call items have an empty tool list. |
| **MediaTek** 2412.01130 (FULL) | APIGen + glaive lists | Unknown | "we can create non-function-call data by removing func_A as input. With only func_B and func_C as the remaining functions, function calling should not be triggered" | Type: no, *inferred*. List is one tool shorter: *inferred*. |
| **Greenstein et al.** 2601.17829 (PARTIAL: s.3, A.7, B.5) | "prefer challenging distractors over obviously irrelevant negatives"; query-similarity retrieval; "ensure the target API is included" | Around the **query**, not the gold | "For negative examples where no API should be called, we retrieve candidates without ensuring any specific target is included", same plausibility filter | Largely no, *inferred*: same retriever and filter for both labels. Best counter-example. |
| **When2Call** 2504.18851, NAACL 2025 (PARTIAL) | Tools fixed; the question changes | No | Same tools, unanswerable question, "in the same semantic domain as the tool" | No, *inferred*. |
| **Toucan** 2510.01179, EMNLP 2026 (PARTIAL) | Whole MCP server tool sets | No | "systematically generate queries unsolvable with the current toolset ... by shuffling MCP server metadata across instances"; "retain only instances with zero tool calls" | No by type, *inferred*: real server sets under both labels. |
| **ToolACE** 2409.00920, ICLR 2025 (PARTIAL) | "One or more API candidates are sampled from our curated API pool" | Not stated | "non-tool-use dialogs"; appendix example with irrelevant functions | **Unknown** |
| **APIGen / xLAM-60k** 2406.18518 (PARTIAL; data gated) | "the number of examples and APIs sampled for each dataset iteration is randomly chosen from a predefined range" | Not stated | No no-call category described | Not applicable alone; unknown when mixed |
| **xLAM** 2409.03215 (PARTIAL) | "we randomly shuffle the tool list" (order only) | Not stated | Not described | Unknown |
| **ToolBench / ToolLLM** 2307.16789, ICLR 2024 (PARTIAL) | "randomly select 2-5 tools from the same category / collection and sample at most 3 APIs from each tool" | Related by category; all sampled APIs are intended to be usable | None built ("Finish by Giving Up" exists) | Not applicable alone |
| **Relign** 2412.04141 (PARTIAL) | From ToolBench; "training data we selected involves only a single tool" | No | "3,000 are modified by replacing tool choices"; benchmark: "irrelevant or mismatched tools" | Possible, *inferred*; not documented |
| **TinyAgent** 2409.00608, EMNLP 2024 demo (PARTIAL) | Gold plus "other irrelevant functions as negative samples" | No | Not described | Unknown |
| **GenesisFunc** ACL 2026 long 1319 (PARTIAL) | Distractors "sampled from other clusters according to their relevance scores, categorized as high ..., medium ..., and low" | Partly: mixed similarity bands | Direct-answer turns generated within dialogues; list rule for them not found | Unknown |
| **ToolLoop** EMNLP 2026 1262 (PARTIAL) | K-means clusters of "semantically related functions"; sampled "belonging to the same usage scenario" | Related to each other, chosen before the call | None found by keyword search of the full text | Unknown |
| **ASTRA** 2601.21558 (PARTIAL) | "uniformly sample up to K tools from each of P high, P med, P low" | Yes, mixed bands | None found | Not applicable |
| **COVERT** 2604.09813 (PARTIAL) | "multiple structurally valid and semantically similar but non-helpful tools" | Similar, reference tool not specified | Queries "irrelevant to any available tool"; their lists not specified in what we read | Possible; unknown |
| **Magnet** 2503.07826 (PARTIAL) | Not detailed | Unknown | "Irrelevance" items, construction not detailed | Unknown |
| **Granite-20B-FC** 2407.00121 (PARTIAL) | Not described | Unknown | Output "<no_function_call>" allowed | Unknown |
| **STAR** 2602.03022 (PARTIAL) | ToolACE + xLAM-60k | Inherited | xLAM-irrelevance (6.7k) | Inherits Hammer's length leak, *inferred* |
| **Nemotron-Tool-N1** 2505.00024 (PARTIAL) | xLAM-60k + ToolACE subset | Inherited | No own construction found | Unknown |
| **Nemotron-Cascade** 2512.13607 (PARTIAL) | Average 4.4 tools | Not stated | "includes cases where the model cannot find a suitable tool in the provided tool list" | Unknown |
| **ToolRet** 2503.01763, ACL 2025 (retriever training; PARTIAL) | "pair each retrieval task with 10 negative tools retrieved by the NV-embed-v1" | Around the query | None | Not applicable |
| APIGen-MT 2504.03601, BalanceSFT 2505.20192, BUTTON 2410.12952, ToolMind 2511.15718, LoopTool 2511.09148, ToolFlow 2410.18447 (keyword search only) | No rule found (ToolFlow samples related tools from a graph) | Unknown | None found | Unknown; absence of a keyword hit is weak evidence |

Counts over the rows with a determination: list-type confound documented in 1 (ToolGrad); near-miss lists only with calls in 1 (DiaFORGE); list-length leak in 1 released set (Hammer); apparently avoided in 5 (Hammer by type, MediaTek, Greenstein, When2Call, Toucan; all *inferred*).

### 6.1 Our own checks on two public releases (not claims of the papers)
- **ToolGrad-500, train split** (HF zhongyi-zhou/toolgrad-500): 500 call and 100 no-call rows. Every list has 10 tools, so size carries nothing. All 100 no-call rows reuse a call row's query with **zero tool overlap**. List-only AUROC for CALL (request not used): mean pairwise TF-IDF similarity 0.734; mean nearest-neighbour similarity 0.710; same-category rate 0.677; same-provider rate 0.592. Combined logistic model, 5-fold grouped by query: **0.713**, row bootstrap 95% [0.664, 0.762].
  - Caveats: lexical features only, so this is a floor on what a stronger scorer might find; the interval is not clustered by query; call lists hold about 3.4 mutually related gold tools, so part of the signal is the golds, not mined distractors.
  - The leak is present but much weaker, *with this scorer*, than an AUROC near 98.
- **Hammer xlam-7.5k-irrelevance** (7,500 rows): tool counts 0:1446, 1:1828, 2:1951, 3:1352, 4:372, 5:229, 6:196, 7:126. An empty list (19.3%) determines NO_CALL. We could not compute the AUROC against xLAM call items because that set is gated.

### 6.2 Does a leaking recipe show the harm?
**ToolGrad does not establish it.** In its Table 6 (BFCL) the "Rel." and "Irrel." columns look swapped between row blocks: relevance scores should be multiples of 1/16, and those appear under "Irrel." for the Gemma base rows but under "Rel." for ToolGrad rows (*inferred*). On that reading, base to ToolGrad:

| Size | Relevance (should call) | Irrelevance (should not call) |
|---|---|---|
| 12B | 93.75 to 93.75 | 70.29 to 59.27 |
| 4B | 100 to 93.75 | 53.94 to 59.27 |
| 1B | 37.5 to 81.25 | 33.18 to 26.89 |

No consistent rise in missed calls. The relevance set is about 16 items, and there is no control arm. Do not cite ToolGrad as evidence of harm, only of construction.

### 6.3 Audit of the ToolGrad release with the project's own classifier (added by the main session)

`results/D116_toolgrad.json`; prediction written first (A12 in the [plan](D116_analysis_plan.md)). List-only AUROC with embedding features: **67.9 [62.6, 73.2]**, in line with the lexical check above. After removing the correct tools from call lists, and as many random tools from no-call lists: **49.2 [42.8, 55.7]**. So the signal comes from several related correct tools per item, not from mined distractors. We had predicted above 75 and above 65. **Both predictions failed.** ToolGrad shows that the asymmetric recipe exists; it does not show that such a recipe leaks strongly in practice.

## 7. Evidence that list content predicts or drives the call label

**Direct evidence in training data (list content predicts CALL): only ToolGrad's stated construction, plus our check in 2.1.** No paper measures it. Adjacent evidence:

| Source | What it shows | Depth | Relation |
|---|---|---|---|
| Repair, Not Improvement (2608.13959) | In MetaTool Task2, paired call and no-call items share query and gold field, but "mean overlap is zero across all 995 pairs, so the pair controls the query but not the distractor set"; "Distractor sets are not matched" | FULL main text; App. O | Same query, different list by label, in an **evaluation** set. Does not test whether the list predicts the label. |
| SABEval (2604.11322) | False calls at most 0.16% with random query-tool pairs, up to 41.86% when structurally aligned | FULL | Cue needs the request; false calls, not missed calls |
| When2Call (2504.18851) | "simply adding negative examples ... by randomly pairing tool specifications with unrelated instruction-following questions ... decreases performance on BFCL AST, as the model becomes too conservative and does not call tools often enough" | PARTIAL | **Closest published hint of the harm**: random-pair no-call data makes models under-call. No mechanism, no matched control. |
| MediaTek (2412.01130) | Adding gold-removed no-call data: relevance detection 37.50 to 57.50 and 47.50 to 65.42; AST 85.25 to 84.81 and 84.63 to 83.44 (Table 2) | FULL | Matched-type no-call lists give a small AST cost. Uncontrolled comparison with other recipes. |
| Toucan (2510.01179) | Single-turn data alone: BFCL irrelevance 68.46 to 46.88; adding irrelevance data: 77.85, with relevance flat at 72.22 (ablation table) | PARTIAL | Label composition moves abstention; not a list effect |
| ASTRA (2601.21558) | Only the tool-set composition varies in RL: no irrelevant tools worst, random better, similarity-banded best (Fig. 6) | PARTIAL | Controlled distractor ablation, call-only |
| When Tools Look Alike (OpenReview cNvIG6qp9f, WiML at NeurIPS 2026; Vidhi Kulkarni) | Query, gold and list size (5) fixed; distractors vary from unrelated to overlapping; accuracy falls as similarity rises; 50 tasks | ABSTRACT | Same manipulation **at evaluation**: cite for the design. No training, no no-call label |
| LoRA pull request (GitHub, weiziwu0218-ux/qwen3-function-calling-lora #9) | A swapped-unrelated-tools variant was replaced by one keeping the row's own tools minus the called ones | Practitioner note | Anecdotal; not citable as research |

## 8. Precedents outside tool calling

### 8.1 NEI-CAP (highest conflict)
- **Title:** Evidence Absence Is Not Evidence Insufficiency: Diagnosing NEI Construction Artifacts in Fact Verification. **Authors:** Jingxi Qiu, Zeyu Han, Cheng Huang. **Venue/date:** Findings of EMNLP 2026, 24-29 Oct 2026, pp. 16862-16885. **Depth:** main text full; appendices A, C, I.5, J.1, M, N.
- **Problem:** the NEI label is realised by constructed evidence, and the construction teaches shortcuts.
- **Data:** SciFact, with FEVER and HoVer as controls. NEI families: placeholder, random irrelevant, position-biased, BM25 near-miss, cited non-rationale, same-document, fixed-claim, missing-hop. "only the NEI evidence condition changes; the label space and claim distribution stay the same" (section 1). Test variants all 76/40/61 SUPPORT/REFUTE/NEI.
- **Training:** DeBERTa-v3-base (RoBERTa, SciBERT), five seeds; Qwen2.5-7B-Instruct LoRA, five seeds, n = 831 in every regime with the same SUPPORT/REFUTE multiset and claim groups (Appendix N.2).
- **Controls:** group-disjoint splits; human adjudication of hard NEI; label-order stability gate; claim-only and shuffled-evidence checks; evidence-only TF-IDF on a FEVER subset.
- **Metrics:** NEI-F1, hard-NEI recall, false SUPPORT/REFUTE, mean class probability.
- **Findings:** placeholder-trained encoders NEI-F1 1.000 matched, 0.000 on BM25 and cited (Table 5). Random-irrelevant training: 0.216 recall on human-adjudicated hard NEI (Table 3). Qwen placeholder-only SFT: hard NEI-F1 0.793 to 0.054, human-hard recall 0.963 to 0.011; balanced-construction SFT 0.817 and 0.856 (Table 6). Mixed training "narrows but does not close the gap" (abstract). Evidence-only TF-IDF trained on BM25 NEI scores 0.826 on placeholder NEI and 0.313 on BM25 NEI (Table 33).
- **Limitations (theirs):** one decoder, one adaptation method, n = 54 human-hard split, paired passages not feature-matched.
- **Overlap:** the same causal story (no-answer items need constructed evidence; construction leaks label; fine-tuning internalises it; mixing partly repairs it), an LLM SFT intervention, and the same base model family.
- **Distinct in the study:** NEI-CAP changes *which* evidence the NEI items get, so the evidence itself changes between arms; the study changes only the set-type/label *association*. NEI-CAP's failure direction is over-commitment on hard NEI; the study's is abstention when candidates are heterogeneous. The cue is claim-evidence relatedness or format, not relations among K candidates. There is no signal-detection split; it only argues from predicted label rates that recovery comes "by discriminating the three classes better, not by predicting NEI more often" (section 5.6), which is a criterion-vs-discrimination argument in words, with the *opposite* conclusion for its repair.
- **Conflict: high.** A reviewer can fairly call the study "NEI-CAP for tool lists" unless the differences are stated.

### 8.2 FEVER
- **Title:** FEVER: a Large-scale Dataset for Fact Extraction and VERification. Thorne, Vlachos, Christodoulopoulos, Mittal. arXiv March 2018 (from the arXiv number); NAACL 2018. **Depth:** partial (NEI simulation, sections 5.5-5.7).
- **Data:** NEI claims have no annotated evidence, so training instances are simulated by NEARESTP (sentence from the nearest retrieved page) or RANDOMS (random Wikipedia sentence).
- **Findings:** oracle accuracy is higher with random sampling (DA 88.00 vs 80.82, Table 3) but pipeline accuracy lower (50.37 vs 52.09; with evidence 23.53 vs 32.57, Table 4), because RANDOMS "harms recall for the NOT ENOUGH INFO class."
- **Overlap:** explicit statement that no-answer items lack anything to anchor on and that the simulated evidence distribution drives learning. A 2018 training-construction comparison.
- **Distinct:** no input-blind classifier, no matched association swap, single evidence sentence rather than a candidate set, no criterion analysis.
- **Conflict:** high for the idea, low for the design.

### 8.3 Answerability in retrieval-augmented ODQA
- **Title:** Answerability in Retrieval-Augmented Open-Domain Question Answering. Abdumalikov, Minervini, Kementchedjhieva. arXiv 3 Mar 2024 (venue not verified). **Depth:** full.
- **Data/training:** T5-Large and T5-XL on NQ with factual plus "answerability" items (random excerpt, target "unanswerable", from Neeman et al.); second arm adds SQuAD 2.0 unanswerables. ChatGPT-written hard excerpts for testing.
- **Findings:** T5-XL abstains on 98.0% of random but 1.1% of question-related excerpts; with SQuAD 2.0 added, 99.9% (Table 2).
- **Limitations:** the repair adds different data (not matched); answerable over-abstention is not reported in what was read; synthetic test excerpts.
- **Overlap:** negatives built differently from positives produce a heuristic rather than answerability; repaired by hard unanswerables.
- **Distinct:** the shortcut is input-context relatedness, which needs the question. The study's cue needs only the candidate set.
- **Conflict:** high (mechanism), medium (design).

### 8.4 SQuAD 2.0
- **Title:** Know What You Don't Know: Unanswerable Questions for SQuAD. Rajpurkar, Jia, Liang. arXiv 11 Jun 2018; ACL 2018. **Depth:** full (not appendices).
- **Findings:** states two desiderata, relevance and existence of plausible answers, each justified by the shortcut it blocks (section 2). The highest score on SQuAD 2.0 is 15.4 F1 lower than the highest score with either TF-IDF or rule-based automatic negatives (Table 4). Abstention uses a tuned threshold.
- **Overlap:** the design remedy (the same paragraph is used for answerable and unanswerable questions, so context cannot reveal the label) is the original form of a matched candidate set.
- **Distinct:** benchmark design; no causal training manipulation.
- **Conflict:** medium-high. It makes "the no-answer items must have matched candidates" old advice.

### 8.5 Visual QA decoys
- **Title:** Being Negative but Constructively: Lessons Learnt from Creating Better Visual Question Answering Datasets. Chao, Hu, Sha. arXiv 24 Apr 2017; NAACL 2018. **Depth:** full.
- **Data:** decoys rebuilt for Visual7W, VQA, Visual Genome: QoU-decoys (targets of similar questions) and IoU-decoys (targets of other questions on the same image).
- **Findings (Table 3, Visual7W):** answers-only model 52.9% vs 25.0% chance with original decoys; 17.7% vs 14.3% chance with IoU+QoU. Also a one-sided warning: with IoU decoys alone, Q+A accuracy *rises* to 84.1%, so fixing one cue opens another.
- **Overlap:** candidates-only baseline; negatives' construction as cause; rebuild-and-retrain intervention; principle of "Neutrality".
- **Distinct:** the shortcut picks the target, not abstention; there is no no-answer class; decoys change between arms.
- **Conflict:** medium-high.

### 8.6 MuSiQue
- **Title:** MuSiQue: Multihop Questions via Single-hop Question Composition. Trivedi, Balasubramanian, Khot, Sabharwal. arXiv 2 Aug 2021; TACL 10, 2022. **Depth:** partial (S1-S8, sections 7-8).
- **Findings:** a context-only model (no question) identifies supporting paragraphs with F1 67.6 (HotpotQA-20K) and 92.0 (2WikiMultihop-20K) but 0.0 on MuSiQue-Ans (Table 4). With distractors from full Wikipedia it would be 66.4; from the gold-paragraph pool 0.0 (Table 7, 20 paragraphs, support F1). MuSiQue-Full pairs each answerable with an unanswerable question, "the context is built as described in S6", so distractor policy is the same for both.
- **Overlap:** closest multi-candidate, input-blind precedent: the candidate set reveals gold because distractors come from a different distribution; the fix is to draw distractors from the pool of golds. Also builds unanswerable items with the same context recipe.
- **Distinct:** input-blind result concerns *which* paragraph is gold, not answerability; no intervention on a fixed-label association.
- **Conflict:** medium-high.

### 8.7 DUD-E decoy bias
- **Title:** Hidden bias in the DUD-E dataset leads to misleading performance of deep learning in structure-based virtual screening. Chen, Cruz, Ramsey, Dickson, Duca, Hornak, Koes, Kurtzman. PLOS ONE 14(8):e0220113, Aug 2019 (preprint Mar 2019, from search result). **Depth:** full text (end of discussion truncated).
- **Data:** decoys chosen relative to each active: matched physical properties, dissimilar topology (keep the 25% most dissimilar).
- **Findings:** ligand-only and receptor-ligand CNNs both average AUC 0.98 over 102 targets. Replacing decoys with actives of other targets (AD set) lowers cross-target ligand-only AUC from 0.618 to 0.500 and same-target from 0.983 to 0.927 (Table 3).
- **Overlap:** an input-blind classifier at about the same AUC as the study's, caused by negative selection; decoy-swap control that isolates the source ("Actives as Decoys" is the same idea as using golds as distractors).
- **Distinct:** per-item rather than set-level; no abstention.
- **Conflict:** medium; a strong analogy from outside NLP.

### 8.8 SURE-RAG
- **Title:** SURE-RAG: Sufficiency and Uncertainty-Aware Evidence Verification for Selective Retrieval-Augmented Generation. Qiu, Han, Huang. arXiv 5 May 2026. **Depth:** partial (intro, datasets, shortcut baselines, limitations).
- **Findings:** on a constructed SciFact sufficiency set, evidence-only, length-only and overlap-only baselines reach 1.2945, 1.2117 and 1.4052 times the main model's Macro-F1 (section VI.A). The authors demote the dataset to a "cautionary control". On HotpotQA-RAG v3 the maximum artefact ratio is still 0.6816.
- **Overlap:** partial-input audit (evidence only) of *sufficiency* labels made by construction.
- **Distinct:** reported as an audit; no causal training study.
- **Conflict:** medium.

### 8.9 RAG refusal tuning
- **Title:** Do Retrieval Augmented Language Models Know When They Don't Know? Zhou, Huang, Liu, Dai, Wang, Zhang, Shi, Deng. arXiv 1 Sep 2025. **Depth:** full main text.
- **Training:** R-tuning vs in-context fine-tuning with negative-only (n), positive-only (p), mixed-context (pn), and combined (w) sets, on Qwen-2.5-7B and LLaMA-3.1-8B.
- **Findings:** Qwen over-refusal with ten negative chunks: vanilla 0.355, R-tuning 0.678, ICFT(n) 0.270, ICFT(p) and (pn) 0.000 (Table 2). ICFT(p)/(pn) contain no refusal targets, so they barely refuse. Untuned models already over-refuse on all-negative contexts.
- **Overlap:** candidate-set composition drives refusal and fine-tuning composition modulates it. Adversarial point for the study: base models may already carry some of this tendency.
- **Distinct:** arms differ in labels and contexts together; no candidates-only probe; no matched association; calibration, not SDT.
- **Conflict:** medium.
- *Related, partial:* **Trust-Align** (arXiv 2409.11242, ICLR 2025; author list not verified here) constructs unanswerables by selecting "documents similar to those entailing gold claims but still irrelevant to q", i.e. it already mines refusal negatives around the gold. we found no input-blind audit in the passages searched. Low-medium.

### 8.10 Asai & Choi
- **Title:** Challenges in Information-Seeking QA: Unanswerable Questions and Paragraph Retrieval. ACL 2021 (arXiv 2010.11915). **Depth:** partial.
- **Findings:** "Question only models yield over 70% accuracy in NQ and TyDi QA, showing there are clues in the question alone" (section 4.2); 63% on SQuAD 2.0, where the QA model with context reaches almost 95%.
- **Overlap/distinct:** a partial-input answerability audit, but on the other half of the input. **Conflict:** medium.

### 8.11 Menon et al.
- **Title:** Overparameterisation and worst-case generalisation: friend or foe? Menon, Rawat, Kumar. ICLR 2021. **Depth:** the authors' ICLR slide deck in full, plus the abstract. **The paper PDF was not read**: OpenReview returned a verification page. Verify the equivalent sentence in the paper before quoting.
- **Findings:** on CelebA and Waterbirds, "Logit distributions show a consistent shift amongst subgroups" (slide 11); adjusted rule "where t_a(x) is a group-dependent threshold" (slide 12); "ERM produces reasonable representations and logits!" (slide 13).
- **Overlap:** this is the prior statement asked for: spurious-attribute damage behaves like a threshold that depends on the attribute.
- **Distinct:** image classifiers; group rarity rather than candidate-set type; no matched causal arm; no LLM abstention.
- **Conflict: high** for any claim that the criterion/discrimination finding is conceptually new.
- *Caveat in the literature:* Kirichenko et al. (ICLR 2023, partial) call re-using training data as Menon et al. did "suboptimal" and prefer held-out last-layer retraining; both agree the features are adequate.

### 8.12 Logit correction; TTLSA
- **Avoiding spurious correlations via logit correction.** Liu, Zhang, Sekhar, Wu, Singhal, Fernandez-Granda. arXiv 2 Dec 2022; ICLR 2023. **Depth:** sections 1-4.1. Proposition 1 and Eq. 6: when the attribute is determined by x, the group-balanced-optimal prediction is arg max f_y(x) - ln P(y, a_x), i.e. "the ERM solution f minus the logarithm of the group prior".
- **Beyond Invariance: Test-Time Label-Shift Adaptation for Addressing "Spurious" Correlations.** Sun, Murphy, Ebrahimi, D'Amour. arXiv 28 Nov 2022; NeurIPS 2023. **Depth:** sections 1-3 opening. Assumes "the generative model for features p(x|y, z) is invariant across domains" and only p(y, z) changes, so adaptation is reweighting by p_t(y,z)/p_s(y,z).
- **Application (our derivation, not theirs):** with binary y (answer/abstain) and observable set type a, changing only P(y|a) gives logit(x,a) = log p(x|1,a)/p(x|0,a) + log P(1|a)/P(0|a). The second term is constant within a, so the ideal learner's within-set AUROC is unchanged and the criterion moves by the log-odds of the association. The matched intervention is a textbook instance of this.
- **What remains empirical:** whether fine-tuned LLMs behave this way; whether the shift equals, over- or under-shoots the log-odds; whether discrimination also changes; whether it survives when set type is not perfectly readable.
- **Conflict: high** for the interpretation, none for the empirical result.

### 8.13 Borkan et al.
- **Nuanced Metrics for Measuring Unintended Bias with Real Data for Text Classification.** Borkan, Dixon, Sorensen, Thain, Vasserman. arXiv 11 Mar 2019 (WWW 2019 companion: venue not verified). **Depth:** partial. Separates subgroup AUC ("model understanding and separability within the subgroup itself") from cross-group AUCs that detect score shift: "This score shift is one way that unintended bias can manifest in a model." Within- versus cross-group AUROC reporting is therefore standard. **Conflict:** medium (metric only).

### 8.14 Signal detection for LLM act/abstain decisions
- **Sensitivity or Criterion? Measuring and Moving When Language Models Act.** Dong, Hu, Yin, Chen, Liu, Chen. arXiv 11 Oct 2026. **Depth:** abstract, introduction, start of related work. 44 open models; steering and self-distillation move the criterion "without a significant change in sensitivity"; training on computed labels raises sensitivity and moves the criterion too. The split and the fact that weights-level training can move criterion alone are taken. It does not concern dataset artefacts or candidate sets. **Conflict: medium-high** for the diagnostic.
- **System Prompts Affect Response Bias More Than Discriminability in LLM Safety.** Gupta, Tanwisuth. arXiv 8 Nov 2026. **Depth:** abstract/intro. 13 models; same headline form ("X shifts criterion, not discriminability"). **Medium.**
- **AgentAbstain: Do LLM Agents Know When Not to Act?** Liu et al. arXiv 11 Jul 2026. **Snippet** for the SDT part. **Do Language Models Know When They'll Refuse?** arXiv 2604.00228: snippet for SDT part.

### 8.15 Artefact theory and balancing
- **Competency Problems.** Gardner et al., EMNLP 2021. **Depth:** partial (sections 1-2). Any p(y|x_i) that is non-uniform is an artefact; "any amount of bias will result in increasing probability of statistically-significant spurious feature correlations as dataset size increases". "Set homogeneity" is one such feature.
- **On the Limitations of Dataset Balancing.** Schwartz, Stanovsky, Findings of NAACL 2022. **Depth:** full except closing pages. "balancing too little will leave some spurious correlations in the dataset" (3.2). If the study's repair is partial, this predicts it. It is an argument with a toy example, not an LLM experiment. Chao et al. (IoU-only decoys) and NEI-CAP (Table 4) are better *empirical* citations for incomplete repair.

### 8.16 Other options-only and provenance results
- **SugarCrepe** (Hsieh et al., arXiv 26 Jun 2023; partial): "blind models with no access to the image outperform state-of-the-art vision-language models" because of how hard negatives were generated; *adding generated hard negatives in training* was overestimated on hackable benchmarks. Medium-low.
- **Answer Matching Outperforms Multiple Choice for Language Model Evaluation** (Chandak et al., arXiv 3 Jul 2025; partial): options-only fine-tuned classifier 41% on MMLU-Pro at 10% chance after LLM-generated distractors were added; discusses "odd one out". Note: a search summary claimed it says NOTA variants worsen choices-only shortcuts; the text we read says only that NOTA variants reduce to verification. Do not cite it for the former. Medium-low.
- **Artifacts or Abduction** (Balepur et al. 2024) and **Is Your LLM Knowledgeable or a Choices-Only Cheater?** (Balepur & Rudinger 2024): abstracts/snippets. The first warns that choices-only success may be inference of the question, not a shortcut. This does not apply neatly to abstention, but the study should say why.
- **Understanding Dataset Design Choices for Multi-hop Reasoning** (Chen & Durrett, NAACL 2019; abstract): multiple-choice versions "can be easily gamed".
- **TruthfulQA "odd one out"** (Turner & Kurzeja 2025, web post; snippet, reported also by Chandak et al.): 73% by always picking the odd answer. This is a genuine *relation-among-candidates* cue arising from how distractors were written, though it selects an answer.
- **Not Until the Evidence Says So** (Nautil; Bi et al., arXiv 2 Oct 2026; partial): "a rule that reads only the source reaches 83.0 balanced accuracy" on close/not-close, and it reports within-source accuracy where that rule scores 50. Same diagnostic logic for an abstention-like label. Medium.
- **DiRe** (Trivedi et al., EMNLP 2020; partial): insufficient contexts from removing support; "we use context length normalization" because sizes could lead to "unintended artifacts models can exploit" (A.3). A precedent for fixing set size.
- **Learn to Not Link** (Zhu et al., Findings of ACL 2023; partial): NIL by annotation plus masking the gold entity from the candidate set. Masking keeps the mined-around-gold structure, so it is a natural matched control; the paper does not discuss it as such in what was read. Low.

### 8.17 Convergence principles (added by the main session)
- **Title:** Convergence Principles: Information in the Answer Sets of Some Multiple-Choice Intelligence Tests. White, Zammarelli. *Applied Psychological Measurement* 5(1), 21-27, 1981. **Depth:** abstract (Crossref).
- **Finding:** the correct answer and the distractors "together form a set of elements that, considered apart from the question, contain information as to which member of the set is the correct answer".
- **Overlap:** the oldest statement we found of a cue among the options, readable without the question. **Distinct:** it picks the answer; there is no option to decline and no training. **Conflict:** medium for "input-blind option cue" as an idea.

### 8.18 When Hard Negatives Hurt (added by the main session)
- **Title:** When Hard Negatives Hurt: Bridging the Generative-Discriminative Gap in Hard Negative Synthesis for Retrieval. Zhang et al. arXiv 2606.01304, 2026. **Depth:** abstract and introduction.
- **Finding:** LLM-generated negatives carry "distributional artifacts" that let a retriever tell negatives by origin, a "source-dependent shortcut".
- **Overlap:** hard negatives that create a shortcut. **Distinct:** retrieval, style of single passages, no abstention. **Conflict:** low-medium.
