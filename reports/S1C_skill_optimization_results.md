# S1-C — Skill optimization: what was optimized, and how

**Decision:** D-097. This follows the registered procedure ([S1B](S1B_preregistered_pilot.md) §3), executed inside the single approved window.

**Artifacts:**
- **Selection:** `paper1-post-training/skills/libraries/selection.json`.
- **Libraries:** `L1.json`, `L2.json`, `L3.json`, each with the original and new text, status, character counts and judge verdicts.
- **Generation summary:** `generation_summary.json`.
- **Ledger:** `results/S1_bedrock_ledger.json`.
- **Optimizer inputs and outputs:** `data/processed/pt/s1/kimi_history.jsonl` (gitignored, because it contains O request text).

## 1. Error evidence (frozen base model on O only)

| O outcome (5,834 items, 1,346 requests) | Items |
|---|---:|
| correct tool | 4,150 |
| wrong tool | 930 |
| missed call | 397 |
| invalid output (not description evidence) | 136 |
| correct NO_CALL | 187 |
| unnecessary call | 34 |

O tool items are easier than UTRB-v1 for base: 75.0% joint on V vs 50.5% on UTRB-v1. The O / V distractor rule is the same, but more of O's golds are frequent, well-described xLAM tools.

## 2. Selection (registered rule; applied automatically)

| Step | Tools |
|---|---:|
| Tools with ≥ 1 error event on O | 813 |
| Evidence from only 1 request (ineligible) | 553 |
| No verified original definition (left unchanged, recorded) | 17 |
| Eligible beyond the bound of 200 | 43 |
| **Selected** | **200** |

**Evidence per selected tool:**
- 2 to 13 distinct O requests (median 3);
- 232 missed / wrongly-routed requests and 387 wrongly-attracted requests shown in total, capped at 6 + 6 per tool.

## 3. Generation outcome (Kimi K3.1)

| Library | Modified | Left unchanged (L3 failed its rule checks twice) | Unchanged (own rule checks failed twice) | Reverted by the two-call judge | Mean characters, original → new |
|---|---:|---:|---:|---:|---|
| **L3** single error-driven rewrite | **169** | 3 | — | **28** | 87.2 → 304.5 |
| **L1** structured, no feedback | 194 | 3 | 2 | 1 | 87.5 → 312.7 |
| **L2** generic, length-matched, no feedback | 197 | 3 | 0 | 0 | 87.5 → 302.1 |

**Actual number of optimized tools:**
- **169** in L3; 168 of them are also modified in L1 and L2 (union 197).
- The three libraries are length-matched per tool: mean 302–313 characters, all ≤ 400.

**Why L3 was reverted more often:**
- The first judge call failed 70 L3 texts, against 3 L1 and 2 L2 texts.
- The confirmation call cleared 42 of them.
- L3 texts add contrastive scope ("use for …, not for …"), which the judge more often read as changing the tool's scope.
- A reverted tool keeps its original description in that library only. So L3 changes 28 fewer tools than the controls. This asymmetry works against L3 and is reported, not corrected.

**Leakage audit** (word 5-grams shared with a request, excluding those already in the original description):

| Library | With UTRB-v1 requests | With confirm3 requests | With O requests |
|---|---:|---:|---:|
| L3 | 0 | 0 | 2 |
| L1 | 2 | 1 | 3 |
| L2 | 5 | 3 | 4 |

**Notes on the leakage counts:**
- None of these shared 5-grams occurs in a request shown to the optimizer for that tool (checked).
- They are generic phrases that also appear in some other request, for example:
  - L3: "latitude and longitude coordinates for", "search suggestions for the query";
  - L1 / L2: "is the standard deviation of", "the next set of results" (the latter is in the schema).
- The L1 and L2 overlaps arise without any request input, so they are of the same kind.

**Prompt length** (UTRB-v1, mean Qwen2.5 tokens per item):

| Library | Mean tokens | Change |
|---|---:|---:|
| L0 | 879 | — |
| L3 | 938 | +6.8% |
| L1 | 960 | +9.2% |
| L2 | 952 | +8.3% |

**Coverage on UTRB-v1** (L3):
- A modified tool appears among the candidates of **1,601 of 2,840 items** (56%; 565 of 568 requests at some K).
- It is the gold in 230 items.

