#import "../lib.typ": *
= Robustness and Sensitivity Analysis <sec:robustness>

No human label validation was performed. To test how much the conclusions depend on rule-derived labels and on how the confirmation set was constructed, we re-analysed the stored predictions. There was no new inference, no label was changed, and no new method was evaluated on confirm3.

*Status of these analyses.*
- *Post hoc and exploratory.* The registered results of @sec:confirmation remain primary.
- *Frozen in advance.* The exclusion criteria, noise models and the consequences for each claim were written down, and their code hashed, before any of these analyses was run.
- *Complete reporting.* Every planned subset is reported, including those too small to estimate.
- *Same statistics.* We use the paired request-clustered bootstrap of the confirmation (10,000 resamples, the same seed). Excluded items receive weight zero, so the five $K$-variants of a request are never treated as independent. The full-set analysis reproduces every registered confirm3 estimate exactly.

== Exclusions

*Subsets.* We evaluated the nine confirm3 contrasts on frozen subsets:
- *Ambiguity:* without ambiguous items, or without ambiguous requests.
- *Near-duplicates:* without near-duplicate requests (none exist in confirm3).
- *Semantic neighbours:* without requests semantically close to an earlier project request (cosine 0.85–0.90).
- *Familiar gold:* without tool requests whose gold tool occurs in SFT's training data.
- *Heuristic flags:* without the heuristic label flags of @sec:audit.
- *All flags:* the union of the ambiguity, near-duplicate, semantic-neighbour and heuristic-flag exclusions.
- *Per candidate count and per NO_CALL kind.*

*Infeasible exposure exclusions.* Two exposure-based exclusions are infeasible by construction. Removing archived early-project SFT rows leaves one tool request, and removing NO_CALL rows that were used in an early evaluation leaves 17 NO_CALL requests. Exposure therefore cannot be separated from confirm3 by exclusion.

@tab:sensitivity and @fig:sensitivity summarize the result.

