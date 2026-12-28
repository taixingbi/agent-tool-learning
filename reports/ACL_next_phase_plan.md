# Paper 1 ACL extension — next-phase plan

**Decision:** D-106. **Date:** 2026-12-28. **Recommendation:** CONDITIONAL GO for **further Tier 1 execution** ([ACL4_research_decision.md](ACL4_research_decision.md)).

## Session A: Tier 1 execution (GPU; about 3–4 GPU-h primary, about 6 with seeds)

**Preconditions (owner):**
- gpu-node-2 rebooted and healthy, or another GPU explicitly authorized;
- the Hugging Face token refreshed, or anonymous download used.

| Step | Work | Gate / stop rule |
|---|---|---|
| A0 | node gate: `nvidia-smi`, no Xid in this boot, 60 s burn < 85 °C, disk > 50 GB; copy the code and the frozen ACL-1 inputs; verify sha256 against `results/ACL1_freeze.json` | any failure stops the session's GPU work |
| A1 | Granite M0: vLLM serve; `pt_eval.py` joint + forced on `acl1/eval.jsonl`; joint on `acl1/dev.jsonl` | the invalid-output rate is reported, not tuned |
| A2 | Granite M3 / M4 SFT (seed 42), final step 250; memory fallback 1 × 16 only on OOM | > 85 °C sustained or any Xid: stop |
| A3 | Granite M3 / M4 inference (joint + forced) | — |
| A4 | Qwen M0 / M3 / M4 on ACL-1 (train + inference) | — |
| A5 | Granite M2 (transferred P3) inference | — |
| A6 | seed 43 for M3 / M4 (both families), if time allows; M5 optional | — |
| A7 | `acl2_analyze.py` once, on the complete arms; report the P1–P6 classes and the GO / CONDITIONAL GO / NO-GO outcome as registered | no reanalysis with a changed specification except as a labelled amendment |

## Session B: writing (no compute; can run in parallel with A)

1. **SDT reframing.** Propensity = criterion; discrimination = sensitivity. Cite the 2026 LLM-SDT and call-propensity work (ACL-0 annex).
2. **Address the contrary literature.** JTPRO, PA-Tool and Trace-Free+ (input-side gains); ToolRL and Tool-N1 (RL > SFT). Scope the claims.
3. **Port to the official ACL LaTeX template** (it needs a TeX installation or Overleaf, owner's choice). Write an 8-page main text, a Limitations section and double-column appendices.
4. **Integrate the ACL-3 corrections:**
   - the UTRB-v1 family-track leakage;
   - the strict-subset transfer results (exploratory);
   - the hard-negative two-axis observation (exploratory).
5. **Fill in the Responsible NLP checklist:** total compute including non-final runs; per-split sizes; AI-assistant disclosure.

## Session C: Tier 2, after A (CPU mapping + about 1–3 GPU-h)

1. **BFCL single-turn** (simple / multiple / irrelevance / live). Map items to one-of-K or NO_CALL; exclude parallel / multi-call items by a registered rule; score names only.
2. **When2Call (test split)** for CALL vs NO_CALL. Our training uses When2Call *train* NO_CALL rows, so run a request-level overlap audit first.
3. **MetaTool / ToolE** for awareness plus similar-choice selection.
4. **Contamination audit with `acl3_leakage.py`,** extended to each benchmark. Preregister before inference.

## Session D: Tier 3 (needs API approval for strong reflectors)

1. corrected-template GEPA, 2 seeds, a stronger reflector, matched budget;
2. JTPRO-style joint instruction + description optimization;
3. a model-specific optimizer for Granite;
4. NO_CALL prevalence shift (π ∈ {0.1 … 0.9}) on ACL-1 outputs (CPU);
5. ablations (K, density, LoRA rank, data size) and ≥ 3 seeds for the headline SFT arms.

## Out of scope throughout

- Paper 2 and Paper 3;
- N9 (paused);
- any reuse of confirm2 / confirm3 for new methods;
- human annotation, unless the owner reverses D-105.
