# D-113 hidden-regression and trade-off analysis

**Rule (unchanged since D-109):** joint accuracy falls by at most 1 point while accuracy on one class falls by at least 5 points with its interval below zero.

## Verdict

- **On ACL-9, the hidden regression follows the cue.** It appears in every model trained with the cue (S2 and S4) and in none of the balanced models, against the base.
- **On API-Bank, balancing does not remove it for Qwen.** Every fine-tuned Qwen variant built on hard-negative or matched data still loses CALL accuracy there.

## Against the base model, ACL-9 (points)

| Family | Training | Joint | CALL accuracy | NO_CALL accuracy | Hidden? |
|---|---|---:|---:|---:|---|
| Qwen | S2 | +4.8 | −20.3 [−23.9, −16.6] | +29.9 | **yes** |
| | S4 | +8.8 | −7.9 [−11.0, −4.7] | +25.5 | **yes** |
| | S3 | +16.0 | +2.2 [−0.5, +4.8] | +29.8 | no |
| | S5 | +16.7 | +1.3 [−1.5, +4.0] | +32.1 | no |
| Qwen, seed 43 | S4 | +11.2 | −6.2 [−9.4, −3.0] | +28.5 | **yes** |
| | S3 | +16.3 | +0.9 [−1.9, +3.7] | +31.8 | no |
| | S5 | +16.1 | −0.9 [−3.7, +1.8] | +33.2 | no |
| Granite | S2 | +0.4 | −11.0 [−14.3, −7.8] | +11.9 | **yes** |
| | S4 | −0.5 | −10.9 [−14.0, −7.9] | +9.8 | **yes** |
| | S3 | +10.0 | +5.3 [+2.7, +7.9] | +14.8 | no |

Against *standard SFT* instead of the base, one model meets the rule: S5 with seed 43 (joint +3.9, CALL accuracy −6.2 [−8.3, −4.1]). S3 loses 2 to 4 points of CALL accuracy there, below the 5-point limit.

## Missed and false calls by list type, ACL-9 (%)

| Family | Training | Missed, random | Missed, near-miss | False, random | False, near-miss |
|---|---|---:|---:|---:|---:|
| Qwen | S1 | 4.1 | 5.3 | 1.8 | 54.7 |
| | S2 | 53.7 | 6.9 | 0.4 | 34.4 |
| | S4 | 31.3 | 2.8 | 0.6 | 42.7 |
| | S3 | 8.7 | 7.9 | 0.8 | 34.4 |
| | S5 | 8.1 | 10.6 | 1.0 | 29.7 |
| Granite | S1 | 3.5 | 4.1 | 2.8 | 51.0 |
| | S2 | 42.1 | 4.9 | 0.4 | 42.3 |
| | S4 | 41.7 | 2.6 | 0.4 | 46.5 |
| | S3 | 7.5 | 5.5 | 1.0 | 36.4 |

- **The gain is on random lists, with a small cost on near-miss lists.** S3 misses 3 to 5 points more calls than S4 there (Qwen +5.1, seed 43 +4.1, Granite +3.0; all intervals above zero).
- **Against standard SFT, S3 still misses more calls:** +3.5, +4.2 and +2.7 points. Its higher joint accuracy comes from fewer false calls.
- **Requests that need no tool:** S3 falsely calls on 1.3 % (Qwen) and 2.5 % (Granite) of near-miss lists, standard SFT on 12–13 %. S3 and S4 do not differ.
- **Irrelevant requests (37):** S3 against S4 is inconclusive (−0.7 [−4.2, +2.9]; Granite −2.0 [−8.3, +4.5]).

## Simulated NO_CALL share (reweighting only, not deployment)

| Contrast | At 10 % NO_CALL | At 90 % | Crossover |
|---|---:|---:|---|
| S3 − S4, Qwen | +9.5 | +4.9 | none: S3 better throughout |
| S3 − S4, Granite | +15.1 | +6.1 | none |
| S3 − S1, Qwen | −1.8 | +9.3 | 23 % |
| S3 − S1, Granite | −1.1 (n.s.) | +7.1 | 20 % |

If nearly every request needs a tool, standard SFT is at least as good as balanced training.

## Spent sets (descriptive)

- **ACL-7:** same pattern. Missed calls S3 − S4: −9.1, −8.0 (seed 43), −15.1 (Granite). S4 is a hidden regression in Granite; S3 in none.
- **API-Bank:** S3 − S4 is −8.0, −11.9 and −8.8 in missed calls. **Qwen S3 still misses 25.7 % of calls (seed 43: 29.7 %), against 15.3 % (16.8 %) for standard SFT and 9.1 % for the base,** and it meets the hidden-regression rule against both. S5 does the same. Granite S3 matches standard SFT (21.1 against 21.8 %).
- **Reading.** For Qwen on API-Bank there is a second cause of missed calls that is present in S3, S4 and S5. The matched sets share gold-removed and no-tool items that standard SFT did not have. This is a candidate cause and is untested.