#figure(
  table(
    columns: (2.1fr, 1fr, 1.7fr, 1fr, 1.6fr),
    align: (left, right, right, right, right),
    thline,
    table.header([*confirm3 subset (tool / NO_CALL requests)*], [*Input side: largest upper bound*], [*SFT − base*], [*SFT − base, forced choice*], [*SFT − 7B*]),
    hline,
    [full set, registered (220 / 220)], [+1.41], [+16.18 [+13.91, +18.45]], [+13.91], [+2.73 [+1.05, +4.36]],
    [− ambiguous requests (208 / 218)], [+1.51], [+15.40 [+13.16, +17.62]], [+12.50], [+2.21 [+0.65, +3.72]],
    [− semantic neighbours (173 / 207)], [+2.35], [+15.95 [+13.58, +18.31]], [+13.64], [+2.53 [+0.83, +4.21]],
    [− heuristic label flags (195 / 220)], [+1.77], [+15.56 [+13.30, +17.81]], [+12.62], [+1.55 [+0.05, +3.00]],
    [− all flags (150 / 205)], [+2.61], [+15.40 [+13.11, +17.70]], [+12.53], [+1.76 [+0.30, +3.22]],
    [− familiar-gold tool requests (29 / 220)], [+7.44#super[a]], [+16.31 [+13.33, +19.31]], [+11.72], [+0.32 [−1.60, +2.13]],
    hline,
    table.cell(colspan: 5)[_Hypothetical label noise (share of 500 draws in which the claim holds)_],
    [20 % of requests mislabelled at random], [≥ 0.998 (all six)], [1.00], [0.88], [0.46],
    [10 % mislabelled, only where it hurts the claim], [≥ 0.954 (all six)], [1.00], [1.00], [0.54],
    [smallest number of targeted mislabelled requests that breaks the claim], [9–16], [31], [11], [3],
    thline,
  ),
  caption: [Post hoc sensitivity of the registered confirm3 conclusions (Δ joint accuracy in pp, 95 % CIs; forced choice over tool items).
  - *Claims tested.* Input-side null: upper bound < +3. SFT gain: lower bound > +3. Forced choice: lower bound > +3. SFT − 7B: lower bound > 0.
  - *Noise model.* A mislabelled request swaps the winner on each item where exactly one arm is correct (the worst case per error).
  - #super[a]The error-driven 1.5B prompt P3 (+5.46 [+3.54, +7.44]). The subset is 88 % NO_CALL items, and P3 trades correct-tool accuracy (−9.0) for NO_CALL accuracy (+7.4).

  #status[Post hoc sensitivity; uncorrected.]],
) <tab:sensitivity>

#figure(
  image("../figures/fig12_sensitivity.svg", width: 100%),
  caption: [The nine registered confirm3 contrasts on the full set, without ambiguity and heuristic flags, and without tool requests whose gold tool occurs in SFT's training data (request-clustered 95 % CIs). The dashed line marks the +3 pp minimum meaningful effect. #status[Post hoc sensitivity.]],
) <fig:sensitivity>

*Input-side arms.* The null holds in every flag-based exclusion: every upper bound is below +3 pp, the largest being +2.61.
- *Exception:* the familiar-gold exclusion, where the error-driven 1.5B prompt P3 reaches +5.46 pp [+3.54, +7.44]. That subset keeps all 220 NO_CALL requests but only 29 tool requests, so 88 % of its items are NO_CALL.
- *Same mechanism as elsewhere:* P3's components there are the same as on the full set (NO_CALL +7.4, correct tool −9.0, forced choice −3.5). The positive joint value is P3's shift towards abstaining, weighted by a NO_CALL-heavy mix (@sec:problem).
- *Development benchmark:* the propensity-shifting prompts gain in the same way when its NO_CALL share is raised from 26 % to about 50 %. Their forced choice never improves.

We therefore state the input-side result for the evaluated label mix. The tested methods did not reach +3 pp at confirm3's 50 % NO_CALL share, and never improved discrimination. Their joint effect is a propensity effect whose sign depends on the share of NO_CALL items.

*SFT.* The gain over the base model is stable in every feasible exclusion subset (+15.40 to +16.78 pp, every lower bound ≥ +13.11), including the familiar-gold exclusion (+16.31). It grows with the number of candidates, ranging from +11.14 to +21.36 pp across candidate counts. On confirm2 it is +17.03 on unseen tools and +17.51 on seen tools.

*SFT − 7B.* The registered +2.73 pp falls to +0.32 [−1.60, +2.13] when familiar-gold tool requests are excluded. On confirm2 no difference is detected in any subset, including seen-tool requests (−1.72 [−3.83, +0.40]). By the downgrade rule fixed before the analysis, this contrast is reported as fragile.

== Hypothetical label noise

No estimate of the true label-error rate exists, so we ask how much error would change each conclusion. On the items where exactly one of two arms is correct, a mislabelled request swaps the winner. This is the worst case per error; a milder variant, in which neither arm's answer is correct, is reported in the supplementary material.

*Random noise.*
- *SFT gain:* with 20 % of requests mislabelled at random, the mean SFT − base is +9.7 pp, and the lower bound stays above +3 pp in every draw.
- *Input-side nulls:* they hold in at least 99.8 % of draws at the same rate.
- *SFT − 7B:* it holds in 81 % of draws at 10 % noise and in 46 % at 20 %.

*Targeted errors.*
- *SFT gain:* targeted errors would have to hit 31 requests (7 %), each chosen to favour the base model, to bring the SFT lower bound to +3 pp.
- *Input-side nulls:* 9–16 targeted requests (2–4 %) would lift an input-side upper bound to +3 pp. A set of 440 requests cannot exclude a small, targeted label bias against the prompt arms.
- *SFT − 7B:* three targeted requests (0.7 %) remove its significance.

*Where SFT − 7B comes from.* On confirm3, SFT wins 128 and the 7B 68 of the 196 items on which exactly one is correct. The net advantage lies entirely on tool items: 7B wrong tool 54 vs SFT 22, and 7B missed call 35 vs SFT 7. These are the decisions that turn on whether the rule-derived gold is the only acceptable tool, and whether the request truly needs one.

== Propensity bounds

To bound how much of SFT's gain a threshold could explain, we re-thresholded the base model's exact call score on confirm3 itself. This is a post hoc bound, not a method: the threshold is optimistic by construction.
- *Matched to SFT's call rate,* the base model reaches 79.09 % joint accuracy.
- *At the threshold that maximizes its confirm3 accuracy,* it reaches 79.36 %, against SFT's 92.91 %. SFT stays +13.55 pp [+11.36, +15.64] ahead, so a threshold recovers 2.6 of the 16.2 pp.

The same bound for the 7B leaves SFT +2.45 pp [+0.77, +4.05] ahead. The SFT − 7B difference is therefore not a threshold artifact either: it is a tool-item difference, and that is where it depends on the labels.

== Why a frozen threshold helped on one set and hurt on another

A threshold on SFT's call score, frozen before confirm2 was evaluated, added +3.4 pp there and cost −2.1 pp on confirm3. The documented score distributions account for this (@tab:shift).
- *Tool side:* SFT's tool-item scores are nearly identical across sets, so the threshold turns a similar share of tool items into missed calls.
- *NO_CALL side:* the sets differ sharply.
  - On confirm2, whose NO_CALL items include the source's own unsuitable tools, 10.8 % of NO_CALL items lie above the threshold, and removing those calls pays.
  - On confirm3, which offers no such tools, raw SFT already abstains on 94.8 % of NO_CALL items. Only 1.5 % remain above the threshold, and the cost on tool items dominates.

#figure(
  table(
    columns: (1.9fr, auto, auto, auto),
    align: (left, right, right, right),
    thline,
    table.header([*SFT with the frozen threshold*], [*UTRB-v1*], [*confirm2*], [*confirm3*]),
    hline,
    [NO_CALL share of items], [26 %], [50 %], [50 %],
    [tool items below the threshold (become missed calls)], [11.3 %], [11.8 %], [13.3 %],
    [NO_CALL items above the threshold (calls the threshold removes)], [71.4 %], [10.8 %], [1.5 %],
    [raw SFT NO_CALL accuracy], [13.1], [75.9], [94.8],
    [source-offered tools among NO_CALL candidates (mean)], [0], [2.0–2.6], [0],
    [median maximum request–candidate cosine, NO_CALL items], [0.62], [0.51], [0.45],
    [Δ joint, thresholded − raw SFT (pp)], [+0.39], [+3.45], [−2.14],
    thline,
  ),
  caption: [Score and construction statistics behind the frozen threshold's reversal (threshold $tau = 2.868$ on the top-20 call score). #status[Descriptive; post hoc.]],
) <tab:shift>

These are documented differences. That NO_CALL construction _causes_ them is a hypothesis: the sets also differ in source dataset, language mix and tool familiarity, and construction was not manipulated in isolation.

== Summary of claim strength

@tab:claims gives the final strength of each claim after these analyses.

#figure(
  table(
    columns: (2.2fr, 1fr),
    align: (left, left),
    thline,
    table.header([*Claim*], [*Strength after sensitivity analysis*]),
    hline,
    [The evaluated input-side methods did not improve tool discrimination], [strong],
    [They did not reach +3 pp joint accuracy at the evaluated 50 % NO_CALL mix], [strong; joint effects depend on the label mix],
    [SFT improves the 1.5B router substantially], [strong],
    [SFT's gain is mainly discrimination, not propensity], [strong],
    [SFT outperformed GRPO in this setting; GRPO after SFT moved the call decision], [strong within the tested reward, model and budget],
    [Frozen thresholds do not transfer across NO_CALL constructions], [strong observation; causal account a hypothesis],
    [The fine-tuned 1.5B exceeded the prompted 7B on confirm3], [weak: report as "at least matched"],
    thline,
  ),
  caption: [Final strength of each claim. Every row also rests on rule-derived labels without human validation, one model family and single-decision routing. #status[Synthesis.]],
) <tab:claims>
