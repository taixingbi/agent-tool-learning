#import "../lib.typ": *
= Dataset Construction <sec:data>

== Sources

All items derive from public single-decision tool-calling data:
- xLAM function-calling data and its irrelevance extension @liu2024apigen @lin2025hammer;
- When2Call @ross2025when2call;
- Glaive function-calling v2 @glaive2023functioncalling;
- BFCL (Berkeley Function-Calling Leaderboard) @patil2025bfcl, for held-out request families and irrelevance rows.

The licences are CC BY 4.0 and Apache 2.0. We built a registry of 6,444 tools, a pool of about 53k usable single-decision items, and item-level provenance. The raw third-party text is not redistributed; the build scripts, manifests and hashes are (@app:repro).

*NO_CALL construction.* NO_CALL items come in three kinds:
+ *Genuine irrelevance rows.* The source dataset marks the request as having no applicable tool. Depending on the source, the candidate list may include the tools that the source offered with the request.
+ *Gold removal.* The correct tool is removed from a tool request's candidates, and the removal is checked.
+ *Request-matched plausible tools.* The candidates are chosen to look relevant to the request; this construction is used in the hard-negative data (below).

@sec:confirmation and @sec:robustness show that conclusions about abstention depend on which construction is evaluated.

== Evaluation sets <sec:sets>

We use four evaluation sets with different statuses (@tab:sets). We never pool them, and we never rank methods across them. Every comparison in this paper is made within one set, on identical items.

#figure(
  table(
    columns: (auto, 1fr, auto, auto, 1.25fr),
    align: (left, left, right, right, left),
    thline,
    table.header([*Set*], [*Construction*], [*Items*], [*Requests*], [*Status in this paper*]),
    hline,
    [Paper-1 confirm], [fresh split; tracks: seen 400, unseen 500, NO_CALL 400, held-out family 88, hard distractors 300; mostly $K = 10$], [1,688], [1,688], [sealed; evaluated once for the registered SFT / GRPO replication; later frontier comparison retrospective],
    [UTRB-v1], [hard-negative evaluation pool; tracks: seen 134, unseen 145, held-out family 142, NO_CALL 147 requests; $K in {5, 10, 20, 50, 100}$; request-matched NO_CALL; distractors mined with BM25 and bge-m3], [2,840], [568], [*development-era, repeatedly inspected*; primary benchmark for all cross-method comparisons and for the input-side screening],
    [confirm2], [fresh; genuine irrelevance NO_CALL (305 requests) whose candidates include 1–7 tools the source offered; seen 138, unseen 159, held-out neighbourhood 8 tool requests; $K in {5, dots, 100}$], [3,045], [609], [sealed; evaluated once after a method / protocol freeze; 5 registered contrasts],
    [confirm3], [fresh, built for the prompt-optimization studies; genuine irrelevance NO_CALL (220 requests) with no source-offered tools; all tool requests seen-tool; $K in {5, dots, 100}$], [2,200], [440], [sealed; evaluated once after a freeze of arms, thresholds, analysis code and nine contrasts; now spent],
    thline,
  ),
  caption: [Evaluation sets. Items within a request (one per $K$) form one bootstrap cluster. The optimization feedback set (2,026 items / 1,426 requests) and gate set (1,274 / 806) used in the prompt studies are disjoint from each other, from UTRB-v1 and from confirm3: 0 request-id and 0 text overlap.],
) <tab:sets>

*UTRB-v1.* The Unified Tool Routing Benchmark is the only pool we have that covers every axis we need: standard routing, NO_CALL, unseen tools, held-out request families, and candidate counts from 5 to 100 with the same requests at every $K$. Same-protocol predictions exist for every registered model.
- *Exclusions.* We removed the 32 requests that overlap the union of all training data, leaving 568 requests.
- *Annotations.* Items are annotated with distractor density (candidates with bge-m3 cosine $>= 0.70$ to the gold @chen2024bgem3), an ambiguity flag (a distractor with cosine $>= 0.80$ to the gold; 465 items) and functional aliases. These are annotations, not exclusions.
- *Not confirmatory.* UTRB-v1 was inspected during method development, so we treat every result on it as screening or descriptive.
- *Two construction properties affect interpretation.*
  - NO_CALL items offer request-matched "plausible" tools, so NO_CALL accuracy measures agreement with that abstention convention.
  - Distractors were mined with BM25 @robertson2009bm25 and bge-m3, which handicaps retrieval routers.

*confirm2.* confirm2 was built after the hard-negative experiments and sealed. It was evaluated once, after a written freeze of methods, thresholds, analysis code and contrasts.
- *NO_CALL construction:* genuine irrelevance rows _without_ request-matched plausible tools, a deliberate change from UTRB-v1. Every NO_CALL item does, however, include between one and seven of the tools that the source dataset offered with the irrelevant request.
- *Exclusion:* one request (5 items), a near-duplicate of a training request, was excluded under the frozen rule, leaving 609 eligible requests.

*Paper-1 confirm.* This split was built fresh for the multi-seed replication of SFT and GRPO and sealed before training. It is lexically easy: BM25's top-1 candidate equals the gold on about 94–98 % of standard tool items. Only its 300-item hard-distractor track is lexically hard.

