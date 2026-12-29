# ACL5-B: external contamination and leakage audit (D-108, Tier 2)

**Script:** `paper1-post-training/acl/acl5_contamination.py` (CPU; no model output read). It reuses the ACL-3 rules (`acl3_leakage.ToolIndex`, `utrb_common.TextIndex`) and bge-m3 embeddings (`acl5_embed.py`; CPU, same model and pooling as UTRB / S1).

**Outputs:**
- `results/ACL5_contamination.json`: summary, plus each registered subset as the ids it excludes, with sha256;
- `data/processed/pt/acl5/_contamination_per_item.json`: per-item flags (gitignored; hash recorded).

The audit ran **before** any inference on external items, and the subsets below are frozen in `results/ACL5_freeze.json`.

## Three forms of exposure

| Form | What it covers | How it was checked |
|---|---|---|
| 1. **Checkpoint** (direct) | the D-107 checkpoints' training inputs: ACL-1 `train_std`, `train_hn` and `dev` (validation loss and the dev-fitted threshold); 4,160 requests, 1,241 tools | Requests: exact normalised text, template skeleton, word-trigram Jaccard ≥ 0.5, TF-IDF ≥ 0.80, bge-m3 cosine ≥ 0.90. Gold tool: name, alias (bge ≥ 0.88), near (≥ 0.80), identical description, name-token Jaccard ≥ 0.5, provider. |
| 2. **Project history** | the 89 other request-bearing files under `data/processed` (270,521 texts) and the frozen D-016 BFCL split, which put every BFCL single-turn item in dev or holdout | Requests: exact normalised, template skeleton, trigram Jaccard ≥ 0.5, split into history-train and history-eval files |
| 3. **Foundation model** | Qwen2.5 / Granite 3.1 pre-training | **Not measurable.** MetaTool (Oct 2023) and BFCL v1 / v2 (2024) were public before both base models were released (Sep / Dec 2024). When2Call (Feb 2025) postdates them, but it is derived from BFCL v2 live. |

The history-eval files cover:
- the BFCL dev / holdout splits;
- UTRB-v1 and the earlier benches;
- confirm2 and confirm3;
- the S1 / S2 prompt-optimization sets;
- the spent ACL-1 holdout.

The history-train files are the P2 pools, PT / N2 / N9 training sets and GRPO pools.

## Results (test splits)

| | BFCL (2,686) | When2Call (2,710) | MetaTool (2,910) |
|---|---|---|---|
| Request flag vs D-107 training inputs | **14** (11 semantic, 2 trigram, 2 TF-IDF) | **6** (4 trigram, 1 template, 1 semantic) | **8** (8 semantic) |
| Gold tool: same normalised name as a D-107 training tool | 36 | 50 | 5 |
| Gold tool: alias (bge ≥ 0.88) / near (≥ 0.80) | 32 / 175 | 14 / 181 | 0 / 0 |
| Gold tool: name-token Jaccard ≥ 0.5 | 143 | 138 | 15 |
| Gold tool: identical description / provider | 0 / 0 | 0 / 0 | 0 / 0 |
| Request in project history (any rule) | **2,686 (all)**: D-016 split; also BFCL items in `paper1/bench` (1,425), `pt/test` (343), confirm3 (180) and others | **2,404**: exact matches to BFCL D-016 requests (1,591), `paper1/bench` (1,129), `pt/test` (220) | **17**: 12 trigram / template vs training pools, 5 vs eval sets |
| Max bge cosine to a D-107 training request: median / p99 / max | 0.59 / 0.86 / 0.97 | 0.59 / 0.81 / 0.92 | 0.59 / 0.81 / 0.95 |

No external request overlaps:
- the spent ACL-1 holdout (`acl1/eval.jsonl`);
- confirm2 (`pt/n8`).

The ACL-1 holdout was built from training-side sources only. BFCL requests do appear in confirm3 (180) and in the UTRB-era benches.

**Cross-benchmark.**
- **When2Call vs BFCL:** 3,266 of 3,394 eligible When2Call items have their `source_id` among the eligible BFCL v4 items, and 1,920 have an identical normalised request. When2Call `tool_call` items are mostly BFCL live items with the same or a lightly edited question.
- **MetaTool vs BFCL / When2Call:** no exact overlap.

## Registered subsets (all splits; test counts in brackets)

| Subset | Rule | BFCL | When2Call | MetaTool |
|---|---|---|---|---|
| official_eligible | every eligible item | 2,933 [2,686] | 3,394 [2,710] | 3,790 [2,910] |
| **ckpt_clean** (primary) | no form-1 request flag | 2,916 [2,672] | 3,387 [2,704] | 3,782 [2,902] |
| history_clean | ckpt_clean, no form-2 request flag, not in the D-016 split | **0** | 381 [302; 294 are `rfi`] | 3,756 [2,887] |
| strict_unseen_tool | ckpt_clean; tool items: the gold passes the ACL-3 unseen-tool rule (no name / alias / description / name-token hit); NO_CALL / RFI items: every candidate passes it | 2,526 [2,327] | 3,095 [2,795] | 3,549 [2,794] |

### What follows

1. **Direct exposure is negligible.** The registered primary subset is ckpt_clean, which drops 14 / 6 / 8 test items. The adapters never saw BFCL, When2Call-test or MetaTool items. The 892 When2Call rows in D-107 training are from the *train* split, whose requests do not match the test split under these rules.
2. **BFCL and When2Call are not project-history-clean.** Every BFCL item was evaluated in earlier project phases:
   - BFCL single-turn dev / holdout in P1–P4;
   - UTRB-era benches;
   - confirm3's BFCL portion.

   When2Call shares those requests. These were never training data for the evaluated checkpoints. However, the project's earlier design decisions (prompt condition, decoding) were made while BFCL dev results were visible. The BFCL history-clean subset is **empty**; the When2Call one (302 test items, 97 % `rfi`) cannot support the decision contrasts. **This limitation is reported; the rules are not relaxed** (brief §5).
3. **MetaTool is the only history-clean benchmark** (2,887 of 2,910 test items). The registered robustness check for every supported primary contrast therefore includes MetaTool history_clean and every benchmark's strict_unseen_tool subset (preregistration §5.4).
4. **Pre-training exposure cannot be ruled out** for any benchmark. Results are therefore described as "external to this study's training data", never as "uncontaminated".

## Provenance and licensing record

| Dataset | Version | License | Kept in repo | Manifest |
|---|---|---|---|---|
| BFCL v4 | gorilla @ `6ea5797` | Apache-2.0 | no (`data/raw/` gitignored) | `data/manifests/bfcl_v4.json` |
| When2Call | HF `nvidia/When2Call` (downloaded D-023) | CC-BY-4.0 | no | `data/manifests/when2call.json` |
| MetaTool | GitHub `HowieHwong/MetaTool` @ `35e81bb` | MIT | no | `data/manifests/metatool.json` |

Only item ids, hashes, counts and flags are committed (`results/ACL5_manifest.json`, `results/ACL5_contamination.json`). Third-party text stays in the gitignored `data/raw/` and `data/processed/pt/acl5/`.
