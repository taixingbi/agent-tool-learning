# F1 — Automated data-quality audit of the Paper 1 evaluation sets (D-105)

**Scope.** CPU only. No inference was run and no label or file was changed. The audit read the frozen item files of
the three request-clustered evaluation sets, every stored prediction file scored on them, and the stored bge-m3
embeddings from earlier phases.

| Set | Requests | Items | Status |
|---|---|---|---|
| UTRB-v1 | 568 | 2,840 | development benchmark, repeatedly inspected |
| confirm2 | 610 | 3,050 | sealed; evaluated once |
| confirm3 | 440 | 2,200 | sealed; evaluated once; spent |

The Paper-1 confirm split (1,688 single-K items, used for the SFT / GRPO replication) was audited in earlier phases
(`results/PT_dataset_audit.json`, `results/PT_R1_audit.json`). Its result is cited below, not re-audited.

**Code and outputs.**
- `paper1-post-training/skills/f1_audit.py` writes `results/F1_data_quality_audit.json`.
- `paper1-post-training/skills/f1_outcomes.py` writes `results/F1_prediction_outcomes.json`.
- Run with `PYTHONHASHSEED=0 HF_HUB_OFFLINE=1 .venv/bin/python <script>`. Each script takes under 10 s.

> **What this audit cannot do.** Every check below is structural or heuristic. None of them shows that a
> rule-derived label matches what a human would judge the correct decision.
> - The research owner decided not to run human annotation or human label review.
> - Two annotation packets exist and were never filled in: `data/processed/pt/annotation_packet.jsonl` (1,060 rows,
>   every annotator field empty) and `data/processed/pt/utrb/human_validation_packet.jsonl` (180 rows, questions
>   only). No human label is used anywhere in Paper 1.
> - The heuristic flags in §2 locate items where a label could be wrong. They do not establish that a label is wrong.

The audit keeps four kinds of evidence apart:

| Kind | Question | Can this audit settle it? |
|---|---|---|
| 1. Structural label correctness | Is every label well formed and consistent with its item (gold in candidates, ids, K, names)? | **Yes**: verified exactly |
| 2. Semantic label validity | Is the rule-derived gold the decision a competent human would make? | **No**: heuristics flag candidates for doubt only |
| 3. Current-checkpoint independence | Were the evaluated checkpoints trained on the evaluation requests? | **Yes, for the audited overlap types**: pid, exact text, template, trigram, TF-IDF |
| 4. Historical project exposure | Were the requests or tools seen earlier in the project or in public sources? | **Partly**: project exposure is recorded; pre-training exposure of public data is unknowable |

---

## 1. Structural label correctness (kind 1): all checks pass

| Check | UTRB-v1 | confirm2 | confirm3 |
|---|---|---|---|
| label ∈ {tool, no_call} | 2,840 / 2,840 | 3,050 / 3,050 | 2,200 / 2,200 |
| K equals the number of candidates | all | all | all |
| tool items: exactly one gold, gold id among candidates, gold name matches that candidate | 2,105 / 2,105 | 1,525 / 1,525 | 1,100 / 1,100 |
| tool items: a distractor shares the gold's normalised name | 0 | 0 | 0 |
| NO_CALL items: gold = `NO_CALL`, no gold name | 735 / 735 | 1,525 / 1,525 | 1,100 / 1,100 |
| tool ids unique within an item; names unique within an item (normalised) | all | all | all |
| empty descriptions; descriptions > 400 characters (truncated in the prompt) | 0; 0 | 0; 0 | 0; 0 |
| requests with all five K; label, request text and gold name constant across K | 568 / 568 | 610 / 610 | 440 / 440 |

### Candidate ordering

The gold position is uniform: the chi-square over five position bins is below the 0.05 critical value 9.49 on
every set. No item with K ≥ 10 has alphabetically sorted candidates.

| | UTRB-v1 | confirm2 | confirm3 |
|---|---|---|---|
| mean relative gold position (0 = first, 1 = last) | 0.494 | 0.499 | 0.495 |
| χ² (df 4) | 4.41 | 2.63 | 2.50 |
| gold first / last | 163 / 141 | 114 / 123 | 88 / 61 |

### Candidate sets across K (correction to the manuscript)

The candidate sets of one request are **not nested** across K. Each K's distractors are drawn separately:

| Mean share of K = 5 distractors that reappear at K = 10 | UTRB-v1 | confirm2 | confirm3 |
|---|---|---|---|
| tool items | 0.75 | 0.75 | 0.75 |
| NO_CALL items | 0.21 | 0.67 | 0.03 |

- No request on any set has its K = 5 candidate names contained in its K = 10 set.
- v1.0 / v1.1 §3.1 say "nested distractors". This is corrected in `reports/F4_errata.md` (E-01).
- The bootstrap is not affected: the five K-variants of a request are clustered together whether or not their
  candidate sets nest.

### Tool-description consistency

The same tool name appears with more than one description:

| | names with several descriptions / distinct names |
|---|---|
| UTRB-v1 | 637 / 4,202 |
| confirm2 | 92 / 904 |
| confirm3 | 90 / 837 |

