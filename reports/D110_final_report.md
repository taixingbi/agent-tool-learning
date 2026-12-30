# D-110 final report: ACL generalization and robustness extension

**Date:** 2026-12-29 (ET).

**Session:** 18:06 to about 23:55 ET.

**Decision:** **GO for ACL manuscript preparation with narrowed claims** (`D110_research_decision.md`).

## Summary

| Phase | Status | Outcome |
|---|---|---|
| A: independent benchmark | **done** | API-Bank level-1 (MIT; independent provenance), routing-only adaptation with gold-removed NO_CALL. **H1 supported, H2 supported, H3 partially supported** in all three families (H3: 2 / 3). The first API-Bank test evaluation was invalid (duplicate ids → wrong prompts); it was rebuilt and re-evaluated once, and this is disclosed (A3) |
| B: third family at 7B | **done** (one seed) | OLMo 2 7B Instruct (Llama 3.1 is gated). The D-107 LoRA recipe was unchanged: BF16, no quantization, 83 min per arm. **H1 and H2 replicate** on API-Bank and ACL-7; H3 holds on API-Bank and is inconclusive on ACL-7 |
| B: fresh holdout | **done** | ACL-7: 240 fresh internal requests (207 after the semantic-duplicate rule), CALL plus gold-removed NO_CALL. H1 and H2 supported in all families; H3 partially supported (2 / 3) |
| C: full FT vs LoRA | **done, exploratory** | Qwen 1.5B: all 1.54 B parameters trained (Adafactor, lr 1e-5 fixed, 1 seed). The hard-negative missed-call cost, matched-rate gap and reversal **also occur under full FT**, so they are not LoRA-specific (exploratory) |

## Key numbers

**API-Bank (Qwen / Granite / OLMo):**
- **SFT + τ − base + τ:** +11.8 / +12.5 / +11.8.
- **HN − SFT missed calls:** +32.8 / +8.9 / +23.8.
- **HN − SFT at a matched call rate:** −9.0 / −6.3 / −4.6.

**ACL-7 (same order):**
- **SFT + τ − base + τ:** +8.9 / +10.0 / +13.8.
- **HN − SFT missed calls:** +25.2 / +20.2 / +22.7.
- **HN − SFT at a matched call rate:** −10.6 / −10.5 / −11.9.

**Hidden regression vs base:** hard-negative SFT matches or beats the base on joint accuracy while losing 12–29 points of CALL accuracy, in 5 of 6 cells.

**Reversal:** standard SFT is ahead at 10 % NO_CALL in 6 / 6 cells. Hard-negative SFT is ahead at 90 % in 4 / 6. On ACL-7 the reversal arises only on hard candidate lists.

## Infrastructure

| Item | Record |
|---|---|
| Node | gpu-node-1 only; gpu-node-2 never contacted |
| Windows (`results/D110_windows.json`) | `d110_w1` 3 h 44 min 48 s (evaluations + OLMo training), `d110_w2` 45 min 56 s (Phase C), `d110_w3` 12 min 32 s and `d110_w4` 11 min 48 s (API-Bank re-evaluation) |
| Total downtime | **4 h 55 min 4 s** |
| Pre-window checks | the service was idle before every window (0 running, 0 waiting, 0 connections); argv recorded |
| Restoration (verified) | HTTP 200; Qwen2.5-7B-Instruct with 4096 context; test inferences "4" and "Paris"; GPU memory 20,205 MiB; 0 Xid; no leftover processes; argv identical |
| Hardware | peak 76 °C; no hardware stop |
| Excluded | no paid or cloud resources; no Bedrock |
| Model weights | the OLMo weights and all adapters remain on the node and are not committed |

## Integrity and deviations

**A1:** the OLMo training wrapper accepted a completed run whose only failure was the trainer's post-training reload check, which loads the 7B twice and ran out of memory. Recorded before training, and the adapters were sha256-verified and served.

**A2 → A3:** API-Bank duplicate ids.
- **Effect:** the first test evaluation is invalid.
- **Handling:** quarantined; items rebuilt with unique ids; one re-evaluation; disclosed. The calibration split and ACL-7 are unaffected.
- **Side effect:** an uncommitted re-freeze made the OLMo job in `d110_w3` refuse to run (guard working as designed), so a fourth short window was needed.

**Other:**
- Llama 3.1 8B was not used (gated, manual approval; no time spent on access).
- Phase C used Adafactor with fp32 master weights (AdamW does not fit 24 GB) and an untuned learning rate, so it is exploratory.

**Tests:** `tests/test_d110.py` plus the full suite pass. Sensitive-data scans were clean on every commit.

## Deliverables

**Reports:**
- `D110_preregistration.md` (+ `_amendments.md`);
- `D110_independent_benchmark_audit.md`;
- `D110_cross_model_generalization.md`;
- `D110_full_finetuning_vs_lora.md`;
- `D110_statistical_analysis.md`;
- `D110_manuscript_evidence_update.md`;
- `D110_research_decision.md`;
- this report.

**Results:**
- `results/D110_analysis.json`, `D110_phasec.json`, `D110_contamination.json`;
- `D110_freeze.json`, `D110_phasec_freeze.json`;
- `D110_sealed_hashes.json`, `D110_windows.json`.

**Manuscript materials:** `paper1-tool-routing/paper/d110_materials/` (tables and two figures).

**Not modified:** the v2.0 draft and v1.2.

## Final ACL assessment (short)

The answers to the brief's eight questions and the Main-vs-Findings assessment are in `D110_research_decision.md` §1 and §3. In short:
- **Independent benchmark:** strengthens external evidence for H1 and H2.
- **Third family and 7B:** H1 and H2 replicate; family and size are confounded.
- **LoRA:** the hidden regression is not LoRA-specific (exploratory).
- **Reversal:** consistent at low NO_CALL prevalence, construction-dependent at high prevalence.
- **Must narrow:** the "criterion shift only" and "near-miss discrimination gain" claims.
- **Venue:** **Findings is the realistic target; Main is possible** with a hidden-regression-led framing.
- **Not ready yet:** experimental completion is not publication readiness.
