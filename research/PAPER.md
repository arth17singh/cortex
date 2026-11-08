# Paper outline (working)

Working title: "Does memory beat grep? Evaluating project memory for coding agents across sessions and compactions"

## Contributions (as they stand; to be confirmed by the remaining experiments)
1. A rigorous evaluation protocol for coding-agent memory: isolated arms, blind question writing with a
   keyword-overlap constraint, per-fact judging with verified contradictions, negative controls, paired intervals,
   and context-cost metrics (characters read, tokens re-added, compression kept).
2. New task families: compaction survival (questions about what a real compaction summary dropped, incl. deep loss
   across many compactions) and proactive constraints (a task whose natural default was rejected earlier).
3. Empirical results: the raw archive dominates extracted memories; ranked retrieval is 1.4–4× more context-efficient
   than grep; dense retrieval is necessary for low-overlap questions; but under free agentic search these gains
   vanish in answer accuracy — the agent compensates.
4. (Target) A memory design that beats grep on accuracy, not only on cost, on fresh and public sets.

## Related work
LongMemEval; LoCoMo (+ audits); MemoryAgentBench; BEAM; HaluMem; Mem0 / Mem0g; Zep / Graphiti; A-MEM; MemGPT / Letta
(sleep-time compute); Generative Agents (reflection); HippoRAG 1/2; GraphRAG / LightRAG; RAPTOR; Anthropic contextual
retrieval; "Is Grep All You Need?"; Agent Memory Bench; VibeMemBench; Aider repo map.

## Publication plan (scope needed for credible claims)
- **Headline claims on public, reproducible data**: LongMemEval-S (and M for scale), a MemoryAgentBench subset, and a
  released coding-agent set built from licensed public transcripts (incl. the compaction-survival and
  proactive-constraint tasks). Private corpora are supporting evidence only (aggregates, clearly labelled).
- **Models**: one frontier model for the full matrix; for generality, the headline benchmark only (1 run) on one other
  closed family and one open-weight family (open weights keep the result reproducible after API models retire).
  CORTEX's tools are an MCP server, so the same tools plug into other vendors' agent CLIs; add one model-agnostic
  harness to separate harness effects from memory effects.
- **Judging**: one fixed judge for all arms; a human-labelled sample (~200 items) to report judge accuracy;
  deterministic and judge-free metrics wherever possible.
- **Release**: harness, prompts, judge prompts, public question sets, raw answers and grades for public sets, model IDs
  and dates, cost logs.
- **Budget** (API-equivalent, from measured ≈ $0.11/answer with caching, judge ≈ $0.01–0.02/answer): roughly
  $1–2k for the full plan; judge-free retrieval metrics cost nothing and should be run on every dataset first.
- **Venues**: arXiv preprint; NeurIPS Datasets & Benchmarks track (benchmark + protocol), or ACL/EMNLP, or TMLR.

## Threats to validity
Small corpora (20–62 chats); private corpora; one model family as agent and judge; LLM judge error ≈ 22% on disputed
items; run-to-run noise; tuning/test leakage (handled by relabelling analysed sets as development sets).
