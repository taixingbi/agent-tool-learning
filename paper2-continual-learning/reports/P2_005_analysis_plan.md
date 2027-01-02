# P2-005 analysis plan: memory from verified self-correction

Registered on 2027-01-02, before any model answered a development or evaluation request. Start 08:47, end 16:47.

## Question

Does a frozen Qwen2.5-7B (4-bit) make fewer wrong **first** tool calls when it sees its own earlier, approved corrections?

No training of any kind. No distillation. One model. Single-turn requests.

## Simulated reviewer

The benchmark label plays the person who says "this answer is wrong" and "this correction is right". It never gives the right call, a parameter name or a value. No person has reviewed anything. This is neither human feedback nor automatic verification, and every stored record says so.

## Sets

| Set | Requests | Use |
|---|---|---|
| Collection | 1,120, in the order Qwen 7B first answered them (P2-001 to P2-004) | Source of the bank; sequential run |
| Development | 152, from P2-004's unused S4; known templates only | Choice of memory format |
| Evaluation | 409 new, 77 templates, seed 70001 | Final results |

Evaluation requests by origin, fixed before any output:

| Setting | Requests | Templates | Meaning |
|---|---|---|---|
| Seen template | 153 | 24 | Same kind of request as in the collection set, other values |
| Unseen template | 39 | 4 | Same family, new wording and structure |
| Unseen family | 67 | 15 | Families B4, H08, X1, D3: removed from the collection set |
| Unseen tools | 78 | 12 | `orders` tools: removed from the collection set |
| Control | 72 | 22 | Families in which Qwen 7B almost never failed before |

Evaluation requests were dropped if their text was in the collection, development or Paper 1 sets, if their reference call equals one in the collection set, or if they share 90% of their words with a collection request. Two families therefore have no seen-template requests (H04 with expenses, H1).

The families with many failures are over-represented, so accuracy levels do not describe an ordinary mix.

## Collection

Each rejected first answer gets up to four repair attempts (temperature 0.7) with P2-004's best practical prompt, R4: suspected parameter **names** with evidence. Names come from comparing with Mistral's stored answer, or, where none is stored (P2-001), with a second answer by Qwen 7B itself. No value from another model is shown. Attempts stop at the first approved one. Earlier R1 and R4 repairs are reused; R6 and R7 never are. Duplicates (same request, wrong call and correction) are removed.

## Arms

| Arm | Text added to the request |
|---|---|
| M0 | none |
| M1 | k random experiences |
| M2 | the k most similar experiences (BGE-small; identifiers, quotes and numbers masked) |
| M3 | as M2, but a tool of the repair must be available, and each kind of mistake appears once |
| M4 | up to six lessons derived by rule from at least two approved repairs each, for available tools |
| M2x | as M2, without experiences from the request's own family |
| M2@n | as M2, with only the first n experiences (10, 25, 50, 100) |

k (2, 3 or 4) and the place of the memory (before or after the request) are chosen on the development set by M2's accuracy; ties go to the shorter prompt. Greedy decoding, same tools, parser and checker. Nothing is retrieved with a label.

**Order of work:** M0, M1, M2, M2x, M3, M4, M2@50, @25, @10, @100, sequential run. What does not run is reported as not run.

## Hypotheses and decisions

"Related" means the seen-template and unseen-template settings together (192 requests, 28 templates). All comparisons are paired; intervals resample templates (10,000 draws).

| | Comparison | Population | Interval |
|---|---|---|---|
| **H1** (primary) | M2 − M0, first-attempt accuracy | related | 97.5% |
| **H2** (primary) | M2 − M1 | related | 97.5% |
| H3 | M2 − M0, repeated failures | related | 95% |
| H4 | M2 − M0, accuracy | control + unseen family + unseen tools | 95% |

A **repeated failure** is a wrong first answer that makes a mistake already in the bank: same tool, same parameter, same kind of change.

| Topic | GO | NO-GO | CONDITIONAL GO |
|---|---|---|---|
| H1 | at least +5 points and interval above 0 | upper end below 5 | interval above 0, gain below 5 |
| H2 | interval above 0 | upper end below 0, or gain not positive with upper end below 5 | – |
| H3 | interval below 0 | lower end above −2 | – |
| H4 | loss of at most 2 points and lower end above −5 | upper end below −2 | loss of at most 2 points, wider interval |
| Cross-family | as H1, on unseen family + unseen tools | as H1 | as H1 |
| Same family | as H1, on seen and unseen templates separately | as H1 | as H1 |

Anything else is INCONCLUSIVE.

**Why these limits.** Five points is the author's proposal: on 192 requests it is about 10 more right answers, large enough to matter beside about 400 added tokens. Two points of loss is also the author's; with 217 requests it can only be shown roughly, hence the second condition.

**Learning curve:** accuracy on all evaluation requests against bank size, with the slope of accuracy on log2(size) from 10 to all experiences, templates resampled. GO if the slope is above 0 with its 95% interval and the last point beats M0; NO-GO if the largest bank is not better than 10 experiences and the interval excludes +1 point per doubling.

**Sequential run:** requests of the collection set in order; each is answered with the repairs of earlier steps only. Compared with the stored answers without memory. Reported separately from the static curve; exploratory, because the format was chosen with knowledge of similar requests.

**Also reported:** right tool; right parameters given the right tool; call or no call; repairs per 100 requests; right answers broken and wrong ones fixed; wrong values copied from an experience; share of retrieved experiences from the same family or with the needed tool; tokens and time; results after removing empty optional fields (P2-004's rule), because memory might only teach that.

## Predictions

1. H1 holds: at least +5 points on related requests.
2. M2 beats M1.
3. Dates do not improve.
4. No gain on unseen families.
5. Accuracy stops growing before the bank is full.

## Threats known in advance

- Requests are generated from templates; seen templates are close relatives of the bank. Only the other settings speak about generalization.
- The reviewer never errs. Real reviewers will.
- Most practical hints used Mistral's answers for parameter names. The corrections themselves are Qwen 7B's.
- I have seen results of Qwen 7B on earlier requests of the same families, and chose the families with that knowledge.

**Safety:** P2-004's guard (free memory, swap, pressure, speed, other GPU jobs); one model at a time; hard stop times.
