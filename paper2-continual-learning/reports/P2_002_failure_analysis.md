# P2-002: why did self-correction fail in P2-001?

**Main finding.** The agent rarely changed its mind, and no silent parameter error was ever repaired. All 23 parameter repairs by the best arm (B3) followed a visible error; of 90 silent parameter errors it repaired **none**.

Every headline number of P2-001 was reproduced from the stored steps: first attempts 62.0%, best single retry 14.7%, same call again 72.7%, label precision 52.0% (49.0% in-house). Numbers are in `results/P2_002_failure_analysis.json`.

## The 346 wrong first attempts

Arm B3 (told what failed, after its own diagnosis):

| Category | Failures | Recovered | Same call again | Tool changed | Parameters changed | Turned into no call | No call turned into a call |
|---|---|---|---|---|---|---|---|
| **All** | 346 | 14.7% (51/346) | 53% | 6% | 18% | 19% | 4% |
| Tool selection | 79 | 13.9% (11/79) | 51% | 20% | 10% | 19% | 0% |
| Parameter grounding | 191 | 12.0% (23/191) | 51% | 1% | 27% | 22% | 0% |
| CALL / NO_CALL | 72 | 22.2% (16/72) | 61% | 0% | 4% | 15% | 19% |
| Invalid format | 4 | 25.0% (1/4) | 50% | 50% | 0% | 0% | 0% |
| Other execution error | 0 | – | – | – | – | – | – |

Arm B3n (told what failed, no diagnosis):

| Category | Failures | Recovered | Same call again | Tool changed | Parameters changed | Turned into no call | No call turned into a call |
|---|---|---|---|---|---|---|---|
| **All** | 346 | 11.0% (38/346) | 68% | 3% | 18% | 1% | 9% |
| Tool selection | 79 | 10.1% (8/79) | 66% | 11% | 23% | 0% | 0% |
| Parameter grounding | 191 | 7.3% (14/191) | 78% | 0% | 22% | 0% | 0% |
| CALL / NO_CALL | 72 | 22.2% (16/72) | 49% | 1% | 6% | 0% | 44% |
| Invalid format | 4 | 0.0% (0/4) | 50% | 25% | 0% | 25% | 0% |
| Other execution error | 0 | – | – | – | – | – | – |

"Invalid format" has only 4 cases. "Other execution error" is empty here because scripted outages were kept apart. In 9% of B3n cases, a missed call became a call.

- **When the agent did change its call, it was often right:** 23 of 62 changed parameters and 12 of 20 changed tools in B3. The bottleneck is getting it to change at all, and for the right reason.
- **Removing the tool (B2)** repaired 29.1% of tool-selection failures (23 of 79), twice as many as B3, but only 1 of 191 parameter failures. It should be used only for the first kind.

## Parameter failures

| What happened at the first attempt | Cases | Repaired by B3 |
|---|---|---|
| The call ran, with a wrong value | 90 | **0** |
| Rejected: does not fit the tool's schema | 63 | 14 |
| Another error | 38 | 9 |

## The agent's diagnosis is poor

- It named "wrong tool" for none of the 79 tool-selection failures. For 41 of them it said no tool was needed.
- It said "no tool needed" for 96 of 191 parameter failures, usually because a wrong result looked complete.
- It sometimes reads an error the wrong way round. The tool reported that `metric` was *unexpected*; the agent concluded that `metric` was *missing*, then happened to drop it.

## The 51 B3 recoveries are not 51 usable examples

| | Count |
|---|---|
| Right according to the hidden label | 51 |
| ... flagged as failures at run time, so a real system would have retried | 44 |
| ... and accepted by the 7B checker | 35 |
| Accepted by the 7B checker in total, including wrong ones | 49 |
| Right only because no tool was called | 11 |

The last group is judged on the action alone. In one case no tool was needed, and the agent called none, but its reply named the wrong category.

## What P2-001 had already told the agent

| Arm | Previous call | Result or error | Diagnosis | Tool removed | Sampling |
|---|---|---|---|---|---|
| B1 | no | no | no | no | temperature 0.7 |
| B2 | no | no | no | always | greedy |
| B3n | yes | yes (first 500 characters) | no | no | greedy |
| B3 | yes | yes | its own | only for "wrong tool" (once in 453) | greedy |

So the history was already there. Missing history cannot explain the weak recovery. What P2-001 did **not** test fairly is repetition: plain retry was sampled, while the history arms were greedy, and greedy decoding favours the same call. P2-002 uses equal sampling for all arms.

## Examples

| Category | Request | First call | B3 |
|---|---|---|---|
| Parameter, repaired | Split a $790.67 bill among 8 people with a 15% tip | `calculate` with "$" signs: could not parse | Same sum without "$" |
| Parameter, not repaired | **Peak** latency over the last 2 hours | `query_metrics` returned the **average** | "No tool needed: the value is 531.57 ms"; still no peak |
| Parameter, not repaired | Add a note to an incident | Empty `severity` rejected | Invented a severity and a status |
| Tool, repaired | Does this expense have a call scheduled? Don't create one | Tried to **book** a call; rejected | Looked up the expense |
| Tool, not repaired | Count the lodging expenses | Listed them with a wrong end date | Same call again |
