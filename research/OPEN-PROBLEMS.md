# Open problems and queued hypotheses

## The central problem
An agent that can grep the raw history answers as well as, or better than, one with a smarter memory, because it
compensates by searching more and reading more. A memory system must beat that on accuracy, not only on cost.

## Evidence without the keyword
The knowledge needed to answer a question is often not in text that contains the question's words: a reason recorded
in another chat, a constraint set weeks earlier, a cause in one place and its effect in another, a vague reference
("the launch thing"). Neither grep nor single-shot similarity search reaches it reliably. Candidate directions:
- **Write-time understanding** (sleep-time compute): consolidate history offline into evolving topic dossiers
  (decisions, rationale, rejected options, current state, with links to the source lines), so a question is routed to
  a topic rather than matched against words. Related: Letta sleep-time compute, A-MEM linking, RAPTOR summaries.
- **Associative expansion**: from the first hits, follow links (same subject, cause/effect, supersession, same files)
  to evidence that shares no words with the question. HippoRAG 2 (PPR over a passage graph) is the reference; our
  first PPR attempt gave no held-out gain, so the graph has to be built from meaning, not co-occurrence.
- **Contextual chunk keys**: index each passage with what it is about (chat topic, date, decision it belongs to) before
  embedding (Anthropic contextual retrieval reports large failure reductions).
- **Query understanding**: rewrite vague and temporal references into concrete subjects and time ranges before search.
- **Sufficiency-checked iterative retrieval**: retrieve, check whether the evidence answers every part, retrieve again
  (IRCoT, Self-RAG); reranking by a small model.

## Queued experiments
- Isolation and budgets (E9): does better retrieval win when the agent cannot compensate?
- Scale (E11): does grep's advantage fall as history grows 10×?
- Public benchmarks (E12).
- Compaction survival accuracy and deep loss (E7).
