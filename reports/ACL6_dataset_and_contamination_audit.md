# ACL Tier 3 (ACL-6): dataset and contamination audit

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Status:** built and audited **before any model, prompt or optimizer saw it**.

**Code:**
- `paper1-post-training/acl/acl6_build.py` (deterministic; re-executes itself with `PYTHONHASHSEED=0`; seed 109001);
- `acl6_contamination.py` (bge-m3, CPU).

**Records:**
- `data/manifests/derived/pt_acl6.json`;
- `results/ACL6_contamination.json`.

**Data:** `data/processed/pt/acl6/` is gitignored (third-party text). Its hashes are in the manifest and in `results/ACL6_freeze.json`.

## 1. Spent sets (historical analysis only, never confirmation)

- UTRB-v1;
- confirm2;
- confirm3;
- the ACL-1 sealed holdout (D-107);
- the Tier 2 BFCL / When2Call / MetaTool test splits (D-108).

## 2. Sources and request eligibility

**Pool:** `data/processed/paper1/pool.jsonl`, the public sources used throughout Paper 1:
- xLAM-60k (CC BY 4.0);
- xLAM irrelevance (CC BY 4.0);
- When2Call **train** (CC BY 4.0);
- Glaive v2 (Apache-2.0).

Paper 2 reserved requests and the Paper 2 region are never used.

**A request is eligible only if:**
1. Its pid is in **no** earlier evaluation-like file and **no** ACL-1 file. That covers 77 prior files: 25,931 evaluation-like pids (ACL-1 included) and 9,930 training-only pids.
2. Its template skeleton matches no earlier evaluation-like or ACL-1 request. 7,998 pool rows were rejected on this rule.
3. It is not a lexical near duplicate of any earlier evaluation-like, ACL-1 or Tier 2 request. "Near duplicate" means any of:
   - the same pid;
   - the same normalized text;
   - the same skeleton;
   - trigram Jaccard ≥ 0.5;
   - TF-IDF ≥ 0.80.

   1,564 candidates were rejected on this rule.
4. It is not a near duplicate of another ACL-6 request (39 rejected).
5. **Fresh first.** A request in no earlier project file at all is taken before one that appeared only as a training input of a discontinued pre-ACL checkpoint. The latter were never evaluated and never trained a D-107 checkpoint.

## 3. Tool partition and tracks

**The partition** is the D-107 partition, recomputed with `acl1_build.tool_sets` and asserted equal:
- H (held-out families): 1,784;
- B (family buffer): 1,275;
- U (unseen tools): 692;
- BU (alias buffer): 521;
- T (trainable): 1,241.

**Tracks:**

| Track | Definition |
|---|---|
| seen tool | the gold is a D-107 training gold |
| unseen tool | gold in U: never in any D-107 training input as gold or candidate; its family is trained |
| unseen family | gold in H: its whole semantic neighbourhood is absent from training |
| NO_CALL | dataset irrelevance |

**Gold disjointness:** holdout gold names never appear as a gold or a candidate in `cal` / `sel` / `opt` / `pareto`, and H tools appear only in the holdout. Verified for all three tracks: 0 of 83 / 77 / 76 distinct holdout golds.

## 4. Partitions

| Partition | Requests | Items | Labels (items) | K | Fresh requests | Ambiguous-flag items |
|---|---:|---:|---|---|---:|---:|
| **holdout (sealed)** | 492 | 2,952 | 1,752 tool / 1,200 NO_CALL | 5 / 20 / 50 (984 each) | 454 | 128 |
| cal | 220 | 1,320 | 720 / 600 | 5 / 20 / 50 | 142 | 42 |
| sel | 220 | 440 | 280 / 160 | 5: 162, 20: 154, 50: 124 | 94 | 24 |
| opt (GEPA feedback) | 360 | 360 | 186 / 174 | 5: 208, 10: 133, 20: 19 | — (ACL-1 training inputs) | — |
| pareto (GEPA D_pareto) | 107 | 107 | 58 / 49 | 5: 64, 10: 38, 20: 5 | — (ACL-1 training inputs) | — |

**Holdout composition:**
- **CALL requests:** 100 seen tool, 100 unseen tool, and 92 unseen family. The unseen-family track is 8 short of its quota of 100 because of the cap of 12 requests per family.
- **NO_CALL requests:** 200, from When2Call train (100), xLAM irrelevance (99) and Glaive (1).
  - **Glaive is effectively absent.** Almost all fresh Glaive requests were lexical near duplicates of earlier sets.
  - **The shortage is in eligible NO_CALL requests.** After the lexical rules, only about 420 remained for all partitions.

**Candidate constructions** (the N2 / ACL-1 validity rules verbatim: not name-equal, description Jaccard < 0.25, name Jaccard < 0.34, cosine < 0.88):