This is inherited from the source registry, where different APIs reuse names such as `search` or `get_weather`.
Within an item, names are always unique (table above), so a router never sees two candidates with the same name.

### Prediction completeness

Every stored prediction file scored on these sets was checked for unique ids, coverage of the set and a sha256
matching its `SEALED.json`.

| Set | Files | Result |
|---|---|---|
| UTRB-v1 | 62 | all unique; seals match. 52 cover every item; 10 are forced-choice-only runs that cover every tool item (`n7b/t1.*`, `utrb/utrbf.gC150`) |
| confirm2 | 18 | all unique, all cover every item, seals match |
| confirm3 | 10 | all unique, all cover every item, seals match |

Skipped rows: 0 on all three sets.

Invalid outputs are model errors, scored as errors. They are counted in `results/F1_prediction_outcomes.json`,
because the `invalid` field of the audit file keys on a label no row uses and reads 0. Examples:

| | invalid outputs / items |
|---|---|
| confirm3 base 1.5B | 43 / 2,200 |
| confirm3 SFT | 12 / 2,200 |
| confirm3 7B P0 | 3 / 2,200 |
| confirm2 base | 77 / 3,050 |

### Dataset and checkpoint hashes

| Artifact | sha256 vs record |
|---|---|
| confirm3 | `68c084d0…` = E1 record ✔ |
| confirm2 | `19cc3364…` = `PT_confirm2_freeze.json` ✔ |
| UTRB-v1 source (`n2/eval.jsonl`) | `fcd48820…` = `utrb_v1.json` manifest ✔ |
| E1 frozen files | 49 / 49 match `results/E1_freeze.json` ✔ |
| Checkpoints (SFT adapter, `hn_merged`, anchoring adapter) | **not re-verifiable here** (see below) |

The checkpoint weights live on the training node and are not in the repository. Their recorded sha256 values are
identical in every record that lists them:

| Checkpoint | Recorded in |
|---|---|
| SFT adapter | E1, S1B, S2B, S3, PT_confirm2, PT_comparison freezes |
| `hn_merged` and anchoring adapter | E1, PT_confirm2 |

E1 re-verified them on the node before its window (`results/E1_freeze.json`, `checkpoint_verification`).

## 2. Semantic label validity (kind 2): heuristic flags only

These heuristics use the stored bge-m3 request and tool embeddings, which share one space, and token overlap. A flag
marks an item where the rule-derived label is *more likely* to be debatable. It is not a judgement that the label is
wrong.

| Heuristic | UTRB-v1 | confirm2 | confirm3 |
|---|---|---|---|
| builder ambiguity flag (a distractor with cosine ≥ 0.80 to the gold): items / requests | 465 / 93 | 207 / 62 | 62 / 14 |
| tool items whose gold is *not* the embedding top-1 among the candidates | 578 / 2,105 (27 %) | 249 / 1,525 (16 %) | 165 / 1,100 (15 %) |
| tool requests whose gold is not the embedding top-1 at *every* K | 92 / 421 | 35 / 305 | 25 / 220 |
| tool items with a distractor whose name tokens all occur in the request while the gold's do not | 598 | 172 | 139 |
| NO_CALL items: median / 99th percentile of the maximum request–candidate cosine | 0.62 / 0.82 | 0.51 / 0.74 | 0.45 / 0.61 |
| NO_CALL items with a candidate at cosine ≥ 0.70 | 151 / 735 | 37 / 1,525 | 1 / 1,100 |
| NO_CALL items where a candidate's name tokens all occur in the request | 530 | 157 | 12 |

**Reading.**
- **The NO_CALL constructions differ measurably.** UTRB-v1's NO_CALL candidates are much closer to the request
  (median 0.62) than confirm2's (0.51) or confirm3's (0.45).
  - Every confirm2 NO_CALL item contains between 1 and 7 of the tools its source dataset offered with the
    irrelevant request.
  - No confirm3 NO_CALL item contains any source-offered tool.
  - This is the documented distribution difference used in F3 (Claim E). It is a property of construction, not
    evidence of mislabelling.
- **The embedding heuristic flags 19–32 % of tool requests at one or more K, and 11–22 % at every K.** The strictest flag (gold never
  the embedding top-1 at any K) covers 25 of 220 confirm3 tool requests. These flags are used as exclusions in F2.
  The routers' errors are not used to define them.
- **What these heuristics cannot detect.**
  - A label that is wrong although the gold is the embedding top-1, for example two tools that do the same thing.
  - A NO_CALL item that a human would answer with a tool. On confirm3 the env-no-tool requests (17) are
    project-generated direct-answer prompts. The BFCL irrelevance requests (203) are public irrelevance rows, some
    in non-English languages.

## 3. Current-checkpoint independence (kind 3): no overlap on confirm3 or UTRB-v1