*confirm3* was built and sealed for the prompt-optimization studies, before any description or prompt was generated (440 requests: 220 seen-tool, 220 NO_CALL; 2,200 items).
- *Independence:* no checkpoint we evaluate was trained on it, and no prompt optimizer read it. An overlap audit found 0 hits on six checks (identifier, exact, template, trigram, TF-IDF, bge-m3 cosine ≥ 0.90) against current-checkpoint training data, the optimization and gate sets, and 45 other project files.
- *Not globally untouched:* its tool requests come from the archived pool that earlier SFT data were drawn from, and its NO_CALL requests from public irrelevance rows used in an early evaluation.
- *Familiar tools:* 191 of its 220 tool requests (87 %) have a gold tool that occurs as a gold in SFT's training data.
- *NO_CALL composition:* 203 dataset-irrelevance requests (some non-English) and 17 project-generated direct-answer requests. None includes any source-offered tool.
- *Use:* it was evaluated exactly once (@sec:confirm3). It is now spent: no further method will be evaluated on it.

== Automated data-quality audit <sec:audit>

No human label validation was performed: the research owner decided not to conduct human annotation. Instead, we ran an automated audit of the three request-clustered sets and of every stored prediction file. @tab:audit summarizes it; the full audit is in the supplementary material. We separate four kinds of evidence:
+ *Structural label correctness.* Verified exactly.
+ *Semantic label validity.* Only flagged by heuristics, never established.
+ *Independence from the evaluated checkpoints.* Verified for the audited overlap types.
+ *Historical exposure.* Recorded, but only partly checkable.

#figure(
  table(
    columns: (1.7fr, auto, auto, auto),
    align: (left, right, right, right),
    thline,
    table.header([*Check*], [*UTRB-v1*], [*confirm2*], [*confirm3*]),
    hline,
    table.cell(colspan: 4)[_Structural (all pass)_],
    [labels well formed; single gold among candidates; names and ids unique per item; all five $K$ per request], [all], [all], [all],
    [gold position uniform ($chi^2$, df 4; 0.05 critical value 9.49)], [4.41], [2.63], [2.50],
    [stored prediction files complete, unique and hash-verified], [62], [18], [10],
    hline,
    table.cell(colspan: 4)[_Semantic heuristics (flags, not judgements)_],
    [ambiguity flag: items / requests], [465 / 93], [207 / 62], [62 / 14],
    [tool requests whose gold is never the embedding top-1 among candidates], [92 / 421], [35 / 305], [25 / 220],
    [NO_CALL items: median maximum request–candidate cosine], [0.62], [0.51], [0.45],
    hline,
    table.cell(colspan: 4)[_Independence and exposure_],
    [requests overlapping evaluated checkpoints' training data], [0], [1 (excluded)], [0],
    [near-duplicate request pairs within set (cosine $>= 0.95$ or 5-gram Jaccard $>= 0.5$)], [2], [0], [0],
    [tool requests with a gold tool that occurs in SFT training], [250 / 421], [129 / 305], [191 / 220],
    thline,
  ),
  caption: [Automated data-quality audit (no inference, no labels changed). Embedding heuristics use the stored bge-m3 embeddings of requests and tools. The confirm2 overlap is the request excluded under its frozen rule. Automated checks cannot establish that rule-derived labels match human judgement. #status[Post hoc audit.]],
) <tab:audit>

*What the audit shows.*
- *No structural defect.* No label, gold placement, identifier, candidate-count set, candidate ordering or prediction file was defective.
- *Independence:* no confirm3 or UTRB-v1 request overlaps the training data of an evaluated checkpoint.
- *A measurable construction difference.* The NO_CALL constructions differ: UTRB-v1's NO_CALL candidates are closest to the request, and confirm3's are furthest. We use this documented difference in @sec:robustness.
- *Heuristic label flags.* They mark 11–22 % of tool requests as possibly debatable. We use them as exclusion criteria in the sensitivity analyses. They do not establish that any label is wrong.

== Training data

*Base training split.* The SFT and GRPO training data come from the training region of the pool:
- SFT: 8,000 rows (standard 3,600, similar-distractor 1,200, dataset NO_CALL 2,000, checked gold-removal NO_CALL 1,200; $K in {5, 10, 15, 20}$);
- GRPO prompt pool: 3,000 disjoint rows with the same mix;
- dev: 837 items for selection.

The training data have 0 exact, 0 template and 0 near-duplicate overlap (word-trigram Jaccard $>= 0.6$) with any evaluation split.

*Hard-negative data.*
- *Requests.* Training-region requests only.
- *Candidates.* Mined at $K$ from 5 to 100 with a semantic (bge-m3 nearest tools), lexical (BM25) and random mix.
- *NO_CALL.* NO_CALL items offer request-matched plausible tools.
- *Held-out families.* Four tool clusters (1,084 tools) were withheld entirely.

The evaluation pool built at the same time became UTRB-v1. Models trained on the hard-negative data therefore share UTRB-v1's NO_CALL convention, an asymmetry we analyse in @sec:confirmation.
