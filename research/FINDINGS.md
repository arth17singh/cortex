# Findings (claims that survived, with limits)

1. **Memory is essential; the kind matters less than having it.** No memory .154 vs .73–.78 with any memory on D-hack
   (+58 to +63 points, intervals ≈ ±10). (E6)
2. **The raw chat archive is the most valuable store.** grep over notes + archive beat curated notes by +7.5 [+1.7,
   +13.3] and every extracted-record system. Extraction loses details (consistent with LongMemEval, HaluMem). (E2)
3. **Ranked retrieval is far more context-efficient than grep.** At an equal character budget CORTEX finds 1.4–4× more
   of the cited evidence; grep matches it only by reading 14–270× more text. (E4, E5
   This is a retrieval-level result: in agentic answers the CORTEX agent reads more, not less (finding 8).
4. **Dense retrieval is needed for low-overlap questions.** Local embeddings raise strict recall 52–89% over keyword on
   semantic sets; keyword-only collapses. (E5)
5. **Retrieval quality does not transfer to answer accuracy under free agentic search.** An agent with shell access
   compensates (iterative reformulation, reading around hits); method differences shrink below run-to-run noise.
   Consistent with "Is Grep All You Need?" (harness effects ≈ retriever effects). (E6)
6. **A typed knowledge graph did not help** answers on held-out sets, and graph queries rarely fired. (E1)
7. **Post-compaction recovery is cheap in context**: either memory arm re-adds ≈ 3–4k tokens median (≈ 5% of the
   pre-compaction context); grep's tail is heavier (p90 10k vs 6k). Accuracy pending. (E7)
8. **On held-out LongMemEval, CORTEX ties plain grep and reads more.** Sealed look 1 (test300, 300 questions, protocol
   #47, one run): accuracy CORTEX - grep -0.005 [-0.043, +0.035] free and -0.015 [-0.052, +0.022] at a 24,000-character
   cap (second judge -0.007 and -0.035 [-0.075, +0.005]); the CORTEX agent read 51-82% more tool output per question.
   The development reading "beats grep on dev" (#49) did not replicate. (Sealed look 1, 2026-11-10)
9. **When history matters but nobody asks, always-on memory saves context, not accuracy.** On 21 such tasks (dev, two
   runs), always-on CORTEX (push on, candidate profile) vs an on-demand grep agent: +0.119 [0.000, +0.238] (no difference
   by the rule); over all 35 graded tasks, the 12 controls included, 35% fewer input tokens (-29k [-43k, -16k]) and 60%
   less tool output; any memory beat none (+0.31 [+0.16, +0.46]); a grep agent
   told to check history first matched it (+0.036); the push padded irrelevant tasks more (control score .417 vs .562).
   The on-demand agent searched on 73-82% of tasks. (#64 stage 2, 2026-11-10)
10. **Users restate a lot.** In two real projects, 29.4% [25.4%, 33.7%] of 463 typed prompts restated, corrected or
   enforced something established earlier (Haiku x3). How much of it memory already held is not yet measured. (#66
   stage A, 2026-11-10)

11. **CORTEX beats grep over Claude Code's own transcripts, and the archive is why.** Pre-registered (#69), development
   sets, 2 runs per arm: on real Claude Code history (D-hack, 81 questions) CORTEX installed .815 vs .506 for an agent
   grepping the raw JSONL transcripts, +0.309 [+0.231, +0.383] (memory tools only +0.324); D-shop (transcripts
   pre-cleaned, favouring grep) +0.078 [+0.014, +0.144]; both hold under the v2 judge. Grep over the CORTEX archive
   scores level with CORTEX's tools (.840 vs .830), so the gain is the archive (consistent with finding 2). Part of
   raw grep's loss is Claude Code moving searches over 120 s to the background (unread output in ~30% of questions).
   (#69, 2026-12-08)

Negative results to report: v7 graph (E1); v8 snippet pack below grep + archive (E2); CORTEX below grep on free-search
answers by 3–7 points (E6, not yet significant); embeddings' retrieval gain not visible in answers (E6); first
proactive-constraint run shows no CORTEX advantage (E8, low power).

Methodological findings (useful to others):
- An LLM judge with per-fact marks still errs on ~22% of disputed verdicts; most errors treat omissions as
  contradictions or invent criteria. Requiring a verbatim contradicting quote fixes a class of them. (audit)
- Eval-harness artefacts changed results several times (primer leak, self-test replacing answers, staleness flags from
  copied file dates, deferred tool schemas, transcript path in compaction summaries). See PROTOCOL.md.

## Candidates from 2026-11-08 (development sets only; not findings until confirmed on fresh data)
- **Grep-ranked lines in unused budget** ("leftover strip"): pre-registered decision rule passed in hybrid mode on the 325 dev questions (pooled evidence seen +0.056 [+0.037, +0.078]; LongMemEval-S dev .605 -> .799; beats spending the same budget on more passages). Needs LongMemEval test400 + an agentic answer run.
- **Lower dense fusion weight** (W_HI 2): +0.012 [+0.005, +0.021] on top of the strip, no set regressing (dev).
- **Against grep at equal budget** (dev): CORTEX's pooled lead comes from low-overlap sets built so grep is near zero; on LongMemEval the best configuration ties grep on the primary metric and, with a mixed line cut, on the strict metric; grep still leads on temporal multi-event questions.
- **Methodological (dev compactions, not a tuned system result):** substring "kept by the summary" tests over-credit summaries (12.9% false keeps vs 1.4% false drops against two-judge gold, judges agreeing on 78.5%); with gold labels compaction pins recover .444 of needed-and-lost details vs .189 for random order.
- **Fusion cost (heuristic):** fusing an extra ranked list at full weight displaced evidence in keyword mode (placebo lists -0.052 / -0.054) but barely in hybrid mode (-0.001); separate, budgeted slots were the only additions that helped.

