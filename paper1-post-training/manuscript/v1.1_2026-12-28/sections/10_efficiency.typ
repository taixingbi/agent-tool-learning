#import "../lib.typ": *
= Efficiency and Operational Trade-offs <sec:efficiency>

*Training cost.* All post-training ran on one RTX 3090.
- *SFT:* 0.35 GPU-h (500 steps).
- *GRPO from base:* 0.61 GPU-h (150 steps) and 1.21 GPU-h (300 steps).
- *Hard-negative SFT:* about 0.4 GPU-h.

At matched GPU time SFT was more accurate (@tab:replication).

*Input-side cost.*
- *Generation.* Prompt and description optimization needed no training. The S1 and S2 generators were API calls (\$17.63 and \$1.95 at proxy list prices). S4 used the local 7B, at no API cost.
- *Evaluation load.* S4's optimization and screening issued about 112,000 inference requests over about 5 h on a shared 7B service.
- *Serving overhead.* The S2/S3 prompts added about 25 % prompt tokens (system prompt 81 → about 300 tokens; mean item prompt 879 → about 1,100 tokens). Under prefix caching this did not measurably change latency or throughput. The S4 prompts stayed within ±13 tokens of P0.

#figure(
  image("../figures/fig7_accuracy_cost_latency.svg", width: 100%),
  caption: [UTRB-v1 joint accuracy versus estimated serving cost and p50 latency. The cost of the local 1.5B models assumes \$0.50 per GPU-hour at 30 % utilisation. The frontier model's cost is measured tokens times a proxy list price, not an invoice. Latencies come from different hardware and load (local 1.5B: 48 concurrent requests; 7B: shared service; Kimi: API at concurrency 4) and are not normalised.],
) <fig:cost>

*Serving cost and latency (@fig:cost).*
- *Estimated cost.* Serving a post-trained 1.5B router cost about \$0.02 per 1,000 decisions on an owned GPU, against about \$7.50 for the frontier model at proxy prices. On the lexically easy Paper-1 split, the matching estimates were \$0.0066 and \$3.14, a ratio of about 480×.
- *Latency.* Single-stream median latency on that split was 118 ms for SFT against 586 ms for the frontier model.

These are estimates from different environments. They support an order-of-magnitude statement, not a precise ratio.

*Regressions.* @fig:errors gives the regression side of every change:
- *Input-side changes* introduced as many errors as they fixed.
- *SFT* introduced 89 errors while fixing 472.
- *Hard-negative training* introduced 298, concentrated in missed calls on tool items: missed calls rose from 1.9 % to 18.7 % on UTRB-v1 and to 28.2 % on confirm2. A deployment that values recall of tool calls would weigh this heavily.

*Candidate count.* All local routers degraded as the number of candidates grew (@fig:scaling).
- *UTRB-v1.* SFT fell from 73.4 % at $K = 5$ to 57.0 % at $K = 100$. The frontier model lost only 5.5 pp over the same range.
- *confirm2.* The degradation was similar for SFT (89.8 → 73.4), the 7B (87.7 → 74.7) and the frontier model (88.3 → 75.7).
- *Paper-1 scale benchmark.* Earlier, with matched prompts, the gap between SFT and the frontier model grew from about 3 pp at $K = 5$ to about 10 pp at $K = 100$.

Candidate-set size therefore remains an open problem for small routers. Retrieval to a shortlist is a plausible remedy that we did not test.

#figure(
  image("../figures/fig8_candidate_scaling.svg", width: 100%),
  caption: [Joint accuracy by candidate count $K$ on UTRB-v1 (568 items per $K$) and confirm2 (609 items per $K$). Same requests at every $K$ within a set. Single run per router.],
) <fig:scaling>
