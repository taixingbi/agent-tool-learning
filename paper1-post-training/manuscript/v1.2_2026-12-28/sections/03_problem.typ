#import "../lib.typ": *
= Problem Formulation <sec:problem>

== Single-decision tool routing

An item is a tuple $(q, C, y)$.
- $q$ is a natural-language request.
- $C = {t_1, dots, t_K}$ is an ordered set of $K$ candidate tools, each given by a name and a description.
- $y in C union {"NO_CALL"}$ is the gold decision.

A router maps $(q, C)$ to a single output $hat(y)$, which should be the exact name of one candidate or the string `NO_CALL`. Items are _tool items_ when $y in C$ and _NO_CALL items_ when $y = "NO_CALL"$.

*Candidate counts.* Each request is instantiated at $K in {5, 10, 20, 50, 100}$ with the same gold tool. The distractors are drawn separately at each $K$: about three quarters of the $K = 5$ distractors of a tool request reappear at $K = 10$, but the sets are not nested. The five items of a request share the request text and the gold label, so they form one statistical cluster.

== Outcomes and metrics

Each greedy output is assigned exactly one outcome:
- *correct tool*: $hat(y) = y in C$;
- *correct NO_CALL*;
- *wrong tool*: a different candidate on a tool item;
- *missed call*: `NO_CALL` on a tool item;
- *unnecessary call*: any candidate on a NO_CALL item;
- *invalid*: any output that is neither a candidate name nor `NO_CALL`.

*Joint accuracy* is the share of items with a correct tool or a correct NO_CALL. It is our primary metric. We also report:
- NO_CALL accuracy over NO_CALL items;
- correct-tool accuracy over tool items;
- the unnecessary-call, missed-call and invalid rates;
- the call rate, the share of all items on which a candidate is called.

*Joint accuracy depends on the label mix.* Joint accuracy is the item-weighted mixture $pi dot "NO_CALL accuracy" + (1 - pi) dot "correct-tool accuracy"$, where $pi$ is the share of NO_CALL items. An intervention that trades correct-tool accuracy for NO_CALL accuracy therefore has a joint effect whose sign depends on $pi$. We compare arms only within one set (fixed $pi$), and we report both components alongside joint accuracy.

== Separating call propensity from tool discrimination <sec:decomp>

A change in joint accuracy can come from two sources: the router calls tools more or less often, or it chooses better among tools. We measure each separately.

*Forced choice (discrimination).* On tool items the router must output one candidate. For local models this is enforced by constrained decoding over the candidate names. Forced-choice accuracy measures which tool the model prefers when abstention is not available, independent of its call threshold and of $pi$.

*Call score (propensity).* Let $p_"NO"$ be the probability of the first token of `NO_CALL` at the first output position. The call score is
$ S = log(1 - p_"NO") - log p_"NO" $ <eq:score>
Its AUROC (area under the receiver operating characteristic curve) over tool versus NO_CALL items measures how well the model _separates_ the two classes, independent of where its greedy threshold lies.

*Exact call score.* Earlier studies approximated $p_"NO"$ from the top-20 first-token log-probabilities. That approximation is truncated whenever the token falls outside the top 20, which happens on 35–45 % of 7B items because the model rarely abstains. The 7B self-optimization study (@sec:s4) and the independent confirmation instead read the exact $p_"NO"$, which we write $S^*$, from the full-vocabulary prompt log-probability of the appended token.

*Calibrated threshold.* The router calls iff $S >= tau$ and then outputs its forced-choice tool. $tau$ is fitted on development data only, to maximize joint accuracy (ties go to the smallest $tau$). This gives a baseline that changes _only_ the operating point of the unmodified model.

*Matched call rate.* To ask whether an intervention improves decisions or only moves the threshold, we fit $tau$ on the reference model's development scores so that the reference's call rate equals the intervention's development call rate. We then compare both on the test items.
- If the intervention beats the reference at the same call rate, it has improved the decision.
- If it does not, its effect is reproducible by a threshold.

These tools are standard in selective prediction and calibration @chow1970reject @geifman2017selective @guo2017calibration @zhao2021calibrate. Our contribution is to apply them jointly, and with registered decision rules, to compare optimization levers for tool routing.