The text-overlap index (`utrb_common.TextIndex`: pid, exact normalised text, template skeleton, word-trigram
Jaccard ≥ 0.5, TF-IDF ≥ 0.80) was re-run against the training data of each evaluated checkpoint:
- **SFT:** `train_sft.jsonl`;
- **GRPO-anchoring:** `n2/train_hn.jsonl` and `n2/grpo_pool_hn.jsonl`;
- **all eight audited training sets**, as listed in the UTRB-v1 manifest.

| Overlapping requests | UTRB-v1 | confirm2 | confirm3 |
|---|---|---|---|
| SFT training data | 0 | 1 (TF-IDF) | 0 |
| GRPO-anchoring training data | 0 | 1 (TF-IDF) | 0 |
| any audited training set | 0 | 1 (TF-IDF) | 0 |

- **The one confirm2 hit is pid `p034485`**, the near-duplicate found by the N9 audit (`results/PT_N9_confirm2_exclusions.json`).
  It was excluded under confirm2's frozen rule, so the registered confirm2 analysis uses 609 requests.
- **S1A additionally checked confirm3 with bge-m3 ≥ 0.90**, against current-checkpoint data, the prompt-optimization
  sets O / V and 45 other project files. It found 0 hits (`results/S1A_confirm3_audit.json`).

### Duplicates within and across sets

| | UTRB-v1 | confirm2 | confirm3 |
|---|---|---|---|
| exact duplicate requests (Unicode-normalised) | 0 | 0 | 0 |
| near-duplicate pairs, bge-m3 cosine ≥ 0.95 / ≥ 0.90 | 1 / 8 | 0 / 3 | 0 / 0 |
| near-duplicate pairs, 5-gram Jaccard ≥ 0.5 | 1 | 0 | 0 |
| requests in any near-duplicate pair (cos ≥ 0.95 or Jaccard ≥ 0.5) | 4 | 0 | 0 |

Across sets, no pid and no normalised text is shared:

| Pair | requests with cosine ≥ 0.95 / ≥ 0.90 in the other set |
|---|---|
| UTRB-v1 → confirm2 | 1 / 4 |
| UTRB-v1 → confirm3 | 0 / 0 |
| confirm2 → confirm3 | 0 / 0 |

An earlier draft of the audit counted 8 "exact duplicates" in confirm3. That was an artifact of the ASCII tokenizer,
which maps non-English requests to an empty string. The Unicode-aware check above is the corrected count.

## 4. Historical project exposure (kind 4)

**confirm3** carries per-request exposure flags written by its builder and re-counted by S1A and F1:

| Exposure | Tool requests (220) | NO_CALL requests (220) |
|---|---|---|
| request text occurs in an archived early-project file | 220 | 17 |
| request was a row of the archived Phase-2 SFT pool (an early-project model, not an evaluated checkpoint) | 219 | 6 |
| request was used in the archived Phase-1 BFCL evaluation | 0 | 203 |
| bge-m3 cosine 0.85–0.90 to an earlier Paper 1 request | 47 | 13 |

**Tool familiarity: the post-trained arms know most confirm3 gold tools.**

| Tool requests whose gold name occurs as a gold in the training data | UTRB-v1 (421) | confirm2 (305) | confirm3 (220) |
|---|---|---|---|
| SFT training data, exact name | 250 (59 %) | 129 (42 %) | **191 (87 %)** |
| SFT training data, normalised name | 250 | 130 | 192 |
| GRPO-anchoring training data, exact name | 115 | 93 | 133 |

Coverage of seen and unseen tools:
- **confirm3** has seen-tool requests only (220).
- **confirm2** has 138 seen, 159 unseen and 8 held-out-family tool requests.
- **UTRB-v1** has 276 seen and 145 test-unseen tool requests, of which 142 are in held-out families (by request).

**Public-source exposure.** All requests come from public datasets: xLAM-60k, xLAM irrelevance, When2Call,
Glaive v2 and BFCL. Whether these appeared in the pre-training data of Qwen2.5-1.5B / 7B is unknown and cannot be
checked from the repository. This applies equally to every arm of a paired contrast. It does not apply equally to the
post-trained versus off-the-shelf comparison, because the SFT data were drawn from the same pools.

## 5. Summary for the later phases

| Finding | Consequence |
|---|---|
| Structure: no defect in labels, gold placement, ids, K sets, ordering or completeness | no exclusion needed for structural reasons |
| Candidate sets across K are not nested | manuscript wording corrected (erratum E-01); statistics unaffected |
| Current-checkpoint overlap: none on confirm3 / UTRB-v1; the one confirm2 hit was already excluded | independence claims stand as written |
| Heuristic label flags on 11–22 % of tool requests (gold never the embedding top-1); few NO_CALL flags on confirm3 | used as frozen F2 exclusions (S1, S6, S7) |
| 87 % of confirm3 tool requests have an SFT-training gold | the familiar-tool advantage is disclosed prominently; F2 S3a removes these requests |
| NO_CALL constructions differ (UTRB-v1 request-matched; confirm2 source-offered tools; confirm3 none) | the documented basis for Claim E (F3) |
| No human label validation exists | stays a limitation; it is not resolved by this audit |
