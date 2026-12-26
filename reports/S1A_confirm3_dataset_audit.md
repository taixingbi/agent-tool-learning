# S1-A — confirm3: construction, integrity and seal

**Decision:** D-097. CPU only. confirm3 was built, audited and **sealed before any skill description was generated**. It is **not evaluated in S1**; evaluating it needs a separate approval (`PT_S1_CONFIRM3_APPROVED=1`, refused otherwise by `pt_eval.py`).

**Scripts:**
- `paper1-post-training/skills/s1a_build.py`
- `s1a_embed.py`
- `s1a_audit.py`

**Outputs:**
- **Manifest:** `data/manifests/derived/pt_s1.json`.
- **Independent re-audit:** `results/S1A_confirm3_audit.json`.
- **Embeddings manifest:** `paper1-post-training/skills/manifests/s1_request_embeddings.json`.

Item files are gitignored (`data/processed/pt/s1/`).

## 1. Result

| Set | Role | Requests | Items | sha256 |
|---|---|---:|---:|---|
| **confirm3** (`sealed/confirm3.jsonl`) | future independent confirmation of skill methods; **sealed** | **440** (220 tool + 220 NO_CALL) | 2,200 (K = 5, 10, 20, 50, 100) | `68c084d0a8545c1c…` |
| O (`s1_opt.jsonl`) | skill-optimization feedback (error mining) | 1,346 (1,122 tool + 224 NO_CALL) | 5,834 | `a52c814a3e6a…` |
| V (`s1_val.jsonl`) | held-out validation (secondary screening; never shown to the optimizer) | 544 (468 tool + 76 NO_CALL) | 2,416 | `d6f37579d571…` |

**The ~640-request target was not reached; confirm3 has 440 independent requests.** No criterion was loosened to reach the target.

**Shortfall (genuine NO_CALL, 320 candidates → 220):**

| Reason | Requests removed |
|---|---:|
| When2Call test rows labelled *gold removed by dataset* whose removed tool could not be identified in the candidate registry. Without it, a candidate set cannot be guaranteed free of the removed tool or its aliases, so the label could be wrong (registered rule: skip) | 76 |
| bge-m3 cosine ≥ 0.90 to an earlier Paper 1 request (new semantic check) | 22 |
| bge-m3 cosine ≥ 0.90 to another confirm3 request | 2 |

The tool side was then trimmed to 220 by the confirm2 balance rule (tool : NO_CALL = 1 : 1). 287 further independent eval-region tool requests remain unused; they are recorded as a possible tool-only supplement and are not built.

**Precision:**
- confirm2 had 609 eligible requests, with paired CIs of about ±2.0 pp between different models and about ±0.9 pp between related arms.
- At 440 requests, confirm3's CIs are expected to be about √(609/440) ≈ 1.18 times wider: about ±2.4 pp and ±1.1 pp.
- This is an estimate, not a simulation.

## 2. Construction (registered order)

1. **Genuine NO_CALL requests reserved first**, from both request regions. They are excluded from every optimization and validation set.
2. **confirm3 tool requests** come from the evaluation request region, under the confirm2 rules:
   - the gold must be in the candidate registry;
   - at most 2 requests per gold tool;
   - tracks are seen / unseen / unseen-family; every eval-region gold is a trained name, so all 220 are *seen_tool*;
   - balanced 1 : 1 with NO_CALL.
3. **O and V** come from the train request region:
   - V is a 30% slice by a pid hash; O is the rest;
   - any request lexically or semantically near a confirm3 request is excluded (4 semantic and 1 lexical removed);
   - their NO_CALL rows are dataset no-call rows of the N2 training split (`n2/train_ctrl.jsonl`), trained on only by the SFT-ctrl checkpoint. Neither S1 model trained on them.
4. **Candidate sets** use the N2 / confirm2 distractor rule, copied verbatim into `s1_common.CandidateBuilder`:
   - semantic 40% / lexical 20% / random for tool items;
   - for NO_CALL items: the source's own offered tools, then their neighbours, never request-BM25 tools.
   - The same request appears at K = 5, 10, 20, 50 and 100.
5. **Reproducibility:** the lexical helpers break ties by Python set order. The first builds were not byte-identical, so every S1 build now runs with `PYTHONHASHSEED=0`, and two rebuilds give identical sha256.

## 3. Independence checks (every one is a rejection)

Every candidate was checked against all **45 Paper 1-era files** (107,477 request rows), the Paper 2 reserved pids and the `p2` region. The 45 files include:
- the training data of both S1 checkpoints;
- every PT / N2 / N8 / N9 split;
- UTRB-v1 / N2 eval;
- confirm2;
- the Baseline sets.

