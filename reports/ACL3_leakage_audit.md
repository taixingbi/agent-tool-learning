# Paper 1 ACL extension — ACL-3: leakage audit (unseen tools and unseen tool families)

**Decision:** D-106. **Date:** 2026-12-28.

**Code:** `paper1-post-training/acl/acl3_leakage.py` → `results/ACL3_leakage_audit.json`. The script reads labels, tools and requests only, never a model output.

**Principle:** a tool is not "unseen" merely because its exact name is absent from the positive training labels. Each held-out gold is checked against **every tool shown in any training input**, whether as gold or as distractor, and for the new split also against dev candidates.

## 1. Rules

**Tool level** (held-out gold vs every training-input tool):

| Check | Definition | Unseen-tool rule | Unseen-family rule |
|---|---|---|---|
| name | normalized name equal | 0 | 0 |
| alias | bge-m3 cosine ≥ 0.88 | 0 | 0 |
| near | cosine ≥ 0.80 | allowed: the family is trained | **0** |
| description | identical normalized description | 0 | 0 |
| related endpoint | name-token Jaccard ≥ 0.5 (e.g. `get_x` / `get_x_details`) | 0 | 0 |
| provider | the description names the same API / service ("… API", "RapidAPI …"); heuristic | reported (secondary subset) | reported (secondary subset) |

**Request level** (eval vs training and dev). Every one of these is a hit:
- pid;
- exact normalized text;
- template skeleton;
- trigram Jaccard ≥ 0.5;
- TF-IDF ≥ 0.80, in both directions.

**Other inputs checked:**
- the hard-negative candidate pools (training distractors);
- the dev / calibration set;
- the transferred prompt's text (M2).

**Not checkable:** foundation-model pre-training. Experimental training exclusion is the only kind of "unseen" this study can establish.

## 2. The new ACL-1 split: all gates pass

| | Seen tool (150) | Unseen tool (150) | Unseen family (126) |
|---|---:|---:|---:|
| name / alias / description / related-endpoint hits | 150 each (by design) | **0 / 0 / 0 / 0** | **0 / 0 / 0 / 0** |
| near (≥ 0.80) | 150 | 38 (allowed) | **0** |
| max cosine to any training tool: median / 99th percentile / max | 1.0 | 0.764 / 0.877 / 0.880 | 0.688 / 0.782 / 0.795 |
| provider mention shared with training | 66 | 15 | 6 |
| request overlap with training or dev (either direction) | 0 of 576 | | |
| held-out golds among training or dev candidates | 0 | | |
| transferred prompt P3 mentions a held-out tool | no (one generic substring, "results") | | |

## 3. Existing UTRB-v1 tracks under the same rules (post hoc)

UTRB-v1 was already request-disjoint from all training sets (D-093: 0 overlaps). The new finding concerns **tool-level** leakage.

| UTRB-v1 track (requests) | vs PT `train_sft` (original SFT) | vs N2 `train_hn` + `train_ctrl` (N3 SFT arms) |
|---|---|---|
| **unseen tool (145)** | alias 17, near 59, identical description 3, related endpoint 62, provider 12 → **77 strict-pass** | alias 17, near 56, description 3, related endpoint 55, provider 12 → **84 strict-pass** |
| **held-out family (142)** | every gold is in training (D-093 † mark) → **0 valid** | alias 8, near 32, description 0, related endpoint 56, provider 24 → **76 strict-pass** |

**Reading:**
1. **The family track is leakier than reported.** UTRB-v1's held-out-family track was valid by name for the N2-trained arms. Under the strict rules, **66 of 142 requests (46 %) have a near neighbour, alias or related endpoint in N2 training.** The N2 hold-out was by cluster membership plus name; it had no similarity buffer.
2. **The unseen-tool track was only partly cleaned.** D-093 removed the 16 alias requests from the column. The related-endpoint rule finds a further 55–62 requests with name-token overlap.
3. **Consequences:**
   - **The v1.2 manuscript.** It does not make a held-out-family claim from UTRB-v1, so no erratum is needed. Its unseen-tool statements rest on confirm2, which has the same partial leakage: only 77 of 159 unseen-tool requests pass the strict rules against the original SFT data. The statement nevertheless survives on the strict subset (§4).
   - **Re-estimates.** The reanalysis in [ACL3_unseen_tool_generalization.md](ACL3_unseen_tool_generalization.md) and [ACL3_unseen_family_generalization.md](ACL3_unseen_family_generalization.md) re-estimates the gains on the strict subsets. They are post hoc and exploratory.
   - **Confirmatory claims** must come from the new split.

## 4. Remaining blind spots

| Blind spot | Status |
|---|---|
| foundation-model exposure to xlam / When2Call / Glaive | unknown for every base model; within-model contrasts cancel common exposure but not its interaction with SFT |
| parameter schemas | the registry has no schemas (name + description only), and the router sees only name + description, so schema leakage reduces to the checks above |
| provider mentions | a regex heuristic that over-matches generic phrases ("RapidAPI service"); kept as a secondary subset, not a rejection |
| semantic families are k-means clusters | "family" means an embedding neighbourhood, not a curated API category; the buffer makes the boundary strict but not taxonomic |
| confirm2 | audited post hoc (`acl3_confirm2_posthoc.py`): 77 (original SFT) / 92 (N2 arms) of 159 unseen-tool requests pass the strict rules; the SFT gain survives on the strict subset ([unseen-tool report](ACL3_unseen_tool_generalization.md) §3b) |
