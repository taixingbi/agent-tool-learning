# S1-B — Preregistered minimum skill-optimization pilot

**Decision:** D-097. **Written and frozen before the GPU window and before any skill text existed.**
- The freeze, `results/S1B_freeze.json`, records the sha256 of every dataset, script, plan and jobs file named here.
- confirm3 was sealed first ([S1A](S1A_confirm3_dataset_audit.md)).
- This is a **screening pilot on UTRB-v1, a development-era benchmark inspected since D-086**. It is not a confirmation.

**Question:** when should we optimize skills (tool descriptions) instead of fine-tuning the model for tool routing? This is an empirical study; no new optimization algorithm is proposed.

## 1. Matrix (registered)

| Skill library | Base (Qwen2.5-1.5B-Instruct @ 989aa79, served `n7sft`) | SFT (original SFT, seed 42, `ckpt/pt/sft/selected`, adapter sha256 `11ff784a2bc1…`, served `sftconv`) |
|---|---|---|
| **L0** original descriptions | **E0** | **E4** |
| **L1** structured description, no error feedback | **E1** | **E5** |
| **L2** length-matched generic rewrite, no error feedback | **E2** | **E6** |
| **L3** single error-driven rewrite (optimized for **base** on O) | **E3** | **E7** (the identical library, transferred to SFT unchanged) |

**L0 cells:**
- E0 and E4 exist on UTRB-v1 (D-094), with the same aliases, prompt, decoding and items.
- They are **re-run in the window** as the compatibility check: greedy decoding must reproduce the stored rows.
- The re-run is also what gives every cell same-window latency and prompt tokens.
- The registered analysis reports agreement with the stored rows. If agreement were below 99% of items, the stored rows would be reported alongside, not substituted.

**Excluded from this pilot:** coordinated / iterative refinement, continual optimization, established optimizers (GEPA etc.), the 7B and Kimi as targets, the full cross-model matrix, and training.

## 2. Data roles

| Set | Use in S1 |
|---|---|
| **O** (1,346 train-region requests, 5,834 items) | the frozen **base** model's joint predictions on O are the **only** error evidence the optimizer sees |
| **V** (544 requests, 2,416 items) | secondary screening (joint only, all 8 cells if the window clock allows); never shown to the optimizer; selects nothing |
| **UTRB-v1** (568 requests × 5 K = 2,840 items) | primary screening benchmark; **no UTRB-v1 error, item or outcome is used to generate or select any edit** |
| **confirm3** (440 requests) | sealed; not evaluated |
| **confirm2** | historical; not used |

## 3. Skill optimization procedure (`s1c_select.py`, `s1c_kimi.py`)

**Tool selection** (from O errors of the base model only):
- **Error events:**
  - wrong_tool: FN for the gold, FP for the chosen tool;
  - missed_call: FN for the gold;
  - unnecessary_call: FP for the chosen tool;
  - invalid outputs are not description evidence.
- **Evidence** = the number of distinct O requests with an event for the tool.
- **Eligible:** evidence ≥ 2, **and** the tool's original definition (name, description, parameters) is found verbatim in the raw xLAM-60k / xLAM-irrelevance / BFCL v4 / When2Call data. These are the "verified semantics"; 4,183 of 6,444 registry tools have one. Ineligible tools stay unchanged and are counted.
- **Order:** evidence, then events, then sha256(name | description).
- **Bound:** first **200** tools.

**Per selected tool, one Kimi K3.1 pipeline (tools concurrently):**
1. **L3 (error feedback):**
   - **Inputs:** original description; schema; up to 6 O requests that needed the tool but got another answer, with the router's choice; up to 6 O requests where it was chosen wrongly, with the correct answer; the 3 most frequent confusers.
   - **Output:** one description of 120–380 characters.
