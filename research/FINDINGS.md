# Findings (claims that survived, with limits)

1. **Memory is essential; the kind matters less than having it.** No memory .154 vs .73–.78 with any memory on D-hack
   (+58 to +63 points, intervals ≈ ±10). (E6)
2. **The raw chat archive is the most valuable store.** grep over notes + archive beat curated notes by +7.5 [+1.7,
   +13.3] and every extracted-record system. Extraction loses details (consistent with LongMemEval, HaluMem). (E2)
3. **Ranked retrieval is far more context-efficient than grep.** At an equal character budget CORTEX finds 1.4–4× more
   of the cited evidence; grep matches it only by reading 14–270× more text. (E4, E5)
4. **Dense retrieval is needed for low-overlap questions.** Local embeddings raise strict recall 52–89% over keyword on
   semantic sets; keyword-only collapses. (E5)
5. **Retrieval quality does not transfer to answer accuracy under free agentic search.** An agent with shell access
   compensates (iterative reformulation, reading around hits); method differences shrink below run-to-run noise.
   Consistent with "Is Grep All You Need?" (harness effects ≈ retriever effects). (E6)
6. **A typed knowledge graph did not help** answers on held-out sets, and graph queries rarely fired. (E1)
7. **Post-compaction recovery is cheap in context**: either memory arm re-adds ≈ 3–4k tokens median (≈ 5% of the
   pre-compaction context); grep's tail is heavier (p90 10k vs 6k). Accuracy pending. (E7)

Negative results to report: v7 graph (E1); v8 snippet pack below grep + archive (E2); CORTEX below grep on free-search
answers by 3–7 points (E6, not yet significant); embeddings' retrieval gain not visible in answers (E6); first
proactive-constraint run shows no CORTEX advantage (E8, low power).

Methodological findings (useful to others):
- An LLM judge with per-fact marks still errs on ~22% of disputed verdicts; most errors treat omissions as
  contradictions or invent criteria. Requiring a verbatim contradicting quote fixes a class of them. (audit)
- Eval-harness artefacts changed results several times (primer leak, self-test replacing answers, staleness flags from
  copied file dates, deferred tool schemas, transcript path in compaction summaries). See PROTOCOL.md.
