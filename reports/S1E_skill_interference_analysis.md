# S1-E — Skill interference: direct gains and collateral regressions

**Decision:** D-097. **Library-level analysis.**
- The 169 L3 edits were deployed and evaluated **together**, never one at a time.
- So every statement below is about the library as a whole. **No per-edit causal claim is made.** A per-tool row is a description of co-occurring outcomes, not the effect of that edit.
- **Sources:**
  - registered: `results/S1_analysis.json` → `interference_L0_to_L3`;
  - exploratory, marked: `results/S1_posthoc.json`.
- **Data:** UTRB-v1, 2,840 identical items, L0 → L3.

## 1. Transitions, L0 → L3

| | Base | SFT (L3 transferred unchanged) |
|---|---:|---:|
| Previously incorrect → correct (fixed) | 61 | 28 |
| Previously correct → incorrect (broken) | 61 | 37 |
| Net | **0.00 pp** | **−0.32 pp** |
| Regression rate on L0-correct items | 4.25% | 2.04% |
| New unnecessary calls (NO_CALL items) | 8, of which 1 is to a modified tool | 3, of which 0 are |
| New missed calls (tool items) | 23 | 6 |
| Errors introduced on items whose gold was **not** modified | 48 | 25 |
| … of which the new answer is a modified tool | 8 | 4 |

**By partition (base):**

| Partition | Items | Fixed | Broken | Net change |
|---|---:|---:|---:|---|
| Direct (gold rewritten) | 230 | 31 | 5 | **+26** |
| Exposed (a rewritten tool is a distractor) | 1,371 | 24 | 49 | **−25** |
| Untouched (prompt byte-identical) | 1,239 | 6 | 7 | −1 (serving nondeterminism) |

**By partition (SFT):**

| Partition | Fixed | Broken |
|---|---:|---:|
| Direct | 10 | 9 |
| Exposed | 18 | 24 |
| Untouched | 0 | 4 |

**Noise floor.** In the untouched partition, 1.53% (base) and 0.65% (SFT) of predictions change between two cells with **identical prompts** (exploratory). Transition counts of the size seen on untouched items are therefore noise.

## 2. Before / after confusion matrix (tool items, 2,105)

**Base:**

| Gold | Library | Correct | Wrong: a modified tool | Wrong: an unmodified tool | NO_CALL | Invalid |
|---|---|---:|---:|---:|---:|---:|
| gold modified (230) | L0 | 133 | 14 | 43 | 33 | 7 |
| gold modified (230) | **L3** | **159** | 13 | 32 | 17 | 9 |
| gold unmodified (1,875) | L0 | 1,198 | 30 | 499 | 88 | 60 |
| gold unmodified (1,875) | **L3** | **1,174** | **47** | 493 | **99** | 62 |

**SFT:**

| Gold | Library | Correct | Wrong: a modified tool | Wrong: an unmodified tool | NO_CALL | Invalid |
|---|---|---:|---:|---:|---:|---:|
| gold modified (230) | L0 | 184 | 5 | 25 | 13 | 3 |
| gold modified (230) | **L3** | 185 | 6 | 25 | 10 | 4 |
| gold unmodified (1,875) | L0 | 1,534 | 27 | 281 | 27 | 6 |
| gold unmodified (1,875) | **L3** | 1,525 | 19 | 299 | 28 | 4 |

**Base model: the gain and the regression have the same cause.**
- On its own items, a rewritten tool is chosen more often when it is right: +26 correct, with missed calls falling 33 → 17.
- On other tools' items, it is chosen more often when it is wrong: wrong picks of modified tools rise 30 → 47.
- Missed calls also rise on those items: 88 → 99.

**The pattern is the same for the libraries without error feedback** (exploratory; base, tool items with unmodified gold):

| Library | Wrong picks of a modified tool, L0 → library | Correct, L0 → library |
|---|---|---|
| L1 structured | 32 → 53 | 1,187 → 1,152 |
| L2 generic | 32 → 59 | 1,177 → 1,147 |
| L3 error-driven | 30 → **47** | 1,198 → 1,174 |

L3 attracts somewhat less than L1 / L2. Its contrastive "not for …" clauses are the plausible reason, but the difference is not tested and could be noise.

**SFT model.** No attraction effect: wrong picks of modified tools go 27 → 19. Its errors on unmodified-gold items shift between unmodified tools (281 → 299), close to the noise floor.

## 3. Changes in confusion patterns (base)

**Persistent confusions.** The five most frequent confusions before and after are largely the same, and L3 did not resolve them:

| Gold → chosen | L0 | L3 |
|---|---:|---:|
| `expand_around_center` → `find_longest_palindromic_substring` | 10 | 9 |
| `loginuser` → `user_login` | 10 | 10 |
| `search` → `searchentries` | 8 | 6 |
| `qrcode` → `generate_qr_code` | 5 | 5 |
| `newlyregistereddomains` → `get_daily_domains` | 5 | 5 |

These are functional near-duplicates. A description rewrite of one member of the pair does not separate them for a 1.5B router.

**Per-tool ledger** (57 modified tools that are a gold in UTRB-v1 or are wrongly picked there):
- **As gold:** gold accuracy improved for 15 tools and worsened for 2.
- **As distractor:** wrong picks increased for 20 tools and decreased for 5.
- SFT (46 tools): 7 better / 5 worse; wrong picks 7 up / 8 down.

## 4. Held-out V (exploratory partitions)

On V, the base model shows the same two-sided effect, larger on the exposed side because exposed items dominate:

| Partition | Items | Base, L3 − L0 |
|---|---:|---|
| Direct | 320 | +7.19 pp [+2.40, +12.33] |
| Exposed | 1,715 | −3.44 pp [−4.87, −1.96] |
| Net (registered) | 2,416 | **−1.49 pp [−2.76, −0.24]** |

L1 and L2 behave the same way: net −2.65 and −1.95.

## 5. Interpretation (library level)

**Base model:**
- Error-driven rewriting produces **real direct benefits**, but **collateral regressions of about the same total size** in other tools' decisions.
- Most of the regressions come from attraction to the rewritten tools, plus extra missed calls.
- The effect is **not specific to error feedback**: generic and structured rewrites of the same tools do the same.
- This pattern is consistent with a **salience** account: a long, specific description among short ones draws the small router's choice. That account is a post-hoc hypothesis, not a tested mechanism.

**SFT model:** after fine-tuning on the original descriptions, the router no longer responds to description text in either direction, at this scale and with these edits.

**NO_CALL:**
- No library changed NO_CALL behaviour beyond noise. New unnecessary calls: 8 (base) and 3 (SFT).
- Both models already call a tool on 73% (base) and 87% (SFT) of NO_CALL items.

**Negative results are preserved:**
- The libraries are in `paper1-post-training/skills/libraries/`.
- The per-item predictions are in `results/pt_runs/s1/` (gitignored).
- The full transition and ledger tables are in `results/S1_analysis.json`.