2. **L1 and L2 (no feedback):**
   - **Inputs:** original description and schema **only**; no requests, confusers or error information.
   - **Length:** target len(L3) ± 10%, so the three libraries are length-matched per tool.
   - **L1** is structured ("Purpose: … Use when: … Inputs: …"); **L2** is plain prose.
3. **Rule checks** (one retry, with the failure named):
   - ≤ 400 characters;
   - one line;
   - no number or quoted string absent from the definition;
   - no 5-word sequence copied from a shown request.
4. **Blind automated judge:**
   - Variants are labelled A/B/C in a shuffled order.
   - It checks *same function as the definition* and *no request-specific content*.
   - A variant that fails is judged again alone; it is **reverted to the original only if both calls fail it**. The rule is identical for L1–L3 and was fixed after an N2-dev smoke test, before the freeze.
   - **Not human validation.**
5. **If L3 fails its rule checks twice**, the tool is left unchanged in **all** libraries, so the modified-tool set stays matched.

**Never changed:** tool names, tool_ids, parameters, permissions, labels, candidate sets and order, the R_name prompt and parser, decoding.
- A library replaces only the `description` text of its tools; `s1d_render.py` asserts this item by item.
- The R_name renderer is unchanged: it renders `description[:400]`, and every library text is ≤ 400 characters.
- So **no new prompt condition is introduced** (a deviation from S0's 600-character `R_skill`, made to keep the prompt identical).

**Recorded for every edit:**
- original and new text and their character counts;
- prompt tokens (Qwen tokenizer);
- the optimizer inputs and outputs (`data/processed/pt/s1/kimi_history.jsonl`, gitignored because it contains O request text);
- token use and cost (`results/S1_bedrock_ledger.json`);
- judge verdicts (`libraries/L*.json`).

**Prompts:** the exact prompt texts are in `s1c_kimi.py`, whose sha256 is in the freeze.

## 4. Evaluation protocol

**UTRB-v1, the identical 2,840 items for all 8 cells:**
- R_name prompt; greedy decoding (temperature 0, top-p 1, seed 42, 32 tokens);
- joint routing plus forced choice (decoding constrained to the candidate names, on tool items).

**Metrics:**
- joint accuracy; forced-choice tool accuracy; NO_CALL accuracy;
- unnecessary-call, missed-call, wrong-tool and invalid-output rates;
- each K (5 / 10 / 20 / 50 / 100);
- the partition *direct* (gold modified) / *exposed* (a modified tool is a distractor) / *untouched*;
- ambiguous vs unambiguous (`flag_ambiguous`);
- prompt tokens; latency p50 / p95 (same window);
- optimization cost.

**Statistics:**
- paired, request-clustered bootstrap (4,000 resamples, seed 93001);
- Holm correction over the six contrasts in §5.

## 5. Contrasts

| Id | Contrast (a − b) | Cells |
|---|---|---|
| C1 | structured vs original (base) | E1 − E0 |
| C2 | generic rewrite vs original (base) | E2 − E0 |
| C3 | error-driven vs generic rewrite (base) | E3 − E2 |
| **C4 (primary)** | base + optimized skills vs base + original | **E3 − E0, joint, all items** |
| C5 | SFT + transferred optimized skills vs SFT + original (transfer) | E7 − E4 |
| C6 | base + optimized skills vs SFT + original | E3 − E4 |

**Descriptive:**
- E5 − E4, E6 − E4, E7 − E6, E3 − E1, E4 − E0;
- the **recovered fraction of the SFT gain** = (E3 − E0) / (E4 − E0), with a bootstrap CI;
- the same ratio for L1 and L2.

**Discrimination vs call propensity, for every contrast:**
- forced-choice change (discrimination);
- call rate on tool items, and on NO_CALL items (the unnecessary-call rate).

**Interference, L0 → L3 per model:**
- fixed / broken transitions overall and by partition;
- new unnecessary calls (and those to a modified tool);
- new missed calls;
- errors introduced on unmodified-gold items, and those attracted to a modified tool;
- before / after confusion matrices;
- a per-modified-tool ledger.

All of this is **library-level**. Edits are not evaluated one at a time, so **no per-edit causal claim** is made.

## 6. Screening criteria (registered)

| # | Criterion |
|---|---|
| 1 | C4 ≥ **+3.0 pp** joint |
| 2 | C4 95% CI excludes 0 |
| 3 | C3 (error-driven − generic) 95% CI > 0 |
| 4a | NO_CALL accuracy, E3 − E0: lower CI bound > −2.0 pp |
| 4b | correct-tool accuracy, E3 − E0: lower CI bound > −2.0 pp |
| 5 | not length alone: C3 > 0, so the length-matched control does not explain the gain |
| 6 | Bedrock spend ≤ the $30 cap; shared-7B downtime ≤ 60 min |

**Power** (`results/S1B_power.json`, from stored UTRB-v1 pairs of closely related routers):
- request-level SD of paired differences 11.9–15.3 pp;
- SE 0.50–0.64 pp;
- **MDE at 80% power 1.4–1.8 pp**, so a 3 pp effect is detectable if spread over the benchmark.
- **Coverage caveat:** an edit can only change items whose prompt changed. The share of UTRB-v1 items with a modified candidate is computed after generation and reported. If coverage is low, a real per-item effect is diluted.

**Decision rules (registered):**
- **GO** (expand: coordinated refinement, established optimizers, transfer, production retrieval): all of criteria 1–5 hold.
- **CONDITIONAL GO** (narrow follow-up): C4's CI excludes 0 but some of 1, 3, 4 fail; **or** the gains are confined to one model, partition or error type, with no material regression.
- **NO-GO** (close this direction; keep the negative result): C4's upper CI bound < +3 pp, **and** C3's CI includes 0 or is negative.
- **INCONCLUSIVE** (not evidence against skills): C4's CI contains both 0 and +3 pp.

## 7. Window (single, gpu-node-1, approved; hard limit 60 min of downtime)

**Plan:** `scripts/gpu/plans/s1_w1.plan`, one server.
- Watchdog **57 min**, with a forced restore of the shared 7B.
- The serve job's own limit is 3,240 s.

**Jobs** (`s1_w1_jobs.txt`, workstation):
1. t0.
2. Base on O (joint) — about 2.5 min.
3. Selection, then start the Kimi generation in the background.
4. UTRB-v1 L0, base + SFT (joint + forced) — about 4.5 min.
5. V L0 (joint), if < 40 min since t0.
6. Wait for the libraries (**abort the window if they are not ready 24 min after t0**), then render.
7. UTRB-v1 L3, L2, L1 (joint + forced) — about 4.5 min each.
8. V L3 / L2 / L1 (joint), each only if fewer than 45 / 47 / 49 min have passed since t0.

**Estimate:** about 32 min of downtime.

**On any failure:** the driver releases the server, the EXIT trap and watchdog restore the service, and completed predictions are kept.

## 8. Bedrock (Kimi K3.1, `research-user` least-privilege profile; no root credentials)

- **Optimizer only:** no Kimi routing evaluation in S1.
- **Cap:** a hard total of **$30**, including smoke tests and retries.
  - The ledger refuses a call that would take the S1 total past $28. Each in-flight call reserves $0.05, which leaves margin for concurrent calls.
  - Smoke tests (N2-dev-based jobs, outputs discarded): **$0.57**.
- **Projection:** about $0.085 per tool, measured in the smoke test (about 4–5 calls; output-heavy reasoning), so **about $17 for 200 tools**.
- **Prices:** Kimi K3 list prices are a **proxy** for K3.1 ($3.30 / M input, $16.50 / M output, $4.125 / M cache write). This is an estimate, not billing.
- **Reservation:** the Bedrock reservation window (2027-01-04 05:00Z – 01-05 06:30Z) is not touched.
