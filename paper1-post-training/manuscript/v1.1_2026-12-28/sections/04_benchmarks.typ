#import "../lib.typ": *
= Benchmark and Dataset Construction <sec:data>

== Sources

All items derive from public single-decision tool-calling data:
- xLAM function-calling data and its irrelevance extension @liu2024apigen @lin2025hammer;
- When2Call @ross2025when2call;
- Glaive function-calling v2 @glaive2023functioncalling;
- BFCL @patil2025bfcl, for held-out request families.

The licences are CC BY 4.0 and Apache 2.0. We built a registry of 6,444 tools, a pool of about 53k usable single-decision items, and item-level provenance. The raw third-party text is not redistributed; the build scripts, manifests and hashes are (@app:repro).

*NO_CALL construction.* NO_CALL items come in three kinds:
+ *Genuine irrelevance rows.* The source dataset marks the request as having no applicable tool.
+ *Gold removal.* The correct tool is removed from a tool request's candidates and the removal is checked.
+ *Request-matched plausible tools.* The candidates are chosen to look relevant to the request; this construction is used in the hard-negative data (below).

The difference matters: @sec:generalization shows that conclusions about abstention depend on which construction is evaluated.

== Evaluation sets <sec:sets>

We use four evaluation sets with different statuses (@tab:sets). We never pool them, and we never rank methods across them. Every comparison in this paper is made within one set, on identical items.

#figure(
  table(
    columns: (auto, 1fr, auto, auto, 1.25fr),
    align: (left, left, right, right, left),
    thline,
    table.header([*Set*], [*Construction*], [*Items*], [*Requests*], [*Status in this paper*]),
    hline,
    [Paper-1 confirm], [fresh split; tracks: seen 400, unseen 500, NO_CALL 400, held-out family 88, hard distractors 300; mostly $K = 10$], [1,688], [1,688], [sealed; evaluated once for the registered SFT / GRPO replication; later Kimi comparison retrospective],
    [UTRB-v1], [hard-negative evaluation pool; tracks: seen 134, unseen 145, held-out family 142, NO_CALL 147 requests; $K in {5, 10, 20, 50, 100}$; request-matched NO_CALL; distractors mined with BM25 and bge-m3], [2,840], [568], [*development-era, repeatedly inspected*; primary benchmark for all cross-method comparisons and for the S1–S4 screening],
    [confirm2], [fresh; genuine dataset-irrelevance NO_CALL (305 requests); seen 138, unseen 159, held-out neighbourhood 8 requests; $K in {5, dots, 100}$], [3,045], [609], [sealed; evaluated once after a method / protocol freeze; 5 registered contrasts],
    [confirm3], [fresh, built for the prompt-optimization studies; genuine dataset-irrelevance NO_CALL (220 requests); all tool requests seen-tool; $K in {5, dots, 100}$], [2,200], [440], [sealed; evaluated once (E1) after a freeze of arms, thresholds, analysis code and nine contrasts; now spent],
    thline,
  ),
  caption: [Evaluation sets. Items within a request (one per $K$) form one bootstrap cluster. The optimization feedback set O2m (2,026 items / 1,426 requests) and gate set V2g (1,274 / 806) used in the prompt studies are disjoint from each other, from UTRB-v1 and from confirm3: 0 request-id and 0 text overlap.],
) <tab:sets>

*UTRB-v1.* The Unified Tool Routing Benchmark is the only existing pool that covers every axis we need: standard routing, NO_CALL, unseen tools, held-out request families, and candidate counts from 5 to 100 with the same requests at every $K$. Same-protocol predictions exist for every registered model.
- *Exclusions.* We removed the 32 requests that overlap the union of all training data, leaving 568 requests.
- *Annotations.* Items are annotated with distractor density (candidates with bge-m3 cosine $>= 0.70$ to the gold @chen2024bgem3), an ambiguity flag and functional aliases. These are annotations, not exclusions.
- *Not confirmatory.* UTRB-v1 was inspected during method development, so we treat every result on it as screening or descriptive.
- *Two construction properties affect interpretation.* NO_CALL items offer request-matched "plausible" tools, so NO_CALL accuracy measures agreement with that abstention convention. Distractors were mined with BM25 @robertson2009bm25 and bge-m3, which handicaps retrieval routers.

*confirm2.* confirm2 was built after the hard-negative experiments and sealed. It was evaluated once, after a written freeze of methods, thresholds, analysis code and contrasts.
- Its NO_CALL items are genuine irrelevance rows _without_ request-matched plausible tools, a deliberate change from UTRB-v1.
- One request (5 items) was excluded under the frozen rule, leaving 609 eligible requests.

*Paper-1 confirm.* This split was built fresh for the multi-seed replication of SFT and GRPO and sealed before training. It is lexically easy: BM25's top-1 candidate equals the gold on about 94–98 % of standard tool items. Only its 300-item hard-distractor track is lexically hard.

*confirm3* was built and sealed for the prompt-optimization studies, before any skill description was generated (440 requests: 220 seen-tool, 220 NO_CALL; 2,200 items).
- *Independence:* no checkpoint we evaluate was trained on it, and no prompt optimizer read it. An overlap audit found 0 hits on six checks (identifier, exact, template, trigram, TF-IDF, bge-m3 ≥ 0.90) against current-checkpoint training data, the optimization and gate sets, and 45 other project files.
- *Not globally untouched:* its tool requests come from the archived pool that earlier SFT data were drawn from, and its NO_CALL requests from a dataset whose rows were used in an early evaluation. 191 of its 220 tool requests have a gold tool that occurs in SFT's training data.
- *Use:* it was evaluated exactly once, after a written freeze (@sec:e1). It is now spent.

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

The evaluation pool built at the same time became UTRB-v1. Models trained on the hard-negative data therefore share UTRB-v1's NO_CALL convention, an asymmetry we analyse in @sec:generalization.
