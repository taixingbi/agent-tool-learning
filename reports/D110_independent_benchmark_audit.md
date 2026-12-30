# D-110 Phase A: independent benchmark audit

**Date:** 2026-12-29 (ET).

**Status:** selection and audit completed **before any inference** on the selected set (preregistration commit `8bf2eca`).

## 1. Requirements and candidates

**Requirements (from the brief):**
- independent provenance;
- meaningful CALL requests from a new source;
- reliable gold tool identities;
- NO_CALL if available;
- candidate diversity;
- licence and reproducible access;
- clean partitions;
- minimal overlap with project data.

| Candidate | Provenance | Gold identity | NO_CALL | Licence / access | Verdict |
|---|---|---|---|---|---|
| **ToolBench** (Qin et al.) | RapidAPI | API name | no | public | **Rejected.** xLAM-60k / APIGen, the source of all T1 / T3 CALL requests and of the D-107 training data, was built from ToolBench's RapidAPI tools, so it is not independent |
| **API-Bank** level-1 (Li et al., EMNLP 2023) | hand-designed APIs (73) and annotated dialogues; health, finance, scheduling, account and similar domains | the dataset's expected API request names one API | no native NO_CALL | **MIT**; `liminghao1630/API-Bank` on the Hugging Face Hub, ungated | **Selected** |
| **Gorilla APIBench** (HF / TorchHub / TFHub) | ML-model hub APIs | one specific model | no | Apache-2.0 | **Rejected for routing.** A request's gold is one model among many functionally equivalent ones (e.g. several sentence-similarity models), so the gold identity is ambiguous for tool discrimination |
| When2Call, BFCL | BFCL live family | yes | yes | used | already used in Tier 2; one source family; not independent of each other |
| MetaTool | ToolE (OpenAI plugins) | yes | reliability subtask | MIT | used in Tier 2 (test split spent) |
| ToolACE, Seal-Tools, ToolAlpaca | LLM-synthesized APIs | yes | partly | various | training-style corpora rather than benchmarks, or very small evaluation sets; not pursued in the time budget |
| ToolRet | aggregates 30+ sources (incl. ToolBench, API-Bank) | retrieval relevance | no | mixed | an aggregator; its API-Bank part is the same data |

## 2. API-Bank as a routing benchmark

**Data:**
- **Test split** (sealed): `test-data/level-1-api.json`, 399 API-call points in 212 dialogues over 49 distinct APIs. GetUserToken is the gold in 82 points.
- **Calibration split:** `training-data/lv1-api-train.json`, 3,178 points over generated APIs, disjoint from the 49 test APIs. 200 dialogues are sampled for calibration only.

**Adaptation:** routing only, **not the official API-Bank metric**, which scores the full API request including arguments.
- **Request:** the dialogue context up to the API call (the dataset's own input, trailer removed).
- **Gold:** the API name in the expected request.
- **Candidates:** the dataset's API name and description, unchanged.

**Item types per API-call point:**
- **native:** the item's own 1–4 listed APIs (CALL only). This is the closest to the official setting.
- **k5 / k10 CALL:** gold + random distractors from the 49-API pool.
- **k5 / k10 NO_CALL (gold-removed):** the same distractor rules without the gold. This is the construction of MetaTool's reliability subtask and of When2Call's gold-removed items.

**Distractor rules:** the D-107 lexical rules (name-token Jaccard < 0.34, description-token Jaccard < 0.25 against the gold). **GetUserToken is never a distractor**: authentication can legitimately precede any call, so offering it would blur the labels.

**Restriction.** API-Bank has no native NO_CALL requests. Every NO_CALL conclusion on API-Bank is about **gold-removed candidate lists**: a tool-requiring request whose matching tool is absent. It is not about requests that need no tool. Hidden-regression and prevalence results on API-Bank are scoped accordingly.

## 3. Contamination and exposure audit (`results/D110_contamination.json`; before inference)

| Check | API-Bank test | ACL-7 holdout (for comparison) |
|---|---|---|
| Requests / clusters | 389 distinct contexts / 212 dialogues | 240 / 240 |
| Exact or normalized overlap with any earlier project request (37,249) | **0** | 127 (training inputs of discontinued pre-ACL checkpoints; disclosed) |
| bge-m3 max cosine to the D-107 training requests (5,200): median / max / n ≥ 0.90 | 0.613 / 0.758 / **0** | 0.746 / 0.989 / 21 |
| bge-m3 max cosine to earlier evaluation requests (7,438): median / max / n ≥ 0.90 | 0.665 / 0.852 / **0** | 0.735 / 0.973 / 15 |
| Clusters excluded from the primary population | **0** | 33 (primary: 207 requests) |
| Gold tools in D-107 training candidate lists | **0 / 49** | 71 / 193 (the seen-tool track, by design) |
| Gold tool names in any earlier project candidate list | 6 / 49 (generic names) | 193 / 193 |
| Tool-family overlap | API-Bank APIs are not in the project tool registry (different provenance) | ACL partition (H / U / T) |
| Training exposure of evaluated adapters | none (no API-Bank data in any training input) | none (lexically and semantically disjoint, primary population) |
| Provenance and licence | MIT; Hugging Face Hub copy of the official release; raw-file sha256 in `data/manifests/derived/pt_d110_apibank.json` | public pool (CC BY 4.0 / Apache-2.0 sources) |
| Base-model pre-training exposure | **unknown** (API-Bank is public since 2023) | unknown |

## 4. What API-Bank can and cannot answer

**Can answer:** whether the three findings hold on CALL requests from a different provenance:
- dialogue-style requests;
- hand-written APIs;
- gold-removed NO_CALL lists.

**Cannot answer:**
- behaviour on natural no-tool requests;
- official API-Bank scores;
- large candidate sets (native K ≤ 4; constructed K ≤ 10).

**Size:** 212 dialogues give wide intervals for small effects. The registered thresholds are 3 pp, and 5 pp for missed calls.

## 5. Execution note and outcome (added after evaluation)

**Pipeline defect (amendment A3).** The first build keyed items by the dataset's per-dialogue `id`, which restarts at 0 in every dialogue file. The evaluator then served many items another item's prompt.
- **First evaluation:** invalid, quarantined (`results/pt_runs/d110/sealed/invalid_A3/`) and not reported.
- **Fix:** the items were rebuilt with position-based ids (the calibration split is byte-identical to the evaluated one).
- **Re-evaluation:** the API-Bank test split was evaluated **once more**, in windows `d110_w3` / `d110_w4`.
- **Disclosure:** the set is reported as re-opened once because of a pipeline defect.

**Phase A decision gate A4** (registered; Holm over 24; `reports/D110_statistical_analysis.md`):

| Finding | API-Bank | Per family (Qwen / Granite / OLMo) |
|---|---|---|
| H1: SFT + τ − base + τ at 50 % NO_CALL | **supported** | +11.8 / +12.5 / +11.8 |
| H2: HN − SFT missed calls | **supported** | +32.8 / +8.9 / +23.8 |
| H3: ranking reversal | **partially supported** | reversal / no (SFT ahead at 90 %, −4.0) / reversal |

**Native lists** (the dataset's own 1–4 APIs, CALL only, secondary):
- standard SFT raises correct-tool accuracy for Qwen (81.2 → 88.0) and Granite (58.9 → 73.2), and not for OLMo (76.9 → 74.7);
- hard-negative SFT lowers it against standard SFT in all three (65.9, 70.7, 64.2).
