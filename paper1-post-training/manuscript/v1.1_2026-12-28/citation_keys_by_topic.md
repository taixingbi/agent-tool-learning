# Citation keys by manuscript section (Paper 1 v1.0, 2026-12-27)

**Source:** every key below is in [`references.bib`](references.bib) (77 entries) and was verified as described in [`citation_audit.md`](citation_audit.md).

**Concurrent work:** keys marked † are 2026 preprints, some posted in December 2026. Cite them as concurrent work, and use hedged wording.

## Introduction

| Topic | Keys |
|---|---|
| Tool-use LLMs and routing | `schick2023toolformer`, `patil2024gorilla`, `qin2024toolllm`, `patil2025bfcl` |
| Prompt optimization as an alternative to training | `yang2024opro`, `khattab2024dspy`, `agrawal2026gepa` |
| Post-training with RL | `shao2024deepseekmath`, `guo2025deepseekr1` |
| Prompt optimization vs fine-tuning (motivating tension) | `soylu2024bettertogether`, `spiegelhalter2026finetuning`†, `agrawal2026gepa` |
| When not to call a tool | `ross2025when2call`, `huang2024metatool` |

## Related work

### Automatic prompt optimization

| Topic | Keys |
|---|---|
| Instruction search | `zhou2023ape`, `yang2024opro`, `pryzant2023protegi`, `khattab2024dspy`, `opsahlong2024mipro`, `yuksekgonul2025textgrad` |
| Evolutionary methods | `fernando2024promptbreeder`, `guo2024evoprompt` |
| Small models as optimizers (S4: the 7B as its own optimizer) | `zhang2024revisitingopro` |

### Reflective and iterative optimization; agent self-improvement and skills

| Topic | Keys |
|---|---|
| Reflective optimizers | `agrawal2026gepa`, `shinn2023reflexion` |
| Skill optimization | `yang2026skillopt`† (gated single-document edits), `cui2026ergo`† (error-driven decision rules) |
| Agent Skills artifact | `anthropic2025agentskills` |
| Validation gains that reverse on held-out data | `giummarra2026reflective`† |

### Tool-description optimization (S1)

| Topic | Keys |
|---|---|
| Description rewriting | `qu2025draft`, `guo2026tracefree`†, `lu2026docschisel`†, `zhou2026singlerewrite`† |
| Joint and contrastive optimization | `ghoshal2026jtpro`, `bodner2026decision`† |

### Agent-side system-prompt optimization for tool agents (S2)

`zhao2026prism`†, `zhang2026sprig`, `ghoshal2026jtpro`, `yang2026skillopt`†

### Prompt sensitivity, transfer and model-specific prompts (RQ3, S3 / S4)

| Topic | Keys |
|---|---|
| Format sensitivity | `sclar2024formatspread`, `voronov2024mindyourformat`, `mizrahi2024multiprompt`, `zhao2021calibrate` |
| Model-specific prompts and drift | `chen2023mapo`, `wang2026promptbridge`, `lu2026docschisel`† |
| Cross-model transfer | `lesort2026chess`†, `zhang2026sprig`, `qu2025draft` |

### Tool learning, benchmarks and data sources

| Topic | Keys |
|---|---|
| Benchmarks | `schick2023toolformer`, `patil2024gorilla`, `qin2024toolllm`, `li2023apibank`, `patil2025bfcl` |
| Datasets used to build our items | `liu2024apigen` (xLAM-60k), `lin2025hammer` (xLAM-irrelevance-7.5k), `ross2025when2call` (When2Call), `glaive2023functioncalling` (Glaive v2), `patil2025bfcl` (BFCL v4) |

### Tool retrieval and large catalogues

`shi2025toolret`, `gan2025ragmcp`, `kate2025longfunceval`, `dai2026toolsearcher`, `chen2024bgem3`, `robertson2009bm25`

### When to call: abstention and irrelevance (RQ2)

| Topic | Keys |
|---|---|
| Tool abstention | `huang2024metatool`, `ross2025when2call`, `patil2025bfcl`, `lin2025hammer`, `sun2026when2tool` |
| General abstention and self-knowledge | `wen2025abstention`, `kadavath2022know` |

### SFT and RL for tool use (RQ1 / RQ4, contribution 4)

| Topic | Keys |
|---|---|
| Policy-gradient RL | `schulman2017ppo`, `shao2024deepseekmath`, `guo2025deepseekr1` |
| GRPO variants | `liu2025drgrpo`, `yu2025dapo` (dynamic sampling), `xiong2025minimalist` (filtering all-correct / all-wrong groups), `yan2025luffy` (off-policy anchoring) |
| RL for tool calling | `qian2025toolrl`, `zhang2026tooln1`, `dai2026toolsearcher` |
| SFT vs RL | `chu2025sftrl`, `liang2026toolsinsideout`† |

### Hard negatives

| Topic | Keys |
|---|---|
| Retrieval | `karpukhin2020dpr`, `xiong2021ance` |
| LLM side | `liang2026toolsinsideout`† (look-alike → no-call refusals) |

### Calibration and selective prediction (contribution 2)

`chow1970reject`, `geifman2017selective`, `guo2017calibration`, `kadavath2022know`, `zhao2021calibrate`, `sun2026when2tool`

## Methods

| Topic | Keys |
|---|---|
| Models | `qwen2024qwen25` (Qwen2.5-1.5B / 7B-Instruct) |
| Frontier descriptive baseline | `kimiteam2026k3` (Kimi K3 family report). Give the Bedrock model ID for K3.1 in a footnote; no K3.1 report exists |
| Retrieval baselines | `robertson2009bm25` (BM25), `chen2024bgem3` (bge-m3) |
| Training | `hu2022lora` (LoRA), `vonwerra2020trl` (TRL; state the version), `shao2024deepseekmath` (GRPO), `liu2025drgrpo` (unnormalised advantage), `yu2025dapo` (dynamic sampling), `yan2025luffy` (anchoring precedent) |
| Serving | `kwon2023vllm` (vLLM / PagedAttention, prefix caching) |
| Prompt-optimization arms | `pryzant2023protegi` (error-driven rewrite), `agrawal2026gepa` and `yang2026skillopt`† (gated iterative loop), `zhao2021calibrate` (calibrated-threshold control rationale) |
| Data | `liu2024apigen`, `lin2025hammer`, `ross2025when2call`, `glaive2023functioncalling`, `patil2025bfcl` |

## Statistics

| Topic | Keys |
|---|---|
| Bootstrap | `efron1979bootstrap` |
| Request-clustered bootstrap | `field2007clustered` |
| Holm correction | `holm1979simple` |
| Significance practice in NLP / LLM evaluation | `dror2018hitchhiker`, `miller2024errorbars` |
| AUROC | `geifman2017selective`. `hanley1982auc` is verified but held back; add it if AUROC needs a reference |

## Discussion and limitations

| Topic | Keys |
|---|---|
| Concurrent overlapping work, discussed explicitly | `spiegelhalter2026finetuning`†, `bodner2026decision`†, `liang2026toolsinsideout`†, `sun2026when2tool`, `ghoshal2026jtpro`, `zhao2026prism`†, `zhou2026singlerewrite`† |
| No established PO baseline was run (limitation) | `opsahlong2024mipro`, `agrawal2026gepa`, `bodner2026decision`† |
| Optimizer overfitting and held-out reversal | `giummarra2026reflective`† |