| Construction | CALL items | NO_CALL items |
|---|---|---|
| **rand** | gold + random tools | random tools |
| **hard** | the N2 mix: 40 % nearest to the gold, 20 % BM25 to the request, the rest random | first the tools the **source dataset itself** offered with the request (dataset-certified irrelevant; 582 of 600 holdout NO_CALL hard items), then 20 % BM25, the rest random |

**Ambiguity flag:** CALL items with a distractor at 0.80 ≤ cosine < 0.88 to the gold are flagged ambiguous (128 holdout items) and never relabelled.

**Why opt / pareto come from the D-107 SFT training inputs:**
- fresh NO_CALL requests are scarce and are reserved for holdout / cal / sel;
- the prompt optimizer then sees the same data distribution SFT was trained on.

**Consequence:** these are development data, never used for evaluation. Excluding every item that contains a holdout gold as a candidate leaves K ≤ 20 only, so **GEPA optimizes on K ≤ 20 lists.**

## 5. Exposure audit

### 5.1 Lexical (registered exclusion rules)

0 holdout, cal or sel requests match an earlier evaluation-like, ACL-1 or Tier 2 request under pid, exact, skeleton, trigram or TF-IDF (by construction; §2).

### 5.2 Semantic (bge-m3, max cosine per request; threshold 0.90)

| Partition | vs checkpoint training (5,200 ACL-1 train requests): median / max / n ≥ 0.90 | vs history evaluation (6,506 requests): median / max / n ≥ 0.90 | vs other ACL-6 partitions: median / max / n ≥ 0.90 |
|---|---|---|---|
| holdout (492) | 0.758 / 0.985 / **51** | 0.687 / 0.994 / **23** | 0.643 / 0.957 / 16 |
| cal (220) | 0.750 / 0.976 / 27 | 0.670 / 0.916 / 3 | 0.682 / 0.964 / 12 |
| sel (220) | 0.753 / 0.960 / 22 | 0.656 / 0.960 / 6 | 0.677 / 0.964 / 7 |
| opt, pareto | 1.0 (they *are* training inputs) | 0.694 / 0.987 / 17; 0.681 / 0.922 / 3 | — |

**The flagged holdout requests:**
- **vs checkpoint training (51):** seen tool 24, unseen tool 11, unseen family 5, NO_CALL 11.
- **vs history (23):** seen tool 6, unseen tool 9, unseen family 3, NO_CALL 5.
- **Union:** 66 requests.

**Registered handling (before inference):**
- the **primary** analysis uses the **semantic-clean holdout**: 426 requests (74 seen, 82 unseen tool, 84 unseen family, 186 NO_CALL), each × 6 items;
- the full holdout is a registered sensitivity analysis.

### 5.3 Tool exposure (holdout golds)

| Track | Distinct golds | In D-107 training golds | In D-107 training candidates | In other ACL-6 partitions | Were ACL-1 eval golds (requests) |
|---|---:|---:|---:|---:|---:|
| seen tool | 83 | 83 (by design) | 83 | 0 | 35 of 100 |
| unseen tool | 77 | **0** | **0** | 0 | 45 of 100 |
| unseen family | 76 | **0** | **0** | 0 | 35 of 92 |

**Project-history exposure of tools.** Many unseen-tool and unseen-family golds were already *golds* in the ACL-1 holdout (D-107), with different requests. The models were never trained on them. Earlier results on those tools informed the D-107 / D-108 claims, so tool-level project-history independence is partial and is reported as such. The requests themselves are new.

### 5.4 Three forms of exposure

| Form | Status |
|---|---|
| **Checkpoint training** | requests are new and lexically disjoint from the D-107 training inputs; semantic near-duplicates are excluded from the primary population. Unseen-tool and unseen-family golds were never trained |
| **Project history** | 454 of 492 holdout requests are fresh; the other 38 were training inputs of discontinued pre-ACL checkpoints only, never evaluated. Some tools were earlier evaluation golds (§5.3) |
| **Foundation model** | **unknown.** xLAM, When2Call and the other sources are public, and Qwen2.5 and Granite 3.1 may have seen them in pre-training or instruction tuning; Granite's documented function-calling training is a specific risk. **No dataset is claimed to be uncontaminated.** Comparisons within a base model (prompt, threshold and adapter arms) cancel exposure common to the arms, but not exposure that interacts with an intervention |

## 6. NO_CALL construction and label validity

**Labels.** Every NO_CALL request is dataset irrelevance: When2Call `cannot_answer` with tools, xLAM irrelevance, or Glaive.
- **No synthetic NO_CALL** is constructed from CALL requests, for example by removing the gold.
- **Rand lists:** random tools rarely fit by chance.
- **Hard lists:** led by the dataset's own offered tools, which the dataset authors judged unable to serve the request. These are topical near-misses, which makes the NO_CALL label *harder*, not trivially identifiable.

**Residual risk:** the 20 % BM25 fill can add a registry tool that could serve the request. Such items are not relabelled. This is the same rule as the D-106 / D-107 sets.
