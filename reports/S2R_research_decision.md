# S2 one-window pilot — research decision

**Decision:** D-099.

**Recommendation: NO-GO** for agent-side routing-prompt / routing-skill optimization as a route to better routing on 1.5B routers. This is the registered outcome. The negative result is kept for Paper 1. **No further experiment has been started.**

## 1. Why

**The primary result is negative, not just null.** C1 = P4 − P0 (base, UTRB-v1 joint) = **−2.68 pp [−4.33, −1.02]** (Holm p = 0.005).
- Every agent-side arm lowered base accuracy, from −1.8 to −2.7 pp.
- Every arm lowered SFT accuracy, from −0.9 to −1.5 pp.
- Recovered fraction of the SFT gain: −0.12 to −0.20.

**The NO_CALL gain is propensity, not decision quality.**
- The structured instructions raised NO_CALL accuracy by about 10 pp, but at a matched call rate they are **2.7 pp worse** than simply re-thresholding P0.
- P(call) AUROC did not improve.
- Forced-choice tool discrimination fell by 6 pp.

**More system text alone hurts at this size.** The content-free, length-matched rewrite P2 cost −2.3 pp joint and −3.8 pp forced choice.

**The error-driven loop found nothing to commit.** Two gated rounds, six module edits, zero acceptances. Every NO_CALL-improving edit traded off missed calls or correct-tool accuracy. The single error-driven rewrite (P3) was also below P0.

**Modular organization hurt slightly, at identical content:** −1.09 pp against the flat layout.

The registered NO-GO condition holds: C1's upper bound is below +3 pp, and P4 − P2 does not exclude 0.

## 2. What this means for the papers

**Paper 1 — consolidated finding (screening, development-era benchmark).** At 1.5B, gains in tool routing come from **post-training**: SFT +13.6 pp. Neither side of the frozen-model input delivers:
- **third-party tool descriptions (S1):** no gain; edits redistribute choices;
- **agent-owned instructions (S2):** net harm; the NO_CALL improvement is a propensity shift with discrimination loss.

The paper framing remains empirical. "Post-training dominates input-side optimization for small routers" is now supported by two registered, adequately powered pilots with matched controls. This agrees with Spiegelhalter et al. and When2Tool.

**Paper 2 (continual agent-side skill learning):** its precondition (S2 shows an agent-side effect beyond propensity) is **not met**. **Paper 2 should stay paused.** Pursuing it on 1.5B routers is not scientifically justified by this evidence.

## 3. What is not established (limits of the NO-GO)

- **Larger models:** 7B, Kimi and other frontier routers were not tested. Prompts may help them, as the PRISM / Reinforced Agent results on large models suggest.
- **Excluded arms and optimizers:** GEPA, the iterative whole-prompt P3i, demonstrations, two-call reasoning, the hand-written PNC rule and module ablations were outside the one-window scope.
- **Instruction placement:** shorter instructions, or placing them after the catalogue, were not tested. The P2 result suggests length or position matters for 1.5B models.
- **Confirmation:** confirm3 stays sealed. It is not recommended for this negative result.

## 4. Options (not started; each needs separate approval; none recommended as a priority)

| Option | Cost | Rationale | Recommendation |
|---|---|---|---|
| (a) Re-test P0 / P1 / P2 / P3 on the **shared 7B service** | no downtime, ≈ 40 min of service time, $0 | tests whether the harm is specific to 1.5B (the upgrade question of the brief) | the only option with a clear scientific question; optional |
| (b) Short instruction (≤ 80 tokens) or instruction placed after the catalogue | ≈ 10 min of one window | separates length / position from content | low priority |
| (c) Paper 1 write-up with S1 + S2 as negative results | CPU only | consolidate | **recommended next step** |

**Status unchanged:** N9 and Paper 2 remain paused, and confirm3 remains sealed.

## 5. Integrity

- **Freeze:** the freeze (re-issued twice before any prompt existed, for checker / calibration bugs) and its addendum were committed before the window. The registered analysis ran unchanged.
- **Data isolation:** no UTRB-v1, confirm2 or confirm3 data was shown to the generator; the gate used V2g only.
- **Frozen catalogue:** tool names, descriptions, schemas, labels and candidate order were never modified. The catalogue hashes are verified.
- **Spend and downtime:** Bedrock $1.95 of the $25 cap; downtime 41.2 min of the 60-min limit; the 7B was restored and verified.