| Check | Rejected (eval + train regions) |
|---|---:|
| pid used anywhere | 29,844 |
| Paper 2 reserved | 5,302 |
| exact normalised text | 8,372 |
| template skeleton | 2,045 |
| word-trigram Jaccard ≥ 0.5 | 1,228 |
| TF-IDF cosine ≥ 0.80 | 82 |
| template duplicate within the new sets | 197 |
| **bge-m3 cosine ≥ 0.90** to a Paper 1 request (new in S1) | 22 NO_CALL + 109 confirm3-tool + 468 O/V-tool |
| bge-m3 ≥ 0.90 within the new sets | 2 + 18 |

**Independent re-audit (`s1a_audit.py`, from scratch).** confirm3 requests hit by each check:

| Compared with | pid | exact | template | trigram | TF-IDF | bge-m3 ≥ 0.90 |
|---|---:|---:|---:|---:|---:|---:|
| Training data of the **current checkpoints** (base: none; original SFT: `pt/train_sft.jsonl`) | 0 | 0 | 0 | 0 | 0 | 0 |
| Every other Paper 1-era file | 0 | 0 | 0 | 0 | 0 | 0 |
| O (optimization feedback) | 0 | 0 | 0 | 0 | 0 | 0 |
| V (validation) | 0 | 0 | 0 | 0 | 0 | 0 |

**Contamination of the checkpoints evaluated in S1 is therefore zero** at request level, on every check.

**Tool level (expected, reported, not excluded):**
- confirm3's 220 tool requests have 190 distinct golds.
- 133 of those golds are also O golds, 191 are PT train_sft golds, and 48 are UTRB-v1 golds.
- So confirm3 can test a library edit on new requests to the same tool.

## 4. Exposure of archived models (flagged, not excluded)

Archived early-project data was audited with the same lexical checks, plus the pool's `used_in_project_sft` flag and the BFCL sample ids. That covers:
- the Phase 2 SFT pools (`data/processed/p2/*.train / *.val`);
- the Phase 3 / 4 environment tasks;
- the Phase 1 BFCL prompts.

| Flag (requests) | Tool (220) | NO_CALL (220) |
|---|---:|---:|
| Row of the archived Phase 2 SFT (xLAM-60k) | 219 | 6 (env tasks) |
| Any lexical overlap with archived training text | 220 | 17 |
| Evaluated in Phase 1 (BFCL v4 irrelevance prompts; base Qwen, archived) | 0 | 203 |
| bge-m3 0.85–0.90 to a Paper 1 request (below the rejection bar) | 47 | 13 |

**Interpretation:**
- No checkpoint in the S1 matrix (Qwen2.5-1.5B base, the original SFT) was trained on these rows.
- Archived Phase 2–4 checkpoints must not be evaluated on confirm3 without this caveat.
- The 203 BFCL irrelevance rows were scored by archived models in Phase 1 under a different protocol (native BFCL prompts). That was evaluation exposure, not training.
- xLAM-60k and BFCL are public, so pretraining exposure of Qwen2.5 or Kimi cannot be audited.

## 5. Labels and provenance of NO_CALL

| NO_CALL source | Kind | Requests | Region |
|---|---|---:|---|
| BFCL v4 live irrelevance (Apache 2.0) | dataset irrelevance label | 202 | 176 train-region + 26 eval-region |
| BFCL v4 irrelevance | dataset irrelevance label | 1 | train-region |
| Project environments (env_p3 14, env_p4g 2, env_p4h_orders 1) | environment no-tool task | 17 | 16 train + 1 eval |

**Notes on the NO_CALL rows:**
- There are **no constructed (gold-removed) NO_CALL items**. D-095 showed that the NO_CALL construction convention can change conclusions.
- Request region is only a template hash; these requests appear nowhere else in the project.
- Candidate sets contain the source's own offered tools, which are unsuitable by the dataset label, plus their registry neighbours and random tools.

**Labels and flags:**
- **Labels are rule-based** and copied from the source datasets. There was no human annotation.
- **Flags kept, never relabelled:**
  - `flag_ambiguous`: 62 items;
  - `fine_grained`: 235 tool items;
  - `source_category` and `nocall_kind`;
  - source ids;
  - licence.
- **Licences:** xLAM-60k CC BY 4.0; BFCL Apache 2.0; project environments under the repository licence.

## 6. Seal

- `data/processed/pt/s1/sealed/SEALED_DO_NOT_EVALUATE.txt` states the rule.
- `pt_eval.py` refuses `data/processed/pt/s1/sealed/` unless `PT_S1_CONFIRM3_APPROVED=1`; this is tested in `tests/test_s1.py`.
- The sha256 is recorded in the manifest, in the S1 freeze (`results/S1B_freeze.json`) and here.
- **The only later read of confirm3 in S1** is the library leakage count in `s1d_render.py`. It counts the 5-grams a library text shares with confirm3 requests and evaluates nothing.
- confirm2 remains a historical result. It is read only as an exclusion list (pid and text) and is never used for optimization.