## 4. Representative before / after descriptions

These are the first three tools in selection order that were modified in all three libraries (verbatim):

**`searchentries`** — original: *"Search for entries with various filters in the query."*
- **L1:** "Purpose: Search for entries using filters in the query. Use when: Filtering by language or grammatical traits, sense count, or inflections, and paging or sampling results. Inputs: Optional analyzed (analyzer or exact matches), morph, monosemous and polysemous booleans; language code, gender, number and part of speech; 1-indexed page and random sample size."
- **L2:** "Search for entries using optional query filters, including language code, grammatical gender and number, and part of speech. Choose analyzer-based or exact matching, search headword inflections when available, and restrict results to monosemous or polysemous entries. Supports 1-indexed result pages and a requested number of randomly sampled results."
- **L3:** "Searches linguistic entries with query filters for language, part of speech, grammatical gender and number, and monosemy or polysemy. Supports analyzer-based or exact matching, optional matching in headword inflections, paginated results, and random sampling; use for lexical entry lookup rather than general web or catalog searches."

**`youtube_search`** — original: *"Searches for YouTube videos based on a keyword and various optional parameters."*
- **L1:** "Purpose: Searches for YouTube videos using a keyword. Use when: The user wants YouTube video results, optionally localized and sorted by time period. Inputs: query is the keyword; optional country and lang set result country and language (defaults us and en); optional order_by selects last_hour, today, this_week, this_month, or this_year (default this_month)."
- **L2:** "Searches YouTube for videos based on a keyword query. Optional country and lang parameters set the country and language codes for the search results, defaulting to 'us' and 'en'. Optional order_by controls result sorting by time period: 'last_hour', 'today', 'this_week', 'this_month', or 'this_year', with 'this_month' as the default."
- **L3:** "Searches YouTube videos by keyword query, with optional country and language codes (defaults 'us', 'en') and recency ordering via order_by: 'last_hour', 'today', 'this_week', 'this_month' (default), or 'this_year'. Use for YouTube video results, not search-term suggestions, general web searches, social posts, or audio track retrieval."

**`searchstation`** — original: *"Search for radio stations based on a provided keyword."*
- **L1:** "Purpose: Search for radio stations using a keyword. Use when: Finding stations by station name or country name, with optional pagination and result ordering. Inputs: keyword (search term); optional limit (items per page, default 10), order (ASC or DESC, default ASC), and page (results page number, default 1)."
- **L2:** "Search for radio stations using a keyword that may be a station name or country name. Returned results can be paginated by choosing a page number (default 1) and the number of items per page (default 10), and sorted in ascending (ASC, default) or descending (DESC) order."
- **L3:** "Search for radio stations using a keyword that can be a radio station name or a country name. Optionally set the results page, items per page (default 10), and ascending (ASC) or descending (DESC) order. Use only for radio-station searches, not for movies, TV shows, news, blogs, pageants, or apps."

**What the three libraries share and how they differ:**
- All three add the parameter semantics that the original 12-word descriptions omit.
- Only L3 adds exclusions, and those come from its confusers.
- Default values such as `us` / `en` and `test@gmail.com` in one email-validation tool are copied from the public dataset schemas. They are not request content.

## 5. Optimization workload and cost

| Item | Value |
|---|---|
| Task-model forward passes for error mining | 5,834 (base on O, joint), 229 s |
| Optimizer calls | 891 (L3 214, L1 203, L2 202, judge 197, judge confirmation 75), 2,009 attempts (22 calls failed after retries, all `ThrottlingException`) |
| Optimizer tokens | 6,083 input + 421,452 cache-write input + 927,230 output (mostly reasoning) |
| Wall time | 542 s (20 concurrent tool pipelines) |
| Estimated cost | **$17.06** generation + $0.57 smoke tests = **$17.63** (K3 list prices as a proxy for K3.1; not billing) |
| Per optimized tool | ≈ $0.085 for all three libraries (≈ $0.03 for L3 alone) |

**Not changed by any library:** tool names, tool_ids, parameters, permissions, labels, candidate sets and order, the prompt, the parser and decoding. `s1d_render.py` asserted this for every item.

**Semantic preservation was checked automatically** (rule checks plus a two-call LLM judge). **There was no human validation.**
