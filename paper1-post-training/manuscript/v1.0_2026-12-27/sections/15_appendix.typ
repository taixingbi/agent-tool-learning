#import "../lib.typ": *
= Reproducibility Appendix <app:repro>

== Artifacts

*Released.*
- All code, manifests, registrations, freezes and aggregate results are in the project repository.
- Raw third-party text and model weights are not redistributed. Datasets are rebuilt from their public sources by the build scripts, and checked against the sha256 values in the manifests.
- Per-item predictions are stored locally and hashed in the result files. They contain third-party request text and are not redistributed.

#figure(
  table(
    columns: (1.25fr, 1.6fr, auto),
    align: left,
    thline,
    table.header([*Evidence*], [*Result file (sha256 prefix)*], [*Producing code*]),
    hline,
    [Paper-1 confirm replication], [`results/PT_replication_comparison.json` (`d7946d77`); freeze `PT_R_freeze_r1.json` (`94434b31`)], [`paper1-post-training/eval/`],
    [UTRB-v1, 30 methods], [`results/UTRB_comparison.json` (`81c17c86`); manifest `benchmark/manifests/utrb_v1.json` (`7578d9aa`)], [`paper1-post-training/benchmark/`],
    [confirm2], [`results/PT_confirm2_analysis.json` (`c9e2a76a`); freeze `PT_confirm2_freeze.json` (`7627642e`)], [`paper1-post-training/eval/`],
    [Post-training diagnostics], [`results/PT_N7B_analysis.json` (`4f40533f`)], [`paper1-post-training/eval/`],
    [S1 tool descriptions], [`results/S1_analysis.json` (`94caf989`)], [`skills/s1_*.py`],
    [S2 agent prompts], [`results/S2_analysis.json` (`0ad9967b`)], [`skills/s2_*.py`],
    [S3 transfer], [`results/S3_analysis.json` (`1fbd704d`)], [`skills/s3_*.py`],
    [S4 model-specific], [`results/S4_analysis.json` (`85412934`); prompts `S4_prompts_freeze.json` (`37b32c9f`)], [`skills/s4_*.py`],
    [Unified S1–S4 table], [`results/S4_unified.json` (`a46baaba`)], [`skills/s4_unified.py`],
    [Efficiency], [`results/UTRB_efficiency.json` (`24b15d34`)], [`paper1-post-training/benchmark/`],
    [This manuscript's figures], [`data/figure_data.json`], [`scripts/make_figure_data.py`, `scripts/make_figures.py`],
    thline,
  ),
  caption: [Result files behind every number in the paper. Paths are relative to the repository root, except the manuscript's own files, which are relative to the manuscript directory.],
) <tab:artifacts>

== Registration order

Each input-side study was registered and frozen before any candidate or output existed. The freezes are commits in the project history:
- *S2:* `1caa6d6`, re-issued twice before any prompt was saved (`2ccb28d`, `e43f61b`); results `6836f09`.
- *S3:* `fed7873`; results `af77e86`.
- *S4:* design `e933136`; final prompts frozen before screening `2dd51a2`; results `0857260`.

confirm2's freeze was written and committed before any confirm2 output existed.

== Environment

*Hardware and serving.*
- *Training:* LoRA on one NVIDIA RTX 3090 (24 GB).
- *Inference:* vLLM 0.17.1, fp16, prefix caching, greedy decoding with at most 32 new tokens.
- *Models:* Qwen2.5-1.5B-Instruct and Qwen2.5-7B-Instruct, pinned to fixed revisions.
- *Frontier model:* Kimi K3.1, through a managed API.

*Statistics and figures.*
- Statistical code is pure Python and NumPy, with fixed bootstrap seeds.
- The figures need matplotlib ≥ 3.8; the PDF is compiled with the `typst` Python package 0.15.2 (`requirements-manuscript.txt`).

*Rebuilding the manuscript* (no model access is needed):
```
python  paper1-post-training/manuscript/v1.0_2026-12-27/scripts/make_figure_data.py
python  paper1-post-training/manuscript/v1.0_2026-12-27/scripts/make_figures.py
python -c "import typst; typst.compile('main.typ', output='main.pdf')"
```

== Prompts

*P0 (default system prompt, 81 tokens):*
#block(inset: (left: 1em), text(size: 9pt)["You are a tool router. You receive a user request and a list of available tools. Decide whether one of the available tools should be called to handle the request. If yes, answer with exactly that tool's name. If none of the tools is appropriate, answer NO_CALL. Do not answer the request, do not explain, and do not write arguments: output only one tool name or NO_CALL."])

*Q1 (7B self-optimized one-shot rewrite, 94 tokens):*
#block(inset: (left: 1em), text(size: 9pt)["Always choose the most precise matching tool. If multiple tools seem suitable, select the one with the closest match. Prioritize exact matches over similar-sounding tools. Only choose NO_CALL if no tool fits the request at all. Avoid tools with broader or narrower scopes than required. Ensure the selected tool's functionality aligns with the request's intent." + protocol sentence])

*Q2 (7B self-optimized concise skill, 70 tokens):*
#block(inset: (left: 1em), text(size: 9pt)["Always choose the most precise fitting tool. If no tool fits, answer NO_CALL. Avoid choosing similar but differently scoped tools. Refrain from selecting unrelated tools. Ensure the answer is exactly one listed tool name or NO_CALL." + protocol sentence])

The S1 libraries and the S2 prompts are in the repository (`paper1-post-training/skills/`).

== Metric definitions

- *Denominators.* Joint accuracy counts all items. NO_CALL accuracy and the unnecessary-call rate count NO_CALL items. Correct tool, wrong tool, missed call and forced choice count tool items.
- *Call rate.* The share of all items with a candidate call.
- *Call-score AUROC.* Computed over all items, with tool items as positives.
- *Fixed / broken counts.* Counts of items whose joint outcome changes from wrong to right, or from right to wrong, between two arms on identical items.
