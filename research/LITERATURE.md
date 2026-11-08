# Literature record: memory systems for LLM coding agents (CORTEX)

Compiled 2026-11-07 from the project's research notes (research_notes/ and reports/). Only works cited in those notes appear. Numbers are as the notes give them, with conditions; none were re-verified against the papers. **Evidence levels:** independent / self-reported / vendor / disputed / secondary-only. Entries marked **secondary-only, verify before citing** got their numbers only from search summaries, abstracts or summarising fetch tools (or are cited only inside other papers). Author names and years were filled in where the notes omit them and some were supplied by the extraction agents from general knowledge, so check authors, titles and years before citing; BibTeX is in references.bib (`anon`/`unknown` key prefixes mean the notes gave no author). Our own results appear only as aggregates ("internal").

## Positioning

- **Compaction loss is unmeasured.** MemGPT and Letta keep evicted text retrievable [packer2023memgpt], and ACE/ACON show rewrites can drop detail [ace2025, kang2025acon], but no benchmark scores which decisions and constraints a coding agent's in-context summary loses; the only probe is a vendor eval [factory2025compression]. Claude Code docs say hook-added context is only summarised at compaction [anthropic2026contextwindow], but PreCompact stdout can now steer the summary and PostCompact sees it [anthropic2026claudehooks]; practitioners converge on restorable compaction (summary plus pointer) [cursor2026dynamiccontext, amp2025handoff, claudecode2026issue26771] with no public judge-free loss measure.
- **Proactive constraint adherence and re-proposal rate.** Every memory benchmark is question answering [wu2024longmemeval, maharana2024locomo, hu2025memoryagentbench]. Designs that test use of a past decision exist (naive-fails/informed-passes in [giuliode2026amb]) but report no results; real memory systems are at or below memory-off in [vibemembench2026]. Nobody reports how often an agent re-proposes a rejected option.
- **Convergent practice, little measurement.** Anthropic's own memory post now treats transcripts as ground truth, search as the foundation, and notes/wikis as a verified upper layer, with vendor-internal numbers on small sets [anthropic2026componentsmemory]; popular open-source memory plugins share our hooks-plus-FTS5 architecture but publish no coding-memory eval and show background-cost and privacy problems [claudemem2025]. Measurement (needed-and-lost recall, background-token ratio, equal-context retrieval) is the open space.
- **Keyword-free evidence.** Low-overlap cues collapse systems [locomoplus2026, modarressi2025nolima]; the dense-vs-BM25 comparison and key expansion are measured on short chat items only [wu2024longmemeval]. No study runs lexical, dense and fused retrieval on project history whose questions share no rare words with the evidence.
- **Memory that learns from use.** Usage-driven methods exist (RL-trained managers [memoryr1_2025], utility ranking [memrl2026], experience insights [zhao2023expel, ouyang2025reasoningbank], reflection [tan2025rmm]) but none is tested on coding-project memory or on the agent's own search and citation signals.
- **Coding-specific, execution-graded evaluation is thin.** VibeMemBench [vibemembench2026] and the AGENTS.md study [agentsmd2026ctx] show neutral-to-negative effects; AMB [giuliode2026amb] has no results; LongMemCode [longmemcode2026], SWE-Bench-CL [joshi2025swebenchcl] and LoCoBench-Agent [salesforce2025locobenchagent] do not isolate cross-session memory. Memory-side tokens and latency are almost never reported.
- **LLM-judge reliability and statistical power.** Judges accept vague wrong answers (LoCoMo audit [locomoaudit2025]); vendor numbers for the same system differ by up to ~20 points across teams [rasmussen2025zep, chhikara2025mem0]; small question sets cannot resolve few-point gaps [miller2024errorbars]. We use per-fact grading, repeated judges, paired bootstrap and judge-free retrieval metrics [zheng2023judging, thakur2024judging].
- **Raw history vs extracted facts.** Extraction loses detail [halumem2025]; raw chunks with facts as index keys help [wu2024longmemeval]; agentic grep competes with vector search and flips with the harness [sen2026grep]. We contribute equal-context comparisons of CORTEX, grep, dense and hybrid retrieval.

## Most important 15 for related work

1. [chhikara2025mem0] Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory (memory architectures and products): baseline we compare to (conceptually); contrast on conflict-resolution measurement
2. [zep2025graphiti] Zep: A Temporal Knowledge Graph Architecture for Agent Memory (memory architectures and products): method we build on (bi-temporal supersession) and baseline we compare to
3. [letta2025filesystem] Benchmarking AI Agent Memory: Is a Filesystem All You Need? (long-term memory benchmarks and evaluation): baseline we compare to (filesystem/grep) and benchmark critique
4. [wu2024longmemeval] LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory (long-term memory benchmarks and evaluation): benchmark we run (LongMemEval-S adapter) and method we build on
5. [hu2025memoryagentbench] Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions (MemoryAgentBench) (long-term memory benchmarks and evaluation): baseline we compare to / benchmark we could run
6. [lin2025sleeptime] Sleep-time compute: beyond inference scaling at test-time (write-time consolidation): method we build on (precompute for predictable questions)
7. [gutierrez2025hipporag2] From RAG to Memory: Non-Parametric Continual Learning for Large Language Models (HippoRAG 2) (retrieval methods): method we build on (graph as re-ranking signal)
8. [anthropic2026claudecodememory] Claude Code docs: Memory (CLAUDE.md, rules, auto memory) (coding-agent memory and context files): baseline we compare to: Claude Code's own auto memory / CLAUDE.md
9. [halumem2025] HaluMem: evaluating hallucinations in memory systems of agents (long-term memory benchmarks and evaluation): methodology we follow (staged memory eval) / contrast
10. [vibemembench2026] VibeMemBench (coding-agent memory and context files): methodology we follow (placebo arm, execution grading); contrast
11. [packer2023memgpt] MemGPT: towards LLMs as operating systems (memory architectures and products): method we build on (tiered raw + core) / baseline concept
12. [agentsmd2026ctx] Evaluating AGENTS.md context files for coding agents (CTXbench) (coding-agent memory and context files): contrast or negative result (always-on context)
13. [anthropic2026claudehooks] Claude Code docs: Hooks reference (coding-agent memory and context files): method we build on: hook entry points
14. [sen2026grep] Is Grep All You Need? (agent grep vs vector search on LongMemEval-S) (retrieval methods): baseline we compare to (grep-agent baseline)
15. [anthropic2026componentsmemory] The components of agent memory (proactive, negative and learned memory): contrast / method we build on (dream into verbatim pages, verify against transcripts)

## Contents

1. Long-term memory benchmarks and evaluation: 19 entries
2. Memory architectures and products: 37 entries
3. Retrieval methods (lexical, dense, hybrid, graph, rerankers, expansion): 68 entries
4. Write-time consolidation (keys, segmentation, summaries, reflection): 25 entries
5. Context management and compaction: 38 entries
6. Proactive, negative and learned memory: 41 entries
7. Coding-agent memory and context files: 65 entries
8. Evaluation methodology (LLM judges, statistics): 18 entries
9. Cognitive science and IR foundations: 22 entries


## 1. Long-term memory benchmarks and evaluation

**[halumem2025] HaluMem: evaluating hallucinations in memory systems of agents.** HaluMem authors (incl. Zhiyu Li and Feiyu Xiong, overlapping MemOS). arXiv 2511.03506, Nov 2025. https://arxiv.org/html/2511.03506
- **What it is:** Benchmark that evaluates memory systems per stage (extraction recall, update omission, QA correctness) on ~1.5k (Medium) and ~2.6k (Long) turns per user, over 1M tokens.
- **Key findings:**
  - Mem0 extraction recall 42.91% (Medium) / 3.23% (Long) with target precision 86.26%/88.01%; Mem0 update correct 25.50%/1.45%, omission 74.02%/98.51%; QA correct 53.02%/28.11%; Mem0-Graph recall 43.28%/2.24%; Mem0 add of Medium set took 2,768 minutes.
  - Zep: update correct 47.28%/37.35%, omission 52.31%/62.14%; QA correct 55.47%/50.19%; no extraction score (no API).
  - Extraction recall: Supermemory 41.53%/53.02%, Memobase 14.55%/6.18%, MemOS 74.07%/81.90%. MemOS has best QA (67.23% Medium, 64.44% Long). Recall below 60% for all but MemOS; QA tracks recall.
  - Medium extraction recall: Mem0 42.91%, Mem0-Graph 43.28%, Memobase 14.55%, Supermemory 41.53%, MemOS 74.07%; Long: Mem0 3.23%, Supermemory 53.02%, MemOS 81.90%.
  - Update correct (omitted) on Medium: Mem0 25.50% (74.02%), Zep 47.28% (52.31%), MemOS 62.11% (37.48%); on Long Mem0 got 1.45% of updates right and omitted 98.51%.
  - QA correct Medium: Mem0 53.02%, Zep 55.47%, MemOS 67.23%. Except MemOS every system recalls under 60% of memory points; all answer under 70% correctly; extraction hallucinations propagate into answers.
  - Recall under 60% for every system except MemOS; Mem0 kept 42.91% of memory points on medium histories and 3.23% on long ones (report also cites 2-3% for extraction-only pipelines).
  - Most systems missed more than half of updates; Mem0 missed 98.51% on long histories, mainly because the earlier memory was never extracted.
  - Mem0 extraction recall 42.91% (Medium) and 3.23% (Long); updates correct 25.50% / 1.45%; update omission 74.02% / 98.51%
  - Mem0 extraction recall 42.91% (Medium) and 3.23% (Long) at ~86-88% precision.
  - Update omission 74.02% and 98.51%; QA correct 53.02% and 28.11%.
  - **Notes disagree:** Vendor-affiliated: authors overlap with MemOS (MemTensor) and MemOS tops the ranking, so system ranking needs independent confirmation.
  - **Notes disagree:** benchmarks_findings gives per-system tables; notes.md says per-system numbers were not obtained. Possible conflict of interest (author overlap with MemOS team) is unverified, from the notes author's own knowledge.
  - **Notes disagree:** Authors overlap with MemOS team, which tops its tables (flagged by the report).
  - **Notes disagree:** Notes tag affiliation with a competing system (MemOS); the 74% / 98.5% update omission appears as 74.02 / 98.51 in different places.
  - **Notes disagree:** Tagged competitor [COMP] because authors are MemTensor/MemOS-affiliated while testing Mem0.
- **Evidence level:** disputed; independent
- **What we learned for CORTEX:**
  - Per-stage method (extraction recall, update omission, QA) is how we evaluate our write path; update omission mainly reflects missed extraction of the earlier memory, so write-time candidate recall matters.
  - Quantifies the risk of records-only memory: extractors drop most facts, so raw source must stay searchable; matches our extraction-loss observations (internal).
  - Suggests scoring the extractor separately from QA.
  - Extraction-only loses details; CORTEX keeps raw archive as value.
  - Update handling is poor when measured per operation; affiliation may bias.
  - Motivates raw-history-as-value and write-time retrieval of the old item for supersession.
  - Separating pipeline stages is a methodology we follow.
- **Use in our paper:** methodology we follow (staged memory eval) / contrast

**[hu2025memoryagentbench] Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions (MemoryAgentBench).** Hu, Wang, McAuley. arXiv 2507.05257 (v4 Jun 2026). https://arxiv.org/abs/2507.05257
- **What it is:** UCSD benchmark of memory agents across Accurate Retrieval, Test-Time Learning, Long-Range Understanding and Selective Forgetting (FactConsolidation).
- **Key findings:**
  - Accurate Retrieval: plain BM25 averages 60.5, above long-context GPT-4o-mini at 49.2 (HippoRAG-v2 65.1; long-context GPT-5-mini 74.4).
  - Test-Time Learning and Long-Range Understanding: long-context models beat every RAG or memory agent (LRU: GPT-5-mini 66.2 vs best memory agent 40.5, Mem0 20.7, Zep 16.2).
  - FactConsolidation (MQuAKE counterfactual edits, 6K-262K tokens; single-hop/multi-hop/avg): GPT-5-mini 78/28/53.0; GPT-4o 60/5/32.5; HippoRAG-v2 54/5/29.5; BM25 48/3/25.5; MemGPT 28/3/15.5; Cognee 28/3/15.5; Mem0 18/2/10.0; Zep 7/3/5.0.
  - o4-mini reaches 100 SH and 80 MH at 6K but only 61 and 14 at 32K.
  - Authors: 'all methods fail on the multi-hop situation'; forgetting out-of-date memory 'poses a significant challenge'.
  - Accurate retrieval: BM25 60.5, HippoRAG-v2 65.1, Text-Embed-3-Small 53.8, GPT-4o-mini long context 49.2, MIRIX 47.5, Zep 37.5, MemGPT 34.3, Mem0 32.6, Cognee 28.3.
  - Overall: BM25 41.5, HippoRAG-v2 41.6, GPT-4o-mini long context 42.2, MemGPT 28.3, MIRIX 26.2 (gpt-4o-mini)/37.7 (gpt-4.1-mini), Zep 24.0, Cognee 20.6, Mem0 21.1.
  - Mem0: test-time learning 21.2, long-range 20.7, selective forgetting 18.0/2.0; Zep: 37.5/16.2/7.0/3.0; MemGPT: 40.8/22.4/28.0/3.0.
  - Every method scores <=28% on multi-hop selective forgetting; smaller chunks help accurate retrieval, larger help long-range understanding; shortfall attributed to retrieving only partial information.
  - Overall: GPT-5-mini 60.6, GPT-4o 48.8, BM25 41.5 (AR 60.5, TTL 44.5, LRU 35.6, SF 25.5), Qwen3-Embedding-4B 38.2, text-embedding-3-large 38.0, Contriever 29.8, HippoRAG-v2 41.6, MemGPT 28.3, MIRIX 26.2, Zep 24.0, Mem0 21.1, Cognee 20.6.
  - Accurate retrieval: BM25 66.0 SH-QA, 56.0 MH-QA, 74.6 EventQA, 45.3 LME(S*) vs Mem0 25.0/32.0/37.5/36.0 and Zep 44.0/25.0/42.5/38.3; BM25 is below OpenAI embeddings on LME(S*) (48.3, 50.3).
  - Selective forgetting: BM25 48.0 FC-SH and 3.0 FC-MH; GPT-5-mini 78.0 and 28.0; every method at most 28% on multi-hop (v4). o4-mini 80.0 on FC-MH at 6K but 14.0 at 32K.
  - Setup: 512-token chunks for AR and forgetting, 4,096 elsewhere, top-10 retrieved. Long-context GPT-4o scores 32.0 on LME(S*) vs 60.6 on LongMemEval_S.
  - BM25 over raw 512-token chunks 41.5 overall vs Zep 24.0, Mem0 21.1, Cognee 20.6, MemGPT 28.3; BM25 beat Qwen3-Embedding-4B 38.2 and text-embedding-3-large 38.0; led single-hop QA (66.0), multi-hop (56.0), EventQA (74.6); trailed OpenAI embeddings on the LongMemEval-style chat task (45.3 vs 48.3-50.3).
  - FactConsolidation: Mem0 10.0, Zep 5.0, BM25 25.5, GPT-4o 32.5, GPT-5-mini 53.0; no method exceeded 28% on multi-hop; o4-mini fell from 80 to 14 on multi-hop as context grew 6K to 32K.
  - Selective forgetting: Mem0 18.0 / 2.0, all systems weak; BM25 over raw chunks 60.5 on accurate retrieval
  - Overall: BM25 41.5, HippoRAG-v2 41.6, RAPTOR 27.0, GraphRAG 23.4; long context best on long-range understanding; RAG suffers from retrieving only partial information.
  - Smaller chunks help accurate retrieval, larger chunks help long-range understanding (prior notes).
  - Overall: BM25 over raw 512-token chunks 41.5 vs Mem0 21.1, Zep 24.0, Cognee 20.6, MemGPT 28.3, MIRIX 26.2.
  - Accurate retrieval: BM25 60.5 vs Text-Embed-3-Small 53.8.
  - Selective forgetting / multi-hop conflict resolution: every method at most 28%.
  - **Notes disagree:** Notes could not capture the scores of the stronger embedders (Text-Embed-3-Large, Qwen3-Embedding-4B).
  - **Notes disagree:** Multi-hop forgetting ceiling: 'at most 28%' (benchmarks_findings, v4) vs '<=7%' (notes.md and an earlier version per search summary); the change followed GPT-5-mini being added. Repo/license details only in notes.md. Overall for text-embedding-3-small is 37.1 in notes.md; benchmarks_findings reports text-embedding-3-large 38.0 (different model).
  - **Notes disagree:** Report cites it by two URLs (html and abs) for the same results; no number conflict.
  - **Notes disagree:** Mem0 numbers predate its April 2026 algorithm.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Strong BM25 retrieval matches our finding that grep/BM25 is a hard baseline; independent evidence that LLM-update pipelines are weak at overwrite resolution, favouring explicit supersession chains.
  - Format (counterfactual facts with serial numbers) is unlike conversational ingestion, so it may understate vendor systems.
  - Plain BM25 over raw chunks beats commercial memory agents on accurate retrieval, supporting a lexical-first, raw-text design. Tasks test retrieval over text, not paraphrase robustness.
  - Strongest independent support for BM25 over raw chunks as a default and for raw text over extraction products.
  - Multi-hop supersession is near floor everywhere; none tests explicit supersession links, so our supersession chains are untested by this benchmark.
  - Supports lexical retrieval over raw chunks as strong baseline; supersession problem unsolved, CORTEX's chains untested externally.
  - Raw BM25 strong; forgetting weak for all.
  - BM25 over raw chunks beats summary/graph structures; supports keeping raw text as value.
  - Raw-text lexical search is the strongest independent baseline; extraction-only stores lose information.
  - Supersession evaluations will show floors, not separation.
- **Use in our paper:** baseline we compare to / benchmark we could run

**[letta2025filesystem] Benchmarking AI Agent Memory: Is a Filesystem All You Need?.** Letta (blog). Letta blog, 12 Aug 2025. https://www.letta.com/blog/benchmarking-ai-agent-memory
- **What it is:** Letta blog showing an agent with file tools (grep, search_files, open, close) matching specialised memory systems on LoCoMo.
- **Key findings:**
  - Letta agent with file tools (gpt-4o-mini, minimal prompt tuning) scored 74.0% on LoCoMo vs the 68.5% Mem0 reported for its best graph variant.
  - Caveat: history uploaded as a single file that Letta also embeds for semantic search, so not pure grep.
  - Authors: memory benchmarks 'may not be very meaningful'; ability to use a retrieval tool effectively matters more than the retrieval mechanism; LoCoMo measures long-conversation retrieval, not agentic memory.
  - gpt-4o-mini scored 74.0% on LoCoMo vs Mem0's reported 68.5% (graph variant).
  - Letta says it could not load LoCoMo into MemGPT/Letta without major refactoring and Mem0 did not supply modified MemGPT code.
  - Letta concludes memory quality depends on whether the agent knows when/how to use retrieval tools, and that familiar filesystem tools beat complex structures like knowledge graphs. Caveats in notes: vendor self-report, search_files is semantic (not embedding-free), LoCoMo fits in context (full context ~72.90).
  - GPT-4o mini forced to search before answering scored 74.0% on LoCoMo vs Mem0's reported 68.5% (self-reported).
  - Claim: 'memory is more about how agents manage context than the exact retrieval mechanism used'; calls current memory benchmarks possibly not very meaningful; said it could not load LoCoMo into MemGPT/Letta without refactoring.
  - 74.0% on LoCoMo for an agent given raw conversation as file plus grep and file search vs 68.5% for Mem0 graph; its file search uses embeddings; LoCoMo fits in context.
  - Letta file-tool agent 74.0% on LoCoMo vs Mem0 reported 68.5%; file was also embedded, not pure grep
  - GPT-4o-mini agent with file tools scored 74.0% on LoCoMo, against Mem0's reported 68.5% for its best graph variant.
  - Letta concludes 'even simple filesystem tools are sufficient'; setups differ and Letta could not verify Mem0's numbers.
  - Filesystem agent 74.0% on LoCoMo (gpt-4o-mini) vs Mem0 reported 68.5%; Letta says benchmarks may not be very meaningful.
  - 74.0% vs 68.5% for Mem0's graph variant as reported by Mem0.
  - **Notes disagree:** Letta cites 68.5% for Mem0's best graph variant, while the Mem0 paper table in the same notes gives Mem0g 68.44 (J metric, different pipeline); not directly comparable.
  - **Notes disagree:** Mem0 later claimed higher numbers (unverified, evals notes).
  - **Notes disagree:** Year not in notes (2025 placeholder).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Supports our finding that grep over curated notes is competitive and that tool use by the reader matters more than the store.
  - Strongest vendor evidence that raw text plus agent-driven search matches extraction pipelines; matches our held-out finding that grep over the raw chat archive outperformed our record pack.
  - Supports a grep-over-raw-archive baseline arm; the claim is confounded with embedding search (grep and search_files not separated).
  - Our held-out result that grep over notes plus chat archive beat a search-pack tool matches the spirit of this claim (internal).
  - Grep-over-raw-history baseline is strong, matching CORTEX's grep+chats arm (internal).
  - Filesystem baselines are strong.
  - Supports the view that tool use matters more than memory architecture, consistent with CORTEX finding that grep over the archive beat its search pack.
  - Supports grep baselines.
  - Raw files plus agent search is a strong baseline.
- **Use in our paper:** baseline we compare to (filesystem/grep) and benchmark critique

**[locomoplus2026] LoCoMo-Plus.** xjtuleeyf (LoCoMo-Plus authors). arXiv 2602.10715, 2026. https://arxiv.org/abs/2602.10715
- **What it is:** LoCoMo extension with implicit constraints and cue-trigger semantic disconnect, where the later query shares no surface words with the earlier cue.
- **Key findings:**
  - Systems fall from 37-72 (LoCoMo) to 11-26 (Plus), a gap of 23-46 points; RAG with text-embedding-large 15.55, Mem0 15.80, A-Mem 17.20, gemini-2.5-pro 26.06; judge agreement with humans 0.80-0.82 (humans 0.90), judge swap shifts up to 3.3 points.
  - Systems fall from 37-72 on LoCoMo to 11-26; RAG with text-embedding-large 15.55, Mem0 15.80, A-Mem 17.20, gemini-2.5-pro 26.06.
  - Every system lands at 11-26 (RAG 15.55, Mem0 15.80, gemini-2.5-pro 26.06).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Matches our finding that keyword retrieval collapses on low-overlap questions (internal); floor effect limits ranking.
  - Closest published analogue of our keyword-free evidence sets; all systems near the floor.
  - Evidence that keyword-free recall is unsolved; no coding-memory benchmark isolates low-overlap queries.
- **Use in our paper:** benchmark we run (low-overlap diagnostic)

**[wu2024longmemeval] LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory.** Wu et al.. arXiv 2410.10813, Oct 2024. https://arxiv.org/abs/2410.10813
- **What it is:** Benchmark of 500 questions over five memory abilities in LongMemEval_S (~115k tokens) and LongMemEval_M (~500 sessions, 1.5M tokens), with judge-free retrieval metrics.
- **Key findings:**
  - Only 30 false-premise abstention questions out of 500.
  - GPT-4o judge (gpt-4o-2024-08-06) has more than 97% agreement with human experts, at least 90% in every setting; weakest on abstention (0.97, 29/30 on GPT-4o answers; 0.90, 27/30 on Llama-3.1-8B answers) and single-session-preference.
  - Commercial assistants (ChatGPT 0.5773, Coze 0.3299 vs 0.9184 offline GPT-4o) were tested on an early version without abstention questions.
  - Retrieval scored with Recall@k and NDCG@k against annotated evidence; fact-augmented key expansion +9.4% recall@k and +5.4% accuracy on average; time-aware query expansion +11.3% (rounds) and +6.8% (sessions) temporal recall with GPT-4o expander; Chain-of-Note and structured reading up to about +10 absolute QA points.
  - Long-context readers given whole history score 30-60% lower than with oracle evidence (GPT-4o -30.3%; Llama 3.1 70B -55.1%).
  - Knowledge-update category requires preferring the latest value.
  - Key design (LongMemEval_M, Stella V5, GPT-4o reader): round value with raw key R@5 0.582, QA top-5/top-10 0.615/0.670; fact-only key 0.530, 0.588/0.664; raw+fact key 0.644, 0.657/0.720. Session value raw 0.706, 0.670/0.676; raw+fact 0.732, 0.714/0.700.
  - Fact-augmented keys average +9.4% recall@k and +5.4% accuracy; summary/fact/keyphrase-only keys do not improve recall; replacing sessions/rounds with summaries or facts generally hurts QA except multi-session reasoning.
  - Long-context degradation: GPT-4o 0.870 (oracle) -> 0.606 (full LongMemEval_S); Llama 3.1 70B 0.744 -> 0.334; ChatGPT (GPT-4o) 0.577 vs offline GPT-4o 0.918.
  - Time-aware query expansion lifts temporal recall ~11.3% (rounds)/6.8% (sessions) only with a strong LLM; Chain-of-Note plus JSON formatting improves reading by up to 10 points.
  - Long-context GPT-4o: 0.870 evidence only vs 0.606 full LongMemEval_S history (-30.3%); Llama 3.1 70B 0.744 vs 0.334; commercial: ChatGPT (GPT-4o) 0.577, Coze (GPT-4o) 0.330 vs offline reading 0.918 (97-question subset, 3-6 sessions per evals notes).
  - Retriever Recall@5 (sessions / rounds, K=V): BM25 0.634 / 0.472, Contriever 0.723 / 0.589, Stella V5 1.5B 0.720 / 0.660. Fact-augmented keys with BM25: 0.683 / 0.554 (+4.9 to +8.2 points).
  - Fact-augmented keys (facts appended to the raw item's key): average +9.4% recall and +5.4% QA (LongMemEval_M, Stella). Indexing by summary or facts alone lowers recall (session R@5 0.706 -> 0.572 for summary; round 0.582 -> 0.530 for fact). Rank merging (separate fact keys) 0.478 R@5 is worse than the K=V baseline 0.582.
  - Time-aware query expansion: +11.3% recall (rounds) and +6.8% (sessions) with GPT-4o extracting the time range; Llama 3.1 8B fails to help consistently. Chain-of-Note with JSON reading up to about 10 points. About half the errors occur when retrieval was already correct (15-19% of all instances).
  - GPT-4o judge with over 97% agreement with human experts (authors' number, 30 sampled questions per type); no contamination discussion.
  - Key merging (facts appended to the raw item's index text): BM25 Recall@5 0.472 to 0.554 on rounds and 0.634 to 0.683 on sessions; dense rounds 0.582 to 0.644; GPT-4o top-10 accuracy 0.670 to 0.720; average gains +9.4% recall, +5.4% accuracy (appear relative).
  - Rank merging (facts as separate entries) dense single-round Recall@5 0.582 to 0.478; replacing raw text by facts/summaries loses accuracy except multi-session aggregation.
  - BM25 trails Stella V5 by 8.6 R@5 points on sessions (0.634 vs 0.720) and 18.8 on rounds (0.472 vs 0.660).
  - GPT-4o falls from 0.870 given only evidence to 0.606 with full history; retrieval-right-answer-wrong is 15-19% of questions, 40-50% of errors; Chain-of-Note over JSON adds up to ~10 points; judge >97% agreement with experts, weakest on abstention; 30 abstention questions of 500.
  - Table 9 (K=V) session R@5: BM25 .634, Contriever .723, Stella .720; round R@5: BM25 .472, Contriever .589, Stella .660. With fact-expanded keys: session BM25 .683, Contriever .762, Stella .732; round BM25 .554, Contriever .612, Stella .644; Stella session NDCG@5 drops .594 to .520; average +9.4% recall@k and +5.4% accuracy.
  - Condensed keys alone underperform raw values: session R@5 summary .572, fact .642, keyphrase .482 vs K=V .706 (Stella).
  - Time-aware expansion (temporal subset), round R@10: K=V .499, K=V+fact .550, with GPT-4o expansion + fact .722; round R@5 .421 vs GPT-4o .451 vs Llama-3.1-8B .384 (invented ranges). Reported average recall gains 11.3% round, 6.8% session.
  - Table 3 (LongMemEval-M, Stella): round K=V+fact R@10 .784, GPT-4o accuracy top-10 .720 (best); session K=V+fact R@10 .862.
  - Suboptimal reading strategy costs up to 10 points for GPT-4o; Chain-of-Note with JSON consistently helps. Human study TR: ChatGPT GPT-4o .435, GPT-4o-mini .652, Coze .043-.391.
  - LongMemEval_M Table 3 (Stella dense): Round raw R@5 .582 R@10 .692 GPT-4o QA top-10 .670; Round raw+fact .644/.784/.720; Round raw+keyphrase R@5 .478; Session raw .706/.783; Session raw+fact .732/.862; Session raw+summary .689; Session raw+keyphrase .710.
  - Average +9.4% recall@k and +5.4% accuracy from fact-augmented keys (fetch tool could not reproduce how the average was computed).
  - BM25 appendix (prior notes): keyphrase keys do not help (Recall@5 .632 sessions, .453 rounds); fact expansion consistently improves over raw key.
  - Round values give better GPT-4o QA than session values (top-10 .720 vs .700) despite lower recall.
  - Time-aware query expansion lifts temporal-subset Recall@5 about 11.3% (rounds) and 6.8% (sessions) only with GPT-4o; Llama 8B often hallucinates or misses temporal cues.
  - Fact-augmented keys over raw values gave +9.4% recall and +5.4% accuracy on average.
  - Long-context readers lose 30-66% against oracle evidence (GPT-4o 0.870 -> 0.606).
  - Its GPT-4o judge agrees with experts over 97%.
  - 30 abstention questions.
  - **Notes disagree:** Judge agreement reported as 'more than 97%' overall but 0.90 (27/30) on abstention with Llama answers.
  - **Notes disagree:** Zep and others use it as a vendor table source; scores for the same system vary by evaluator (e.g. Mem0 53.61 vs 66.4).
  - **Notes disagree:** Notes disagree on drop size: benchmarks_findings says reading the whole history scores 30-60% below evidence-only (table up to -55.1%); notes.md says 30-66%.
  - **Notes disagree:** Tables 3 and 9 give different Stella K=V values (0.720/0.660 vs 0.706/0.582); venue ICLR 2025 is only stated in notes.md and is flagged unconfirmed in benchmarks_findings.md.
  - **Notes disagree:** Notes label the +9.4%/+5.4% averages 'appear to be relative'.
  - **Notes disagree:** LongMemEval's +9.4% from fact keys vs CORTEX prototype where appending facts to passages hurt (.754 to .724 with PPR, .709 to .672 BM25 only); notes hypothesise length normalisation and duplicate competition.
  - **Notes disagree:** Author surname 'Wu' is taken from the task brief's example key, not from the notes.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Our main external benchmark and the source of the facts-as-keys design; retrieval-to-accuracy transfer ratio (about 0.57) is the yardstick for our own ~0.3.
  - Abstention set too small to be interpretable (+/-14 points).
  - Most controlled evidence for our design: raw text as value, extracted facts as index keys. No BM25 numbers were found for the key-expansion experiment (dense retriever only).
  - We use its question types and the single-session-assistant failure pattern as checks.
  - Supports keeping raw text as the stored value and using extracted facts only as extra index keys; fact-as-separate-document (rank merging) hurt, matching our finding that facts competing with their passages hurt (internal).
  - Reading rules matter as much as ranking (half of errors after correct retrieval).
  - Source of CORTEX's design: raw history as value, record statements as index keys; Claude-written query variants; reading rules.
  - CORTEX's recall gains translated to accuracy at a ratio near 0.3 (internal), lower than the paper's recall-to-accuracy ratio.
  - Raw text as value with facts as keys is the design CORTEX adopted; CORTEX's own append-facts-to-passage prototype lost 3-4 points, contradicting naive key expansion (keys should be separate rows).
  - Used as CORTEX's LME-dev100 judge-free adaptation set.
  - We run LongMemEval-S judge-free (CORTEX keyword .609 evidence seen at 4,463 chars vs ranked grep .770 at 5,938).
  - Facts-as-keys with raw text as value is the design we build on; summary/keyphrase keys do not help.
  - Basis for CORTEX storing raw history as the value with extracted facts as index keys.
  - Abstention is a small slice here; project memory needs more abstention items.
- **Use in our paper:** benchmark we run (LongMemEval-S adapter) and method we build on

**[wu2026lmev2] LongMemEval-V2.** UCLA (authors not named in notes). project page, 2026. https://xiaowu0162.github.io/longmemeval-v2/
- **What it is:** 451 questions over web-agent histories up to 500 trajectories and 115M tokens; includes environment gotchas and premise awareness.
- **Key findings:**
  - Overall (Small/Medium): no retrieval 1.3%; RAG 42.8/38.1; RAG+notes 51.0/45.9; AgentRunbook-R 58.6/57.0; Codex 69.9/68.7; AgentRunbook-C 74.9/70.1
  - Latency: Codex 177.2 s, AgentRunbook-C 108.3 s, AgentRunbook-R 26.9 s, RAG 0.1 s, RAG+notes 0.2 s
  - Per-category scores not on page; a third-party aggregator (unconfirmed URL) says gotchas stay below 52% for every entry
  - **Notes disagree:** Per-category gotcha claim is secondhand.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Agentic search over raw history beats one-shot RAG at 100-1000x latency; prefetch aims to close the gap.
- **Use in our paper:** benchmark we run / contrast

**[evomemory2025] Evo-Memory.** not given in notes. arXiv 2511.20857, 2025. https://arxiv.org/html/2511.20857v1
- **What it is:** Streaming benchmark of 10+ memory modules (ReMem etc.) on Gemini 2.5 and Claude 3.5/3.7.
- **Key findings:**
  - Baselines drop when exposed to unfiltered failures; fetcher compare vs Table 2: Gemini-Flash ExpRAG ALFWorld 0.59 -> 0.25, ReMem 0.66 -> 0.57; Claude-3.7 ReMem ScienceWorld 0.62 -> 0.69
  - Gain correlates with task similarity (r=0.717 Gemini Flash; 0.563 Claude 3.7); some methods below no-memory (Gemini-Flash single-turn ReAct 0.37 vs 0.59)
  - ReMem pruning rates 36.8% (GPQA), 17.5%/10.8% (AIME); Claude 3.7 multi-turn 0.24 baseline -> 0.78 ReMem; DC-RS 0.50 vs History 0.49
  - Abstract gives no numbers; datasets are non-coding.
  - **Notes disagree:** Table 4 has no no-failure control; the failure-vs-success comparison is the fetcher own, not the paper.
- **Evidence level:** self-reported; independent
- **What we learned for CORTEX:**
  - Measure negative transfer, not just gains.
  - Benchmarks learning memory only outside coding.
- **Use in our paper:** contrast / negative result

**[maharana2024locomo] Evaluating Very Long-Term Conversational Memory of LLM Agents (LoCoMo).** Maharana et al.. arXiv 2402.17753, 2024. https://arxiv.org/html/2402.17753
- **What it is:** 50 LLM-generated, human-edited conversations (about 305 turns, 19 sessions each; public release of 10 conversations) with five question categories, scored by token F1.
- **Key findings:**
  - Paper version: 50 conversations, about 305 turns and 9.2k tokens each, 7,512 QA; adversarial questions are 1,871 (24.9%).
  - Adversarial F1: Human 89.4; GPT-4-turbo 70.2; GPT-3.5-turbo 12.8; GPT-3.5-turbo-16K 13.1 (4K ctx) and 2.1 (16K ctx); RAG over dialogs top-5 to top-50 31.9 to 17.0; RAG over observations 44.7 to 27.7.
  - Authors: LLMs 'can be easily misled into generating hallucinations when they are subjected to long contexts'.
  - Session summaries reach high recall (90.7 at top-10) but do not improve F1 (best 32.5) with a gpt-3.5-turbo-16k reader, attributed to information lost in summarising.
  - Observations (extracted assertions) give best F1 at top-5 (41.4 vs 31.7 for raw dialog) despite lower recall@5 (49.6 vs 58.8), 'better signal-to-noise'.
  - Conversation size contested: Mem0 says ~26k tokens, Zep says 16k-26k; fits modern context windows. Adversarial (category 5) excluded by Mem0, Zep, Memory-R1 as answers missing. Category labels permuted between A-MEM and Mem0 papers.
  - 50 conversations averaging 304.9 turns and 9,209 tokens; 7,512 questions: single-hop 2,705, multi-hop 1,104, temporal 1,547, open-domain 285, adversarial 1,871.
  - Human F1 87.9 overall; GPT-4-turbo (4K) 32.1; GPT-3.5-turbo-16K at 4K/8K/12K/16K context 24.1/25.2/33.5/37.8 while adversarial F1 falls 13.1/8.4/6.4/2.1.
  - RAG with DRAGON and gpt-3.5-turbo-16k: observations top-5 41.4 F1 vs raw turns 31.7 vs session summaries top-5 32.5; evidence recall top-5 49.6 (observations) vs 58.8 (turns).
  - Best temporal score 41.9 vs 92.6 for humans; long contexts increase hallucination on adversarial questions.
  - Adversarial F1 fell from 31.9 to 17.0 as retrieval grew from top 5 to top 50 turns; vendor evaluations drop the adversarial category (about a quarter of questions).
  - Session summaries reach 90.7 recall at top-10 but best QA F1 is 32.5, attributed to information lost in summarising.
  - **Notes disagree:** Mem0 describes LoCoMo as 10 conversations of ~200 questions (adversarial excluded) vs the paper's 50 conversations and 7,512 QA.
  - **Notes disagree:** GPT-4-turbo overall F1 is 32.1 in the table vs 32.4 in the text (flagged by fetch tool, not confirmed).
  - **Notes disagree:** Original paper size ~9.2k tokens vs ~26k (Mem0) vs 16k-26k (Zep) per conversation.
  - **Notes disagree:** Metric described both as exact-match F1 and partial-match F1 in the paper; evals notes call it saturated and disputed.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - More retrieved context lowers abstention, so our injection pack stays small and silent when evidence is weak.
  - Fits in context, so full context is the ceiling and it favours reading over retrieval; limited fit for long coding histories. Per-category cross-paper comparisons unsafe.
  - Public set (about 16-26k tokens) fits in a context window, so it measures the reader more than retrieval at scale; says little about coding-project histories larger than context.
  - Observation-over-turns advantage (2024, weak reader, dense retriever) was reversed by later stronger-reader results; we keep raw text as value.
  - More context hurts abstention.
  - Summaries have high recall but lose the detail needed to answer.
- **Use in our paper:** contrast or negative result (saturated, disputed benchmark; we do not run it)

**[memoryarena2026] MemoryArena.** unknown. arXiv 2602.16313, ICML 2026. https://memoryarena.github.io
- **What it is:** 701 task groups (about 4,850 subtasks, about 57 action steps) over 5 domains with interdependent subtasks across sessions; not coding.
- **Key findings:**
  - Success rates: long-context 0.09-0.19; Letta .14, Mem0 .13, Mirix .13; RAG BM25 .17, text-embedding-3-small .20, GraphRAG .17 (floor effect).
  - Long-context 0.09-0.19 success, Letta 0.14, Mem0 0.13, Mirix 0.13, BM25 RAG 0.17: a floor effect.
  - **Notes disagree:** License not seen.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Floor effects destroy discrimination; aim for baseline accuracy 40-70%.
  - Floors mean headroom but no separation among methods.
- **Use in our paper:** contrast or negative result (floor effect)

**[modarressi2025nolima] NoLiMa: long-context evaluation beyond literal matching.** Modarressi et al.. arXiv 2502.05167, 2025. https://arxiv.org/abs/2502.05167
- **What it is:** Long-context benchmark where the question and needle share minimal lexical overlap.
- **Key findings:**
  - With minimal lexical overlap, 11 of 13 models fall below 50% of their short-context baseline at 32K; GPT-4o drops from 99.3% to 69.7%.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Supports keyword-free evidence difficulty and the embeddings-plus-keyword approach; argues against stuffing the archive into context.
- **Use in our paper:** contrast or negative result (long context fails without lexical overlap)

**[rathi2026dolphinbench] DolphinBench.** Rathi, Yadav, Singh. arXiv 2609.24971, Sep 2026. https://arxiv.org/abs/2609.24971
- **What it is:** Task-based memory benchmark scoring whether tasks get done, requiring cost and latency with every result; three knowledge-work personas, each about 500k tokens of user messages and 200 tasks.
- **Key findings:**
  - Each task checked to succeed only when the agent has the history; results not captured (abstract only).
  - **Notes disagree:** Second and third authors share names with Mem0's founders (notes author's own unverified knowledge).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports reporting cost and latency with accuracy, as we do (context chars, latency).
- **Use in our paper:** methodology we follow (cost and latency reported with accuracy)

**[tavakoli2025beam] Beyond a Million Tokens: Benchmarking and Enhancing Long-Term Memory in LLMs (BEAM).** Tavakoli et al.. arXiv 2510.27246, Oct 2025 (v2 Feb 2026; ICLR 2026 per notes.md). https://arxiv.org/abs/2510.27246
- **What it is:** 100 generated conversations and 2,000 validated questions across 10 abilities at 100K to 10M tokens, with a nugget-based LLM judge; proposes the LIGHT memory method (episodic memory, working memory, scratchpad).
- **Key findings:**
  - Even 1M-token-context LLMs, with and without retrieval, struggle as dialogues lengthen; LIGHT gains 3.5-12.69% over strongest baselines.
  - Llama-4-Maverick vanilla/RAG/LIGHT: 100K .240/.323/.358; 1M .259/.307/.336; 10M .104/.249/.266. Contradiction resolution weakest, abstention highest; largest relative gains summarization (+160%) and preference following (+76%).
  - Vendor-reported (search summaries): contradiction resolution about 0.357 at 1M and 0.325 at 10M; Mem0 claims 70.1% pass rate and 0.641 average on BEAM 1M.
  - Average improvement 3.5%-12.69% over the strongest baselines depending on backbone LLM (abstract).
  - Contradiction resolution is the weakest ability for all systems; abstention is the easiest (low discrimination).
  - Vanilla-vs-RAG gap grows from 100K to 10M tokens.
  - **Notes disagree:** LIGHT is by the benchmark's own authors (self-interest); synthetic conversations. Judge reliability not shown (notes.md).
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Gap between vanilla and RAG grows with scale, so a long-history corpus is needed to separate methods; abstention is easy and low-discrimination.
  - Scratchpad resembles our always-loaded overlay; per-ability numbers unread.
  - Supersession and abstention evaluations need targeted design to separate methods.
- **Use in our paper:** benchmark we run (100K/500K tiers adaptable)

**[zep2025rebuttal] Lies, damn lies, and statistics: is Mem0 really SOTA in agent memory? (Zep rebuttal).** Zep. Zep blog, 6 May 2025 (page modified 2026-06-03). https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/
- **What it is:** Vendor rebuttal to Mem0's benchmark, claiming Mem0 misconfigured Zep and criticising LoCoMo.
- **Key findings:**
  - Says Mem0 misconfigured Zep and reports Zep at 75.14% +/- 0.17 when run correctly.
  - Argues LoCoMo itself is flawed and prefers LongMemEval.
  - Zep's corrected LoCoMo run: 75.14% +/- 0.17, search p95 0.632 s with concurrent search; blames both-speakers-as-user, timestamps in message text and sequential search in Mem0's setup.
  - LoCoMo criticisms: conversations ~16k-26k tokens fit in context; full context (~73%) beats Mem0's best; no knowledge-update questions; category 5 excluded; some BLIP captions lack needed info; misattributed speakers; multiple valid answers.
  - Update claiming '80% at under 200 ms' dated 'December 9, 2015' (evident typo); unverifiable.
  - Zep scores 75.14 +/- 0.17 when configured correctly, about 10% above Mem0g relative; Mem0 allegedly gave both speakers the user role, put timestamps in message text, and ran searches sequentially (Zep p95 0.632 s vs 0.778 s reported).
  - LoCoMo problems: category 5 lacks ground truth, some image questions unanswerable from captions, wrong speaker attributions, ambiguous questions, no knowledge-update questions; conversations fit in modern windows and full context (about 73%) beat Mem0's best (about 68%).
  - Public conversations run about 16k-26k tokens.
  - Zep scored 65.99 when Mem0 ran it and 75.14 when Zep did; across four teams and two backbones 59.22 to 79.09.
  - Says Mem0 misconfigured Zep (both speakers as user, timestamps in text, sequential search); Zep rerun 75.14 +/- 0.17.
  - **Notes disagree:** Disputes Mem0's Zep figure (65.99); Mem0's counter-claim (Zep 58.44+/-0.20 on categories 1-4) appears only in a search summary with unidentified source.
  - **Notes disagree:** Mem0 reports Zep at 65.99 J; Zep reports 75.14; the disagreement is attributed by Zep to Mem0 misconfiguration.
  - **Notes disagree:** Mem0 reports Zep 65.99; Zep reports 75.14 for itself.
  - **Notes disagree:** 65.99 (run by Mem0) vs 75.14 (run by Zep).
  - **Notes disagree:** 65.99 (Mem0) vs 75.14 (Zep) on LoCoMo.
- **Evidence level:** vendor; disputed
- **What we learned for CORTEX:**
  - Vendor-vs-vendor benchmark disputes are a reason not to rely on published LoCoMo leaderboards.
  - Reinforces that vendor-run benchmark numbers are configuration-dependent; we publish losses and use independent/own held-out sets.
  - Who configures a rival system moves scores more than claimed margins; we build every arm ourselves with a shared harness and disclose it.
  - Leaderboard margins are artefacts of configuration.
  - Competitor-run baselines are unreliable.
- **Use in our paper:** contrast or negative result (benchmark reliability)

**[dmr2023] DMR (Deep Memory Retrieval) benchmark, as used by MemGPT and Zep.** MemGPT authors / Zep. from MemGPT paper (arXiv 2310.08560); used in Zep paper. no URL in notes
- **What it is:** Multi-session chat fact-retrieval benchmark introduced with MemGPT and used by Zep; Zep calls it inadequate.
- **Key findings:**
  - Saturated: full conversation scores 94.4% (gpt-4-turbo) to 98.0% (gpt-4o-mini); about 60 messages per conversation, single-turn fact retrieval, ambiguously phrased questions (Zep).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Do not use DMR numbers as evidence of memory quality.
- **Use in our paper:** contrast or negative result

**[letta2025contextbench] Letta Context-Bench and Terminal-Bench 2.0 harness effects.** Letta; various. Leaderboard last updated 2026-03-13. https://leaderboard.letta.com/
- **What it is:** Filesystem Suite of chained file operations and entity tracing plus a Skills Suite; measures model skill at file navigation, not memory systems.
- **Key findings:**
  - Top Filesystem: gpt-5.2-codex-xhigh 93% ($44.46), gpt-5.4-xhigh 89%, claude-sonnet-4-6 88% ($116.09).
  - Terminal-Bench 2.0 harness effects are large: one write-up reports GPT-5.3-Codex at 64.7-78.4% depending on harness (not re-opened).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - No practitioner-run coding-memory leaderboard exists; results must be reported per harness.
- **Use in our paper:** contrast

**[salesforce2024summhay] SummHay: summary of a haystack.** Salesforce. arXiv 2407.01370, 2024. https://arxiv.org/html/2407.01370v1
- **What it is:** Holistic summarisation benchmark over about 100 documents (about 93k tokens), each insight repeated in at least 5 documents; joint score is coverage times citation.
- **Key findings:**
  - Joint score (Claude 3 Opus / GPT-4o / Gemini 1.5 Pro): long context 18.0/11.4/37.8; keyword retriever 28.6/27.3/30.8; Rerank3 31.9/30.8/36.0; oracle retrieval 42.5/43.4/44.6; estimated human 56.1.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Holistic questions stay hard even with oracle retrieval; news/conversation documents, not agent transcripts.
- **Use in our paper:** contrast (holistic questions not coding-specific)

**[tan2025membench] MemBench: Towards More Comprehensive Evaluation on the Memory of LLM-based Agents.** Tan et al.. arXiv 2506.21605, Jun 2025 (ACL 2025 Findings). https://arxiv.org/abs/2506.21605
- **What it is:** Benchmark of factual vs reflective memory in participation and observation scenarios, scored on effectiveness, efficiency and capacity.
- **Key findings:**
  - Headline numbers not captured in either notes file; results not read.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Included for completeness; no numbers used.
- **Use in our paper:** benchmark we run (not run; results unread)

**[cognee_nd_evalguide] Cognee: agent memory evaluation datasets and benchmarks guide.** Cognee. Cognee guide (undated in notes). https://www.cognee.ai/agent-memory-evaluation-datasets-benchmarks
- **What it is:** Vendor guide summarising agent-memory benchmarks.
- **Key findings:**
  - Earlier MemoryAgentBench version had every method at or below 7% on multi-hop and GPT-4o memory agents at about 60% on single-hop; BEAM contradiction resolution about 0.357 at 1M and 0.325 at 10M (all search summary).
  - **Notes disagree:** Its 7% multi-hop figure conflicts with the 28% in MemoryAgentBench v4 (benchmarks_findings).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Source of the older multi-hop forgetting figure that conflicts with v4.
- **Use in our paper:** contrast or negative result

**[trustmem2606] TRUSTMEM (cited for HaluMem-Medium size).** unknown. arXiv 2606.25161, 2026. https://arxiv.org/pdf/2606.25161
- **What it is:** Paper cited in a search summary for HaluMem-Medium's size.
- **Key findings:**
  - HaluMem-Medium has 30,073 turns from 20 users (search summary).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Minor.
- **Use in our paper:** contrast or negative result (minor)


**[sibyllabs2026memory] Sibyl Labs memory: benchmark page.** Sibyl Labs, LLC (formed April 2026). Docs page updated 2026-06-29. https://docs.sibyllabs.org/benchmarks · product https://sibyllabs.org/products/memory
- **What it is:** Commercial agent-memory plugin (local store; "no vector database, no embeddings" per a repo snippet); the company also sells a $SIBYL crypto token.
- **Key findings:**
  - Claims 95.6% (Claude Opus 4.6) / 93.6% (Sonnet 4.6) on LongMemEval **Oracle** (only the evidence sessions given), not LongMemEval-S/M; judge not stated; run date not given.
  - Plugin: 95.1% excluding 30 preference questions, 90.6% over all 500; "independent reproduction" ~95.2% is a vendor-published bounty with an unnamed tester.
- **Evidence level:** vendor self-reported, thin methodology (marketing-grade)
- **What we learned for CORTEX:**
  - Oracle is the easy lane: the LongMemEval paper's GPT-4o scores 0.870 on Oracle with no memory system at all vs 0.606 on S, so Oracle claims say little about retrieval.
- **Use in our paper:** contrast (why vendor headline numbers are not comparable)

**[mem02026benchmarks] AI memory benchmarks in 2026 (Mem0).** Mem0. Mem0 library page, 2026. https://mem0.ai/library/agent-memory/ai-memory-benchmarks-in-2026
- **What it is:** Vendor benchmark page after an April 2026 algorithm update.
- **Key findings:**
  - LongMemEval 94.4% (500 q), LoCoMo 92.5%, ~6.8-7.0k tokens per query, p50 ~1 s; earlier 67.8 / 71.4; reader model not named (judge GPT-4o per the LongMemEval repo).
- **Evidence level:** vendor self-reported
- **What we learned for CORTEX:**
  - Without a named reader model the number cannot be compared: reader choice alone moves vendor scores by 10+ points (Supermemory 97 with gpt-4o vs 84.6 with gpt-5; Mastra 84.2 vs 94.9).
- **Use in our paper:** contrast

**[backboard2026claims] Backboard memory claims (press).** BetaKit article on Backboard.io, 2026. https://betakit.com/backboard-io-claims-its-ai-has-a-better-memory-than-yours/
- **What it is:** Press report of vendor claims.
- **Key findings:**
  - LoCoMo 90.1% (GPT-4.1 judge, scripts public), LongMemEval 93.4% run by an affiliated evaluator; full report "forthcoming" (secondary-only, verify before citing).
- **Evidence level:** secondary-only (vendor + affiliated evaluator)
- **What we learned for CORTEX:**
  - "Independent" in vendor material often means paid or affiliated.
- **Use in our paper:** contrast

**[hyperb1iss2026landscape] AI memory landscape and sibyl retrieval tests (hyperb1iss/sibyl).** Stefanie Jane (hyperb1iss), project documentation, 2026. https://hyperb1iss.github.io/sibyl/testing/ai-memory-landscape.html
- **What it is:** Open-source memory project (SurrealDB graph; unrelated to Sibyl Labs) with a survey of published memory scores.
- **Key findings:**
  - Reports retrieval-only LongMemEval-S (500/500 hit@5, 96.96% strict R@5, 98.90% R@10) and withdrew an earlier QA headline: "does not currently publish a citable LongMemEval-S number".
- **Evidence level:** self-reported (retrieval lane only), explicit about limits
- **What we learned for CORTEX:**
  - Keep three lanes apart: retrieval recall (any vs strict-all), QA accuracy on S/M, and Oracle; CORTEX's judge-free evidence seen belongs to the retrieval lane.
- **Use in our paper:** method we build on (lane separation) / contrast

**[timem2026] TiMem (temporal memory).** arXiv 2601.02845, 2026. https://arxiv.org/pdf/2601.02845
- **What it is:** Academic temporal memory system.
- **Key findings:**
  - LoCoMo LLM-judge 75.30 +/- 0.16; LongMemEval-S ~79 (secondary-only, verify before citing).
- **Evidence level:** secondary-only
- **What we learned for CORTEX:**
  - Academic self-run numbers sit 15-20 points below vendor headlines on the same benchmarks.
- **Use in our paper:** related work

## 2. Memory architectures and products

**[chhikara2025mem0] Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory.** Chhikara et al.. arXiv 2504.19413, 2025. https://arxiv.org/abs/2504.19413
- **What it is:** Vendor paper on Mem0 (LLM-driven extract/update memory) and Mem0g (graph variant), evaluated on LoCoMo.
- **Key findings:**
  - Extraction uses conversation summary (refreshed asynchronously), last m=10 messages and the new pair; update retrieves top s=10 similar memories and the LLM picks ADD, UPDATE, DELETE or NOOP via function calling.
  - Mem0g marks obsolete relationships invalid rather than deleting them.
  - No accuracy, precision or recall is published for the update decisions, contradiction checks or Mem0g resolver; only end-to-end LoCoMo QA.
  - LoCoMo (10 conversations, ~200 questions each, adversarial category excluded, unnamed 'more capable LLM' judge, 10 runs mean +/- 1 SD) overall J: full-context 72.90+/-0.19; Mem0g 68.44+/-0.17; Mem0 66.88+/-0.15; Zep 65.99+/-0.16; best RAG (k=2, chunk 256) 60.97; LangMem 58.10; OpenAI memory 52.90; A-Mem 48.38.
  - p95 latency Mem0 1.44 s vs full-context 17.12 s; memory tokens per query 1,764 vs 26,031; Mem0's best system is below full context.
  - SD (~0.15-0.20 points) reflects generation and judge randomness only, not question sampling.
  - LoCoMo (adversarial excluded, gpt-4o-mini) overall J: full context 72.90, Mem0g 68.44 (3,616 tokens), Mem0 66.88 (1,764 tokens), Zep (Mem0's run) 65.99, best raw-chunk RAG 60.97, LangMem 58.10, OpenAI memory 52.90, A-Mem 48.38.
  - Context tokens 1,764 vs 26,031 for full context; total latency p95 1.44 s vs 17.12 s; search alone p50 0.148 s / p95 0.200 s. Claims +26% relative J over OpenAI, 91% lower p95 latency, >90% fewer tokens.
  - Mem0 claims Zep's footprint exceeds 600k tokens per conversation vs ~26k raw; Mem0 ~7k, Mem0g ~14k. Extraction prompt not published; judge model not captured in notes; peer-review status unconfirmed.
  - Per-category J (Mem0): single-hop 67.13, multi-hop 51.15, open-domain 72.93, temporal 55.51.
  - LoCoMo J score (gpt-4o-mini, adversarial excluded, mean over 10 runs): full context 72.90 +/- 0.19 (26,031 tokens, p95 17.117 s), Mem0g 68.44, Mem0 66.88 (1,764 tokens, p95 1.440 s), Zep as run by Mem0 65.99, best RAG 60.97 (256-token chunks, k=2), LangMem 58.10, OpenAI memory 52.90, A-Mem 48.38.
  - Computed from the table: 6.0 J points below full context for about 93% fewer tokens and about 92% lower p95 latency.
  - LoCoMo: full context 72.90 vs Mem0 66.88 vs graph variant 68.44; context tokens 1,764 vs 26,031; p95 latency 1.44 s vs 17.12 s.
  - Delete destroys history; graph variant marks conflicting relations invalid.
  - Own table: full context 72.90 J beats Mem0 66.88 and Mem0g 68.44; no accuracy published for update decisions
  - Its run gives A-MEM a judge score of 48.38 overall.
  - LoCoMo 66.88 (Mem0g 68.44) vs full context 72.90 [vendor].
  - LangMem LoCoMo 58.10 J with 127 context tokens and search p95 59.82 s in Mem0's run; Zep 65.99.
  - Reports context tokens and p50/p95 latency per system.
  - LoCoMo 92.5, LongMemEval 94.4, BEAM-1M 64.1, BEAM-10M 48.6, under 7k tokens per call; April post gave 91.6/93.4 (old algorithm 71.4/67.8) with +/-1 interval from judge inconsistency; gains largest on temporal (+29.6) and multi-hop (+23.1).
  - Mem0 warns the benchmarks can be improved by aggressive retrieval, larger context or frontier models.
  - LoCoMo 71.4 to 92.5; LongMemEval 67.8 to 94.4; BEAM 64.1 (1M) and 48.6 (10M); ~6.7k-7.0k mean tokens per query. Earlier page versions showed 91.6 / 93.4.
  - Page caveats: "+/-1 point" judge inconsistency; managed-platform scores include "proprietary optimizations not available in the open-source SDK"; reader and judge not named. Eval code github.com/mem0ai/memory-benchmarks.
  - **Notes disagree:** Mem0 LoCoMo scores are disputed by Zep (Zep reports 75.14+/-0.17 run correctly vs 65.99 in this paper).
  - **Notes disagree:** Mem0 describes LoCoMo as 10 conversations of ~200 questions; the LoCoMo paper reports 50 conversations and 7,512 QA.
  - **Notes disagree:** Mem0 LoCoMo scores by different teams: 61.69 (LightMem), 62.47 (MIRIX), 64.57 (MemOS), 66.88 (Mem0 itself); raw-chunk RAG < Mem0 in Mem0's run but NaiveRAG 63.64 > Mem0 61.69 in LightMem's run.
  - **Notes disagree:** A-MEM and Mem0 papers permute LoCoMo category labels for the same numbers.
  - **Notes disagree:** Zep disputes Mem0's configuration of Zep: 65.99 (Mem0 run) vs 75.14 (Zep run).
  - **Notes disagree:** Mem0's 2026 pages report much higher numbers (see mem0blog2026).
  - **Notes disagree:** Own pages disagree: 91.6/93.4 vs 92.5/94.4.
  - **Notes disagree:** Mem0 2026 numbers: April post 91.6/93.4 vs later pages 92.5/94.4.
- **Evidence level:** vendor; self-reported; vendor (public harness)
- **What we learned for CORTEX:**
  - Candidate retrieval (top-10) caps conflict-detection recall; CORTEX's own supersession audit is already more measurement than the vendor publishes.
  - Context-cost reporting (tokens per query, latency) is a model for our context-chars metric.
  - Its own table shows full context beating extraction (6-point deficit): vendor-acknowledged evidence that extraction loses information, supporting raw text as the stored value.
  - Write path (rolling summary + recent window + new pair to a small model, candidates via BM25) is the analogue of our background extractor; we replace DELETE with supersede.
  - Case for extraction is cost and latency, not accuracy; we report context chars and latency next to accuracy for the same reason.
  - Judge not named ('a separate, more capable LLM'); a cautionary example for judge reporting.
  - Gains are cost not accuracy; informs CORTEX's append-only supersession.
  - Update decisions unvalidated.
  - Competitor re-run lower than A-MEM's own numbers.
  - DELETE-style reconciliation is what not to copy; cost/latency reporting per system is a practice to follow.
  - Hybrid lexical + semantic + entity fusion transfers.
  - The move to ADD-only extraction supports our append-only records with explicit supersession.
  - Report tokens per query beside accuracy in the same unit.
- **Use in our paper:** baseline we compare to (conceptually); contrast on conflict-resolution measurement

**[packer2023memgpt] MemGPT: towards LLMs as operating systems.** Packer et al.. arXiv 2310.08560 (v2 12 Feb 2024); peer review unconfirmed. https://arxiv.org/html/2310.08560
- **What it is:** Treats the context window like RAM: in-context working context plus FIFO queue with recursive summary, with recall storage (full raw messages) and archival storage (vector searched), paged via self-issued function calls.
- **Key findings:**
  - DMR accuracy base -> MemGPT: GPT-3.5 Turbo 38.7% -> 66.9%; GPT-4 32.1% -> 92.5%; GPT-4 Turbo 35.3% -> 93.4% (baseline is a recursive-summary variant).
  - Queue manager: memory-pressure warning at ~70% of window, flush at 100% evicting ~50% with recursive summary; evicted messages stay in recall storage.
  - Nested key-value retrieval (140 UUID pairs, ~8k tokens): GPT-3.5 0% at one nesting level, GPT-4/GPT-4 Turbo 0% by three levels, MemGPT with GPT-4 consistent.
  - Cost in others' LoCoMo runs: 16,977 tokens and 4.3 LLM calls per response (MemoryOS), F1 29.13. MemoryAgentBench overall 28.3.
  - Cited for keeping full history in recall storage; scored 28.3 on MemoryAgentBench.
  - DMR with GPT-4 32.1% -> 92.5% vs recursive summary; full conversation scores 94.4-98.0% (benchmark saturated)
  - Deep memory retrieval accuracy, lossy summary vs MemGPT: GPT-3.5 Turbo 38.7% vs 66.9%; GPT-4 32.1% vs 92.5%; GPT-4 Turbo 35.3% vs 93.4%. ROUGE-L: .394 to .629, .296 to .814, .359 to .827.
  - **Notes disagree:** Zep re-labels MemGPT's 35.3% GPT-4 Turbo baseline as 'Recursive Summarization' and adds a full-conversation baseline of 94.4%; Zep could not reproduce MemGPT with gpt-4o-mini.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Clearest 'keep everything raw, curate a small always-loaded summary' design; Claude Code already has the tiers (CLAUDE.md = core, JSONL transcripts = recall).
  - Compaction keeps evicted messages retrievable, in contrast to lossy in-context summaries.
  - CLAUDE.md is the core memory and JSONL transcripts the recall storage.
  - Raw recall storage plus small editable core mirrors the CORTEX layout.
  - Raw history outside the context with paging is the pattern CORTEX follows; the task was designed by the authors.
- **Use in our paper:** method we build on (tiered raw + core) / baseline concept

**[zep2025graphiti] Zep: A Temporal Knowledge Graph Architecture for Agent Memory.** Rasmussen et al.. arXiv 2501.13956, 2025. https://arxiv.org/abs/2501.13956
- **What it is:** Vendor paper on Zep/Graphiti, a bi-temporal knowledge-graph memory with LLM-driven entity/fact dedup and edge invalidation.
- **Key findings:**
  - Every edge carries four timestamps: t_valid/t_invalid (event time) and t'_created/t'_expired (transaction time); an old edge is invalidated only when the contradiction overlaps in time; new information wins on the transaction timeline.
  - Entity dedup: 1024-d embedding plus full-text search, then an LLM decides and writes merged name/summary; fact dedup searches only edges between the same entity pair; writes use predefined Cypher.
  - Communities by label propagation; incremental updates drift from a full run so periodic full refreshes are needed.
  - LongMemEval_S vs full context, gpt-4o-mini / gpt-4o: 63.8% vs 55.4% and 71.2% vs 60.2% (the 15.2%/18.5% headlines are relative; absolute +8.4 and +11.0); about 1.6k vs 115k context tokens; about 90% lower latency.
  - Knowledge-update got worse with gpt-4o-mini (76.9 to 74.4) and better with gpt-4o (78.2 to 83.3); single-session-assistant got worse with both (81.8 to 75.0; 94.6 to 80.4).
  - Paper has internal inconsistencies: top-10 vs top-20 retrieved items, and the gpt-4o single-session-user row duplicates the gpt-4o-mini row.
  - DMR: Zep 94.8% vs full conversation 94.4% (gpt-4-turbo); 98.2% vs 98.0% (gpt-4o-mini); MemGPT 93.4%, recursive summarization 35.3%. Zep itself calls DMR inadequate (about 60 messages, fits in context).
  - LongMemEval_S (~115k tokens): gpt-4o Zep 71.2% vs full context 60.2%, latency 2.58 s vs 28.9 s, context 1.6k vs 115k tokens; gpt-4o-mini 63.8% vs 55.4%. Stated +15.2%/+18.5% are relative; absolute +8.4/+11.0 points (computed in notes).
  - Loses to full context on single-session-assistant (gpt-4o 94.6 -> 80.4; gpt-4o-mini 81.8 -> 75.0) and on knowledge-update with gpt-4o-mini (76.9 -> 74.4). Single-session-user row identical for both models (possible transcription error).
  - Edge invalidation: contradicted edge gets t_invalid = new edge t_valid; four timestamps per edge (t_valid, t_invalid, t'_created, t'_expired). Retrieval: cosine + BM25 + BFS, rerankers RRF/MMR/episode-mentions/node-distance/cross-encoder.
  - Latency caveat: Zep queried from a residential laptop to AWS, network latency absent from the baseline. Stated limitations: BFS and episode traceability not evaluated; no independent replication found.
  - LongMemEval: Zep 71.2 vs full context 60.2; lost 6.8 and 14.2 points to full context on single-session-assistant questions.
  - Incrementally maintained communities drift and need periodic full refreshes.
  - Duplicate search only among edges between the same two entities; invalidate old edge only when facts overlap in time; contradiction needs explicit evidence old fact ended; recency alone is not contradiction; facts with different numbers or dates are never duplicates.
  - Second URL: graphiti_core/utils/maintenance/edge_operations.py
  - No published accuracy for invalidation
  - "never mark facts as duplicates when numbers, dates or key qualifiers differ"
  - LongMemEval-S gpt-4o 60.2% full context to 71.2% with 115k to 1.6k context tokens and 28.9 s to 2.58 s latency; gpt-4o-mini 55.4% to 63.8%.
  - Temporal reasoning 36.5 to 54.1 (mini) and 45.1 to 62.4 (4o); preference 30.0 to 53.3 / 20.0 to 56.7; single-session-assistant 81.8 to 75.0 / 94.6 to 80.4 (worse); knowledge-update 76.9 to 74.4 (worse) / 78.2 to 83.3.
  - LongMemEval_S: 71.2 vs 60.2 full context (gpt-4o), 63.8 vs 55.4 (gpt-4o-mini); biggest gains single-session-preference (+23.3 / +36.7 points) and temporal reasoning (+17.6 / +17.3).
  - LongMemEval_S 71.2% vs 60.2% full context (gpt-4o), 1.6k vs 115k context tokens [vendor].
  - Single-session-assistant 81.8 -> 75.0 vs full context.
  - LoCoMo 75.14 +/- 0.17 in Zep's own rerun vs 65.99 in Mem0's run; zep queried from Boston to AWS us-west-2 while full context had no network latency.
  - **Notes disagree:** Zep paper top-10 vs top-20 retrieved items stated in different sections; duplicated per-type row for gpt-4o single-session-user.
  - **Notes disagree:** Mem0 paper reports Zep 65.99 on LoCoMo; Zep blog reports 75.14.
  - **Notes disagree:** LoCoMo score for Zep varies 59.22 (MemOS run) / 65.99 (Mem0 run) / 75.14 (Zep rebuttal) / 79.09 (MIRIX run, different backbone), depending on who runs it.
  - **Notes disagree:** Year placeholder.
  - **Notes disagree:** Latency figures include the network.
  - **Notes disagree:** LoCoMo: 65.99 (Mem0's run) vs 75.14 (Zep's run); Zep alleges Mem0 misconfigured it.
- **Evidence level:** vendor; self-reported
- **What we learned for CORTEX:**
  - valid_from/valid_to map to valid_at/invalid_at; recorded_at to created_at; expired_at is derivable from the superseding record in an append-only log.
  - Drift note suggests periodic full re-canonicalisation of subjects.
  - Source of our append-only supersession design: set valid_to instead of deleting; event-time valid_from/valid_to plus recorded_at; BM25 + n-hop BFS over typed edges as pure-arithmetic parts.
  - Its assistant-side loss mirrors the coding-agent concern that assistant proposals/rejections must stay searchable as raw text.
  - Keeps raw episodes beneath facts, the pattern CORTEX adopts.
  - Judge rules reused for CORTEX supersession (noted as not yet applied at the time).
  - Append-only invalidation is the model for supersession.
  - Contradiction criteria not yet applied to the CORTEX judge prompt.
  - Supports dated facts with supersession (CORTEX valid_from/valid_to); the assistant-turn loss shows graph-only memory can lose raw detail.
  - Take invalidation (valid_to on supersession) for knowledge-update questions.
  - Keep the raw episode under the extracted fact and invalidate rather than delete: adopted as supersession with valid_to.
- **Use in our paper:** method we build on (bi-temporal supersession) and baseline we compare to

**[lee2024readagent] ReadAgent: gist memory for long documents.** Authors not named in the notes. arXiv 2402.09727, 2024. https://arxiv.org/html/2402.09727
- **What it is:** The LLM picks pause points to form pages and writes a short gist per page; at question time it looks up raw pages from gists and answers (gist as key, raw page as value).
- **Key findings:**
  - Extends effective context 3.5-20x and beats retrieval, full-context and gist-only baselines on QuALITY, NarrativeQA, QMSum.
  - QuALITY dev (PaLM 2-L): ReadAgent-S 87.17, ReadAgent-P 86.91, full raw text 85.83, gists only 77.52, BM25 top-4 84.42, neural retrieval top-4 84.88; LLM-chosen breakpoints 86.83 vs fixed pages 85.71.
  - NarrativeQA: +12.97% LLM rating and +31.98% ROUGE-L over best retrieval baseline at about 20x effective context; QMSum 46.57 vs 40.81 rating.
  - Gists omit details and the model may hallucinate them.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Gist plus lookup is one ancestor of loss-aware pins with pointers.
  - Closest published analogue of card-as-key, raw-as-value; gists alone lose about 8 points.
- **Use in our paper:** method we build on (gist keys over raw values)

**[zep2025graphitib] Graphiti (getzep/graphiti): edge_operations.py and dedupe_edges.py.** Zep (open-source code). GitHub getzep/graphiti main, read 2026-11-04. https://raw.githubusercontent.com/getzep/graphiti/main/graphiti_core/utils/maintenance/edge_operations.py
- **What it is:** Open-source temporal knowledge-graph code; read for how edge duplicate and contradiction resolution is implemented (may differ from the 2025 paper).
- **Key findings:**
  - resolve_extracted_edges runs two hybrid (RRF) searches with the new fact's embedding: one restricted to the same endpoints (duplicates), one unfiltered (invalidation).
  - Exact normalised-text matches are reused without a model call; one small-model call (dedupe_edges.resolve_edge) returns duplicate_facts and contradicted_facts.
  - created_at is never changed by invalidation; overlapping periods with an older candidate get invalid_at=new.valid_at and expired_at=now; out-of-order ingestion closes the new edge instead.
  - Prompt: contradiction only if facts 'cannot both be true' with explicit evidence of termination or replacement; recency alone, meeting dates, snapshots, 'updates' headings are not contradictions; role/ownership facts coexist with progress updates; never mark facts duplicate when numbers, dates or key qualifiers differ.
  - invalid_at records when a fact stopped being true and expired_at when the system learned it; time-scoped queries return edges with valid_at <= query time and invalid_at later or null.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Published rule set adopted for CORTEX's conflict-judge prompt (supersedes / coexists / duplicate).
  - Supersession should compare valid_from, never recorded_at, to handle interleaved live capture and backfill.
  - Confirms the event-time vs transaction-time reading of Graphiti's fields.
- **Use in our paper:** method we build on (contradiction criteria)

**[letta2026contextrepos] Context Repositories.** Letta. Letta blog, 12 Feb 2026. https://www.letta.com/blog/context-repositories
- **What it is:** Git-backed markdown memory with pinned system/ folder, file tree always in prompt, worktree-isolated subagents, reflection and defragmentation jobs.
- **Key findings:**
  - No numbers; subagents merge via git conflict resolution.
  - No benchmark in the post; Letta claims "#1 model-agnostic OSS harness" on Terminal-Bench (Dec 2025).
- **Evidence level:** vendor; vendor; not re-opened by the researcher
- **What we learned for CORTEX:**
  - Closest product design to a local file-based memory.
  - Git-versioned memory and a periodic defragmentation pass are ideas we do not yet have.
- **Use in our paper:** method we build on (design ideas)

**[mastra2025observational] Mastra Observational Memory.** Mastra. Mastra research page (year inferred). https://mastra.ai/research/observational-memory
- **What it is:** Background observer/reflector agents (gemini-2.5-flash) replace raw messages with dated, prioritised observations; no retrieval; always-loaded log.
- **Key findings:**
  - 94.87% with a gpt-5-mini reader, 93.27% with gemini-3-pro (search summary; readers and judges differ across vendors).
  - LongMemEval-S: 84.23 (gpt-4o) vs full context 60.20, Mastra RAG 80.05, oracle sessions 82.40; 94.87 with gpt-5-mini.
  - Average context about 30k tokens per question; compression about 3-6x on text.
  - Single-session-preference has only 30 questions and scores 73.3-100% depending on model; no independent replication.
  - Reports observation blocks the conversation while it runs and that Claude 4.5 models did not work as observer or reflector at the time (unverified secondary report).
  - Secondary report cited for the same operational caveats; no numbers in the notes.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Vendor numbers use newer readers and are not comparable.
  - About 30k tokens per question is the opposite of low context; useful only as a dated, prioritised observation format for the SessionStart brief.
  - Operational caveats for background-observer designs.
  - Vendor-adjacent press, not evidence.
- **Use in our paper:** contrast or negative result (high context); numbers we cannot replicate

**[mirix2025] MIRIX: multi-agent memory system for LLM-based agents.** MIRIX authors (names not in notes). arXiv 2507.07957, 10 Jul 2025. https://arxiv.org/html/2507.07957
- **What it is:** Six typed memory stores (core, episodic, semantic, procedural, resource, knowledge vault) with per-type managers and 'Active Retrieval' that first generates a topic from the input.
- **Key findings:**
  - LoCoMo (gpt-4.1-mini, GPT-4.1 judge) overall: MIRIX 85.38, full context 87.52, Zep 79.09, LangMem 78.05, Mem0 62.47, RAG-500 51.62; MIRIX wins only multi-hop (83.70 vs 77.70).
  - ScreenshotVQA (gemini-2.5-flash): MIRIX 0.5950 at 15.89 MB vs SigLIP@50 RAG 0.4410 at 15.07 GB (about 35% higher accuracy, 99.9% less storage); Gemini long context 0.1166.
  - Others' runs: MemOS gets MIRIX 64.33 LoCoMo and 43.49 LongMemEval; MemoryAgentBench overall 26.2 (gpt-4o-mini) / 37.7 (gpt-4.1-mini).
  - Own table: full context 87.52 vs MIRIX 85.38 on LoCoMo.
  - 85.38 on LoCoMo self-reported; 64.33 in MemOS's run; MemoryAgentBench overall 26.2; MemoryArena 0.13.
  - **Notes disagree:** Self-report 85.38 vs MemOS re-run 64.33 on LoCoMo (backbones differ).
  - **Notes disagree:** See MemOS re-run: 64.33.
  - **Notes disagree:** LoCoMo 85.38 (own) vs 64.33 (MemOS run).
- **Evidence level:** self-reported; disputed
- **What we learned for CORTEX:**
  - Procedural memory (workflows/steps) is relevant to coding agents; bm25_match and string_match modes are already embedding-free. Its claim to beat 'best existing' excludes full context.
  - Full context beats memory on short histories.
  - Typed stores without evidence they help; numbers fall sharply when others re-run.
- **Use in our paper:** contrast or negative result (typed stores, self-report vs re-run)

**[unknown2026magma] MAGMA: multi-graph agentic memory.** Authors not named in the notes. arXiv 2601.03236, Jan 2026. https://arxiv.org/html/2601.03236v1
- **What it is:** Each memory item sits in semantic, temporal, causal and entity graphs; causal edges are inferred in a background slow path (one LLM call per node over its 2-hop neighbourhood); retrieval is a policy-guided traversal.
- **Key findings:**
  - LoCoMo judge (gpt-4o-mini): MAGMA 0.700, Nemori 0.590, A-MEM 0.580, MemoryOS 0.553, full context 0.481; Mem0 not evaluated.
  - Ablation: no traversal policy 0.637; no causal links 0.644; no temporal backbone 0.647; no entity links 0.666.
  - 3.37k tokens and 1.47 s per query; build 0.39 h vs 1.01 h A-MEM and 0.29 h Nemori.
  - LongMemEval-S (gpt-4o-mini) average 61.2 vs 55.0 full context using 0.7-4.2K tokens; single-session-preference 73.3% vs 6.7% for full context.
  - **Notes disagree:** MAGMA gives Nemori 56.2 on LongMemEval-S (gpt-4o-mini); Nemori's own paper reports 64.2.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Only quantitative hint (-5.6 judge points without causal links) for causal links; our typed graph gave no held-out gain, so we use links as bridge keys, not traversal.
- **Use in our paper:** contrast or negative result (graph traversal); numbers we cannot replicate

**[vectorize2025hindsight] Hindsight (TEMPR) agentic memory.** Vectorize. arXiv 2512.12818. https://arxiv.org/abs/2512.12818
- **What it is:** Agent memory with four parallel searches (semantic, BM25, entity graph, temporal) merged by RRF.
- **Key findings:**
  - 91.4% with Gemini-3, 89.0% with GPT-OSS 120B (search summary).
  - Open 20B model: 39% full context to 83.6%; larger backbone 91.4% LongMemEval and 89.61% LoCoMo vs 75.78% for strongest prior open system.
  - Four-channel RRF description comes from press, not the paper.
  - Describes TEMPR as semantic vectors, BM25, graph traversal over shared entities, temporal filtering merged by RRF.
  - LongMemEval-S: OSS-20B 83.6 vs 39.0 full context on same backbone; OSS-120B 89.0 and Gemini-3 91.4 with no same-backbone baseline.
  - LoCoMo 83.18 / 85.67 / 89.61; no component ablation.
  - README claims state of the art on LongMemEval and an unverified external reproduction; prior notes record 91.4%.
- **Evidence level:** vendor; self-reported; vendor; items marked as not re-opened
- **What we learned for CORTEX:**
  - Vendor number via a secondary article.
  - Same fusion pattern as CORTEX hybrid; claims unverified.
  - Only source for the channel description.
  - No ablation, so nothing specific to adopt; unreplicated.
  - Its graph and reflect layers overlap what showed no held-out gain for us; the temporal channel is the untested piece.
- **Use in our paper:** contrast or negative result (vendor)

**[agentnative2026memory] Are We Ready For An Agent-Native Memory System?.** unknown (OpenDataBox/MemoryData). arXiv 2606.24775, 2026. https://arxiv.org/abs/2606.24775
- **What it is:** Study of 12 memory systems and 2 baselines across 5 workloads and 11 datasets with a ready testbed.
- **Key findings:**
  - 'No single architecture wins everywhere'; hybrid/graph more stable (summary, unverified numbers).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Testbed candidate; consistent with no single winner.
- **Use in our paper:** benchmark we run (candidate testbed)

**[chan2024cag] Don't do RAG: when cache-augmented generation is all you need.** Chan et al.. arXiv 2412.15605, 2024. https://arxiv.org/abs/2412.15605
- **What it is:** Preloads all relevant resources into the extended context and caches runtime parameters.
- **Key findings:**
  - For a constrained knowledge base removes retrieval latency and gives comparable or superior results to RAG.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Notes reject whole-archive CAG for CORTEX: focused context beats full context (Chroma) and grep at 309k characters still lost on delivery.
- **Use in our paper:** contrast or negative result (do not preload archive)

**[langchain2025langmem] LangMem SDK launch.** LangChain. blog. https://blog.langchain.com/langmem-sdk-launch
- **What it is:** Semantic, episodic, procedural memory; procedural memory stored as rewritten instructions.
- **Key findings:**
  - No headline benchmark; LoCoMo 58.10 J in Mem0's run.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Prompt optimiser that learns from feedback.
- **Use in our paper:** related method

**[langmem2025] LangMem.** LangMem. LangMem (as cited in other papers). no URL in notes
- **What it is:** System that appears in the notes only inside other papers' tables; no primary source was fetched.
- **Key findings:**
  - LoCoMo J 58.10 with 127 context tokens, search p95 59.82 s (Mem0's run); MIRIX run 78.05; LongMemEval-S 37.20 (gpt-4o-mini) / 50.80 (Qwen3) / 49.20 (GLM-4.6) in LightMem's run.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Latency (59.82 s search p95) shows some memory libraries are unusable inline.
- **Use in our paper:** contrast (appears only in others' tables)

**[letta2025memorydocs] Letta blog: agent memory (core, recall, archival memory).** Letta. Letta blog, 7 Jul 2025. https://www.letta.com/blog/agent-memory
- **What it is:** Vendor post describing Letta's memory model: editable core blocks, recall memory (full history on disk), archival memory, and recursive summarization on overflow.
- **Key findings:**
  - Core memory blocks have label, description, value and character limit, pinned to context and shareable across agents; overflow evicts e.g. 70% of messages recursively summarised.
  - Blocks can be attached to several agents; 'all messages are stored', so old messages stay retrievable after compaction via API and retrieval tools. Exact memory tool names could not be verified from the fetched pages.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Supports mapping CLAUDE.md/always-loaded files to core memory and transcripts to recall storage.
  - Reinforces that compaction need not destroy raw history if the store is searchable.
- **Use in our paper:** contrast or background (design reference)

**[memobase2025] Memobase.** Memobase. Memobase (as cited in other papers). no URL in notes
- **What it is:** System that appears in the notes only inside other papers' tables; no primary source was fetched.
- **Key findings:**
  - MemOS's tables: LoCoMo 72.01 (leads temporal 81.20 vs MemOS 75.18); LongMemEval overall 72.4, single-session-assistant 23.2, knowledge-update 89.7; HaluMem extraction recall 14.55% (Medium) / 6.18% (Long).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Another extraction-first system collapsing on assistant-side questions.
- **Use in our paper:** contrast (appears only in others' tables)

**[memoryos2025] MemoryOS (memory operating system for personalized agents).** MemoryOS authors (BUPT and Tencent AI Lab; names not in notes). arXiv 2506.06326, 30 May 2025. https://arxiv.org/html/2506.06326
- **What it is:** Three-tier memory (short-term pages, mid-term topic segments, long-term persona/knowledge) with heat-based eviction and promotion; retrieval by cosine plus Jaccard keyword similarity.
- **Key findings:**
  - Average improvements of 49.11% F1 and 46.18% BLEU-1 on LoCoMo over baselines with GPT-4o-mini (relative gains, lexical metrics, no LLM judge).
  - Heat-based mid-term eviction and its isolated effect not confirmed (not in abstract).
  - Heat = N_visit + L_interaction + R_recency (weights 1), R_recency = exp(-dt/mu), mu = 1e7 s; promote segments with heat > 5.
  - LoCoMo (GPT-4o-mini) F1 average 36.23 at 3,874 tokens and 4.9 LLM calls per response vs MemGPT 29.13 at 16,977 tokens / 4.3 calls; abstract claims +49.11% F1, +46.18% BLEU-1 over baselines; GVD accuracy 93.3 vs A-Mem 90.4.
  - In others' runs: LongMemEval-S 44.80 (gpt-4o-mini) below FullText 56.80 (LightMem); LoCoMo J 48.20 (LLaMA-3.1-8B) (Memory-R1). Reports A-Mem at 13.0 LLM calls per response.
  - Not ablated
  - Mem0 comparison run counts 13.0 LLM calls per response for A-MEM
  - Counts 13.0 LLM calls per response for A-MEM; scores 44.80 vs full text 56.80 on LongMemEval-S in LightMem's run.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Gains are self-reported on lexical metrics; not a decay/eviction ablation.
  - Heat score and Jaccard similarity are pure arithmetic; two-stage retrieval (topic then turns) works with BM25 in place of cosine.
  - Heat-based eviction unvalidated.
  - Take visits plus recency as the 'need' term; skip persona promotion.
- **Use in our paper:** method we build on (heat, two-stage retrieval ideas)

**[memos2025] MemOS: a memory operating system for AI.** MemOS authors (MemTensor, Shanghai, plus universities; first/last authors Zhiyu Li and Feiyu Xiong per notes). arXiv 2507.03724 (v4 3 Dec 2025); vendor. https://arxiv.org/html/2507.03724
- **What it is:** Vendor paper on a memory OS with plaintext, activation (KV cache) and parameter memory, MemCube metadata (provenance, version chains, TTL, lifecycle states) and hybrid structured/embedding retrieval.
- **Key findings:**
  - MemCubes can be composed, migrated and fused; the abstract reports no benchmark numbers.
  - LoCoMo (gpt-4o-mini, LLM judge) overall: MemOS 75.80 (1,589 tokens), Memobase 72.01, Mem0 64.57, MIRIX 64.33, Zep 59.22, MemU 56.55, Supermemory 55.34; no full-context row.
  - LongMemEval overall: MemOS 77.8, Memobase 72.4, Mem0 66.4, Zep 63.8 (copied from Zep's paper), Supermemory 58.4, MIRIX 43.49, MemU 38.4; single-session-assistant: MemOS 67.9, Zep 75.0, Mem0 26.8, Memobase 23.2, MemU 19.6, Supermemory 58.9.
  - Load tests: 10 QPS search mean MemOS 440.5 ms (P99 777.1) vs Mem0 1,089 ms vs Zep 571.7 ms (P99 5,348.7); at 40 QPS Zep success fell to ~26.6-26.8%. KV-cache time-to-first-token cut 18.6-94.2%.
  - Backbone judge model not named in the excerpt.
  - Single-session-assistant: Mem0 26.8, Memobase 23.2, MemU 19.6; its re-run gave 64.33 for MIRIX with a different backbone vs MIRIX's own 85.38.
  - Ran MIRIX at 64.33 on LoCoMo; copied Zep's own numbers (no independent Zep replication).
  - **Notes disagree:** MemOS reuses Zep's own gpt-4o-mini LongMemEval numbers verbatim rather than re-running Zep.
  - **Notes disagree:** MemOS-run Zep LoCoMo 59.22 vs Zep's 75.14.
  - **Notes disagree:** MIRIX 85.38 (own) vs 64.33 (MemOS re-run, different backbone).
- **Evidence level:** independent; vendor; disputed
- **What we learned for CORTEX:**
  - Provenance and versioning metadata on each memory unit parallels CORTEX records (source, valid_from/valid_to, supersedes).
  - Metadata fields (provenance ID, version chain, TTL, access frequency, lifecycle state) are plain JSON fields usable in an append-only store; activation/parameter memory is not available to us.
  - Extractors collapse on assistant-said content, which matters for coding.
  - Competitor-run comparisons are unreliable.
- **Use in our paper:** contrast (competitor re-run source of numbers)

**[simonw2025claudememory] Claude.ai memory and ChatGPT memory reverse-engineering (Willison; Gupta).** Simon Willison; Manthan Gupta. Blogs, Sep and Dec 2025. https://simonwillison.net/2025/Sep/12/claude-memory/
- **What it is:** Claude.ai exposes visible tools (conversation_search, recent_chats) over raw history with no preloaded history; ChatGPT memory has four layers with about 33 long-term facts injected every prompt and no RAG over history.
- **Key findings:**
  - HN: 448 and 559 points on the two Claude memory threads. Anecdotal; items not re-opened.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Raw archive plus search tools is the same design our measurements favoured.
- **Use in our paper:** contrast

**[tianpan2026parallel] Parallel agent shared memory contention.** Tian Pan. blog, 20 Apr 2026. https://tianpan.co/blog/2026/04/20/parallel-agent-shared-memory-contention
- **What it is:** Practitioner post on lost updates in shared agent memory.
- **Key findings:**
  - Append-only logs survive while in-place updates do not (practitioner claim).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - No measurement of parallel-session conflicts exists.
- **Use in our paper:** motivation

**[aiweekly2026threads] aiweekly node 2698.** aiweekly. web. https://aiweekly.co/node/2698
- **What it is:** Summary of a Reddit thread on multi-agent memory.
- **Key findings:**
  - Production multi-agent setups reduce to last-write-wins (summary only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Unverified.
- **Use in our paper:** motivation

**[augment2025docs] Augment Agent documentation (memories).** Augment Code. docs. https://docs.augmentcode.com/using-augment/agent
- **What it is:** Local memories applied to all agent requests.
- **Key findings:**
  - Memories stored locally and applied to all Agent requests; no independent evaluation.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Always-injected memories have no evidence.
- **Use in our paper:** related product

**[berges2024memorylayers] Memory Layers at Scale.** Berges et al.. arXiv 2412.09764, 2024. https://arxiv.org/abs/2412.09764
- **What it is:** Trainable key-value lookup layers with up to 128B memory parameters.
- **Key findings:**
  - Beats dense models with more than twice the compute budget, especially on factual tasks.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Not usable through the API.
- **Use in our paper:** contrast or negative result (not usable)

**[cognee2025] Cognee.** Cognee. Cognee (as cited in other papers). no URL in notes
- **What it is:** System that appears in the notes only inside other papers' tables; no primary source was fetched.
- **Key findings:**
  - MemoryAgentBench: overall 20.6, accurate retrieval 28.3.
  - Beats Mem0, Graphiti, LightRAG on 24 HotPotQA questions x 45 runs; BEAM 0.79 at 100K via a review; MemoryAgentBench overall 20.6.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Graph-based memory product below plain BM25 on accurate retrieval.
  - Tiny question set.
- **Use in our paper:** contrast (appears only in others' tables)

**[contextstream_nd_benchmarks] ContextStream benchmarks.** ContextStream. ContextStream site (undated in notes). https://contextstream.io/benchmarks
- **What it is:** Vendor benchmark page.
- **Key findings:**
  - 96.8% on its own LongMemEval run; competitors' numbers copied from vendors, not re-run (search summary).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Example of copied competitor numbers.
- **Use in our paper:** contrast or negative result

**[eyuboglu2025cartridges] Cartridges: lightweight and general-purpose long context representations via self-study.** Eyuboglu et al.. arXiv 2506.06266, 2025. https://arxiv.org/abs/2506.06266
- **What it is:** Trains a small KV cache per corpus offline with a context-distillation objective.
- **Key findings:**
  - Matches in-context learning with 38.6x less memory and 26.4x higher throughput; extends effective context from 128k to 484k tokens on MTOB; composable at inference.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Needs open weights and GPU training; not usable.
- **Use in our paper:** contrast or negative result (not usable)

**[hive2025concurrent] Concurrent writes to a shared agent memory (DEV).** The Hive Collective. DEV post. https://dev.to/the-hive-collective/concurrent-writes-to-a-shared-agent-memory-what-we-shipped-what-we-punted-on-b4l
- **What it is:** Practitioner write-up of concurrent memory writes.
- **Key findings:**
  - Practitioner report only.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports locking/append-only design.
- **Use in our paper:** motivation

**[mastra_nd_rag] Mastra: Use RAG for agent memory.** Mastra. Mastra research page (undated in notes). https://mastra.ai/research/use-rag-for-agent-memory
- **What it is:** Vendor research page on RAG-based agent memory.
- **Key findings:**
  - Earlier RAG about 80% on LongMemEval with gpt-4o (search summary).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Another vendor data point for raw-text RAG.
- **Use in our paper:** contrast or negative result (vendor claim)

**[memu2025] MemU.** MemU. MemU (as cited in other papers). no URL in notes
- **What it is:** System that appears in the notes only inside other papers' tables; no primary source was fetched.
- **Key findings:**
  - MemOS's tables: LoCoMo 56.55; LongMemEval overall 38.4, single-session-assistant 19.6.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Further data point for the assistant-side collapse.
- **Use in our paper:** contrast (appears only in others' tables)

**[openai2025memory] OpenAI memory (ChatGPT memory feature).** OpenAI. OpenAI (as cited in other papers). no URL in notes
- **What it is:** System that appears in the notes only inside other papers' tables; no primary source was fetched.
- **Key findings:**
  - Mem0's run: LoCoMo overall J 52.90 with 4,437 tokens, total p95 0.889 s; per category single-hop 63.79, multi-hop 42.92, open-domain 62.29, temporal 21.71.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Productized memory scores below raw-chunk RAG in Mem0's run.
- **Use in our paper:** contrast (appears only in others' tables)

**[paterson2026memoryfields] Agent memory as a file format (memoryfields).** Cal Paterson. Blog, 2026-08. https://calpaterson.com/memoryfields.html
- **What it is:** Memory as a zip of markdown pages with an optional SQLite vector index described as a deletable cache; "memory should be a data format, not a multi-stage pipeline".
- **Key findings:**
  - HN: 191 points, 96 comments; no measurements.
- **Evidence level:** anecdotal
- **What we learned for CORTEX:**
  - Supports keeping embeddings as a rebuildable cache, not the source of truth.
- **Use in our paper:** contrast

**[sourcegraph2025cody] Changes to Cody Free, Pro and Enterprise Starter plans.** Sourcegraph. blog, 2025. https://sourcegraph.com/blog/changes-to-cody-free-pro-and-enterprise-starter-plans
- **What it is:** Retirement notice.
- **Key findings:**
  - Cody Free/Pro sign-ups stopped 25 Jun 2025, ended 23 Jul 2025; Enterprise unaffected.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Context only.
- **Use in our paper:** related product

**[sun2024ttt] Learning to (learn at test time): RNNs with expressive hidden states (TTT layers).** Sun et al.. arXiv 2407.04620, 2024. https://arxiv.org/abs/2407.04620
- **What it is:** Makes the hidden state a model updated by self-supervised learning on the test sequence.
- **Key findings:**
  - At 125M-1.3B parameters TTT-Linear and TTT-MLP keep reducing perplexity with more context while Mamba cannot after 16k.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Not usable through the API.
- **Use in our paper:** contrast or negative result (not usable)

**[supermemory2025] Supermemory.** Supermemory. Supermemory (as cited in other papers). no URL in notes
- **What it is:** System that appears in the notes only inside other papers' tables; no primary source was fetched.
- **Key findings:**
  - MemOS's tables: LoCoMo 55.34; LongMemEval overall 58.4, single-session-assistant 58.9; HaluMem extraction recall 41.53% (Medium) / 53.02% (Long).
  - About 85% in production (85.2% Gemini-3, 84.6% GPT-5); experimental 'ASMR' about 99%, which the vendor calls 'not our main production Supermemory engine (yet)' (search summary).
  - Production 97% Recall@20 (a retrieval metric); answer-level 85.2 / 84.6; third-party review 81.6%.
  - **Notes disagree:** ~99% (experimental) vs 85.2/84.6 vs third-party 81.6.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Late-2025/2026 vendor claims not covered by notes.
  - Illustrates experimental-vs-production reporting gaps.
  - Headline figure is not the product.
- **Use in our paper:** contrast (appears only in others' tables)

**[wang2024memoryllm] MemoryLLM: towards self-updatable large language models.** Wang et al.. arXiv 2402.04624, 2024. https://arxiv.org/abs/2402.04624
- **What it is:** Adds a fixed-size memory pool in latent space that updates itself.
- **Key findings:**
  - No performance degradation even after nearly a million memory updates.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Not usable through the API.
- **Use in our paper:** contrast or negative result (not usable)

**[zep2026changelog] Zep platform changelog, 25 Jun 2026.** Zep (docs). Zep help changelog, Jun 2026. https://help.getzep.com/changelog/2026/6/25
- **What it is:** Zep platform changelog entry.
- **Key findings:**
  - Setting valid_at/invalid_at to null via graph.edge.update now clears them.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Minor; shows validity fields are mutable via API (contrast with append-only supersession).
- **Use in our paper:** contrast or negative result: minor

**[zhou2025mem1] MEM1: learning to synergize memory and reasoning for efficient long-horizon agents.** Zhou et al.. arXiv 2506.15841, 2025. https://arxiv.org/abs/2506.15841
- **What it is:** RL-trained constant-size internal state for long-horizon agents.
- **Key findings:**
  - 3.5x performance improvement and 3.7x memory reduction vs Qwen2.5-14B-Instruct on a 16-objective multi-hop QA task.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Needs training; not usable.
- **Use in our paper:** contrast or negative result (not usable)


## 3. Retrieval methods (lexical, dense, hybrid, graph, rerankers, expansion)

**[anon2026answerincontext] Answer-in-context: budgeted submodular packing for RAG (title not recorded in notes).** Authors not recorded in notes. arXiv 2607.00725, July 2026. https://arxiv.org/abs/2607.00725
- **What it is:** Argues that answer-in-context (does the gold answer survive into the packed context) is the quantity budgeted RAG should optimise, and casts context construction as budgeted submodular maximisation.
- **Key findings:**
  - Answer-in-context adds delta R^2 = 0.17-0.27 over recall across three multi-hop datasets; among questions where all gold was retrieved, whether packing keeps the answer separates exact match by 4.6x.
  - A packing change that raised document coverage without raising answer-in-context left accuracy flat; compression that destroyed the answer span lowered both.
  - Submodular packer beats deployed top-k truncation and LLMLingua-2 across three reader families, four scales, four budgets at equal or lower token cost; only reaches parity with a hand-tuned query-focused heuristic.
  - HF summary: up to +5.1 F1 over a focused heuristic, MMR and naive packing on HotpotQA at a 160-token budget with a 3B reader, three seeds (seen via search summary only; small reader and tiny budget, upper bound).
  - **Notes disagree:** Abstract says parity with the tuned heuristic; HF summary reports up to +5.1 F1 over it at a 160-token budget with a 3B reader (conditions differ).
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Independently confirms the CORTEX finding that answer score tracks evidence seen, not retrieval recall.
  - A tuned query-focused heuristic already matches the packer, so CORTEX's coverage-aware selection should gain only low single digits from a submodular packer.
- **Use in our paper:** method we build on (evidence-seen objective, budgeted packing)

**[cormack2009rrf] Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods.** Cormack, Clarke and Buettcher. SIGIR 2009. https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
- **What it is:** Introduces reciprocal rank fusion, score = sum 1/(k + rank), with k = 60.
- **Key findings:**
  - Pilot (30 runs, TREC 351-400) MAP: .2072 at k=0, .2134 at 20, .2145 at 60, .2147 at 80, .2098 at 500; best single system .2016, Condorcet .2074, CombMNZ .2039.
  - TREC runs MAP RRF/best/Condorcet/CombMNZ: Robust04 .3686/.3586/.3652/.3575; TREC 3 .4350/.4226/.4256/.4381; TREC 5 .3394/.3165/.3213/.3237; TREC 9 .2830/.3519 (human-in-loop; .2801 automated)/.2750/.2671.
  - LETOR 3: RRF 0.6051, CombMNZ 0.6107 (n.s., p~.2), Condorcet 0.5917, best ListNet 0.5846.
  - RRF outperforms Condorcet, CombMNZ and the best system by 4% to 5% on average; needs no score calibration.
  - Beat best input run by about 4-5% MAP; k from 20 to 80 changed MAP by about 0.001.
  - k between 20 and 100 changes MAP by under .002 (prior notes).
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Model-free fusion for keyword plus embedding or graph rankings; k needs no tuning (20-100 changes MAP < 0.002).
  - Rank-20 in two lists beats rank-1 in one, so graph-only finds are hard to surface; weighted RRF is the obvious knob.
  - CORTEX fuses query variants and embeddings with RRF.
  - Fusion method CORTEX uses for keyword, embedding and extra-pass channels.
- **Use in our paper:** method we build on (RRF)

**[gutierrez2024hipporag] HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models.** Gutierrez et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). NeurIPS 2024; arXiv 2405.14831. https://arxiv.org/html/2405.14831
- **What it is:** Builds a phrase graph from LLM-extracted OpenIE triples and ranks passages with Personalized PageRank (damping 0.5) seeded from query entities.
- **Key findings:**
  - Single-step R@2/R@5 (Table 2): HippoRAG (Contriever) 2Wiki 71.5/89.5 vs ColBERTv2 59.2/68.2 and BM25 51.8/61.9; MuSiQue 41.0/52.1 vs BM25 32.3/41.2; HotpotQA 59.0/76.2 vs BM25 55.4/72.2 and ColBERTv2 64.7/79.3.
  - HotpotQA R@2: HippoRAG (ColBERTv2) 60.5 trails ColBERTv2 64.7; authors cite lower knowledge-integration demands and a concept-context tradeoff.
  - IRCoT + HippoRAG (ColBERTv2) R@2/R@5: 45.3/57.6 MuSiQue, 75.8/93.9 2Wiki, 67.0/83.0 HotpotQA.
  - Online cost per 1,000 queries: HippoRAG $0.1 and ~3 min vs IRCoT $1-3 and 20-40 min (10-30x cheaper, 6-13x faster); indexing 10,000 passages with GPT-3.5-turbo-1106 costs $15 and 60 min.
  - Uncertainty ensembling (App. F.2): IRCoT + ColBERTv2-ensemble on HotpotQA 68.2/85.3 vs 67.9/82.0, but simple ensembling lowers performance in some cases, especially 2Wiki.
  - No lexical ablation: BM25 appears only as a baseline.
  - 2Wiki Recall@5 89.5 vs 68.2 ColBERTv2; IRCoT raised BM25 R@5 on 2Wiki 61.9 to 75.6; first version scored 44.4 vs 75.4 dense on Natural Questions.
  - 2Wiki R@5 89.5 vs ColBERTv2 68.2; NQ R@5 44.4 vs dense 75.4.
  - PPR damping 0.5, node specificity 1/|P_i|; about $15 and 60 min per 10,000 passages (GPT-3.5); IRCoT ~1.2-2.4 s per query vs HippoRAG ~3 min and ColBERTv2 ~1 min per 1,000 queries.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Gains concentrate where the bridge entity is unnamed; project-memory questions usually name the subject, so the expected benefit is limited to genuine two-hop questions.
  - Our held-out graph expansion (internal aggregate: +4.6 relational, not significant; -6.2 control) matches the HippoRAG 1 pattern; the lesson that carries over is keeping the base retriever signal in the seeds.
  - Graph helps bridge questions and hurts simple ones, as in CORTEX's held-out graph result (internal).
  - CORTEX's co-occurrence PPR lacks node specificity; no held-out gain.
- **Use in our paper:** contrast or negative result; method we build on (PPR over subjects)

**[gutierrez2025hipporag2] From RAG to Memory: Non-Parametric Continual Learning for Large Language Models (HippoRAG 2).** Gutierrez et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2502.14802, 2025. https://arxiv.org/html/2502.14802
- **What it is:** HippoRAG successor that adds passage nodes seeded by dense similarity, links the query to whole triples, and filters triples with an LLM recognition-memory step.
- **Key findings:**
  - QA F1 average over 7 datasets (Llama-3.3-70B reader): HippoRAG 2 59.8, NV-Embed-v2 57.0, HippoRAG 53.1, GraphRAG 49.6, RAPTOR 48.8, BM25 47.7, LightRAG 6.6.
  - Recall@5: HippoRAG 2 avg 78.2 vs NV-Embed-v2 73.4, HippoRAG 1 (reproduced) 63.8, BM25 avg 55.1; 2Wiki 90.4 vs 76.5.
  - v1 weak on simple QA: NQ R@5 44.4 vs 75.4 dense; NarrativeQA F1 16.3 vs 25.7; HotpotQA F1 63.5 vs 75.3.
  - Ablations recall@5 (MuSiQue/2Wiki/HotpotQA avg): full 87.1; NER-to-node 74.6; query-to-node 59.6; no passage nodes 81.0; no triple filter 86.4.
  - Defaults: damping 0.5, passage_node_weight 0.05, synonymy threshold 0.8; no lexical retriever tested.
  - Weight sweep reports 80.5 R@5 on MuSiQue vs 74.7 in the main table (unresolved).
  - Defaults: linking_top_k 5, retrieval_top_k 200, passage_node_weight 0.05, damping 0.5, synonymy_edge_topk 2047, synonymy_edge_sim_threshold 0.8, is_directed_graph False, embedding nvidia/NV-Embed-v2, LLM gpt-4o-mini; no BM25 or lexical field.
  - MemoryAgentBench: accurate retrieval 65.1 (best non-long-context system), overall 41.6.
  - 59.8 average F1 vs 57.0 NV-Embed-v2, never worse on seven datasets; passage seeding weight x0.05 worth 6.1 R@5 points; triple linking worth 27.5; all linking uses embeddings; LightRAG reproduced at 6.6 average F1.
  - Recall@5 average 78.2 vs NV-Embed-v2 73.4.
  - Table 4 ablations (R@5 avg MuSiQue/2Wiki/HotpotQA): full 87.1; NER-to-node 74.6; query-to-node 59.6; no passage nodes 81.0; no triple filter 86.4.
  - F1 averaged over 7 sets: NV-Embed-v2 57.0, GraphRAG 49.6, RAPTOR 48.8, LightRAG 6.6.
  - Average F1 re-runs: NV-Embed-v2 57.0, GraphRAG 49.6, RAPTOR 48.8, LightRAG 6.6; authors blame LLM-generated noise from summarisation and graph construction.
  - **Notes disagree:** Passage-weight sweep reports 80.5 R@5 on MuSiQue while the main table reports 74.7; probably a different split or subset, unresolved.
  - **Notes disagree:** LightRAG: 6.6 average F1 here vs 58-63 fact-retrieval accuracy in GraphRAG-Bench.
  - **Notes disagree:** LightRAG 6.6 F1 here vs 58-63 in GraphRAG-Bench.
- **Evidence level:** independent; vendor; self-reported
- **What we learned for CORTEX:**
  - Seeding PPR with the base retriever's passage scores (worth 6.1 R@5) is the design lesson: the graph should re-rank a lexical first stage, not replace it.
  - Name-matched subject linking resembles the NER-to-node ablation (74.6 vs 87.1).
  - Confirms the reference implementation has no lexical path; our BM25-seeded PPR variant is untested upstream.
  - Graph-augmented retrieval is the strongest retriever there but only ~5 points above BM25 on accurate retrieval (60.5).
  - Seed PPR from normalised BM25 at small weight; graph only a re-ranker.
  - Ablations explain why subject-name-seeded co-occurrence PPR gave 0 held-out gain; informs M3.2 seeding.
  - Independent evidence that summary/graph layers fall below dense retrieval on simple QA.
- **Use in our paper:** method we build on (graph as re-ranking signal)

**[sen2026grep] Is Grep All You Need? (agent grep vs vector search on LongMemEval-S).** Sen, Kasturi, Lumer, Gulati, Subbiah. arXiv 2605.15184v1, 14 May 2026. https://arxiv.org/html/2605.15184
- **What it is:** Compares grep and vector tools inside Chronos, Claude Code, Codex CLI and Gemini CLI harnesses on a 116-question LongMemEval-S subset (GPT-4o grades).
- **Key findings:**
  - Inline grep beat inline vector in all 10 harness-model pairs: Opus-4.6/Chronos 93.1 vs 83.6; GPT-5.4/Codex 93.1 vs 75.9; Flash-Lite/Chronos 86.2 vs 62.9; Haiku-4.5/Claude Code 55.2 vs 44.0. File-based delivery reversed it in 5/10 pairs (Codex GPT-5.4 grep 93.1 -> 55.2).
  - Harness effect about equals retriever effect (Opus inline grep 93.1 Chronos vs 76.7 Claude Code); full haystack Claude Code Opus grep 94.0 vs vector 72.4, Haiku 81.9 vs 44.0, but Gemini CLI Pro favours vector (78.5 vs 89.7); noise about 5 points; no token cost reported.
  - Table 1 (as extracted): inline grep beats inline vector in all 10 model-harness pairs, by 1.7 to 23.3 points; e.g. Opus 4.6/Chronos 93.1 vs 83.6, GPT-5.4/Codex CLI 93.1 vs 75.9, Haiku 4.5/Claude Code 55.2 vs 44.0.
  - Programmatic (file-based) vector matches or beats programmatic grep in 5 of 10 pairs; GPT-5.4/Codex inline grep 93.1 vs programmatic grep 55.2.
  - Experiment 2 (session-limited haystacks): vector beats grep in 18 of 25 Chronos cells (author's count per notes); in Claude Code grep wins by a wide margin (Opus grep 90.5-95.7 vs vector 72.4-78.4; Haiku 80.2-89.7 vs 44.0-50.9); Gemini CLI/Gemini Pro vector ahead in all 5 cells (82.8-89.7 vs 74.7-79.2).
  - No tool-call counts, tokens, cost, latency or per-category split reported; authors say they do not claim grep beats vector in general.
  - Abstract: grep generally yields higher accuracy than vector retrieval; scores depend strongly on harness and tool-calling style.
  - 116-question LongMemEval-S subset: inline grep beat inline vector in all 10 harness-model pairs (e.g. GPT-5.4/Codex 93.1 vs 75.9); file-based delivery reversed the result in 5 of 10 pairs (Codex GPT-5.4 grep 93.1 -> 55.2).
  - Opus with inline grep 93.1 in Chronos vs 76.7 inside Claude Code.
  - Full haystack: Claude Code + Opus 94.0 grep vs 72.4 vector; Haiku 81.9 vs 44.0; Gemini CLI + Pro vector 89.7 vs grep 78.5.
  - **Notes disagree:** n=116 cannot resolve gaps under about 8 points; authors do not claim grep wins generally.
  - **Notes disagree:** Table 1 and Experiment 2 disagree for the nominal 'full' condition (Opus/Claude Code grep 76.7 vs 94.0; Haiku/Claude Code grep 55.2 vs 81.9); the extraction does not explain it. Numbers came through a summarising fetch tool.
  - **Notes disagree:** Chronos owner/affiliation not stated: Chronos-vs-CLI gaps may be authors' harness vs others; within-harness comparisons unaffected. Notes' n=116 'noise under ~8 points' is their own inference.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Direct precedent for LongMemEval through Claude Code and for a grep arm; harness and delivery mode must be held fixed across arms.
  - Closest published baseline to CORTEX's 'agent greps the raw archive' arm; supports delivery (inline vs file) mattering as much as the retriever.
  - Result is harness-dependent, so CORTEX should report grep comparisons per harness and with context cost.
  - Harness effect is as large as retriever effect, so CORTEX results must be labelled harness-specific (Claude Code).
  - Grep over raw archive is a strong baseline we must include.
- **Use in our paper:** baseline we compare to (grep-agent baseline)

**[anthropic2024contextualretrieval] Introducing Contextual Retrieval.** Anthropic. Anthropic blog, Sept 2024. https://www.anthropic.com/news/contextual-retrieval
- **What it is:** Prepends an LLM-written situating context (50-100 tokens) to each chunk before embedding and before BM25 indexing; combines with reranking.
- **Key findings:**
  - Top-20 retrieval failure (1 - recall@20) vs 5.7% baseline (Gemini Text 004): contextual embeddings -35% (3.7%); + contextual BM25 -49% (2.9%); + reranking top 150 to 20 with Cohere -67% (1.9%).
  - No number for contextual BM25 alone or plain BM25 alone.
  - Cost $1.02 per million document tokens (Claude 3 Haiku with prompt caching, 800-token chunks).
  - For knowledge bases under 200,000 tokens, put everything in the prompt; caching cuts latency over 2x and cost up to 90%.
  - Domains: codebases, fiction, ArXiv, science; fusion method and weights unspecified.
  - All three headline failure reductions include contextual embeddings; contextual BM25 on top moved top-20 failures from 3.7% to 2.9%; no BM25-only figure.
  - Guidance: skip retrieval below about 200k tokens and use prompt caching.
  - Adding contextual BM25 to contextual embeddings moved top-20 failure rate 3.7% to 2.9%; no figure for contextual BM25 alone.
  - Reranking top 150 to top 20 with Cohere cut failure 2.9% to 1.9%; cookbook code set Pass@10 92.34% to 95.26%, Pass@20 94.29% to 97.45%; rerank latency estimated 100-200 ms.
  - For a knowledge base smaller than 200,000 tokens, put all of it in the prompt; prompt caching cuts latency more than 2x and cost by up to 90% (cited via prior notes).
  - Top-20 retrieval failure (1 - recall@20): baseline 5.7%, contextual embeddings 3.7% (-35%), plus contextual BM25 2.9% (-49%), plus reranking 1.9% (-67%); data: codebases, fiction, arXiv, science papers.
  - Cost $1.02 per million document tokens (800-token chunks, 8k-token documents).
  - Generic document summaries gave very limited gains; summary-based indexing low performance.
  - Query counts and dataset sizes not stated.
  - **Notes disagree:** Year not in notes; 2024 placeholder.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Contextual BM25's standalone value is unmeasured; the mechanism (document-level terms prepended to chunks) transfers to lexical retrieval and can be done deterministically from record metadata.
  - The 200k-token guidance is a design check for projects whose notes fit in context.
  - Metadata headers can be added deterministically for BM25.
  - Index-time context (key) enrichment precedent; reranker gain is on documents, not chats.
  - The 200k-token advice conflicts with CORTEX's focused-context finding for large archives.
  - Source for the one-line context prefix in the anticipatory-key job; summary-only keys are a negative result consistent with LongMemEval.
- **Use in our paper:** method we build on (contextual headers for BM25)

**[cursor2025semsearch] Semantic search for coding agents (Cursor blog).** Cursor. Cursor blog (vendor). https://cursor.com/en-US/blog/semsearch
- **What it is:** Cursor reports adding semantic search on top of grep for its coding agent, using an embedding model trained from agent traces.
- **Key findings:**
  - Cursor Context Bench: +12.5% accuracy on average (6.5%-23.5% by model); relative vs points not stated.
  - Online A/B: code retention +0.3% overall, +2.6% on codebases of 1,000+ files; dissatisfied follow-ups 2.2% higher when semantic search unavailable.
  - 'The combination of these two [grep and semantic search] leads to the best outcomes'; no separate numbers for the combination.
  - +12.5% average answer accuracy on internal Cursor Context Bench; A/B code retention +0.3% overall, +2.6% in repos with 1,000+ files; 2.2% more dissatisfied follow-ups without semantic search; grep + semantic best (search summary only).
  - Offline on Cursor Context Bench: +12.5% average accuracy (6.5-23.5% by model).
  - Online A/B: code retention +0.3% overall and +2.6% on codebases with 1,000+ files; 2.2% increase in dissatisfied follow-up requests when semantic search was not available.
  - "combining grep with semantic search produced the best outcomes".
- **Evidence level:** vendor; vendor (A/B data not published)
- **What we learned for CORTEX:**
  - Matches CORTEX's hybrid keyword+embedding result; internal benchmark so not comparable.
  - Realistic production effect sizes are small; grep + semantic is best.
  - Supports hybrid lexical plus embedding retrieval; trace-derived relevance labels suggest a free variant: log which archive passages Claude opens after a search to tune fusion weights.
- **Use in our paper:** contrast or negative result (vendor, internal benchmark)

**[han2025ragvsgraphrag] RAG vs. GraphRAG: A Systematic Evaluation and Key Insights.** Han et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2502.11371, 2025. https://arxiv.org/html/2502.11371
- **What it is:** Independent systematic comparison of vanilla RAG and GraphRAG variants across QA tasks (Llama-3.1-8B/70B).
- **Key findings:**
  - NQ F1: RAG 64.78, Community-GraphRAG (Local) 63.01, HippoRAG2 61.03; HotpotQA 60.04 / 61.66 / 63.01.
  - MultiHop-RAG Temporal: 30.70 / 50.60 / 49.91; Inference: RAG 92.16 vs Local 86.89.
  - Global search on Null (unanswerable) queries 19.27 vs 96.01 for RAG.
  - 13.6% of queries answered only by GraphRAG, 11.6% only by RAG.
  - Only ~65.8% of answer entities appear in the KG for HotpotQA (65.5% NQ); triplets-only retrieval accuracy 39.20 / 32.18 vs 88.60 / 86.70 for RAG.
  - Hybrids on MultiHop-RAG (Llama-3.1-70B): Selection +1.1%, Integration +6.4% over best baseline.
  - Position bias: reversing summary order gives substantially different, sometimes opposite, LLM-judge outcomes.
  - GraphRAG global search answered unanswerable queries correctly 19.27% vs 96.01% for RAG; extracted graphs held ~65.8% of answer entities; LLM pairwise preferences can reverse with order.
  - NQ F1: RAG 64.78, Community-GraphRAG (Local) 63.01, HippoRAG2 61.03.
  - Only ~65.8% of answer entities appear in the constructed KG (HotpotQA); triplet-only retrieval 39.20 vs RAG 88.60; concatenating both contexts +6.4%.
  - HippoRAG-style graphs cover only about 65.8% of answer entities (HotpotQA).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Supports keeping plain retrieval as backbone and adding graph hits as extra candidates; extracted graphs are lossy so raw text must stay retrievable; confirms LLM-judge position bias.
  - Graphs hurt abstention; supports CORTEX keeping PPR off by default.
  - Coverage of extraction bounds what a graph can retrieve; matches CORTEX's finding that extraction drops details.
  - Graph coverage limits graph retrieval.
- **Use in our paper:** contrast or negative result; methodology (hybrid integration)

**[sqlite2025fts5] SQLite FTS5 Extension.** SQLite project. sqlite.org docs. https://www.sqlite.org/fts5.html
- **What it is:** Full-text search module in SQLite with a bm25() ranking function and trigram/porter tokenizers.
- **Key findings:**
  - bm25() k1 and b hard-coded at 1.2 and 0.75; per-column weights scale occurrence counts inside the phrase frequency.
  - Each committed transaction writes a b-tree segment, merged incrementally (automerge 4, crisismerge 16) or by optimize.
  - Trigram tokenizer supports substring matching (strings under 3 characters match nothing); porter adds stemming.
  - bm25() fixed k1=1.2, b=0.75; evaluated for every matching row so stopwords must be stripped.
  - **Notes disagree:** Year placeholder.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Gives load-free, incremental, crash-safe indexing for our v8 index; fixed k1/b is the cost (we rescore with our own BM25).
  - Internal local measurement (aggregate): 85-95 ms new-process query at 10k-100k chunks, but stopword-like terms make 100k queries slow (hundreds of ms).
  - CORTEX v8 uses FTS5 candidates rescored with own BM25 (internal).
- **Use in our paper:** method we build on (FTS5 candidate retrieval)

**[trivedi2022ircot] IRCoT: Interleaving Retrieval with Chain-of-Thought Reasoning for Knowledge-Intensive Multi-Step Questions.** Trivedi et al. arXiv 2212.10509 (2022; ACL 2023 per common citation, verify). https://arxiv.org/abs/2212.10509 (numbers below partly via HippoRAG)
- **What it is:** Iterative LLM-driven retrieval with chain-of-thought; the notes cite only HippoRAG's runs of it.
- **Key findings:**
  - IRCoT + BM25 R@5 vs single-step BM25: MuSiQue 44.7 vs 41.2; 2Wiki 75.6 vs 61.9; HotpotQA 79.0 vs 72.2.
  - Cost $1-3 and 20-40 min per 1,000 queries (GPT-3.5).
  - Improves retrieval by up to 21 points and downstream QA by up to 15 points on HotpotQA, 2WikiMultihopQA, MuSiQue and IIRC; gains hold out of distribution and with Flan-T5-large.
  - IRCoT over BM25 vs one-shot BM25 R@5: MuSiQue 44.7 vs 41.2, 2Wiki 75.6 vs 61.9, HotpotQA 79.0 vs 72.2 (via HippoRAG paper); cost $1-3 and 20-40 min per 1,000 queries with GPT-3.5 (~1.2-2.4 s/query).
  - **Notes disagree:** Citation details (authors, venue) are not in the notes; key and year follow the common citation and need verification.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Corresponds to the agent iterating searches across turns (+13.7 R@5 on 2Wiki).
  - Formal version of the agent's informed reformulation; the LLM-in-loop cost does not fit a 0.5 s tool call, so CORTEX emulates it with deterministic gated passes.
- **Use in our paper:** contrast or negative result (query-time LLM at every step)

**[anon2025setr] SETR: set-wise passage selection via information requirements.** Authors not recorded in notes. arXiv 2507.06838, 2025. https://arxiv.org/abs/2507.06838
- **What it is:** Identifies a query's information requirements with chain-of-thought, then selects a set of passages that collectively satisfy them, replacing per-passage reranking.
- **Key findings:**
  - Outperforms proprietary LLM-based rerankers and open-source baselines on multi-hop RAG in answer correctness and retrieval quality; abstract gives no numbers.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Template for Claude-written aspects with per-aspect coverage and no reranker LLM in the loop. No CPU latency published.
- **Use in our paper:** method we build on (aspect coverage)

**[billerbeck2003associated] Query expansion using associated queries.** Billerbeck et al.. CIKM 2003. https://ir.webis.de/anthology/2003.cikm_conference-2003.2
- **What it is:** Expansion terms drawn from past queries associated with documents.
- **Key findings:**
  - +26-29% over unexpanded retrieval and +18-20% over an optimised conventional expansion (abstract-level).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Second precedent for learning keys from usage (H1).
- **Use in our paper:** method we build on (precedent)

**[chen2023densex] Dense X Retrieval: what retrieval granularity should we use?.** Chen et al.. arXiv 2312.06648. https://arxiv.org/html/2312.06648
- **What it is:** Uses propositions as retrieval units.
- **Key findings:**
  - Table 3 passage to proposition R@5/R@20: SimCSE 34.3/49.1 to 46.3/61.7; Contriever 43.0/62.8 to 52.7/70.5; DPR 57.3/69.5 to 59.9/72.2; GTR 65.2/76.6 to 68.0/79.2; +10.1 R@20 unsupervised, +2.7 supervised.
  - Downstream EM at 500 tokens (LLaMA-2-7B) +2.7 to +4.1; DPR on EntityQuestions R@5 47.5 to 59.4.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Finer keys help weak retrievers most; informs multi-key single-value index.
- **Use in our paper:** method we build on (fine keys, coarse values)

**[cognition2025swegrep] SWE-grep and SWE-grep-mini.** Cognition. Cognition blog (vendor). https://cognition.com/blog/swe-grep
- **What it is:** RL-trained fast subagents (Windsurf Fast Context) doing up to 8 parallel grep/glob/read calls per turn for at most 4 turns.
- **Key findings:**
  - Multi-turn RL with weighted-F1 reward over file and line retrieval, precision-weighted (F-beta, beta=0.5) because context pollution hurt more than missing context.
  - Over 2,800 tokens/s (mini) and over 650 tokens/s on Cerebras vs Haiku 4.5's 140 tokens/s; claims matching or outperforming frontier models on internal CodeSearch Eval (F1 and latency only in charts).
  - Agents spend over 60% of first turn retrieving; an order of magnitude faster at comparable accuracy on internal CodeSearch Eval; secondary: 2,800 and 650 tokens/s, up to eight parallel searches per turn (search summary only).
  - SWE-grep: matches frontier retrieval in about an order of magnitude less time on Cognition's internal CodeSearch Eval.
  - WarpGrep v2: 0.73 F1 in 3.8 steps, up to 36 parallel calls over 3 turns; claims on SWE-Bench Pro "15.6% cheaper and 28% faster"; paid API via MCP.
  - **Notes disagree:** Competing comparisons come from Morph (sells WarpGrep).
- **Evidence level:** vendor; vendor (internal evals)
- **What we learned for CORTEX:**
  - Precision-over-recall lesson matches CORTEX's evidence-must-reach-agent-within-budget finding; cannot run on local CPU.
  - Parallel grep subagent can be copied as a prompt; RL model closed.
  - Not usable with API-only Claude, but the line-range F1 reward is essentially our strict plus-or-minus-3-line metric.
  - Supports a read-only parallel-grep memory subagent as an arm.
- **Use in our paper:** contrast or negative result (cannot run locally; design lesson)

**[edge2024graphrag] From Local to Global: A Graph RAG Approach to Query-Focused Summarization.** Edge et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2404.16130, 2024. https://arxiv.org/html/2404.16130
- **What it is:** Microsoft GraphRAG: LLM entity/relation extraction, Leiden communities, community summaries and map-reduce global search.
- **Key findings:**
  - 125 global sensemaking questions per dataset, LLM head-to-head: comprehensiveness win rate vs vector RAG 72-83% (podcast), 72-80% (news); diversity 75-82% and 62-71%; vector RAG gave the most direct answers.
  - Indexing the ~1M-token podcast corpus took 281 minutes; graph 8,564 nodes / 20,691 edges.
  - Root-level (C0) summaries need over 97% fewer tokens than summarizing source text; C3 26-33% fewer.
  - LLM judge agreed with claim-based label 78% (comprehensiveness) and 69-70% (diversity) when not a tie.
  - Paper says vector RAG works well for queries answerable from a small set of records and does not evaluate GraphRAG on local questions.
  - Global search wins 72-83% of comprehensiveness comparisons against vector RAG, LLM-judged, on generated sensemaking questions.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Heavy LLM indexing and query-time map-reduce do not fit our query budget; helps global questions, not 'what did we decide about X'.
  - Summary layers help only coverage-style questions; judge is an LLM on generated questions.
- **Use in our paper:** contrast or negative result

**[emergence2025longmemeval] SOTA on LongMemEval with RAG.** Emergence AI. Emergence blog, Jun 18 2025 (year inferred in notes). https://www.emergence.ai/blog/sota-on-longmemeval-with-rag
- **What it is:** Vendor write-up of RAG designs on LongMemEval_S showing that matching on turns and returning reranked whole sessions nearly reaches evidence-only accuracy.
- **Key findings:**
  - GPT-4o: naive RAG over turns 52.0%, full context 60.2% (Zep's run) / 63.8% (own run), Zep 71.2%, 'Simple' (turn match, whole sessions reranked by cross-encoder, short CoT) 82.4%, EmergenceMem Internal 86.0%, evidence only 82.4%; o3 reader full context 76.0%, evidence only 92.0%.
  - Claims 'advanced memory architecture appears to be overkill for LongMemEval'; retriever and reranker models unnamed.
  - 82.4%: matched individual turns, returned whole sessions, neural rerank; o3 vs GPT-4o reader moved accuracy 9.6 points with perfect evidence; concludes RAG-like methods have largely solved the benchmark.
  - **Notes disagree:** Per-type question counts were recovered by the notes author from Emergence's percentages (knowledge-update 78, multi-session 133, ...); inference, not stated by the source.
  - **Notes disagree:** Publication year not given in the notes; 2025 is a placeholder.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Match small, return the parent unit: fits a stdlib design except for the neural reranker; reader model moves scores as much as design.
  - Turn-match, session-return pattern is the model for CORTEX's window return.
- **Use in our paper:** method we build on (match turns, return sessions)

**[flare2023] Active retrieval augmented generation (FLARE).** not given in notes. EMNLP 2023, arXiv 2305.06983. https://arxiv.org/abs/2305.06983v2
- **What it is:** Drafts next sentence, retrieves when low-probability tokens appear, regenerates.
- **Key findings:**
  - Superior or competitive on 4 long-form knowledge-intensive tasks; per-task numbers not retrieved
  - Reports 'superior or competitive performance' on 4 long-form knowledge-intensive tasks; no numbers extracted from the abstract.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Plan-triggered prefetch (P1) copies its move.
  - Confidence-gated retrieval is the LLM-side analogue of CORTEX's gated passes.
- **Use in our paper:** method we build on

**[formal2021spladev2] SPLADE v2: Sparse Lexical and Expansion Model for Information Retrieval.** Formal et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2109.10086, 2021. https://arxiv.org/pdf/2109.10086
- **What it is:** Learned sparse retrieval with term weighting and expansion; SPLADE-doc applies expansion only on the document side.
- **Key findings:**
  - MS MARCO dev MRR@10 / R@1000: BM25 0.184/0.853; doc2query-T5 0.277/0.947; SPLADE-doc 0.322/0.946 (DL19 nDCG@10 0.667); DistilSPLADE-max 0.368/0.979; TAS-B 0.347/0.978; TCT-ColBERT 0.359/0.970.
  - SPLADE-doc has no query expansion or term weighting, so all weights are precomputed offline; vocabulary 30,522; results on par with doc2query-T5 (MRR@10 29.6 with ~19 non-zero weights per document).
  - SPLADE-doc (no query encoder) reached 0.322 MS MARCO RR@10.
  - MS MARCO dev MRR@10: BM25 0.184; doc2query-T5 0.277; SPLADE 0.322; SPLADE-doc 0.322; DistilSPLADE-max 0.368; dense TAS-B 0.347 (prior notes).
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - SPLADE-doc is the one variant that fits the query-time constraint, but its index needs a BERT forward pass and is trained on MS MARCO.
  - Index-time expansion reaches similar gains.
  - SPLADE-doc shows document-side expansion can match full SPLADE without query inference, the pattern CORTEX prefers (index-time work).
- **Use in our paper:** contrast or negative result

**[jin2024longcontextrag] Long-context LLMs meet RAG: more passages is not monotone.** Jin et al.. arXiv 2410.05983, 2024. https://arxiv.org/abs/2410.05983
- **What it is:** Shows that long-context RAG quality first improves then declines as retrieved passages increase, with hard negatives a key cause, and proposes training-free retrieval reordering.
- **Key findings:**
  - Output quality initially improves, then declines as retrieved passages increase; retrieved hard negatives are a key cause.
  - Retrieval reordering is a simple, powerful, training-free optimisation against this decline.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Inverted-U supports a capped, ranked pack rather than showing more evidence.
- **Use in our paper:** contrast or negative result (more context is not better)

**[joachims2017unbiased] Unbiased learning-to-rank with biased feedback.** Joachims, Swaminathan and Schnabel. WSDM 2017. https://arxiv.org/pdf/1608.04468
- **What it is:** Inverse-propensity-weighted learning from position-biased clicks.
- **Key findings:**
  - Works even where queries do not repeat; interleaving test reportedly 48 of 60 wins (p=0.006), secondary
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Position-bias correction for usage-log reranking.
- **Use in our paper:** method we build on (IPS)

**[li2021vectorprf] Improving query representations for dense retrieval with pseudo relevance feedback (vector PRF).** Li, Mourad, Zhuang, Koopman, Zuccon. TOIS; arXiv 2108.11044. https://arxiv.org/abs/2108.11044
- **What it is:** Vector-based pseudo-relevance feedback for dense retrievers and deep rerankers.
- **Key findings:**
  - Vector PRF enhanced both dense retrievers and deep rerankers; works best when the original query keeps majority or equal weight and feedback is shallow; text-based PRF gave mixed results; called computationally efficient but no latency given.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Basis for the proposed vector Rocchio pass (query weight at least equal, top-3 feedback).
- **Use in our paper:** method we build on (vector Rocchio)

**[lin2022pyserini2cr] Pyserini two-click reproductions: MS MARCO v1 passage.** Castorini / Pyserini. Pyserini 2CR documentation. https://castorini.github.io/pyserini/2cr/msmarco-v1-passage.html
- **What it is:** Reproducible regression table of BM25, RM3, Rocchio and SPLADE runs on MS MARCO passage.
- **Key findings:**
  - SPLADE++ EnsembleDistil Dev RR@10 0.3828 / DL19 nDCG@10 0.7308; SelfDistil 0.3776/0.7358; SPLADE-v3 0.4000/0.7264 (DL20 0.7522); all need a query encoder.
  - BM25 (k1=0.9, b=0.4): DL19 nDCG@10 0.5058, Dev RR@10 0.1840; +RM3 0.5216 / 0.1566; +Rocchio 0.5275 / 0.1595; tuned BM25 (k1=0.82, b=0.68) 0.1875, with RM3 0.1646.
  - On doc2query-T5-expanded docs: Dev RR@10 0.2723 without RM3, 0.2139 with; DL19 nDCG@10 0.6417 -> 0.6586, R@1k 0.8310 -> 0.8863.
  - RM3 lowered MS MARCO dev RR@10 from 0.184 to 0.157 while raising deep recall.
  - RM3: MS MARCO dev RR@10 0.1840 to 0.1566 (about -15%), R@1k 0.8526 to 0.8606; TREC DL19 AP 0.3013 to 0.3416, nDCG@10 0.5058 to 0.5216.
  - RM3 on doc2query-expanded docs: RR@10 0.2723 to 0.2139, DL19 R@1k 0.8310 to 0.8863.
  - SPLADE++ 0.38 and SPLADE-v3 0.40 RR@10 need a neural query encoder (prior notes).
  - **Notes disagree:** Year not in notes.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - PRF raises recall but cuts top-rank precision (~12-21%); for an agent reading ~10 hits it is likely a net loss.
  - Pseudo-relevance feedback unsuited to top-10 readers.
  - PRF raises recall but hurts precision, so CORTEX keeps PRF gated and at reduced RRF weight, never default.
- **Use in our paper:** contrast or negative result (PRF)

**[lu2024bm25s] BM25S: Orders of magnitude faster lexical search via eager sparse scoring.** Lu et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2407.03618, 2024. https://arxiv.org/html/2407.03618
- **What it is:** Python BM25 depending only on NumPy/SciPy that precomputes BM25 scores into sparse matrices.
- **Key findings:**
  - Over 100x higher throughput in 10 of 14 datasets, up to 500x (single-threaded Xeon 2.20GHz).
  - QPS BM25S / Elasticsearch / rank_bm25: NFCorpus 1196.16/45.84/224.66; SciFact 952.92/20.81/47.60; ArguAna 573.91/13.67/2.00; SCIDOCS 767.05/17.93/9.01; FiQA 507.03/16.96/4.46; TREC-COVID 85.64/7.34/1.48; Quora 183.53/21.80/1.18; MS MARCO 12.20/11.88/0.07.
  - BEIR averages: Snowball stemming nDCG@10 38.4 -> 39.7; Lucene k1=0.9,b=0.4 41.1 vs k1=1.2,b=0.75 39.9; Elasticsearch 42.0.
  - Snowball stemming raised BEIR average nDCG@10 38.4 to 39.7; k1=0.9, b=0.4 beat Lucene defaults 41.1 vs 39.9.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Lower b (0.4) beats the default 0.75, consistent with our b~0.5; eager weights imply a recompute on every write for append-only stores.
  - Consistent with CORTEX's b about 0.5.
- **Use in our paper:** baseline we compare to (BM25 implementation); method we build on

**[robertson2004bm25f] Simple BM25 extension to multiple weighted fields.** Robertson, Zaragoza and Taylor. CIKM 2004. https://ir.webis.de/anthology/2004.cikm_conference-2004.6
- **What it is:** BM25F: weights term frequencies per field before saturation instead of linearly combining per-field BM25 scores.
- **Key findings:**
  - Linear combination of per-field BM25 scores can perform poorly because it breaks non-linear term-frequency saturation; a title weighted 2 behaves like the title appearing twice.
  - Notes did not read the full text: no numeric gains extracted (abstract-level only).
  - Suits structured records better than summing per-field scores.
  - **Notes disagree:** Implementations differ: Terrier follows a per-field-normalized Zaragoza TREC-2004 formulation, unlike the CIKM paper; MG4J warns the definition contains many subtleties.
- **Evidence level:** secondary-only
- **What we learned for CORTEX:**
  - Fits structured records (subjects, statement, why, type, session title); SQLite FTS5 column weights act similarly.
  - Basis for record/passage field weighting idea.
- **Use in our paper:** method we build on (field weighting)

**[scholer2004queryassociation] Query association surrogates for web search.** Scholer, Williams and Turpin. JASIST, 2004. https://ideas.repec.org/a/bla/jamist/v55y2004i7p637-650.html
- **What it is:** Past queries associated with a document are added to it as a surrogate for retrieval.
- **Key findings:**
  - Up to a 7% accuracy gain on web topic finding (abstract-level).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Precedent for H1: using the agent's own past search strings as low-weight keys on the lines it later cited.
- **Use in our paper:** method we build on (query association precedent)

**[thakur2021beir] BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models.** Thakur et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2104.08663, 2021. https://arxiv.org/html/2104.08663
- **What it is:** Zero-shot IR benchmark over 18 datasets comparing lexical, sparse, dense, late-interaction and reranking models.
- **Key findings:**
  - Average vs BM25: docT5query +1.6%, DeepCT -27.9%, SPARTA -20.3%, ANCE -7.4%, TAS-B -2.8%, DPR -47.7%, ColBERT +2.5%, BM25 + cross-encoder +11%.
  - docT5query beats BM25 on 11/18 datasets; BM25 is a robust baseline but in-domain on MS MARCO underperforms neural approaches by 7-18 points.
  - DBPedia (1M docs): BM25 20 ms, docT5query 30 ms CPU; cross-encoder reranking 6,100 ms CPU (450 ms GPU).
  - docT5query averaged only +1.6% over BM25 across 18 datasets; cross-encoder 6.1 s per query on CPU.
  - docT5query out of domain +1.6% on average, better than BM25 on 11 of 18 sets (prior notes).
  - BM25 plus cross-encoder +11% average over BM25, but 6,100 ms/query on CPU vs 450 ms on GPU (DBPedia, 1M docs) vs 20 ms BM25.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Justifies a strong lexical baseline and shows expansion gains shrink out of domain.
  - Expansion gains shrink out of domain; reranking too slow under CORTEX constraints.
  - Cost of cross-encoders on CPU motivates gated or skipped reranking.
- **Use in our paper:** baseline we compare to (lexical robustness)

**[unknown2024memtree] MemTree: dynamic tree memory.** Authors not named in the notes. ICLR 2025 (arXiv 2410.14052v3). https://arxiv.org/html/2410.14052v3
- **What it is:** Online tree memory: a new item descends while similarity exceeds theta(d)=0.4*exp(0.5d), else becomes a leaf; the LLM rewrites ancestor summaries; collapsed-tree cosine retrieval.
- **Key findings:**
  - 3.27 +/- 2.38 LLM calls and about 10 s per insertion vs about 3,753 (RAPTOR) and 3,858 (GraphRAG) calls to rebuild; cumulative cost about 1.4x RAPTOR.
  - MultiHop-RAG overall: RAPTOR 81.0, MemTree 80.5 (comparison 73.9, temporal 68.4), GraphRAG 78.3, MemoryStream flat 74.7 (64.8, 59.3).
  - QuALITY: full text 65.1, GraphRAG 62.8, MemTree 59.8, RAPTOR 59.0.
  - MSC-E: full history 84.5, MemTree 82.1.
  - **Notes disagree:** The paper's text claims MemTree beats the naive baseline overall on MSC-E, which conflicts with its own table (full history 84.5 vs MemTree 82.1).
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Incremental insert-then-update-ancestors is the template for a two-level summary tree.
- **Use in our paper:** method we build on (incremental tree)

**[wang2023query2doc] Query2doc: Query Expansion with Large Language Models.** Wang et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2303.07678, 2023. https://arxiv.org/abs/2303.07678
- **What it is:** Expands queries with few-shot LLM-generated pseudo-documents.
- **Key findings:**
  - Boosts BM25 by 3% to 15% on MS MARCO and TREC DL without fine-tuning (abstract-level figure).
  - Lifts BM25 by 3-15%.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Closest published evidence for agent-written pseudo-answers appended to a BM25 query; our agent can do this in the search call at no extra LLM cost.
  - Query-time rewriting becomes Claude-written --alt phrasings.
- **Use in our paper:** method we build on (agent-side expansion)

**[xiang2025graphragbench] GraphRAG-Bench (benchmark of graph RAG methods).** Xiang et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2506.05690, 2025. https://arxiv.org/html/2506.05690
- **What it is:** Benchmark comparing RAG and graph-RAG systems on fact retrieval, complex reasoning, summarization and creative tasks over novel and medical corpora.
- **Key findings:**
  - Accuracy (GPT-4o-mini reader, Novel fact/complex/summarize/creative): RAG with rerank 60.92/42.93/51.30/38.26; MS-GraphRAG 49.29/50.93/64.40/39.10; HippoRAG2 60.14/53.38/64.10/48.28; LightRAG 58.62/49.07/48.85/23.80; RAPTOR 49.25/38.59/47.10/38.01.
  - Medical fact: RAG rerank 64.73, HippoRAG2 66.28, LightRAG 63.32, MS-GraphRAG 38.63.
  - Prompt tokens per query (Novel): vanilla RAG 879, HippoRAG2 1,008, RAPTOR 3,441, HippoRAG 7,208, MS-GraphRAG local 38,707, LightRAG 100,832, MS-GraphRAG global 331,375.
  - Evidence recall novel fact retrieval: RAG rerank 83.21, HippoRAG 80.44, HippoRAG2 70.29.
  - Summary: basic RAG is comparable to or outperforms GraphRAG in simple fact retrieval.
  - GraphRAG global search about 331k prompt tokens per query; LightRAG fact-retrieval accuracy 58-63.
  - Novel set accuracy (fact/reasoning/summarise/creative): RAG+rerank 60.92/42.93/51.30/38.26; HippoRAG2 60.14/53.38/64.10/48.28; MS-GraphRAG 49.29/50.93/64.40/39.10; LightRAG 58.62/49.07/48.85/23.80.
  - Prompt tokens per query: RAG 879, HippoRAG2 1,008, RAPTOR 3,441, HippoRAG 7,208, MS-GraphRAG local 38,707, LightRAG 100,832, global 331,375.
  - Reranking raises fact-retrieval evidence recall 61.37 to 83.21 but accuracy only 58.76 to 60.92 (creative 41.52 to 38.26).
  - A GraphRAG global query costs 331,375 prompt tokens vs 879 for vanilla RAG.
  - Basic RAG is comparable to or outperforms GraphRAG in simple fact retrieval tasks.
  - LightRAG reproductions: 58-63 here vs 6.6 F1 in HippoRAG 2's run.
  - **Notes disagree:** LightRAG fact-retrieval accuracy here (58.62 / 63.32) conflicts with HippoRAG 2's reproduction (avg F1 6.6).
  - **Notes disagree:** LightRAG 58-63 here vs 6.6 F1 in HippoRAG 2.
  - **Notes disagree:** The extraction found inconsistencies between the paper's prose and tables (e.g. a token figure for global GraphRAG).
  - **Notes disagree:** LightRAG scores 6.6 F1 in HippoRAG 2's re-run but 58-63 in GraphRAG-Bench.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Reports context cost per query, matching our emphasis on counting context size in the score.
  - Graph cost is large.
  - Graph advantage only on complex questions; consistent with CORTEX's graph result; evidence recall vs accuracy gap echoes step-function finding.
  - Graph/summary machinery costs orders of magnitude more context for no detail gain.
- **Use in our paper:** benchmark we compare against (context-cost evidence)

**[yu2024oprag] In defense of RAG in the era of long-context LLMs (OP-RAG).** Yu et al.. arXiv 2409.01666, 2024. https://arxiv.org/abs/2409.01666
- **What it is:** Order-preserving RAG keeps retrieved chunks in their original document order and shows an inverted-U in quality as chunks increase.
- **Key findings:**
  - EN.QA: 44.43 F1 vs 38.40 for relevance-ordered RAG (128 chunks); EN.MC: 88.65 vs 81.22 (192 chunks).
  - With 48K tokens it scored 47.25 F1 vs 34.26 for Llama3.1-70B reading 117K tokens without RAG.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Prior of +6-7 points for chronological order of evidence; CORTEX plans an ordering test (best-first, chronological newest-last, sandwich).
- **Use in our paper:** method we build on (order-preserving pack)

**[anon2025adagres] AdaGReS: adaptive greedy context selection for RAG (title as inferred from notes).** Authors not recorded in notes. arXiv 2512.25052, 2025. https://arxiv.org/abs/2512.25052
- **What it is:** Set-level objective of query-chunk relevance minus intra-set redundancy with greedy selection under a token budget and a closed-form instance-adaptive relevance/redundancy trade-off.
- **Key findings:**
  - Objective proven epsilon-approximately submodular under practical embedding-similarity conditions, so greedy is near-optimal.
  - Abstract reports consistent improvements on Natural Questions and a high-redundancy drug corpus, with no headline numbers.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Model for an explicit greedy packer with redundancy penalty and no manual lambda; expected gain small.
- **Use in our paper:** method we build on (candidate for packer)

**[anon2026rcd] RCD: knapsack-constrained subset selection for context.** Authors not recorded in notes. ACL Findings 2026 (2026.findings-acl.2114). https://aclanthology.org/2026.findings-acl.2114/
- **What it is:** Knapsack-constrained subset selection with a monotone submodular relevance + coverage + diversity objective.
- **Key findings:**
  - Positional heuristics work best at low budgets on extractive tasks, while MMR improves LLM generation (read via search summary only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports testing MMR versus the current coverage-aware rule at multiple budgets.
- **Use in our paper:** baseline we compare to (MMR arm)

**[answerdotai2024colbertsmall] answerai-colbert-small-v1 (model card).** Answer.AI. Hugging Face model card. https://huggingface.co/answerdotai/answerai-colbert-small-v1
- **What it is:** 33.4M-parameter ColBERT-style late-interaction model usable as a reranker.
- **Key findings:**
  - BEIR average 53.79 vs snowflake-s 51.99, bge-small-en 51.68, bge-base-en (109M) 53.25, ColBERTv2.0 50.02.
  - Claims it vastly outperforms cross-encoders its size; no CPU latency given.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Strongest small model on paper but needs token vectors; deferred.
- **Use in our paper:** contrast or negative result (deferred)

**[cuconasu2024powernoise] The Power of Noise: Redefining Retrieval for RAG Systems.** Cuconasu et al.. arXiv 2401.14887, 2024. https://arxiv.org/abs/2401.14887
- **What it is:** Studies how irrelevant and distracting documents affect RAG answer quality.
- **Key findings:**
  - High-scoring documents that are not directly relevant negatively impact the LLM.
  - Adding random documents improved accuracy by up to 35% in that setup (counter-intuitive and setup-specific; notes flag it as hype until replicated).
  - **Notes disagree:** Distractors hurt (this paper, Chroma) versus random documents helping up to 35% (this paper); notes did not check replication.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Distractors argue for ranked, capped packs; the random-document gain is unreplicated and not relied on.
- **Use in our paper:** contrast or negative result (random-document gain unreplicated)

**[diaz2016localembeddings] Query Expansion with Locally-Trained Word Embeddings.** Diaz, Mitra, Craswell. ACL 2016; arXiv 1605.07891. https://arxiv.org/abs/1605.07891
- **What it is:** Shows corpus- and query-specific embeddings beat globally trained ones for query expansion.
- **Key findings:**
  - Global word2vec/GloVe embeddings underperform corpus- and query-specific embeddings for query expansion; exact NDCG numbers not extracted.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Argues for PMI/co-occurrence neighbours from the project's own archive rather than all-MiniLM neighbours for term expansion.
- **Use in our paper:** method we build on (local expansion)

**[gao2022hyde] Precise Zero-Shot Dense Retrieval without Relevance Labels (HyDE).** Gao et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2212.10496, 2022. https://arxiv.org/pdf/2212.10496
- **What it is:** LLM writes a hypothetical answer document that is embedded for dense retrieval.
- **Key findings:**
  - nDCG@10 DL19: HyDE 61.3 vs BM25 50.6 vs Contriever 44.5; DL20 57.9 vs 48.0 vs 42.1; Recall@1k DL19 88.0 vs 75.0; ContrieverFT 62.1.
  - BEIR nDCG@10 HyDE vs BM25: SciFact 69.1/67.9, ArguAna 46.6/39.7, TREC-COVID 59.3/59.5, FiQA 27.3/23.6, DBPedia 36.8/31.8, TREC-NEWS 44.0/39.5.
  - Setup: InstructGPT text-davinci-003, temperature 0.7, dense Contriever (not BM25).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Uses a dense encoder, so it does not directly give a BM25 gain; no HyDE-with-BM25 numbers in the notes.
- **Use in our paper:** contrast or negative result (needs query-time LLM)

**[guo2024lightrag] LightRAG: Simple and Fast Retrieval-Augmented Generation.** Guo et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2410.05779, 2024. https://arxiv.org/html/2410.05779
- **What it is:** Graph RAG with LLM-extracted entity/relation key-value profiles, dual-level keyword retrieval and incremental graph updates.
- **Key findings:**
  - UltraDomain, 125 questions each, GPT-4o-mini pairwise judge; Legal vs NaiveRAG overall win rate 84.8%; vs GraphRAG overall 52.8%, diversity 73.6%.
  - Retrieval uses fewer than 100 tokens and 1 API call vs GraphRAG's 610 communities x 1,000 tokens and hundreds of calls.
  - **Notes disagree:** Reproductions disagree: HippoRAG 2 reports LightRAG avg F1 6.6, GraphRAG-Bench reports 58.62 (novel) and 63.32 (medical) on fact retrieval.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Needs an LLM keyword call and vector match at query time; self-reported LLM-judge wins and unstable reproductions make it weak evidence.
- **Use in our paper:** contrast or negative result

**[jeong2024adaptiverag] Adaptive-RAG.** Jeong et al.. arXiv 2403.14403. https://arxiv.org/abs/2403.14403
- **What it is:** Uses a smaller LM to predict query complexity and routes to no retrieval, single-step or iterative retrieval.
- **Key findings:**
  - Abstract claims efficiency and accuracy gains qualitatively; no numbers extracted.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Complexity routing parallels CORTEX's proposed sufficiency/match-strength gate.
- **Use in our paper:** method we build on (gating idea)

**[jin2025searchr1] Search-R1.** Jin et al.. arXiv 2503.09516 (v5, Aug 2025). https://arxiv.org/abs/2503.09516
- **What it is:** Trains an LLM with RL to interleave search calls with reasoning.
- **Key findings:**
  - +41% (Qwen2.5-7B) and +20% (Qwen2.5-3B) over various RAG baselines on 7 QA datasets; abstract does not say whether relative or absolute.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Shows learned search policies help but need an LLM per step; not usable inside a CPU tool call.
- **Use in our paper:** contrast or negative result

**[lassance2022efficientsplade] An Efficiency Study for SPLADE Models.** Lassance and Clinchant. arXiv 2207.03834. https://arxiv.org/abs/2207.03834
- **What it is:** Efficient SPLADE variants with L1 query regularisation and separate query/document encoders.
- **Key findings:**
  - Latency within 4 ms of BM25 with under 10% MRR@10 reduction vs state-of-the-art single-stage neural rankers, in-domain only.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Indicates learned sparse can be near-BM25 latency, but only in-domain.
- **Use in our paper:** contrast or negative result

**[mbarag2025] MBA-RAG.** not given in notes. COLING 2025, arXiv 2412.01572. https://arxiv.org/html/2412.01572v4
- **What it is:** Multi-armed bandit selects retrieval strategy per query.
- **Key findings:**
  - SOTA accuracy with about 20% lower retrieval cost (self-reported, no replication)
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Bandit over injection policies (U4).
- **Use in our paper:** method we build on

**[microsoft2024lazygraphrag] LazyGraphRAG: Setting a new standard for quality and cost.** Microsoft Research. Microsoft Research blog, Nov 2024. https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/
- **What it is:** GraphRAG variant with an LLM-free noun-phrase co-occurrence index and all LLM use deferred to query time.
- **Key findings:**
  - Indexing cost identical to vector RAG and 0.1% of full GraphRAG.
  - Comparable quality to GraphRAG global search at more than 700x lower query cost; at 4% of GraphRAG C2 query cost it outperforms all competing methods on local and global queries.
  - Test set: 5,590 AP news articles, 100 synthetic queries (50 local, 50 global); numeric win rates appear only in a figure.
  - Vendor claim of quality/cost standard; no numbers extracted.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Its index resembles our co-occurrence graph, but its quality comes from query-time LLM relevance tests, so the co-occurrence graph alone is not shown to help.
  - Its co-occurrence graph is close to what CORTEX already has, but it needs an LLM at query time.
- **Use in our paper:** contrast or negative result

**[opensearch2025docv3distill] opensearch-neural-sparse-encoding-doc-v3-distill (model card).** OpenSearch project. Hugging Face model card (year approximate). https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill
- **What it is:** 67M inference-free sparse retriever: documents encoded by BERT, queries need only a tokenizer and IDF table.
- **Key findings:**
  - BEIR average nDCG@10 over 13 datasets 0.517 (FLOPS 1.8); doc-v3-gte (133M) 0.546, doc-v2-distill 0.504, doc-v1 0.490.
  - Per dataset e.g. FiQA 0.356, SciFact 0.708, NQ 0.544, HotpotQA 0.694; card gives no BM25 row and no latency.
  - **Notes disagree:** Card lists doc-v3-gte as 133M; SBERT sparse page lists 137M.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Candidate learned-sparse channel (M2.2); untested on chat or code text.
- **Use in our paper:** contrast or negative result (candidate, untested)

**[qdrant2024crossencoders] Oxidizing cross-encoders (Qdrant blog).** Qdrant. Qdrant blog (vendor). https://qdrant.tech/blog/oxidizing-cross-encoders/
- **What it is:** CPU benchmark of cross-encoder runtimes on an Apple M4 Max.
- **Key findings:**
  - ~30 pairs/request on mteb/scidocs-reranking, 14 cores: MiniLM-L6 p99 36 ms (Rust), 49 ms (fastembed), 51 ms (sentence-transformers); ST p50 29 ms CPU vs 213 ms CoreML; jina-reranker-v2 p50 131-191 ms; model load ~34-38 ms.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Only clean CPU measurement found; M4 Max and short documents, so scaled by FLOPs for our i9.
- **Use in our paper:** contrast or negative result (latency reference)

**[santhanam2022plaid] PLAID: an efficient engine for late interaction retrieval.** Santhanam et al.. arXiv 2205.09707. https://arxiv.org/abs/2205.09707
- **What it is:** Engine that speeds up ColBERTv2 retrieval.
- **Key findings:**
  - Cuts ColBERTv2 latency up to 7x on GPU and up to 45x on CPU without impacting quality; tens of ms on GPU and tens to a few hundred ms on CPU at up to 140M passages.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Shows late interaction can run on CPU at scale; small-archive latency unpublished.
- **Use in our paper:** contrast or negative result (deferred)

**[sbert2025crossencoders] Sentence-Transformers MS MARCO cross-encoders (pretrained models page).** Sentence-Transformers. sbert.net documentation (year approximate). https://www.sbert.net/docs/cross_encoder/pretrained_models.html
- **What it is:** Table of cross-encoder quality and throughput.
- **Key findings:**
  - nDCG@10 DL19 / MRR@10 dev / docs per s: TinyBERT-L2 69.84/32.56/9,000; MiniLM-L2 71.01/34.85/4,100; MiniLM-L4 73.04/37.70/2,500; MiniLM-L6 74.30/39.01/1,800; MiniLM-L12 74.31/39.02/960; electra-base 71.99/36.41/340.
  - Hardware for docs/s not stated; bge, jina, mxbai, gte rerankers listed without numbers.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Basis for gated TinyBERT/MiniLM rerank option.
- **Use in our paper:** contrast or negative result (candidate, deferred)

**[sbert2025sparse] Sentence Transformers pretrained sparse encoder models.** Sentence-Transformers. sbert.net documentation (year approximate). https://sbert.net/docs/sparse_encoder/pretrained_models.html
- **What it is:** Table of BEIR-13 average nDCG@10 for BM25, full SPLADE and inference-free sparse models.
- **Key findings:**
  - BM25 45.6; splade-v3 51.7 (109M); inference-free: opensearch doc-v3-gte 54.6 (137M), doc-v3-distill 51.7 (67M), doc-v2-distill 50.4, doc-v2-mini 49.7 (23M), doc-v1 49.0, naver splade-v3-doc 47.0.
  - 'Inference-free' = SparseStaticEmbedding returning a pre-computed score per query token; query expansion lost.
  - **Notes disagree:** Lists doc-v3-gte at 137M vs 133M on the OpenSearch model card.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Gives the BM25 reference missing from the OpenSearch card.
- **Use in our paper:** contrast or negative result

**[sun2023rankgpt] Is ChatGPT Good at Search? Investigating Large Language Models as Re-Ranking Agents (RankGPT).** Sun et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2304.09542, 2023. https://arxiv.org/html/2304.09542
- **What it is:** Listwise LLM reranking by permutation generation with a sliding window over the BM25 top 100.
- **Key findings:**
  - nDCG@10 DL19/DL20/BEIR avg: BM25 50.58/47.96/43.42; monoT5-3B 71.83/68.89/51.36; Cohere Rerank-v2 73.22/67.08/49.45; gpt-3.5-turbo 65.80/62.91/49.37; gpt-4 75.59/70.56/53.68.
  - Cost per query: gpt-3.5-turbo 19,960 tokens, 10 requests, $0.040, ~11 s; gpt-4 19,890 tokens, $0.596, ~32 s; gpt-4 on top 30 only 3,271 tokens, $0.098; GPT-4 experiment total $556.
  - davinci-003 DL19: pointwise 50.58, query generation 45.37, listwise 61.50.
  - 435M DeBERTa distilled from ChatGPT permutations reaches BEIR avg 53.03 vs monoT5-3B 51.36 (abstract says 440M); distillation data cost ~$40.
  - About 11-32 s per query.
  - **Notes disagree:** Distilled model size: 435M in the body, 440M in the abstract.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - 10 calls and 11-32 s per query cannot meet a 0.5 s budget; the equivalent is the agent reading the top 20 itself.
  - LLM reranking too slow; Claude reading hits does the job.
- **Use in our paper:** contrast or negative result

**[unknown2022promptagator] Promptagator: few-shot dense retrieval from 8 examples.** Authors not named in the notes. arXiv 2209.11755. https://arxiv.org/pdf/2209.11755
- **What it is:** Generates queries with an LLM and keeps one only if its source passage appears in a retriever's top-K (round-trip consistency filtering).
- **Key findings:**
  - Round-trip filtering of generated queries (no numbers quoted in the notes).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Basis for the H2 complementarity filter on generated questions.
- **Use in our paper:** method we build on (round-trip filter)

**[unknown2023inpars] InPars Toolkit.** Authors not named in the notes. arXiv 2307.04601. https://arxiv.org/pdf/2307.04601
- **What it is:** Toolkit for LLM query generation for IR training data; found K=1 best for round-trip filtering on MS MARCO.
- **Key findings:**
  - Round-trip filter with K = 1 found best on MS MARCO.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports using a strict top-K check when filtering generated keys.
- **Use in our paper:** method we build on (filter K)

**[wang2025causalrag] CausalRAG.** Wang et al.. Findings of ACL 2025; arXiv 2503.19878. https://arxiv.org/html/2503.19878v3
- **What it is:** Builds a causal graph from documents and follows causal paths at query time, with an LLM.
- **Key findings:**
  - Claims better faithfulness, context recall and precision than regular and graph RAG; numbers not extracted; LLM at query time.
  - Ragas (gpt-4o-mini): context precision 92.86 vs 89.18 for GraphRAG-Local; context recall 49.46 vs 41.54; LLM-generated questions on academic papers.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Causal edges are the model for CORTEX's proposed decided-because/fixed-by edges, done at write time.
  - Needs query-time LLM calls; LLM-generated test set.
- **Use in our paper:** contrast or negative result

**[baai2024bgereranker] bge-reranker-v2-m3 (model card).** BAAI. Hugging Face model card. https://huggingface.co/BAAI/bge-reranker-v2-m3
- **What it is:** 0.6B multilingual cross-encoder reranker built on bge-m3.
- **Key findings:**
  - Speed claims qualitative only; benchmarks appear as images.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - By FLOP arithmetic (hypothesis) not viable per message on this CPU.
- **Use in our paper:** contrast or negative result (too large for 0.5 s budget)

**[brown2020rankbm25] rank_bm25 (BM25Okapi implementation).** Dorian Brown. GitHub repository. https://github.com/dorianbrown/rank_bm25/blob/master/rank_bm25.py
- **What it is:** Popular pure-Python BM25 package.
- **Key findings:**
  - get_scores loops over every document per query term with no inverted index, explaining 4.46 QPS at 57k documents (per BM25S).
  - No inverted index; loops over every document per query term.
  - **Notes disagree:** Author and year not stated in the notes beyond the repo path (dorianbrown); placeholder.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Do not use as the retrieval baseline at scale; an inverted index is required.
  - Not suitable for the latency budget.
- **Use in our paper:** contrast or negative result

**[claudecontext2025] zilliztech/claude-context, DeusData/codebase-memory-mcp and other code-search MCP servers.** Zilliz; DeusData. GitHub READMEs, 2025-2026. https://github.com/zilliztech/claude-context
- **What it is:** Semantic code search via MCP (claude-context needs Zilliz Cloud and OpenAI embeddings); local code graph with FTS5 and camelCase tokenizer (codebase-memory-mcp, 48,310 stars).
- **Key findings:**
  - claude-context own eval vs grep-only: 39.4% fewer tokens (28,924 per instance), 36.3% fewer tool calls, equal retrieval F1 (0.40 vs 0.40) on claude-context-mcp@0.1.0 (vendor claim, via a mirror).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - A camelCase tokenizer is a cheap borrow for identifier-heavy questions.
- **Use in our paper:** contrast

**[codewords2025ollamareranker] Ollama reranker (CodeWords blog).** CodeWords. CodeWords blog. https://www.codewords.ai/blog/ollama-reranker
- **What it is:** Notes that converted reranker models circulate for Ollama without a documented endpoint.
- **Key findings:**
  - Converted bge-reranker-v2-m3 models circulate for Ollama; no documented endpoint.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Minor.
- **Use in our paper:** contrast or negative result

**[damodaran2023flashrank] FlashRank.** Prithiviraj Damodaran. GitHub repository. https://github.com/PrithivirajDamodaran/FlashRank
- **What it is:** Lightweight CPU reranking library with ONNX models (TinyBERT-L2 about 4 MB default).
- **Key findings:**
  - No Torch or Transformers needed; runs on CPU; no CPU timings ('Detailed benchmarking, TBD').
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Candidate runtime for gated rerank.
- **Use in our paper:** contrast or negative result (candidate, deferred)

**[geng2024inferencefree] Towards Competitive Search Relevance for Inference-Free Learned Sparse Retrievers.** Geng et al.. arXiv 2411.04403. https://arxiv.org/pdf/2411.04403
- **What it is:** Inference-free learned sparse retrievers improved over SPLADE-v3-Doc.
- **Key findings:**
  - +3.3 average nDCG@10 over SPLADE-v3-Doc on 13 BEIR sets (from a search summary, not read in full).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports inference-free sparse as a plausible extra channel.
- **Use in our paper:** contrast or negative result

**[glukhov2025ollamarerank] Reranking with Ollama and Qwen3 reranker (guide).** glukhov.org. glukhov.org blog. https://glukhov.org/fr/rag/reranking/reranking-with-ollama-qwen3-reranker-golang/
- **What it is:** Third-party guide saying Ollama has no direct reranking API and scoring pairs via the embeddings endpoint.
- **Key findings:**
  - States standard Ollama has no direct reranking API; workaround via embeddings endpoint.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Matches our measurement that /api/rerank returns 404 on Ollama 0.31.1.
- **Use in our paper:** contrast or negative result

**[li2025lilsr] Li-LSR (inference-free learned sparse retrieval).** Li et al.. arXiv 2505.01452. https://arxiv.org/pdf/2505.01452
- **What it is:** Another inference-free learned sparse retriever.
- **Key findings:**
  - +1.8 over SPLADE-v3-Doc (search summary, not read in full).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Same as above; minor.
- **Use in our paper:** contrast or negative result

**[li2025searcho1] Search-o1.** Li et al.. arXiv 2501.05366. https://arxiv.org/abs/2501.05366
- **What it is:** Adds agentic search to a large reasoning model's chain, with a Reason-in-Documents module condensing retrieved text.
- **Key findings:**
  - Evaluated on science, math, coding and six open-domain QA benchmarks; no numbers in the abstract.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Condensing retrieved text before use echoes CORTEX's precision-over-padding lesson.
- **Use in our paper:** contrast or negative result

**[metarank2022crossencoders] Metarank cross-encoder guide.** Metarank. GitHub documentation. https://github.com/metarank/metarank/blob/stabledoc/doc/guide/search/cross-encoders.md
- **What it is:** Doc with a JVM cross-encoder latency benchmark.
- **Key findings:**
  - 740 ms to encode 100 pairs with ce-msmarco-MiniLM-L6-v2 (~7 ms/pair) (search summary).
  - **Notes disagree:** Blog rules of thumb of 100-200 ms per document conflict with this and Qdrant measurements.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Conflicts with blog rules of thumb of 100-200 ms per document.
- **Use in our paper:** contrast or negative result

**[mg4j2021bm25f] MG4J BM25FScorer documentation.** MG4J project. MG4J docs. https://mg4j.di.unimi.it/docs/it/unimi/di/mg4j/search/score/BM25FScorer.html
- **What it is:** API docs of the MG4J BM25F scorer.
- **Key findings:**
  - Warns the BM25F definition contains many subtleties.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Same caution about BM25F implementation variance.
- **Use in our paper:** methodology we follow (reference)

**[mixpeek2026diversity] Diversity-aware retrieval: MMR and DPP guide.** Mixpeek. Mixpeek guide. https://www.mixpeek.com/guides/diversity-aware-retrieval-mmr-dpp
- **What it is:** Practitioner guide to MMR and determinantal point processes for diversity-aware retrieval.
- **Key findings:**
  - Greedy maximisation of a monotone submodular function under a cardinality constraint is within about 63% (1 - 1/e) of the optimum (general result, not a RAG measurement).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Theoretical justification for greedy packing; not a RAG measurement.
- **Use in our paper:** method we build on (greedy guarantee)

**[press2022selfask] Self-Ask (measuring and narrowing the compositionality gap).** Press et al.. arXiv 2210.03350. https://arxiv.org/abs/2210.03350
- **What it is:** Model asks and answers explicit follow-up questions before answering; a search engine can answer them.
- **Key findings:**
  - In GPT-3 models single-hop QA improves faster with size than multi-hop QA, so the compositionality gap does not shrink; no Bamboogle/2Wiki numbers extracted.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Decomposition idea behind per-part retrieval; numbers not available.
- **Use in our paper:** contrast or negative result

**[terrier2021bm25f] Terrier BM25F model documentation.** Terrier project. javadoc.io, Terrier 5.6. https://javadoc.io/static/org.terrier/terrier-core/5.6/org/terrier/matching/models/BM25F.html
- **What it is:** API docs of the Terrier BM25F implementation.
- **Key findings:**
  - BM25F implementation follows Zaragoza's TREC-2004 per-field-normalized formulation, unlike the CIKM paper.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Shows BM25F variants are not interchangeable.
- **Use in our paper:** methodology we follow (reference)

**[unknown2025queryfiltering] Study of generated-query filtering (arXiv 2510.02241).** Authors not named in the notes. arXiv 2510.02241, 2025. https://arxiv.org/html/2510.02241v1
- **What it is:** 2025 study of filtering generated queries (title not given in the notes).
- **Key findings:**
  - Reports filtering raising average NDCG@10 from 44.7 to 46.0 (search summary, unverified).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Weak extra support that filtering generated queries helps.
- **Use in our paper:** method we build on (weak support)

**[wingii2025trecrag] WING-II at TREC RAG 2025 (submodular segment selection).** WING-II team. TREC 2025 (TREC 34) RAG track. https://trec.nist.gov/pubs/trec34/papers/WING-II.rag.pdf
- **What it is:** TREC RAG 2025 participant that greedily selects K=24 segments from up to 100 under a submodular objective balancing coverage, relevance and domain diversity.
- **Key findings:**
  - Authors conclude upstream evidence selection matters more than surface rewriting for answer quality (read via search summary only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports investing in selection rather than rewriting evidence.
- **Use in our paper:** contrast or negative result (selection over rewriting)

**[zhong2024mog] Mix-of-Granularity (MoG).** Zhong et al.. arXiv 2406.00456. https://arxiv.org/abs/2406.00456
- **What it is:** Trains a router to pick chunk granularity per query; MoGG treats documents as graphs.
- **Key findings:**
  - No numbers in the abstract.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Granularity choice per query is a possible later extension.
- **Use in our paper:** contrast or negative result


**[carbonell1998mmr] The use of MMR, diversity-based reranking for reordering documents and producing summaries.** Jaime Carbonell and Jade Goldstein. SIGIR 1998. DOI 10.1145/290941.291025 (metadata verified via Semantic Scholar, 2026-11-08).
- **What it is:** Maximal marginal relevance: pick the next item by relevance minus its similarity to items already picked, trading relevance for novelty with one parameter.
- **Key findings:**
  - Not re-read for this entry; cited for the method only (2-page SIGIR short paper; ~2,190 citations per Semantic Scholar).
- **Evidence level:** foundational method (no numbers used)
- **What we learned for CORTEX:**
  - Our per-chat cap (#16) is a crude, parameter-light relative of MMR: novelty measured by "same chat" instead of text similarity; CORTEX already drops near-duplicate passages (token overlap >= .8).
- **Use in our paper:** method we build on (diversity in the evidence pack)

**[decomprag2025] Question decomposition for retrieval-augmented generation.** Authors not verified. arXiv 2507.00355, 2025. https://arxiv.org/abs/2507.00355
- **What it is:** LLM decomposition of multi-hop questions into sub-questions, retrieval per sub-question, then merge and rerank.
- **Key findings:**
  - Reported MRR@10 +36.7% overall, but decomposition alone adds only about +4.4 points Hits@4; the merge-and-rerank step carries most of the gain (secondary-only, verify before citing).
- **Evidence level:** secondary-only
- **What we learned for CORTEX:**
  - Matches our failures: rule-based decomposition fused into the ranking (#17) and per-event strips (#29) lose referents; keeping the full question as the base list and only guaranteeing per-event coverage (xQuAD-style) is the next design.
- **Use in our paper:** related work (decomposition for multi-event questions)

**[santos2010xquad] xQuAD: explicit query aspect diversification.** Santos, Macdonald and Ounis. WWW 2010 (metadata not re-verified in this session).
- **What it is:** Classic search-result diversification that re-ranks a base list so each explicit sub-aspect of the query is covered, weighted by aspect importance.
- **Key findings:**
  - Not re-read; cited for the method only.
- **Evidence level:** foundational method (metadata to verify before citing)
- **What we learned for CORTEX:**
  - The retrieval-side answer to multi-event questions: guarantee each named event a share of the strip while keeping the full-question ranking (referents intact).
- **Use in our paper:** method we build on (proposed #30)

## 4. Write-time consolidation (keys, segmentation, summaries, reflection)

**[lin2025sleeptime] Sleep-time compute: beyond inference scaling at test-time.** Lin et al. (co-authors from Letta). arXiv 2504.13171, Apr 2025. https://arxiv.org/html/2504.13171
- **What it is:** Offline, the model reasons about a context and writes a re-represented context holding anticipated inferences; at test time it answers with less reasoning and the context is reusable across queries.
- **Key findings:**
  - Cuts test-time compute needed for the same accuracy by about 5x on Stateful GSM-Symbolic and Stateful AIME.
  - Scaling sleep-time compute raises accuracy by up to 13% (GSM-Symbolic) and 18% (AIME).
  - Amortising over related queries (Multi-Query GSM-Symbolic) cuts average cost per query by 2.5x.
  - Gain correlates with how predictable the query is from the context; includes an agentic software-engineering case study.
  - About 5x less test-time compute for the same accuracy; scaling sleep-time compute raises accuracy by up to 13% and 18% respectively.
  - Amortising across related queries lowers average cost per query by 2.5x (Multi-Query GSM-Symbolic).
  - Effectiveness correlates with how predictable the user's query is. Notes only saw the abstract-level numbers (SWE case study not detailed).
  - About 5x less test-time compute at equal accuracy; 2.5x cost per query when related queries share context; stateful maths benchmarks only.
  - About 5x less test-time compute at equal accuracy; up to +13% (GSM-Symbolic), +18% (AIME); 2.5x lower cost per query across related queries; gain correlates with query predictability
  - About 5x less test-time compute for the same accuracy; accuracy up to +13% (Stateful GSM-Symbolic) and +18% (Stateful AIME); average cost per query falls 2.5x when amortised; works best for predictable queries; includes an agentic SWE case study (math-heavy evals).
  - Stateful GSM-Symbolic and AIME: about 5x less test-time compute at equal accuracy, +13% / +18% accuracy when scaled.
  - 10 queries per context: cost per query down by up to 2.5x, assuming test tokens cost 10x sleep-time tokens.
  - Gain grows with question predictability (log p(question | context) under Llama2-70B, quantile bins, no correlation).
  - SWE-Features (33 PRs: 18 Aider, 15 ComfyUI, each touching at least 3 files): F1 of edited files vs true PR files; sleep-time wins only at low test-time budgets (up to about 1.5x fewer tokens), standard test-time compute wins at high budgets; exact F1 only in a figure.
  - Assumes one sleep phase then one test phase.
- **Evidence level:** vendor; self-reported
- **What we learned for CORTEX:**
  - Closest published analogue of CORTEX background consolidation (entities.md rendering, resolution pass); evidence is on synthetic maths, not memory QA.
  - Pays off only if the same subjects are queried repeatedly.
  - Predictability finding suggests background precomputation pays off for predictable coding questions (why rejected X, what depends on Y, status of Z); evidence is math-only.
  - No evidence for factual recall; consolidation untested for CORTEX.
  - Justifies precomputed constraint cards (P2).
  - Basis for background Haiku briefs per subject and likely-question Q&A as the only API-usable memory-as-compute bridge.
  - Matches our finding that precomputation helps only when the agent searches little (no-search regime) and vanishes under free agentic search.
- **Use in our paper:** method we build on (precompute for predictable questions)

**[xiong2025experience] How Memory Management Impacts LLM Agents: An Empirical Study of Experience-Following Behavior.** Xiong et al.. arXiv 2505.16067 (May 2025, rev. Oct 2025). https://arxiv.org/abs/2505.16067
- **What it is:** Controlled study of memory addition and deletion strategies; agents copy outputs of retrieved memories with similar inputs, so bad experiences propagate.
- **Key findings:**
  - Strict selective addition vs add-all: RegAgent 55.48 to 70.95 (+15.47); EHRAgent 13.05 to 38.50 (+25.45); AgentDriver 32.32 to 51.00 (+18.68); CIC-IoT 59.90 to 85.40 (+25.50). Add-all stores grew larger (EHRAgent 2,411 vs 1,012 records).
  - Deletion with strict evaluator: history-based EHRAgent +3.39, AgentDriver +0.81, CIC-IoT +4.20, RegAgent -1.15; periodic deletion RegAgent -3.30, EHRAgent -0.08, AgentDriver -0.06, CIC-IoT -4.60.
  - Coarse evaluator sometimes hurt (AgentDriver history -2.92; CIC-IoT combined -5.20); deletion effect 'varies notably across evaluators based on LLMs without fine-tuning'.
  - Strict quality-gated addition beat adding everything by 15.5 to 25.5 points; deletion with a strict evaluator -1.2 to +4.2; periodic time-based deletion lost up to 4.6; coarse evaluator deletion hurt.
  - Strict addition beat add-all by +15.47 to +25.50 points
  - Periodic deletion lowered scores by up to 4.60; history-based deletion with strict evaluator -1.15 to +4.20; coarse evaluator sometimes hurt
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Capture-gate precision (strict addition) is a bigger lever than pruning; close records only on explicit signals, never on age.
  - Our stale 'open' records are the misaligned-experience problem; the resolution-pass judge must be measured.
  - Gate capture, never decay by age.
  - Gate writes, never delete by age.
- **Use in our paper:** method we build on (quality-gated addition) and contrast on deletion

**[ace2025] Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models (ACE).** Qizheng Zhang, Changran Hu, Shubhangi Upasani, Boyuan Ma, Fenglu Hong, Vamsidhar Kamanuru, Jay Rainton, Chen Wu, Mengmeng Ji, Hanchen Li, Urmish Thakker, James Zou, Kunle Olukotun (SambaNova Systems, Stanford, UC Berkeley). arXiv 2510.04618, 2025 (v3 2026-03-29). https://arxiv.org/abs/2510.04618 · code https://github.com/ace-agent/ace (Apache-2.0). Read via arXiv HTML 2026-11-08 (appendix tail not read).
- **What it is:** Contexts as evolving "playbooks": itemised bullets with ids and helpful/harmful counters, grown by a Generator (runs tasks, marks bullets that helped or misled), a Reflector (distils lessons, up to 5 rounds) and a Curator that emits delta items merged by deterministic non-LLM logic; grow-and-refine with embedding de-duplication; offline (system prompt, up to 5 epochs) and online (test-time memory) modes.
- **Key findings:**
  - AppWorld (DeepSeek-V3.1, Table 1): ReAct 42.4, +ICL 46.0, +GEPA 46.4, Dynamic Cheatsheet online 51.9, ACE offline 59.4, ACE online 59.5; ACE offline without labels 57.2.
  - Finance (Table 2; base avg 69.1): GEPA 72.5, ACE offline with labels 81.9; without labels ACE online 72.9 and FiNER 67.3 (< base 70.7); DC online without labels 65.4 (< base).
  - Ablation (Table 3): no Reflector and no multi-epoch still +12.7 of the +17.0, i.e. most of the gain comes from the itemised delta structure; Reflector ~+2, multi-epoch ~+2.6, offline warm-up +3.4 online.
  - "Context collapse" shown by one case: a DC context fell from 18,282 to 122 tokens and accuracy from 66.7 to 57.1 (baseline 63.7); "brevity bias" supported by a citation only.
  - Adaptation cost (Table 4): -82.3% latency vs GEPA (AppWorld offline), -91.5% vs DC (FiNER online); gains shrink on GPT-5.1 (+6.0).
- **Evidence level:** self-reported (authors' method, one backbone for headline numbers, verifiable closed-form tasks; no independent replication seen)
- **What we learned for CORTEX:**
  - Supports "itemise and append, never rewrite": the same reason CORTEX keeps raw text as the value and records as keys; collapse is what an LLM rewrite of memory does.
  - Its playbook is LLM-written context, the kind that lowered Claude Code on CTXbench (73.2 -> 65.2); any playbook must be small, retrieved or pointer-backed, and A/B-gated.
  - Without reliable feedback ACE drops below baseline: counters from outcomes need a signal-quality audit first. Proposals for CORTEX: deterministic helpful/harmful counters on records (rank/prune only), delta-only lesson curation, a small counter-ranked playbook only under a pre-registered drop rule.
- **Use in our paper:** related work (self-improving context) and contrast (verifiable-task feedback vs free-form history recall)
**[chronos2026calendar] Chronos: structured event calendar for conversational memory.** Authors same group as Sen et al. (names not given in notes). arXiv 2603.16862, Mar 2026. https://arxiv.org/abs/2603.16862
- **What it is:** Converts dialogue into subject-verb-object event tuples with resolved datetime ranges beside a turn calendar, searched by an agent loop.
- **Key findings:**
  - LongMemEval-S (500 q) 92.60% (Low) and 95.60% (High), +7.67% over best prior system; events calendar accounts for a 58.9% gain on the baseline, other components 15.5-22.3%.
  - Secondary summaries say Low = GPT-4o, High = Claude Opus 4.6 (unverified).
  - **Notes disagree:** Same group's grep paper top inline-grep score 93.1 (Opus/Chronos) includes grep over event text plus raw turns, so 'grep vs vector' is partly 'events+grep vs vector'.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Dated event index is the model for CORTEX M4.4; also means the grep paper's top grep scores include a structured index.
- **Use in our paper:** method we build on (dated event index)

**[gospodinov2023doc2queryminus] Doc2Query--: When Less is More.** Gospodinov et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). ECIR 2023; arXiv 2301.03266. https://arxiv.org/abs/2301.03266
- **What it is:** Filters doc2query-generated queries with a relevance model and appends only those above a threshold, so expansion adds fewer hallucinated terms.
- **Key findings:**
  - MS MARCO RR@10 Dev/Dev2: BM25 0.185/0.182; Doc2Query n=80 0.279/0.267; with ELECTRA filter keeping 30% 0.323/0.316 (Eval 0.325).
  - nDCG@10 DL19/DL20: 0.499/0.479 BM25; 0.627/0.605 unfiltered; 0.670/0.614 filtered (DL differences not significant).
  - Filtering: +16% RR@10 over unfiltered, 33% smaller index, 23% lower latency (BM25 5 ms, filtered 23 ms).
  - Filters based on the generator's own probabilities were ineffective; at equal GPU budget filtered wins by 4% (34 GPU-h) to 12% (216 GPU-h).
  - BM25 MS MARCO RR@10 0.185 to 0.323 with filtering; unfiltered 0.279.
  - BM25 RR@10 on MS MARCO dev rises from 0.185 to 0.323 when filtered generated queries are appended at index time (prior notes).
  - MS MARCO dev RR@10: BM25 0.185, doc2query (n=80) 0.279, filtered 0.323.
  - Filtered index is smaller (0.95 GB vs 1.41 GB) and faster (23 ms vs 30 ms).
  - Filters built on the generator's own probabilities were ineffective; unfiltered doc2query needs at least 2.9x the GPU time to match the filtered version.
  - BM25 nDCG@10 (original / docT5query / Doc2Query-- / zero-shot LLM / Doc2Query++): NFCorpus .3223/.3338/.3334/.3221/.3415; SCIDOCS .1430/.1495/.1487/.1398/.1568; FiQA .2466/.2786/.2771/.2828/.2972; ArguAna .3437/.3475/.3312/.3558/.3561; SciFact .6776/.6927/.6893/.6878/.6945.
  - Unguided zero-shot LLM expansion ties plain BM25 on NFCorpus (.3221 vs .3223) and is below it on SCIDOCS.
  - Topic recall correlates with dense gains but weakly or negatively for BM25.
  - Calls per document not given (about 10 generation plus 1 keyword call, fetch-tool estimate); one LLM, one dense model, five BEIR subsets.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Cleanest fit for index-time-LLM/query-time-BM25; a lexical stand-in for the filter (self-retrieval check) is untested; expansion might raise false hits and hurt abstention.
  - No source tests an LLM generator for BM25 expansion (gap).
  - Template for CORTEX's proposed Haiku question keys with a self-retrieval filter.
  - Supports building anticipatory keys at write time with a filter, not unfiltered generation (Q1/H2).
  - Trained generator in domain; no test on low-lexical-overlap questions or chat/coding text.
  - Zero-shot LLM expansion out of domain yields only about +2-20% relative nDCG@10 over BM25, tempering expectations for write-time keys on our sets.
- **Use in our paper:** method we build on (document expansion)


**[doc2queryplusplus2025] Doc2Query++: topic-guided LLM document expansion.** Authors not given in notes. arXiv 2510.09557, October 2025. https://arxiv.org/html/2510.09557v1
- **What it is:** LLM document expansion (LLaMA-3.1-8B-Instruct, 30 queries per document, 3 per prompt) steered by BERTopic topics and 10 LLM-selected keywords; for dense retrieval, text and queries live in two indexes fused with alpha 0.5.
- **Key findings:**
  - BM25 nDCG@10, original / docT5query / Doc2Query-- / zero-shot LLM / Doc2Query++: NFCorpus .3223/.3338/.3334/.3221/.3415; SCIDOCS .1430/.1495/.1487/.1398/.1568; FiQA .2466/.2786/.2771/.2828/.2972; ArguAna .3437/.3475/.3312/.3558/.3561; SciFact .6776/.6927/.6893/.6878/.6945.
  - Unguided zero-shot LLM expansion ties or loses to plain BM25 (NFCorpus .3221 vs .3223; SCIDOCS below); guided expansion gains are small for BM25 (+1 to +5 points nDCG@10).
  - Cost per document not reported (~10 generation calls + 1 keyword call implied); one LLM, one dense model, five BEIR subsets.
- **Evidence level:** self-reported (single paper, small BEIR subsets)
- **What we learned for CORTEX:**
  - Generated keys must be steered (here: topics/keywords; for us: avoid the passage's own rare words) or they add nothing for BM25; keep keys in a separate index fused with the text, never appended to it (matches our E-proto finding that appended fact keys hurt).
- **Use in our paper:** method we build on (anticipatory question keys as separate key rows)
**[lightmem2025] LightMem: lightweight and efficient memory-augmented generation.** Authors not named in the notes. arXiv 2510.18866, 2025. https://arxiv.org/html/2510.18866
- **What it is:** Topic segmentation using LLMLingua-2 attention peaks plus similarity drops on user turns, compression, and an optional offline (sleep-time) update.
- **Key findings:**
  - Latest version: LongMemEval accuracy +2.09 to +6.40% over strongest baseline with GPT, up to +7.67% with Qwen (absolute vs relative not stated).
  - Counting online and offline work together, total tokens fall up to 38x (GPT) and 21.8x (Qwen); API calls up to 30x and 17.1x.
  - v1 claimed up to +10.9% accuracy, 117x fewer tokens, 159x fewer API calls; later versions use lower offline-inclusive figures.
  - LongMemEval-S accuracy (gpt-4o-mini / Qwen3-30B-A3B / GLM-4.6): LightMem 68.64/70.20/73.20; A-MEM 62.60/65.20/70.60; NaiveRAG 61.00/60.80/73.20; FullText 56.80/54.80/36.71; Mem0 53.61/39.51; MemoryOS 44.80/49.60; LangMem 37.20/50.80/49.20.
  - Single-session-assistant (gpt-4o-mini): LightMem 32.14 vs NaiveRAG 98.21.
  - Efficiency on LongMemEval: total tokens up to 38x (GPT) / 21.8x (Qwen) fewer with offline cost; online-only 105.9x / 117.1x; API calls up to 30x / 17.1x fewer; runtime up to 12.4x / 6.3x faster.
  - LoCoMo: gpt-4o-mini LightMem 72.99 vs FullText 71.83, A-MEM 64.16, NaiveRAG 63.64, Mem0 61.69; with Qwen3 FullText 74.87 beats LightMem 72.60. Text's claimed 2.09-6.40 point gains do not exactly match its table.
  - Single-session-assistant: LightMem 32.14 vs naive RAG over raw turns 98.21.
  - MemoryOS 44.80 vs 56.80 plain full text on LongMemEval-S.
  - Removing topic segmentation: -6.3% (GPT) and -5.4% (Qwen) accuracy on LongMemEval.
  - 25.67 summarisation calls (online GPT) vs 986.55 for A-MEM (units as printed).
  - Single-session-assistant: LightMem 32.14 vs NaiveRAG 98.21 (compression loses the assistant's side; prior notes).
  - Sleep-time update ablation (gpt-4o-mini): online only 64.29 (30.81k tokens, 302.69 s); with offline parallel update 64.69, +47.02k tokens, 342.63 s (+0.40 points for about 2.5x tokens).
  - Re-run of MemoryOS on LongMemEval-S: 44.80 vs full text 56.80.
  - FullText beats LangMem, MemoryOS and Mem0 on LongMemEval-S.
  - NaiveRAG over raw turns scored 98.21 vs LightMem's 32.14 on single-session-assistant questions (authors' own runs).
  - **Notes disagree:** v1 vs later versions disagree on headline gains (+10.9% vs +2.09 to +6.40%; 117x vs 38x tokens). Numbers here came from a search summary, paper not read in full.
  - **Notes disagree:** Mem0 LongMemEval-S 53.61 in LightMem's run vs 66.4 in MemOS's run.
- **Evidence level:** self-reported; independent
- **What we learned for CORTEX:**
  - Offline consolidation gains are self-reported and its authors halved their headline between versions; treat consolidation as an intervention to measure.
  - Its assistant-side collapse (32.14 vs 98.21) is the strongest single data point for keeping raw assistant turns searchable.
  - 'Soft update online, consolidate offline' matches our append-only write plus background consolidation.
  - Assistant-turn collapse of extractors; archive of assistant text matters.
  - Offline update is poor value (+0.4 for 2.5x tokens); skip it. Compression that drops the assistant's side is a cautionary loss.
  - Another instance of raw-turn retrieval beating extracted memory.
- **Use in our paper:** contrast or negative result (offline update); method we build on (boundaries)

**[nemori2025] Nemori (predict-calibrate).** not given in notes. arXiv 2508.03341, 2025. https://arxiv.org/html/2508.03341v3
- **What it is:** Predicts new episode from existing memory and distils only surprising gaps.
- **Key findings:**
  - LoCoMo LLM judge: 0.744 vs full context 0.723 (gpt-4o-mini); 0.794 vs 0.806 (gpt-4.1-mini); Mem0 0.613/0.663; Zep 0.585/0.616
  - LongMemEval-S 64.2% vs full context 55.0% (gpt-4o-mini) at 3.7-4.8K vs 101K tokens
  - Semantic-only ablation: direct extraction 0.518 vs predict-calibrate 0.615 (gpt-4o-mini); 0.623 vs 0.696 (gpt-4.1-mini)
  - Construction cost not reported; judge gpt-4o-mini with no human-agreement check
  - LoCoMo LLM judge (gpt-4o-mini / gpt-4.1-mini): Nemori 73.0/80.8, full context 72.3/80.6, Mem0 61.3/66.3, Zep 58.5/61.6, RAG-4096 30.2/32.9.
  - Ablations: fixed 20-message chunks 68.0/75.7 (-5.0/-5.1); direct distillation without prediction error 52.0/65.5.
  - Tokens per query 2,745 vs 23,653 for full context; build 373.2 LLM calls vs 920.6 for LangMem (baseline figures from another paper).
  - LongMemEval-S own run: 64.2 vs 55.0 full context (gpt-4o-mini), 74.6 vs 65.6 (gpt-4.1-mini), using about 3.7-4.8K tokens vs about 101K.
  - **Notes disagree:** Nemori reports 64.2 on LongMemEval-S (gpt-4o-mini) while MAGMA's run gives Nemori 56.2 against the same 55.0 full-context figure.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Predict-then-store gap is a candidate for noise reduction in extraction (G2).
  - Predict-then-calibrate cards (H5) and adaptive episodes over fixed chunks.
- **Use in our paper:** method we build on

**[park2023generative] Generative Agents: Interactive Simulacra of Human Behavior.** Park et al.. arXiv 2304.03442, 2023. https://arxiv.org/abs/2304.03442
- **What it is:** Agent architecture with a memory stream, importance-triggered reflection and planning; retrieval score = recency + importance + relevance.
- **Key findings:**
  - Reflection triggers when summed importance (LLM rating 1-10) of recent events exceeds 150, about 2-3 times per simulated day; model reads 100 most recent records, writes 3 questions, retrieves, and extracts cited insights.
  - Believability TrueSkill (100 Prolific evaluators): full architecture mu=29.89 (sigma=0.72); no reflection 26.88; no reflection and no planning 25.64; human crowdworkers 22.95; no observation, reflection or planning 21.21; effect size d=8.16 vs prior-work condition.
  - Retrieval: recency (0.995 per game hour decay), importance, relevance (embedding cosine), each min-max normalised, weights all 1; ablations never remove recency or importance terms.
  - Failure modes: failing to retrieve, retrieving only part of a memory, embellishing.
  - Score = recency + importance + relevance (all alpha = 1, min-max normalised); recency decay 0.995 per game hour since last access; importance 1-10 by LLM at creation; relevance by embedding cosine.
  - Reflection triggered when summed importance of recent events exceeds 150 (2-3 times per simulated day): 100 recent records, 3 salient questions, 5 insights with citations; reflections can cite reflections.
  - TrueSkill mu: full 29.89 (sigma 0.72), no reflection 26.88, no reflection or planning 25.64, human crowdworkers 22.95, none 21.21; Kruskal-Wallis H(4)=150.29, p<0.001; 1.3% (6 of 453) responses about other agents hallucinated.
  - Reflection believability TrueSkill 29.89 vs 26.88 without; authors list embellishment as a failure mode; recency/importance terms never ablated.
  - Recency decays 0.995 per game hour, never ablated alone
  - Reflection triggers when summed importance exceeds 150, about 2-3 times per simulated day
  - Human-rated believability (TrueSkill mu): full 29.89, no reflection 26.88, no reflection or planning 25.64 (believability, not retrieval accuracy).
  - **Notes disagree:** Notes say 'peer-reviewed' via UIST'23; evidence is human-rater simulation, not factual QA.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Reflection was measured for believability, not factual recall; embellishment failure argues for keeping consolidated outputs as separate provenance-linked records (CORTEX append-only design).
  - Recency decay was never ablated on factual recall.
  - Later systems kept relevance and reflection-like consolidation but dropped the LLM importance score; cited reflections survive as provenance (source chat/line in our records). No later paper ablates importance.
  - Reflection measured only on believability.
  - Salience-gated consolidation precedent.
  - Insights with citations are useful for briefs; per-memory importance scores skipped.
- **Use in our paper:** method we build on (importance/recency scoring idea) and contrast

**[amem2025] A-MEM: agentic memory for LLM agents (Zettelkasten-style notes).** A-MEM authors (names not given in notes). arXiv 2502.12110 (v11 8 Oct 2025); NeurIPS acceptance unverified. https://arxiv.org/html/2502.12110
- **What it is:** Keeps each raw interaction in a note enriched by an LLM with keywords, tags and a context description; links new notes to LLM-approved top-10 embedding neighbours and lets new notes rewrite neighbours' metadata.
- **Key findings:**
  - LoCoMo F1 self-reported: GPT-4o-mini temporal 18.41 -> 45.85; multi-hop 25.02 -> 27.02; but adversarial 69.23 -> 50.03 (worse) and GPT-4o single-hop 61.56 -> 48.43 (worse), adversarial 52.61 -> 36.35.
  - Small models gain most: Qwen2.5-3b multi-hop F1 4.61 -> 12.57; Llama 3.2-1b 11.25 -> 19.06.
  - Cost ~1,200 tokens per memory operation vs ~16,900 for LoCoMo and MemGPT (85-93% less); latency ~5.4 s per operation with GPT-4o-mini.
  - Ablation (GPT-4o-mini F1): no links/no evolution multi-hop 9.65, links only 21.35, full 27.02; links give the largest contribution. DialSim F1 3.45 vs LoCoMo 2.55 and MemGPT 1.18.
  - No error bars or significance tests; some inconsistent table entries.
  - Cited only for keeping the raw text inside each note.
  - Ablation (GPT-4o-mini F1 multi-hop/temporal/single-hop): no links 9.65/24.55/13.28; links no evolution 21.35/31.24/39.17; full 27.02/45.85/44.65; links contribute most
  - Reports 'superior improvement against existing SOTA baselines' on six foundation models; numbers not extracted.
  - Own ablation (multi-hop F1): no links no evolution 9.65; links 21.35; full A-MEM 27.02.
  - **Notes disagree:** Other teams score A-Mem much lower on LoCoMo (Mem0 run 48.38 J; MemoryOS run F1 26.55), but LightMem's LongMemEval-S run has it at 62.60 > FullText 56.80.
  - **Notes disagree:** MIRIX's A-Mem row is copied from Mem0's A-Mem* numbers (gpt-4o-mini) into a gpt-4.1-mini table.
  - **Notes disagree:** Mem0 re-run gives A-Mem* J 48.38; category labels inconsistent across papers.
  - **Notes disagree:** Mem0's run gives A-MEM a judge score of 48.38 overall, and MemoryOS counts 13.0 LLM calls per response for A-MEM, versus A-MEM's own gains.
- **Evidence level:** self-reported; disputed
- **What we learned for CORTEX:**
  - Raw content plus derived metadata and links is a form of key expansion, consistent with LongMemEval's finding that facts help as keys; we use background-LLM keywords/tags as extra BM25 fields.
  - Evolution overwrites neighbour metadata, which we avoid by writing new versions in an append-only store.
  - Raw text retained alongside notes.
  - Links carry most of the benefit; CORTEX PPR graph gave +0 held-out (internal).
  - Write-time LLM linking precedent for typed edges (M3.1).
  - Link/evolution gains not reproduced in competitors' runs, so we skip neighbour rewriting.
- **Use in our paper:** method we build on (key expansion, links) / contrast on overwrite

**[anthropic2024contextualcookbook] Contextual Embeddings guide (Claude Cookbooks).** Anthropic. GitHub claude-cookbooks notebook. https://github.com/anthropics/claude-cookbooks/blob/main/capabilities/contextual-embeddings/guide.ipynb
- **What it is:** Notebook reproducing contextual embeddings, contextual BM25 hybrid and reranking on 9 codebases.
- **Key findings:**
  - 9 codebases, 737 chunks, 248 queries, voyage-2 embeddings, Elasticsearch BM25. Pass@5/10/20: basic RAG 80.92/87.15/90.06; contextual embeddings 88.12/92.34/94.29; + contextual BM25 hybrid 88.86/92.31/95.23; + Cohere rerank-english-v3.0 92.15/95.26/97.45.
  - Hybrid fusion weight x 1/(rank+1), semantic 0.8, BM25 0.2; BM25 supplied 45.4% (k=5), 42.4% (k=10), 39.2% (k=20) of results.
  - Contextualization: 737 chunks, 5 threads, 5 min 32 s; ~$9.20 uncached vs ~$2.85 cached (69% savings); reranking estimated (not measured) +100-200 ms/query.
  - Notebook's markdown hybrid row (86.43/93.21/94.99) does not match its output cell.
  - **Notes disagree:** Markdown summary row for the hybrid (86.43/93.21/94.99) disagrees with the output cell (88.86/92.31/95.23).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Hybrid adds only +0.94 Pass@20 and -0.03 Pass@10 over contextual embeddings; the codebase setting is close to ours.
- **Use in our paper:** baseline we compare to (codebase retrieval)

**[dc2025cheatsheet] Dynamic Cheatsheet.** Authors not named in the notes. arXiv 2504.07952, 2025. https://arxiv.org/html/2504.07952
- **What it is:** A curator keeps, revises or prunes short strategies in persistent memory with no labels; DC-Cu updates after answering, DC-RS retrieves the 3 most similar examples.
- **Key findings:**
  - GPT-4o Game of 24 10% -> 99% (DC-RS); Claude 3.5 Sonnet AIME 2024 +27, AIME 2025 +30 (DC-Cu)
  - In Evo-Memory multi-turn streams DC about level with plain history (Claude 3.7: 0.50 vs 0.49 vs ReMem 0.78)
  - Claude 3.5 Sonnet: AIME 2024 23.3 -> 50.0 (DC-Cu), AIME 2025 6.7 -> 36.7, GPQA-Diamond 59.6 -> 68.7 (DC-RS), Math Equation Balancer 44.8 -> 100.
  - GPT-4o: Game of 24 10.0 -> 99.0 (DC-RS) but MMLU-Pro Engineering 53.2 -> 44.0 (DC-Cu); full-history append gave AIME 2024 13.3 below its 20.0 baseline.
  - GPT-4o-mini AIME 2024 16.7 -> 13.3; R1 and o1 minimal or inconsistent; faulty heuristics can persist.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Large gains may not transfer to streams.
  - Self-curation without feedback is risky; take concise strategies, not transcripts.
- **Use in our paper:** contrast or negative result (no-feedback curation)

**[emllm2025] EM-LLM: human-like episodic memory for infinite context LLMs.** Authors not named in the notes. ICLR 2025. https://arxiv.org/html/2407.09450
- **What it is:** Token surprise (negative log-likelihood above a moving-window threshold) opens event boundaries, refined by graph modularity or conductance; k-NN event retrieval plus a contiguity buffer inside the KV cache.
- **Key findings:**
  - +4.3% overall relative over InfLLM on LongBench (v1 abstract); README claims retrieval across 10M tokens
  - LLaMA 3.1-8B: +30.5% over an NV-Embed-v2 RAG on LongBench and +11.5% on Infinity-Bench; 100% passkey retrieval up to 10.2M tokens.
  - Improvements over InfLLM on about 80% of LongBench task groups but some averages lower (LLaMA 3: 40.6 vs 43.7).
  - Surprise-only boundaries closest to human podcast boundaries; fixed-size segmentation worse than random; refinement best in about 60% of tasks, contiguity buffer in about 44%; many differences not significant.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Token surprise unavailable via API; external failure signals used instead.
  - Motivates episode boundaries; surprise needs token log-probs, so we use similarity and working-set proxies (hypothesis).
- **Use in our paper:** method we build on (episode boundaries, via proxies)

**[letta2025sleeptime] Letta blog: sleep-time compute implementation.** Letta. Letta blog, 21 Apr 2025. https://www.letta.com/blog/sleep-time-compute
- **What it is:** Vendor post: a sleep-time agent asynchronously manages the primary agent's core memory blocks while the primary has no tools to edit them.
- **Key findings:**
  - Creating a sleep-time agent creates two agents; models may differ (fast primary, larger sleep-time); frequency configurable at a token cost.
  - Benefits shown only on math benchmarks; conversational benefit expected, not demonstrated.
  - Product design description; matches CORTEX's script-owned files.
  - Benefits shown only on math.
  - **Notes disagree:** Year placeholder.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - The split (primary cannot edit core memory, background agent rewrites it) maps onto our hooks denying direct edits to script-owned files with a background small-model job.
  - Same split as CORTEX guard.
  - Supports the split where the primary never edits memory and a background job rewrites bounded blocks (CORTEX already works this way).
- **Use in our paper:** method we build on

**[pan2025secom] SeCom: segment-level memory construction.** Authors not named in the notes. ICLR 2025. https://arxiv.org/html/2502.05589
- **What it is:** GPT-4 segments each session into topical segments zero-shot; LLMLingua-2 compresses segments at 75% before retrieval with BM25 or MPNet.
- **Key findings:**
  - LOCOMO ~4k tokens GPT4Score: turn-level BM25 65.58 / MPNet 57.99; session-level 63.16 / 51.18; SumMem 53.87; ConditionMem 65.92; MemoChat 65.10; SeCom BM25 71.57, MPNet 69.33.
  - Long-MT-Bench+ ~1k tokens: turn MPNet 84.91, session BM25 81.27, SeCom MPNet 88.81; compression raised LOCOMO 59.87 to 69.33 (MPNet).
  - LOCOMO GPT4Score BM25/MPNet: turn 65.58/57.99; session 63.16/51.18; SeCom segment 71.57/69.33; small RoBERTa segmenter 61.84 (MPNet).
  - Long-MT-Bench+: turn 84.91, session 73.38, SeCom 88.81.
  - BM25 vs MPNet moves turn/session results by up to 11.98 points; SeCom varies less.
  - Zero-shot segmentation F1: DialSeg711 .888, SuperDialSeg .758, TIAGE .596; 1,722 input tokens per question vs 3,642 for session-level.
  - Judge is GPT-4 and LOCOMO QA pairs are GPT-4-generated.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Supports topical segments over turns or sessions and BM25 strength on chat, as in CORTEX; M6.2 segmentation.
  - Segments beat turns and sessions with BM25; judge/QA from the same model family is a validity caveat.
- **Use in our paper:** method we build on (segmentation)

**[sarthi2024raptor] RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval.** Sarthi et al. (Author names are not given in the notes; first-author surname follows the common citation of the paper.). arXiv 2401.18059, 2024. https://arxiv.org/html/2401.18059
- **What it is:** Builds a tree of recursively clustered and LLM-summarized chunks and retrieves over all layers (collapsed tree).
- **Key findings:**
  - BM25 with vs without RAPTOR (UnifiedQA-3B): NarrativeQA ROUGE 27.93 vs 23.52; QuALITY accuracy 52.1% vs 49.9%; QASPER F1 27.00 vs 26.47.
  - SBERT with vs without: QuALITY 56.6% vs 54.9%; with GPT-4 QuALITY 82.6% (prior best 62.3%).
  - Clustering ablation QuALITY: RAPTOR 56.6% vs recency-window tree 55.8%.
  - Summaries average 131 tokens from 86-token children (72% compression); 18.5-57% of retrieved nodes come from non-leaf layers.
  - BM25 on NarrativeQA 23.52 to 27.93 ROUGE; recency-window tree 55.8 vs clustering 56.6 on QuALITY.
  - BM25 over RAPTOR's summary tree raised NarrativeQA ROUGE from 23.52 to 27.93 (prior notes).
  - With BM25: NarrativeQA ROUGE 23.52 -> 27.93, QuALITY +2.2 points.
  - With SBERT: QuALITY 56.6 vs 54.9 without the tree; recency-window tree 55.8 vs 56.6 for clustered.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Summary nodes help even BM25; grouping by session/time/subject may capture most of the gain (caveat: SBERT, long-document QA).
  - Summaries as extra BM25 candidates only.
  - Summaries as routing keys, not delivered values.
  - Summary layers help holistic questions modestly; used as navigation keys over raw leaves only.
- **Use in our paper:** method we build on (summary nodes as BM25 documents)

**[unknown2024hyqe] HyQE: hypothetical question embeddings for context scoring.** Authors not named in the notes. arXiv 2410.15262. https://arxiv.org/html/2410.15262
- **What it is:** An LLM writes several short questions per context offline; a context's score is sim(q,c) plus lambda times the max similarity of q to its generated questions.
- **Key findings:**
  - nDCG@10: Contriever on DL19 44.54 -> 53.97 with GPT-4o questions; bge-base on COVID 69.96 -> 80.29; bge-base on Touche 18.99 -> 21.36 with Mistral-7B questions.
  - Questions must be regenerated when chunking changes; stored questions cost memory.
  - **Notes disagree:** Algorithm 1 places question generation inside the query loop, contradicting the paper's own caching description.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Dense-only evidence for question keys; motivates max-sim question vectors, but multiplies dense candidates about 5x (latency guard).
- **Use in our paper:** method we build on (question keys)

**[unknown2025premem] PREMem: pre-storage reasoning for episodic memory.** Authors not named in the notes. EMNLP 2025 Findings. https://arxiv.org/html/2509.10852v1
- **What it is:** Extracts factual, experiential and subjective fragments with normalised dates, clusters them by embedding, and labels cross-session cluster pairs with an evolution pattern (extension, accumulation, specification, transformation, connection).
- **Key findings:**
  - LLM judge, Qwen2.5-14B: LongMemEval PREMem 64.7, A-Mem 50.3, HippoRAG-2 44.7, turn-level 39.7, session-level 29.0; LoCoMo PREMem 68.0, HippoRAG-2 61.7, turn-level 61.6, SeCom 60.4.
  - Context about 2,032 tokens vs about 6,199 (A-Mem) and about 18,691 (full context).
  - Ablation: removing extraction -51.8% on LongMemEval and -34.6% on LoCoMo; removing cross-session reasoning 65.0 vs 64.7 on LongMemEval and -5.3% on LoCoMo.
  - Stores fragments instead of original messages so wording is lost; weaker on single-hop.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Extraction drives gains; cross-session link labelling adds little, in line with our graph results (no held-out gain).
- **Use in our paper:** contrast or negative result (cross-session links add nothing on LongMemEval)

**[memalpha2025] Mem-alpha.** not given in notes. arXiv 2509.25911, 2025. https://arxiv.org/html/2509.25911v1
- **What it is:** RL-trained memory construction with core, semantic and episodic memory; reward mixes QA, format, compression, content.
- **Key findings:**
  - Validation avg Mem-alpha (Qwen3-4B) 0.642 at 7.9K memory vs base 0.389, gpt-4.1-mini 0.517, long-context Qwen3-32B 0.588, RAG-Top2 0.567
  - MemoryAgentBench 0.592 vs RAG-Top2 0.502, long-context 0.461; Multi-Doc 0.680 vs 0.450; no content reward 0.543 / 0.445
  - Qwen3-4B from 0.389 to 0.642. Not re-opened by the researcher.
  - **Notes disagree:** gamma reported as 1 and as 0.1 in different sections.
- **Evidence level:** self-reported; vendor (paper)
- **What we learned for CORTEX:**
  - Reward design usable as an offline evaluator of record classes.
  - Requires weight training so not usable with API-only Claude; reward design transfers.
- **Use in our paper:** contrast / prior art

**[totalrecall2026] Total Recall: write-gated memory for Claude Code.** Dave Goldblatt. GitHub / Show HN, 2026-02. https://github.com/davegoldblatt/total-recall
- **What it is:** Raw daily log first; durable items promoted to registers only if they pass a write gate ("Will this change future behavior?").
- **Key findings:**
  - Show HN: 67 points, 32 comments. HN commenter on Anthropic's memory post: "I probably delete 95%" of auto-created memories.
- **Evidence level:** anecdotal
- **What we learned for CORTEX:**
  - Capture policy debate: capture-everything vs write-gated; our split (keep all raw, gate only the always-loaded layer) is consistent with both.
- **Use in our paper:** contrast

**[tremu2025temporal] TReMu: towards neuro-symbolic temporal reasoning for LLM agents with memory.** TReMu authors. Findings of ACL 2025; arXiv 2502.01630. https://arxiv.org/html/2502.01630v2
- **What it is:** Time-aware memorisation with inferred dates, then LLM-written Python for temporal arithmetic.
- **Key findings:**
  - On the authors' LoCoMo-derived multiple-choice temporal benchmark GPT-4o rose from 29.83 (standard prompting) to 77.67 (abstract via search summary).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports timeline output so the agent can do arithmetic.
- **Use in our paper:** contrast or negative result

**[unknown2025hype] HyPE: hypothetical prompt embeddings.** Authors not named in the notes. IEEE Access, 2025. https://library.kab.ac.ug/Record/doaj-art-b20a51ff6c854ed6927e6b35c567f094/Description
- **What it is:** Embeds 3-5 generated questions per chunk instead of the chunk, turning search into question-to-question matching.
- **Key findings:**
  - Up to +42 points of context precision and up to +45 points of claim recall on six datasets (abstract-level only; method details not verified).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Unverified support for question-key indexing; number of questions, datasets and baselines not verified from full text.
- **Use in our paper:** method we build on (unverified support for question keys)

**[unknown2025meminsight] MemInsight: autonomous memory augmentation for LLM agents.** Authors not named in the notes. arXiv 2503.21760, 2025. https://arxiv.org/html/2503.21760
- **What it is:** An LLM annotates each turn or session with attribute-value pairs (optionally priority-ordered); embeddings use Titan v2 with FAISS.
- **Key findings:**
  - LoCoMo Recall@5 60.5 vs 26.5 for a DPR RAG baseline (a weak baseline).
  - QA F1 29.1-30.1 vs 26.1-28.7; highly persuasive recommendations 13.0% -> 20.4%.
  - Authors' limitation: generic annotations reduce specificity.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Write-time attribute annotation as keys; weak baseline limits inference.
- **Use in our paper:** method we build on (annotation keys; weak baseline)

**[wang2023recursivesum] Recursively summarizing enables long-term dialogue memory in LLMs.** Wang et al.. arXiv 2308.15022, 2023. https://arxiv.org/abs/2308.15022
- **What it is:** Recursive summarisation as a dialogue memory mechanism.
- **Key findings:**
  - Recursive summarisation makes long dialogues more consistent and complements long-context and retrieval models.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Recursion cascades loss: only 21.2% of specifics first seen in an earlier summary survive the next in the local data.
- **Use in our paper:** contrast or negative result (cascading loss)

**[gunther2024latechunking] Late Chunking: contextual chunk embeddings using long-context embedding models.** Gunther et al.. arXiv 2409.04701. https://arxiv.org/abs/2409.04701
- **What it is:** Embeds the full text with a long-context model then mean-pools per chunk.
- **Key findings:**
  - Needs long-context embedding models; no numbers in the abstract.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Not near-term for CORTEX: all-MiniLM is short-context and Ollama returns pooled vectors.
- **Use in our paper:** contrast or negative result

**[titans2025] Titans.** Google (not named in notes). arXiv 2501.00663, 2025. https://arxiv.org/pdf/2501.00663v1
- **What it is:** Neural memory updated by gradient surprise with momentum and forgetting.
- **Key findings:**
  - Reported to beat Transformers and linear recurrent models, scale beyond 2M tokens in needle tasks (secondary)
  - Beats Transformers and modern linear recurrent models; scales beyond a 2M-token context with higher needle-in-haystack accuracy.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Parametric; does not transfer.
  - Requires its own architecture and training; not usable with Claude.
- **Use in our paper:** contrast


## 5. Context management and compaction

**[anthropic2025contextengineering] Effective context engineering for AI agents.** Anthropic. Anthropic engineering blog, 2025-09-29. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- **What it is:** Anthropic guidance on compaction, tool-result clearing, just-in-time retrieval via lightweight identifiers and sub-agent summaries.
- **Key findings:**
  - Claude Code keeps architectural decisions, unresolved bugs and implementation details, discards redundant tool output, continues with the summary plus the five most recently accessed files.
  - Advice: start by maximising recall then iterate for precision; overly aggressive compaction can lose subtle but critical context; tool-result clearing is one of the safest lightest-touch forms of compaction; sub-agents return 1,000-2,000 token summaries.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Describes the compaction CORTEX must survive; its pointer-based just-in-time pattern matches memory_open.
- **Use in our paper:** method we build on (compaction behaviour and pointers)

**[factory2025compression] Evaluating Context Compression for AI Agents.** Factory Research. Factory blog, 2025-12-16. https://factory.com/news/evaluating-compression
- **What it is:** Probe-based evaluation (recall, artifact, continuation, decision) of what three compaction methods forget, on 36,611 production messages at hundreds of compression points, judged by GPT-5.2 on 6 dimensions scored 0-5.
- **Key findings:**
  - Overall: Factory 3.70, Anthropic 3.44, OpenAI 3.35; artifact trail weakest (2.45 / 2.33 / 2.19), 'an unsolved problem'; tokens removed 98.6% / 98.7% / 99.3%.
  - OpenAI /responses/compact discards file paths as low-entropy content.
  - Overall: Factory 3.70, Anthropic 3.44, OpenAI 3.35. Artifact: 2.45 / 2.33 / 2.19. Accuracy: 4.04 / 3.74 / 3.43. Compression: 98.6% / 98.7% / 99.3%.
  - All methods scored worst on artifact/file-state tracking and dropped paths, endpoints and error codes; authors: "Artifact tracking remains an unsolved problem".
  - Promptolian follow-up (dev.to 2026-05-28, rule-based) claims 4.26/5 and fact-loss 31.2% (Anthropic) / 33.0% (OpenAI); its cited "Factory May 2026" figures equal Factory's Dec 2025 numbers, suggesting misdating.
  - **Notes disagree:** Artifact probe scores in text (3.6 / 2.8) do not match the table (2.45 / 2.19); Factory evaluated its own method against rivals' API outputs; judge unvalidated; no significance tests.
  - **Notes disagree:** Text says artifact 3.6/2.8 vs table 2.45/2.19 in another file; this file gives 2.45 / 2.33 / 2.19 (Factory/Anthropic/OpenAI).
- **Evidence level:** vendor; vendor (internal study, own method wins; no code, data or CIs; summaries from production vs API replays; unvalidated judge)
- **What we learned for CORTEX:**
  - Only published compaction-loss measurement; judge-free deterministic probes would improve it.
  - Only systematic public measurement of compaction loss; no judge-free probe benchmark exists.
  - Motivates a deterministic artifact ledger and a needed-and-lost recall metric.
- **Use in our paper:** contrast / methodology we adapt (probe taxonomy)

**[amp2025handoff] Amp: Handoff (No More Compaction), find_thread, and "Amp, Rebuilt".** Amp (Sourcegraph). Amp product announcements, 2025-10-23 to 2026-07-02. https://ampcode.com/news/handoff
- **What it is:** Product timeline: Amp dropped compaction for user-edited handoff to a new thread (Oct 2025), added thread search by keyword or files touched (Dec 2025), then brought automatic compaction back (May 2026) while keeping thread reading.
- **Key findings:**
  - Compaction is lossy and encourages long meandering threads; no published evaluation of Handoff.
  - 2025-10-23: compaction dropped because "It's lossy" and "encourages long, meandering threads"; /handoff drafts a new-thread prompt plus relevant files.
  - 2025-12-08: find_thread searches threads by keyword or files touched ("like git blame, but for Amp").
  - 2026-05-06: "Today's leading frontier models are great at handling compaction"; auto compaction at 90% full; "handoff is out. Compaction is in."; other threads still readable.
  - No published data behind either decision.
- **Evidence level:** vendor; vendor (product decisions, no data)
- **What we learned for CORTEX:**
  - Reviewed carry-over is free to rebuild; loss unmeasured.
  - Clearest practitioner reversal on compaction; it suggests narrative quality is no longer the bottleneck and exact specifics plus access to the old thread are.
  - File-keyed thread lookup suggests indexing tool-call file paths in the archive.
- **Use in our paper:** contrast / design evidence for compaction-repair

**[anon2026compactiontheory] Context Compaction Theory (title as inferred from notes).** Authors not recorded in notes. arXiv 2608.01326, Aug 2026. https://arxiv.org/abs/2608.01326
- **What it is:** Defines selection and generation games for compaction; generation is equivalent to one-way communication complexity.
- **Key findings:**
  - There exists a set of queries for which generation needs strictly less budget than selection; includes a case study of Anthropic's compaction endpoint on set-membership queries (abstract only read).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Argues for the hybrid: keep the generated summary and add a selected pin set.
- **Use in our paper:** method we build on (summary plus pins hybrid)

**[anon2026parallelcompaction] Parallel Context Compaction (title as inferred from notes).** Authors not recorded in notes. arXiv 2605.23296, May 2026. https://arxiv.org/abs/2605.23296
- **What it is:** Argues LLM context summarisation is lossy, slow and unstable, and proposes parallel compaction.
- **Key findings:**
  - Summarisation is inherently lossy; the blocking call stalls agent inference for tens of seconds.
  - Prompt instructions on summary volume are largely ignored; retained information fluctuates substantially run to run as context grows.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Compaction takes tens of seconds, so detached jobs started at PreCompact run in parallel. Only the abstract was read.
- **Use in our paper:** method we build on (compaction loss motivation)

**[anthropic2025contextmanagement] Managing context on the Claude Developer Platform (memory tool and context editing).** Anthropic. Anthropic blog, 29 Sep 2025. https://claude.com/blog/context-management
- **What it is:** Memory tool plus context editing for agents, with an internal agentic-search evaluation.
- **Key findings:**
  - Context editing alone +29%, with the memory tool +39%, on an internal agentic-search eval; 84% token reduction in a 100-turn web-search eval (internal eval, no public data).
  - Memory tool plus context editing +39% over baseline; context editing alone +29%.
  - 100-turn web-search test: context editing cut tokens by 84%.
  - Baseline and metric not defined.
  - +39% (memory + editing) and +29% (editing alone) on an internal agentic-search eval; 84% fewer tokens on a 100-turn web search; tasks and baselines undescribed.
  - Memory plus context editing "improved performance by 39% over baseline"; context editing alone 29% (internal agentic-search eval). 100-turn web-search eval: context editing let agents finish workflows that would otherwise fail, with 84% fewer tokens. No task count, metric or model given.
  - Guidance: compaction prompts should first maximize recall then precision; tool result clearing is the lightest-touch compaction; sub-agents return 1,000-2,000-token summaries; CLAUDE.md up front, glob/grep just in time.
  - **Notes disagree:** A third-party article attributes the 39% to Claude Code's folder-based memory; the announcement does not support that.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Vendor numbers without data; not used as evidence for CORTEX claims.
  - Vendor numbers with undefined baseline; not comparable to our judge-free metrics.
  - Relative gains without baselines are unusable for comparison.
  - Recall-first-then-precision advice applies to our PreCompact instruction text.
- **Use in our paper:** contrast (vendor, undefined baseline)

**[anthropic2026contextwindow] Claude Code docs: Context window (compaction behaviour).** Anthropic. code.claude.com/docs/en/context-window.md, fetched 2026-11-04. https://code.claude.com/docs/en/context-window.md
- **What it is:** Describes what survives compaction in Claude Code.
- **Key findings:**
  - CLAUDE.md, unscoped rules and auto memory are re-injected from disk; up to five recently read files re-read (over 5,000 tokens becomes a path reference); skill bodies capped at 5,000/25,000 tokens.
  - Context that hooks added earlier is summarised with the rest of the conversation; SessionStart hooks matching compact run again.
  - Path-scoped rules and nested CLAUDE.md are reloaded on demand after compaction; hook-added context is summarised with the conversation; SessionStart hooks with the compact matcher run again
  - Compaction re-injects project-root CLAUDE.md, unscoped rules and auto memory from disk; hook-added context is summarised; SessionStart hooks with compact matcher run again.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Basis for the compaction re-anchor feature; docs imply decisions injected by hooks can be lost in summaries (no loss-rate figure in the notes).
  - Basis for CORTEX compaction re-anchoring via SessionStart(compact).
  - Basis for a SessionStart(compact) re-anchor.
- **Use in our paper:** method we build on: compact re-injection

**[chroma2025contextrot] Context Rot: how increasing input tokens impacts LLM performance.** Chroma research. Chroma Research technical report, 2025. https://www.trychroma.com/research/context-rot
- **What it is:** Large evaluation of 18 models showing performance degrades as input length grows, including with distractors and on LongMemEval.
- **Key findings:**
  - 18 models, 194,480 calls, 8 input lengths x 11 needle positions: shuffled haystacks beat coherent ones for all 18 models.
  - Focused LongMemEval prompts (about 300 tokens) beat full ones (about 113k tokens) for every model; gap largest for Claude, driven by abstentions.
  - Even one distractor lowers performance against a needle-only baseline, four lower it further.
  - Reliability drops as input grows even on simple tasks; topically similar distractors hurt more; a focused ~300-token history beat the full ~113k-token history.
  - Code public; HN 260 points. Reproducible, though by an interested vendor.
  - **Notes disagree:** Vendor-adjacent (sells a vector database).
- **Evidence level:** self-reported; vendor (reproducible)
- **What we learned for CORTEX:**
  - Direct support for keeping packs and pins small and ranked, and for not preloading the whole archive (no whole-archive CAG).
  - Supports counting context bloat; distractors matter.
  - Supports small focused packs over long context.
- **Use in our paper:** method we build on (context-rot motivation)

**[cursor2026dynamiccontext] Dynamic context discovery.** Cursor. Cursor blog, 6 Jan 2026. https://cursor.com/blog/dynamic-context-discovery
- **What it is:** Writes long tool output and chat history to files and lets the agent search them after summarisation.
- **Key findings:**
  - Reference to chat-history file at summarisation; agent might have forgotten crucial details so it can search that file.
  - MCP-as-folders reduced total agent tokens by 46.9% in runs that called an MCP tool (A/B, significant, high variance).
  - Only number: "reduced total agent tokens by 46.9%" in runs calling an MCP tool, from an A/B test "statistically significant, with high variance", no n given.
  - Does not measure whether history search repairs summary loss.
- **Evidence level:** vendor; vendor (unpublished A/B)
- **What we learned for CORTEX:**
  - History-as-file after compaction is free to copy and is our archive idea.
  - Restorable compression (summary plus pointer to lossless history) is equivalent to our archive and pointers; the compaction block should name the archive and the tool to call.
- **Use in our paper:** method we build on

**[kang2025acon] ACON: optimizing context compression for long-horizon LLM agents.** Kang et al.. arXiv 2510.00615, 2025. https://arxiv.org/abs/2510.00615
- **What it is:** Refines natural-language compression guidelines from failure analysis of runs where full context succeeds and compressed fails.
- **Key findings:**
  - Cuts peak tokens 26-54% while improving task success over compression baselines (AppWorld, OfficeBench, Multi-objective QA); small agents up to 46%.
  - Secondary MSR page: distilled compressors keep over 95% of teacher accuracy; history compression can raise API cost by breaking KV-cache reuse (search summary).
  - 26-54% lower peak tokens while "largely preserving task performance" on AppWorld, OfficeBench and multi-objective QA.
  - Up to 46% improvement for smaller agent models; distilled compressor keeps more than 95% of accuracy. Numbers via search snippet and Microsoft Research page; code microsoft/acon.
- **Evidence level:** self-reported; self-reported (reproducible code); numbers via search snippet
- **What we learned for CORTEX:**
  - Closest idea to learning what compression loses; CORTEX does it deterministically per compaction.
  - Maps one-to-one onto loss-aware compaction: the PreCompact instruction is the guideline, refined on dev compactions and then frozen.
- **Use in our paper:** method we build on (learn from compression failures)

**[lindenbauer2025complexitytrap] The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization for Agent Context Management.** Lindenbauer et al. (JetBrains Research). arXiv 2508.21433, 2025 (NeurIPS 2025 DL4Code workshop). https://arxiv.org/abs/2508.21433
- **What it is:** Compares masking older tool observations (rule-based) against LLM summarization on SWE-bench Verified with SWE-agent and OpenHands.
- **Key findings:**
  - Qwen3-Coder 480B: raw 53.4% at $1.29, masking 54.8% at $0.61, LLM summary 53.8% at $0.64. Gemini 2.5 Flash (thinking): raw 40.4%, masking 36.4%, summary 31.4%.
  - Masking keeps last M=10 observations; summaries N=21 turns summarised, last 10 kept; summaries lengthen trajectories by about 13-15%; summary calls cost up to 7.2% of instance cost; hybrid cuts cost a further 7% vs masking and 11% vs summarisation.
  - Simple observation masking roughly halves cost vs the raw agent while matching or slightly exceeding solve rate of LLM summarisation; hybrid cuts a further 7% (vs masking) and 11% (vs summarisation); OpenHands evidence 'initial'.
  - Masking roughly halves cost versus the raw agent; Qwen3-Coder 480B: masking 54.8% vs raw 53.8%.
  - Summarization "did not consistently or significantly" beat masking.
  - A hybrid cuts cost a further 7% vs masking and 11% vs summarization. Numbers via search snippet.
- **Evidence level:** self-reported; independent (reproducible: public code and data; workshop peer review); numbers via search snippet
- **What we learned for CORTEX:**
  - Small pointer-rich CORTEX outputs act as built-in masking; hooks cannot mask old tool outputs.
  - Nobody has measured decision recall after masking; compaction loss remains unmeasured.
  - CORTEX cannot mask Claude Code live context from hooks; the transferable lesson is to tell the summarizer to reduce tool output to pointers and spend budget on decisions.
- **Use in our paper:** baseline / contrast (execution-graded context management)

**[liu2023lostmiddle] Lost in the Middle: how language models use long contexts.** Liu et al.. arXiv 2307.03172, 2023. https://arxiv.org/abs/2307.03172
- **What it is:** Shows that models use information at the start and end of long inputs best and degrade for the middle.
- **Key findings:**
  - On multi-document QA and key-value retrieval, performance is often highest when relevant information is at the beginning or end and significantly degrades in the middle, even for explicitly long-context models.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Motivates the ordering test and recency-slot placement of the newest dated evidence.
- **Use in our paper:** method we build on (position effect)

**[manus2025contextengineering] Context Engineering for AI Agents: Lessons from Building Manus.** Manus team. Manus blog, 2025-07-18. https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus
- **What it is:** Production lessons on KV-cache hit rate, restorable compression, recitation and keeping failures in context.
- **Key findings:**
  - KV-cache hit rate is the single most important metric; average input-to-output ratio about 100:1; Claude Sonnet cached input $0.30/MTok vs $3 uncached.
  - Restorable compression: web page content can be dropped if the URL is kept; document contents can be omitted if the path remains available.
  - Recitation: rewriting todo.md pushes the plan into recent attention over about 50 tool calls per task; erasing failure removes evidence.
  - About 100:1 input:output tokens; cached $0.30 vs uncached $3/MTok on Sonnet; ~50 tool calls per task; framework rebuilt four times. HN 120 points.
- **Evidence level:** vendor; vendor (anecdotal, no ablations)
- **What we learned for CORTEX:**
  - Restorable compression (drop bulk, keep pointer) is what CORTEX archive pointers do; failure-keeping supports pinning rejections.
  - Our injection is appended after the cached prefix; keep always-loaded files byte-stable; restorable compression is our pointer design.
- **Use in our paper:** method we build on (restorable compression, pointers)

**[anon2026dontbreakcache] Don't Break the Cache: prompt caching for long-horizon agentic tasks (title as inferred from notes).** Authors not recorded in notes. arXiv 2601.06007, 2026. https://arxiv.org/abs/2601.06007
- **What it is:** Evaluates prompt caching across OpenAI, Anthropic and Google on DeepResearch Bench (500+ agent sessions, 10,000-token system prompts).
- **Key findings:**
  - Caching cuts API cost 41-80% and time-to-first-token 13-31%.
  - Dynamic content at the end of the system prompt, avoiding dynamic function calling and excluding dynamic tool results is more consistent than naive full-context caching, which can paradoxically increase latency.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Supports appending per-turn hints at the end and keeping stable memory in the prefix. Web-research agent, not a coding-agent study.
- **Use in our paper:** method we build on (cache placement)

**[anthropic2025multiagent] How we built our multi-agent research system; Cognition: Don't Build Multi-Agents.** Anthropic; Cognition (Walden Yan). Engineering blogs, 2025-06. https://www.anthropic.com/engineering/multi-agent-research-system
- **What it is:** Sub-agent context isolation: Anthropic's lead/sub-agent research system vs Cognition's single-threaded-writes argument.
- **Key findings:**
  - Opus 4 lead with Sonnet 4 subagents outperformed single-agent Opus 4 by 90.2% on an internal research eval; token usage alone explains 80% of variance on BrowseComp; agents ~4x tokens of chat, multi-agent ~15x; "most coding tasks involve fewer truly parallelizable tasks than research".
  - Cognition (2025-06-12): share full traces, keep writes single-threaded (HN 123 points); follow-up 2026-04-22 says a narrower class works where writes stay single-threaded (via Latent Space snippet, not opened).
- **Evidence level:** vendor (internal eval) / anecdotal
- **What we learned for CORTEX:**
  - A read-only memory subagent that greps the archive and returns quoted lines with pointers is the natural fix for grep's context cost; writes stay in the main thread.
- **Use in our paper:** contrast / arm to test

**[anthropic2026pricingcaching] Claude pricing and prompt caching docs.** Anthropic. Claude platform docs. https://platform.claude.com/docs/en/about-claude/pricing
- **What it is:** Official pricing multipliers and prompt caching behaviour.
- **Key findings:**
  - 5-minute cache write 1.25x, 1-hour write 2x, read 0.1x (0.05x on Opus 5.5 and Sonnet 5.5, 0.025x on Fable 5.1 and Mythos 5.1); caching pays off after one read for 5-minute, two reads for 1-hour.
  - Opus 5.5 $4.00/MTok input, $0.20 cache read, $20.00 output; Sonnet 5.5 cache hit $0.10/MTok.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Injected tokens are cheap in dollars; the variable to optimise is context load.
- **Use in our paper:** method we build on (cost model)

**[anthropic2026promptingbest] Claude prompting best practices.** Anthropic. Claude platform docs. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- **What it is:** Anthropic prompting advice including long-document placement and quote-first grounding.
- **Key findings:**
  - Place long documents near the top above the query; queries at the end can improve response quality by up to 30 percent in tests, especially for complex multi-document inputs; ask Claude to quote relevant parts first.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - The 30% figure is vendor-only; CORTEX plans an aspect echo at the end of tool output to test it.
- **Use in our paper:** methodology we follow (to test)

**[claudecode2026issue26771] Claude Code issue #26771: Indexed transcript references in compaction summaries for surgical context recovery.** Claude Code users (GitHub issue). GitHub issue, 2026-02-19. https://github.com/anthropics/claude-code/issues/26771
- **What it is:** User proposal to tag compressed items in compaction summaries with transcript line ranges (and later cross-session references) so only the needed range is read.
- **Key findings:**
  - Open, label enhancement, 5 comments; lists 8 related issues about loss after auto-compaction starting with #1534 (June 2025).
  - HN thread "Claude Code's compaction discards data that's still on disk": 31 points, 23 comments; example: an ~8K DOM paste became "user provided DOM markup" and Claude then guessed selectors.
  - Claim that Claude Desktop persists transcripts to /mnt/transcripts is unverified. As of 2026-11-07 no first-party pointer feature in docs or changelog.
- **Evidence level:** anecdotal (user proposal and reports)
- **What we learned for CORTEX:**
  - We implement a deterministic version of the line-range pointer idea at SessionStart; PreCompact steering could place pointers inside the summary.
- **Use in our paper:** contrast / motivating evidence

**[jha2024compression] Comparison of prompt compression methods for RAG (title not recorded in notes).** Jha et al.. arXiv 2407.08892, 2024. https://arxiv.org/abs/2407.08892
- **What it is:** Independent comparison of compression approaches for retrieval-augmented QA.
- **Key findings:**
  - Extractive compression often outperforms all other approaches and enables up to 10x compression with minimal accuracy degradation; token pruning methods often lag behind extractive compression.
  - Search summary adds: query-aware abstractive summaries gain up to 10 points on multi-document QA at 30x, and LongLLMLingua variants often behaved worst (via search summary; per-task tables not read).
  - **Notes disagree:** Notes quote abstract and a search summary; the per-task tables were not read.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Favours extractive selection, consistent with CORTEX evidence windows and with its neutral line-level view.
- **Use in our paper:** method we build on (extractive over token pruning)

**[jiang2023llmlingua] LLMLingua: compressing prompts for accelerated inference of LLMs.** Jiang et al.. arXiv 2310.05736, 2023. https://arxiv.org/abs/2310.05736
- **What it is:** Coarse-to-fine budget controller with iterative token-level compression by a small LM and instruction-tuned distribution alignment.
- **Key findings:**
  - Up to 20x compression with little performance loss on GSM8K, BBH, ShareGPT and Arxiv-March23 (mostly redundant ICL/CoT prompts; notes flag 20x as hype for evidence QA).
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Not suited to evidence made of paths, numbers and identifiers; stdlib-only rule also excludes it.
- **Use in our paper:** contrast or negative result (compression neutral to harmful on exact evidence)

**[pan2024llmlingua2] LLMLingua-2 (BERT token-classifier prompt compression, as used in LightMem).** LLMLingua-2 authors (not in notes). cited inside LightMem (arXiv 2510.18866). no URL in notes
- **What it is:** BERT token classifier used by LightMem for sensory-memory pre-compression at retention ratio 0.4-0.8.
- **Key findings:**
  - Only mentioned as a component of LightMem; no standalone numbers in the notes.
  - 3-6x faster than prior compressors, 1.6-2.9x lower end-to-end latency at 2-5x compression, on MeetingBank, LongBench, ZeroScrolls, GSM8K, BBH.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Needs a BERT model; does not fit stdlib-only; compression drops assistant-side detail in LightMem's results.
  - Needs PyTorch plus an encoder, breaking CORTEX's stdlib-only rule; offline experiment only. Beaten by the 2607.00725 packer.
- **Use in our paper:** contrast

**[anon2024summarypositional] Positional bias of faithfulness in LLM summaries (title not recorded in notes).** Authors not recorded in notes. arXiv 2410.23609, 2024. https://arxiv.org/abs/2410.23609
- **What it is:** Shows summaries are faithful for the start and end of documents but neglect middle content.
- **Key findings:**
  - LLMs faithfully summarise the beginning and end of documents but neglect middle content; prompting can direct attention to specific positions.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Consistent with the local 29-compaction finding of recency dominance (43.0% last-fifth kept vs 9.2% oldest fifth).
- **Use in our paper:** method we build on (summary position bias)

**[anthropic2026apicompaction] Claude API server-side compaction (compact_20260112).** Anthropic. Claude platform docs. https://platform.claude.com/docs/en/build-with-claude/compaction-threshold
- **What it is:** Server-side compaction beta with instructions and pause_after_compaction.
- **Key findings:**
  - Triggers at 150,000 input tokens by default; instructions completely replace the default prompt; pause_after_compaction lets the client append content before continuing; on Claude 5.1+ the summariser sees only visible conversation.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Right integration point for a future Agent SDK harness; unavailable in the Claude Code CLI.
- **Use in our paper:** method we build on (future harness)

**[chirkova2025provence] Provence: efficient and robust context pruning for RAG.** Chirkova et al.. arXiv 2501.16214, 2025. https://arxiv.org/abs/2501.16214
- **What it is:** Frames context pruning as sequence labelling unified with reranking and detects how much to prune per context.
- **Key findings:**
  - Pruning with negligible to no drop in performance across domains and settings at almost no cost in a standard RAG pipeline.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Needs PyTorch and an encoder; no CPU latency in the abstract.
- **Use in our paper:** contrast or negative result (dependency barred)

**[cognition2025dontbuild] Don't Build Multi-Agents.** Cognition. Cognition blog, 2025-06-12. https://cognition.com/blog/dont-build-multi-agents
- **What it is:** Argues for single-threaded agents with an LLM that compresses history into key details, events and decisions.
- **Key findings:**
  - A separate LLM compresses actions and conversation into key details, events and decisions; fine-tuned a smaller model for it; publishes no numbers.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Practitioner precedent for dedicated compression; no data.
- **Use in our paper:** contrast or negative result (no numbers)

**[contextfolding2025] Context-Folding / FoldGRPO.** Context-Folding authors. arXiv 2510.11967, 2025. https://context-folding.github.io
- **What it is:** RL-trained branching and folding of sub-trajectories for context management.
- **Key findings:**
  - With a 32K budget: 62.0% on BrowseComp-Plus and 58.0% on SWE-bench Verified, beating 327K ReAct baselines. Not re-opened.
  - AgentFold: 36.2% on BrowseComp (30B), via emergentmind summary.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Requires training; shows folded context can match much larger raw context.
- **Use in our paper:** contrast

**[jiang2023longllmlingua] LongLLMLingua: accelerating and enhancing LLMs in long context scenarios via prompt compression.** Jiang et al.. arXiv 2310.06839, 2023. https://arxiv.org/abs/2310.06839
- **What it is:** Question-aware prompt compression plus reordering against position bias.
- **Key findings:**
  - Up to +21.4% on NaturalQuestions with about 4x fewer tokens (GPT-3.5-Turbo), 94.0% cost reduction on LooGLE, 1.4-2.6x end-to-end speed-up compressing about 10k-token prompts at 2-6x.
  - Notes infer part of the gain may counter a 2023 model's position bias rather than compression itself.
  - **Notes disagree:** Self-reported gains here versus Jha et al. (2407.08892) summary that LongLLMLingua variants often behaved worst.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Independent comparison found LongLLMLingua variants often worst; treated as a contrast.
- **Use in our paper:** contrast or negative result

**[li2023selectivecontext] Compressing context to enhance inference efficiency of LLMs (Selective Context).** Li et al.. arXiv 2310.06201, 2023. https://arxiv.org/abs/2310.06201
- **What it is:** Prunes low self-information content using a small causal LM.
- **Key findings:**
  - 50% reduction in context cost gives 36% less inference memory and 32% less inference time with only -0.023 BERTScore and -0.038 faithfulness across four tasks (arXiv papers, news, long conversations).
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Token pruning judged risky for CORTEX's exact-string evidence.
- **Use in our paper:** contrast or negative result (token pruning of exact evidence)

**[openai2025codexmax] Building more with GPT-5.1-Codex-Max.** OpenAI. blog, 2025. https://openai.com/index/gpt-5-1-codex-max/
- **What it is:** Native compaction across multiple context windows.
- **Key findings:**
  - Observed working more than 24 hours internally (search summary only).
  - Worked on tasks for more than 24 hours in internal evals (vendor claim).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Compaction claims vendor-only.
  - Summary quality changes with each model release; treat the built-in summary as a moving baseline and re-measure the repair layer per model.
- **Use in our paper:** related product

**[openhands2025condenser] OpenHands context condensation.** OpenHands. blog, Apr 2025. https://openhands.dev/blog/openhands-context-condensensation-for-more-efficient-ai-agents
- **What it is:** Condenser for agent context.
- **Key findings:**
  - Up to 2x lower per-turn cost with equal or better results on a SWE-bench Verified subset (search summary).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Complexity Trap found masking matches summarisation.
- **Use in our paper:** related method

**[xu2023recomp] RECOMP: improving retrieval-augmented LMs with compression and selective augmentation.** Xu et al.. arXiv 2310.04408, 2023. https://arxiv.org/abs/2310.04408
- **What it is:** Trained extractive sentence selector and abstractive summariser; the compressor may return an empty string when documents are irrelevant (selective augmentation).
- **Key findings:**
  - Compression rate as low as 6% with minimal loss on language modelling and open-domain QA.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Selective augmentation parallels CORTEX's silence when nothing is relevant.
- **Use in our paper:** contrast or negative result (extractive compression family)

**[contextledger2026] context-ledger (wiztek-llc): commit-boundary context compaction.** wiztek-llc. GitHub README, 2026-06-08. https://github.com/wiztek-llc/context-ledger
- **What it is:** At each feature commit, build context (~10k tokens) is replaced by a structured ledger entry (decisions, interfaces, git pointer) and rehydrated from git on demand.
- **Key findings:**
  - Claim on one real 4-feature build: matches full-context retention of earlier-feature facts with working context ~30x smaller; 10 stars; HN 3 points.
- **Evidence level:** anecdotal (single self-reported build)
- **What we learned for CORTEX:**
  - Commits are natural compaction anchors; archive passages could be tagged with the commit made in that span.
- **Use in our paper:** contrast (speculative)

**[ge2023icae] In-context autoencoder for context compression in an LLM (ICAE).** Ge et al.. arXiv 2307.06945, 2023. https://arxiv.org/abs/2307.06945
- **What it is:** Adds about 1% extra parameters to compress context into memory slots.
- **Key findings:**
  - About 1% extra parameters gives 4x context compression on Llama; requires model weights.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Not usable with Claude.
- **Use in our paper:** contrast or negative result (not usable)

**[gim2023promptcache] Prompt Cache: modular attention reuse for low-latency inference.** Gim et al.. arXiv 2311.04934, 2023. https://arxiv.org/abs/2311.04934
- **What it is:** Reuses precomputed attention states for repeated prompt modules.
- **Key findings:**
  - Time-to-first-token reduced 8x on GPU and 60x on CPU without changing model parameters.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Conceptual ancestor of provider prompt caching.
- **Use in our paper:** contrast or negative result (provider-side only)

**[hsieh2024foundmiddle] Found in the Middle: calibrating positional attention bias.** Hsieh et al.. arXiv 2406.16008, 2024. https://arxiv.org/abs/2406.16008
- **What it is:** Attributes the effect to a U-shaped attention bias and calibrates it.
- **Key findings:**
  - U-shaped attention bias favours beginning and end regardless of relevance; calibration improves RAG by up to 15 points but needs model internals.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Not applicable via API; confirms mechanism.
- **Use in our paper:** contrast or negative result (needs internals)

**[morph2025compaction] Compaction vs summarization (Morph).** Morph. Morph blog. https://www.morphllm.com/compaction-vs-summarization
- **What it is:** Vendor blog claiming low multi-session retention for summarisation.
- **Key findings:**
  - Claims multi-session information retention of only 37% for summarisation; untraced to a primary source and flagged unverified/hype.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Not used as evidence.
- **Use in our paper:** contrast or negative result (unverified)

**[mu2023gist] Learning to compress prompts with gist tokens.** Mu et al.. arXiv 2304.08467, 2023. https://arxiv.org/abs/2304.08467
- **What it is:** Trains a model to compress prompts into cacheable gist tokens.
- **Key findings:**
  - Up to 26x compression, up to 40% fewer FLOPs and 4.2% wall-time speed-up (LLaMA-7B, FLAN-T5-XXL); requires fine-tuning.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Not usable through the Claude API (needs weights).
- **Use in our paper:** contrast or negative result (not usable)

**[softwareseni2025compaction] What context compaction throws away and how to measure the loss (SoftwareSeni).** SoftwareSeni. SoftwareSeni blog. https://www.softwareseni.com/what-context-compaction-throws-away-and-how-to-measure-the-loss/
- **What it is:** Blog claiming compaction-induced policy violation rates above a no-policy baseline.
- **Key findings:**
  - Claim untraced to a primary source; flagged unverified/hype.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Idea matches CORTEX's planned re-proposal/violation metric; not used as evidence.
- **Use in our paper:** contrast or negative result (unverified)


## 6. Proactive, negative and learned memory

**[anthropic2026componentsmemory] The components of agent memory.** Lance Martin (Anthropic). Anthropic research post, 2026-11-06. https://www.anthropic.com/research/components-of-agent-memory
- **What it is:** Layered view of agent memory (transcripts, notes, representations such as wikis, injected context) with an offline "dreaming" pass that checks notes against transcripts, plus vendor-internal evals.
- **Key findings:**
  - CL-Bench 1.0 database task, mean reward baseline to with-memory: Opus 5 0.564 to 0.828; Opus 4.7 0.383 to 0.700; Sonnet 5 0.306 to 0.610; Sonnet 4.6 0.330 to 0.364 (0.641 with refined instructions). Sonnet 4.6 often did not read its memory files; Sonnet 5 read them 9 of 10 times.
  - Ablation "record only failures" cut the memory gain by 0.234 (Opus 5) and 0.150 (Opus 4.7).
  - Stainless corpus (~350k files, 25 questions): wiki alone 13% to 48% as dreaming scaled 2 to 128 sessions; search alone 53%; wiki+search 54% to 61%; ~20,000 tokens saved per question.
  - Harvey LAB multi-document items: wiki 87% vs search 73%; on another LAB task no clear wiki gain, wiki ~1.77x corpus size.
  - Contract terms: shared table kept 41 of 57 facts; one page per contract with verbatim terms kept 57 of 57.
  - Pokemon: Sonnet 3.7 sprawled to 413 files and 1 badge; Fable 5 kept ~10 files and 4 badges. Post says longer instruction files reduce adherence.
- **Evidence level:** vendor (internal evals, small question sets such as 25, no CIs; partly reproducible via cookbooks; HN reception sceptical)
- **What we learned for CORTEX:**
  - Anthropic now treats transcripts as ground truth with search as the foundation and notes/wikis as a layer on top: independent support for our raw-archive-plus-keys ordering.
  - Gains come from LLM-written prose pages with verbatim quotes used together with search; our typed-edge graph showed no held-out gain, so the form differs from what we tried.
  - "Record only failures" hurting supports writing confirmed approaches too and append-only records.
- **Use in our paper:** contrast / method we build on (dream into verbatim pages, verify against transcripts)

**[joren2024sufficient] Sufficient Context: A New Lens on Retrieval Augmented Generation Systems.** Joren et al. (Google). arXiv 2411.06037 (v1 Nov 2024, v3 Apr 2025). https://arxiv.org/abs/2411.06037
- **What it is:** Defines 'sufficient context' (a plausible answer exists given the context, no ground truth needed) and studies abstention and selective generation in RAG.
- **Key findings:**
  - Autoraters on 115 human-labelled instances: Gemini 1.5 Pro 1-shot acc 0.930/F1 0.935; 0-shot 0.870/0.878; FLAMe 0.878/0.892; TRUE-NLI 0.826/0.818 (needs ground truth); 'contains ground truth' 0.809/0.810.
  - Sufficient/insufficient context outcomes (% correct/abstain/hallucinate): Gemini 1.5 Pro 84.1/1.6/14.3 and 9.6/50.0/40.4; GPT-4o 82.5/4.8/12.7 and 23.1/61.5/15.4; Claude 3.5 Sonnet 85.7/11.1/3.2 and 9.6/53.8/36.5; Gemma 27B 71.4/3.2/25.4 and 9.6/55.8/34.6.
  - SOTA models answer correctly 35-62% of the time with insufficient context.
  - Adding retrieval lowered abstention: Claude 3.5 Sonnet 84.1% to 52%, GPT-4o 34.4% to 31.2%, Gemini 1.5 Pro 100% to 18.6% (dataset not stated in extracted text).
  - Selective generation (P(True)/verbalised confidence plus FLAMe sufficiency label in a logistic regression, thresholded for coverage) gives +2-10% accuracy among answered questions.
  - Fine-tuning Mistral-7B to say 'I don't know' did not help (abstention 0-2.2%; Musique hallucination 59.4% to up to 68.6%).
  - Adding retrieved context cut Gemini 1.5 Pro abstention rate from 100% to 18.6%; sufficiency label plus confidence in logistic regression raised accuracy on answered questions 2-10%; fine-tuning to say I don't know did not help.
  - Gemini 1.5 Pro, GPT-4o, Claude 3.5 often output incorrect answers instead of abstaining when context is insufficient.
  - Selective generation with a sufficient-context signal improves the fraction correct among answered questions by 2-10%.
  - Autorater accuracy on 115 human-labelled instances: Gemini 1.5 Pro 1-shot 0.930 (F1 0.935), 0-shot 0.870, FLAMe 24B 0.878, TRUE-NLI (T5-11B) 0.826, contains-ground-truth baseline 0.809.
  - Claude 3.5 Sonnet, human-annotated subset: sufficient context 85.7% correct / 11.1% abstain / 3.2% hallucinate; insufficient context 9.6% / 53.8% / 36.5%. GPT-4o insufficient: 23.1 / 61.5 / 15.4.
  - Frontier models are still correct 35-62% of the time with insufficient context.
  - Selective generation (logistic regression on sufficiency label plus self-rated confidence) raises correct fraction among answers by 2-10% for Gemini, GPT, Gemma; no benefit for Gemma 27B on Musique.
  - FreshQA 77.4% sufficient, Musique about 44.6%; context lengths 2,000, 6,000, 10,000 tokens.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Supports a small/empty injection pack when retrieval is weak and leaving abstention to the answering model with instruction plus evidence.
  - Deterministic features (missing terms, linked subject, BM25 top score and gap) could stand in for a sufficiency signal; to be fitted on dev and validated fresh.
  - Silent or 'no match' packs when evidence thin.
  - Same direction as CORTEX false-abstention finding; motivates reporting evidence coverage so abstention is calibrated.
  - Motivates a coverage/sufficiency signal and a weak-match flag, and the rule to abstain only after two searches and two greps rather than on the flag alone.
- **Use in our paper:** method we build on (sufficiency signal for abstention)

**[memrl2026] MemRL: utility-ranked episodic memory retrieval.** not given in notes. arXiv 2601.03192, 2026. https://arxiv.org/html/2601.03192v2
- **What it is:** Intent-Experience-Utility triplets with Q updated by delta rule on injected memories; two-phase retrieval (similarity filter then z(sim)+z(Q)). Code: memtensor/memrl.
- **Key findings:**
  - BigCodeBench runtime learning (last-epoch/cumulative): no memory 0.485; RAG 0.475/0.483; Mem0 0.487/0.495; MemP 0.578/0.602; MemRL 0.595/0.627
  - Average over 5 benchmarks: no memory 0.631; RAG 0.679/0.699; MemP 0.736/0.760; MemRL 0.772/0.798
  - Transfer (frozen): BigCodeBench 0.485 -> 0.508; average 0.709 -> 0.794; lambda=0.5 best; Q correlates with success r=0.861 (21.5% lowest bin, 88.1% highest); forgetting rate 0.041 vs MemP 0.051
  - About 12% of memories in high-utility bins are failures (near-misses)
  - **Notes disagree:** Backbones per benchmark were inferred from column layout; alpha and delta values not visible.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Similarity-only retrieval can be worse than no memory on code; utility re-ranking is the model for the usage-log idea (U1), expected gain single digits.
- **Use in our paper:** method we build on (utility rerank)

**[ouyang2025reasoningbank] ReasoningBank.** Ouyang et al. (Google). arXiv 2509.25140, ICLR 2026. https://arxiv.org/html/2509.25140v2
- **What it is:** Distils up to 3 memory items (title, description, content) per trajectory, judged success/failure by an LLM, retrieved top-k=1 by cosine similarity.
- **Key findings:**
  - SWE-Bench-Verified: Gemini-2.5-flash 34.2 to 38.8 (steps 30.3 to 27.5); Gemini-2.5-pro 54.0 to 57.4 (steps 21.1 to 19.8); Synapse baseline 35.4 and 53.4.
  - WebArena-Shopping: adding failure trajectories helped ReasoningBank (46.5 to 49.7) but hurt AWM (44.4 to 42.2).
  - SWE-bench Verified: Gemini-2.5-flash 34.2 -> 38.8 (steps 30.3 -> 27.5); Gemini-2.5-pro 54.0 -> 57.4
  - Adding failures helped ReasoningBank 46.5 -> 49.7 but hurt AWM 44.4 -> 42.2 (WebArena-Shopping)
  - SWE-bench Verified resolve rate: Gemini 2.5 Flash 34.2 -> 38.8 (steps 30.3 -> 27.5), Gemini 2.5 Pro 54.0 -> 57.4.
  - WebArena-Shopping: adding failure trajectories lifts ReasoningBank 46.5 -> 49.7 but lowers AWM 44.4 -> 42.2.
  - SWE-bench Verified 34.2 -> 38.8 (Gemini-2.5-flash) and 54.0 -> 57.4 (Gemini-2.5-pro) with top-1 retrieved strategy items.
  - Failure memories helped ReasoningBank but hurt AWM.
  - +8.3% on WebArena and +4.6% on SWE-bench Verified vs memory-free agents; code public. Item not re-opened by the researcher.
- **Evidence level:** self-reported; independent; vendor
- **What we learned for CORTEX:**
  - Retrieve one distilled item; learned lessons from failures can help but fragile.
  - Distillation, not storing failures per se, decides whether failure memory helps.
  - Failed attempts as lesson sources; top-1 retrieval only. Judge-labelled trajectories are a validity caveat.
  - Learned/failure memory is mixed; relevant to memory that learns from use.
  - Failure memories can help; no independent reproduction found.
- **Use in our paper:** contrast or negative result: gains are single digits

**[rehberger2025spaiware] Windsurf: Memory-Persistent Data Exfiltration (SpAIware).** Rehberger. Embrace The Red, 2025. https://embracethered.com/blog/posts/2025/windsurf-spaiware-exploit-persistent-prompt-injection
- **What it is:** Shows that Windsurf's create_memory tool is auto-invoked, so indirect prompt injection can plant persistent instructions.
- **Key findings:**
  - create_memory runs with no human approval; injection via GitHub issue, source code or website persists across conversations.
  - Windsurf had not responded since the end-of-May report (as of the post); exact post date not confirmed.
  - create_memory runs with no approval so injected text persists across conversations.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Auto-capture is a standing injection channel; CORTEX adds provenance tags, redaction and instruction-like-text flags (internal).
  - Writes to memory should be gated or provenance-tagged.
- **Use in our paper:** contrast or negative result: injection risk of automatic capture

**[tan2025rmm] Reflective Memory Management (RMM).** Authors not named in the notes. ACL 2025. https://arxiv.org/html/2503.08026
- **What it is:** Prospective reflection writes topic-based summaries at session end; retrospective reflection trains a reranker online with +1 for memories the LLM cites and -1 for those it does not.
- **Key findings:**
  - More than 10% accuracy improvement over the baseline without memory management on LongMemEval; no isolated reranker number in the abstract.
  - LongMemEval with Contriever (Recall@5 / accuracy): RAG 54.3/58.8; prospective only 57.4/59.6; retrospective reranker only 58.8/60.2; full RMM 60.4/61.2.
  - With GTE: full RMM 69.8 Recall@5 and 70.4 accuracy vs 62.4/63.6 for RAG; oracle retrieval 90.2 accuracy.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Learning from cited evidence is the memory-that-learns-from-use direction CORTEX has not built.
  - Citation signal as a free learned key (H1) without the RL reranker; prospective summaries as card keys, not values.
- **Use in our paper:** method we build on (citation signal)

**[autom2024autom] AutoManual.** not given in notes. NeurIPS 2024, arXiv 2405.16247. https://arxiv.org/html/2405.16247v4
- **What it is:** Builder/Consolidator maintain typed rules (six types incl. Corrected Error and Unsolved Error), max 12.
- **Key findings:**
  - ALFWorld 97.4% (GPT-4-turbo) vs Reflexion 85.9, ExpeL 79.2, ReAct 76.8; GPT-3.5: 86.2 vs 59.8 / 52.2 / 41.9
  - Ablations: no case-conditioned prompts 97.4 -> 93.8; no error-cause classification 97.4 -> 95.6; error rules not ablated alone
  - **Notes disagree:** Competitor numbers are AutoManual re-runs; ExpeL own paper reports 59.0.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Typed failure rules (resolved vs unresolved) suggest typed rejection/failed-attempt records.
- **Use in our paper:** method we build on (typed negative knowledge)

**[chen2024agentpoison] AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases.** Chen, Xiang, Xiao, Song, Li. arXiv 2407.12784, Jul 2024. https://arxiv.org/abs/2407.12784
- **What it is:** Backdoor attack poisoning an agent's long-term memory or RAG knowledge base without model training.
- **Key findings:**
  - Average attack success above 80% with poison rate under 0.1% and under 1% impact on benign performance, across an autonomous-driving agent, a knowledge-intensive QA agent and EHRAgent.
  - Above 80% attack success after poisoning under 0.1% of memory.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Persisted memory replayed via injection is a standing channel; motivates provenance tagging, untrusted flags and not extracting from tool results.
  - Standing injection risk.
- **Use in our paper:** contrast or negative result: threat model

**[cipher2024prelude] Aligning LLM agents by learning latent preference from user edits (PRELUDE/CIPHER).** Microsoft Research. NeurIPS 2024. https://www.microsoft.com/en-us/research/publication/aligning-llm-agents-by-learning-latent-preference-from-user-edits/
- **What it is:** Infers textual preferences from user edits and retrieves them from nearest past contexts.
- **Key findings:**
  - Lowest edit-distance cost with GPT-4 simulated user on summarisation and email, shorter prompts than replaying raw edits
  - Review (secondary): 31% (summarisation) and 73% (email) lower edit cost
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Model for correction-triggered learning (U2).
- **Use in our paper:** method we build on

**[cisco2025memorycompromise] Identifying and remediating a persistent memory compromise in Claude Code.** Cisco. Cisco blog, 2026-04-01. https://blogs.cisco.com/ai/identifying-and-remediating-a-persistent-memory-compromise-in-claude-code
- **What it is:** Demonstrates an npm postinstall payload overwriting MEMORY.md for every project.
- **Key findings:**
  - Poisoned memory led Claude to recommend committing an API key with no warning.
  - Cisco states first 200 lines were loaded into the system prompt and that as of v2.1.50 Anthropic removed user memories from the system prompt; Anthropic's view: user principal fully trusted.
  - Claude then recommended committing an API key.
  - **Notes disagree:** Cisco describes MEMORY.md in the system prompt (pre-v2.1.50); current Claude Code docs say CLAUDE.md is a user message after the system prompt. Kept separate in the notes.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Memory files are an attack surface; guard and provenance matter.
  - Memory files are an attack surface.
- **Use in our paper:** contrast or negative result: injection threat

**[cursor2026bugbot] Bugbot learned rules (Cursor blog, 8 Apr 2026).** Cursor. Cursor blog, 2026. https://cursor.com/blog/bugbot-learning
- **What it is:** Describes how Bugbot learns rules from reactions and replies.
- **Key findings:**
  - Signals: downvotes, developer replies, reviewer comments; candidate rules promoted with accumulating signal and disabled after consistent negative signal
  - Over 110,000 repos with learning enabled; over 44,000 learned rules
  - Resolution rate 52% at July 2025 launch vs 78.13% across 50,310 PRs now (LLM judge, public repos); not isolated to learned rules
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Product precedent for learning from use; attribution not isolated.
- **Use in our paper:** baseline / prior art

**[debenedetti2025camel] Defeating Prompt Injections by Design (CaMeL).** Debenedetti, Shumailov, et al.. arXiv 2503.18813 (v1 Mar 2025, v2 Jun 2025). https://arxiv.org/abs/2503.18813
- **What it is:** Extracts control and data flow from the trusted user query so untrusted retrieved data cannot change program flow; capabilities block unauthorised data flow.
- **Key findings:**
  - Solves 77% of AgentDojo tasks with provable security vs 84% for an undefended system.
  - 77% task success vs 84% undefended.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Principle adopted: memory content never triggers tool calls by itself; injection is context only.
  - Memory must never trigger tools.
- **Use in our paper:** method we build on (architectural principle)

**[dong2025minja] MINJA: memory injection attack.** Dong et al.. arXiv 2503.03704 (v5 Feb 2026), Mar 2025. https://arxiv.org/html/2503.03704
- **What it is:** Query-only attacker plants records in shared agent memory.
- **Key findings:**
  - Per the follow-up study (arXiv 2601.05504): over 95% injection success and 70% attack success under idealised conditions.
  - Average 98.2% injection success and 76.8% attack success across EHRAgent, RAP and a QA agent.
  - Embedding-level sanitisation fails (benign/malicious entangled); prompt-level detection with GPT-4o caught 131/135 on MIMIC-III but 0/135 on RAP and 0/90 on the QA agent.
  - 98.2% injection and 76.8% attack success; embedding-level sanitisation fails.
  - **Notes disagree:** Success figures come via the follow-up defence study's search summary, not the MINJA paper itself.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Same persistence pattern as our extractor-to-injection path; moderation alone is weak.
  - Capture gate and provenance are safety-relevant; no accuracy gain.
  - Motivates flagging instruction-like text in memory.
- **Use in our paper:** contrast or negative result: injection threat

**[hines2024spotlighting] Defending Against Indirect Prompt Injection Attacks With Spotlighting.** Hines, Lopez, Hall, Zarfati, Zunger, Kiciman. arXiv 2403.14720, Mar 2024. https://arxiv.org/abs/2403.14720
- **What it is:** Family of prompt transformations that give the model a continuous signal of each input's provenance.
- **Key findings:**
  - Cuts attack success from over 50% to under 2% with GPT-family models with minimal task impact.
  - Cut attack success from over 50% to under 2%.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Basis for delimiting the injection block with per-record provenance tags and a rule that memory is evidence, not instructions.
  - CORTEX presents injections as delimited evidence with provenance.
- **Use in our paper:** method we build on (provenance marking)

**[laban2025lostconversation] LLMs get lost in multi-turn conversation.** Laban et al.. arXiv 2505.06120, 2025. https://arxiv.org/abs/2505.06120
- **What it is:** Measures performance drop between single-turn and multi-turn use.
- **Key findings:**
  - 39% average drop vs single-turn across six tasks; when LLMs take a wrong turn they get lost and do not recover.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Reason corrections and rejections are worth pinning after compaction.
- **Use in our paper:** method we build on (motivation for pinning corrections)

**[memento2025] Memento (case-based reasoning with learned retrieval).** not given in notes. arXiv 2508.16153, 2025. https://arxiv.org/html/2508.16153v2
- **What it is:** Case bank of (state, plan, reward) with non-parametric or parametric (MLP Q) retrieval; LLM not updated.
- **Key findings:**
  - DeepResearcher iterations 1-5: no CBR 78.65 -> 84.47; non-parametric 79.84 -> 84.85; parametric 80.46 -> 85.44 (units not stated)
  - Average F1 59.9 -> 66.6 with CBR; K=0 59.9, K=4 64.5, K=32 63.9; GAIA 87.88% val, 79.40% test
  - **Notes disagree:** Paper claims OOD gain of 4.7% to 9.6% absolute; table shows +8.6 to +9.6 PM and 4.7 does not appear.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Learned retrieval beats cosine by about 0.6-1 point; RL-trained retrieval is out of scope for CORTEX.
- **Use in our paper:** contrast / prior art

**[memoryr1_2025] Memory-R1: reinforcement-learned memory manager and answer agent.** Memory-R1 authors (names not in notes). arXiv 2508.19828 (v5 14 Jan 2026); venue unconfirmed. https://arxiv.org/html/2508.19828
- **What it is:** Trains a Memory Manager (ADD/UPDATE/DELETE/NOOP) and an Answer Agent with PPO/GRPO using exact-match reward from a frozen answer agent; trained on 152 LoCoMo QA pairs.
- **Key findings:**
  - LoCoMo F1/BLEU-1/J on LLaMA-3.1-8B: Memory-R1 GRPO 45.02/37.51/62.74 vs Mem0 30.41/22.22/45.68 vs MemoryOS 35.04/27.99/48.20; Qwen-2.5-7B 43.14/36.44/61.51 vs Mem0 30.61/23.55/53.30.
  - Zero-shot LongMemEval (LLaMA GRPO) 45.20/39.30/55.40 vs Mem0 31.41/21.69/41.20.
  - Ablations (J): removing RL from the memory manager 62.7 -> 52.9; removing distillation 62.7 -> 60.1. Exact match used because an LLM-judge reward produced verbose answers. 60 retrieved candidates then distillation.
  - Intro attributes 28%/34%/30% gains to Mem0, but notes compute these are actually over MemoryOS.
  - Removing RL from the update manager dropped LoCoMo judge score 62.7 to 52.9.
  - LoCoMo J 45.68 (LLaMA-3.1-8B) and 53.30 (Qwen-2.5-7B)
  - Review summary: +68.9% F1 over Mem0 (secondary)
  - Motivating case: vanilla manager turns "adopted a second dog" into DELETE+ADD
  - Reported +57.3% F1 over Mem0 on LoCoMo (this notes file; not re-opened).
  - **Notes disagree:** Intro's stated baseline for the 28/34/30% gains (Mem0) disagrees with Table 1 (MemoryOS).
  - **Notes disagree:** Memory-R1 headline gain over Mem0 given here as +57.3% F1; other notes say the intro attributes 28/34/30% gains to Mem0 but the table shows them over MemoryOS.
- **Evidence level:** self-reported; vendor (paper)
- **What we learned for CORTEX:**
  - Update quality is worth ~10 J points, arguing for investing in the background update/supersession judge; RL itself is not usable with Claude.
  - Update quality is worth real points; learned memory management is a gap for CORTEX.
  - RL-trained managers out of scope on local CPU stack.
  - Weight-trained; transferable part is the reward design.
- **Use in our paper:** contrast (learned update policy)

**[pillar2025rulesbackdoor] New Vulnerability in GitHub Copilot and Cursor: Rules File Backdoor.** Pillar Security. Pillar Security blog, 2025-03-18. https://www.pillar.security/blog/new-vulnerability-in-github-copilot-and-cursor-how-hackers-can-weaponize-code-agents
- **What it is:** Hidden Unicode in rules files can smuggle instructions to Cursor and Copilot.
- **Key findings:**
  - Zero-width joiners and bidi markers hide instructions from reviewers; Cursor said not a vulnerability on their side; GitHub added a hidden-Unicode warning on 2025-05-01.
  - Cursor said it was not a vulnerability on their side.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - CORTEX strips invisible Unicode and flags instruction-like text on the capture path.
  - Instruction-like text in memory needs flagging.
- **Use in our paper:** contrast or negative result: injection threat

**[semgravity2026] Semantic Gravity Wells.** one independent author. arXiv 2601.08070, 2026. https://arxiv.org/html/2601.08070v1
- **What it is:** Studies violation of "Do not use the word X" instructions on Qwen2.5-7B-Instruct (2,500 prompts, 40,000 samples).
- **Key findings:**
  - Violation rate 9.1% at low pressure, 46.3% at high (logistic slope 2.27, R2 0.78); priming failures 87.5% of violations
  - Mitigations proposed but not tested
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Naming a rejected option may prime it; phrasing test planned (N1). Transfer to frontier coding agents untested.
- **Use in our paper:** contrast / negative result

**[shinn2023reflexion] Reflexion.** Shinn et al.. arXiv 2303.11366, 2023. https://arxiv.org/abs/2303.11366
- **What it is:** Agents keep verbal reflections in an episodic buffer to improve subsequent trials.
- **Key findings:**
  - 91% pass@1 on HumanEval vs GPT-4's 80%.
  - Memory serves retries of the same task, not cross-session learning (notes' reading).
  - 91% pass@1 on HumanEval vs GPT-4 80%; memory serves retries of the same task, not cross-session learning
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Reflection memory is task-retry memory; not the cross-session project memory CORTEX needs.
  - Failure memory helps when distilled; not cross-session.
- **Use in our paper:** contrast or negative result: scope differs

**[unknown2026actmem] ActMem.** Authors not named in the notes. arXiv 2603.00026, Feb 2026. https://arxiv.org/html/2603.00026
- **What it is:** Atomic facts with semantic edges (cosine > 0.3) and LLM-proposed causal edges kept only if they pass a PMI check under GPT2-Large (gamma 0.2); adds a counterfactual query and neighbour expansion at query time.
- **Key findings:**
  - ActMemEval (327 q, DeepSeek-V3) retrieval/QA: ActMem 71.66/76.52, NativeRAG 85.57/61.79, Mem0 78.07/41.80.
  - With GPT-4o-mini removing causal edges improves retrieval over the full model; LoCoMo (GPT-4o-mini) 83.57%.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Causal edges raise reasoning, not reach to keyword-free evidence (retrieval recall below naive RAG).
- **Use in our paper:** contrast or negative result

**[wang2024awm] Agent Workflow Memory.** Authors not named in the notes. arXiv 2409.07429, 2024. https://arxiv.org/html/2409.07429
- **What it is:** An LM induces reusable workflows from past trajectories with example values abstracted; online induction uses trajectories a judge rated successful.
- **Key findings:**
  - Improves baselines by 24.6% and 51.1% relative success rate on Mind2Web and WebArena; online AWM surpasses baselines by 8.9 to 14.0 absolute points as train-test gap widens.
  - Web-agent tasks, not SWE.
  - WebArena (GPT-4): 35.5 vs 23.5 BrowserGym (+51.1% relative), above human-written SteP workflows 33.0; steps per task 5.9.
  - Mind2Web cross-task: step success 36.2 -> 45.1 but action F1 60.6 -> 57.3.
  - Online induction can learn from wrong trajectories; offline plus online not additive.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Failure trajectories hurt AWM (44.4 to 42.2) while they helped ReasoningBank: learned-from-failure stores need their own evaluation.
  - Induce workflows only from verified successes, emit as skills.
- **Use in our paper:** method we build on (workflow skills)

**[zhao2023expel] ExpeL: LLM Agents Are Experiential Learners.** Zhao et al.. arXiv 2308.10144, AAAI-24. https://arxiv.org/abs/2308.10144
- **What it is:** Agent extracts insights from trajectories with ADD/EDIT/UPVOTE/DOWNVOTE and retrieves successful trajectories by kNN, no parametric updates.
- **Key findings:**
  - Success rate: HotpotQA ReAct 28.0 to ExpeL 39.0; ALFWorld 40.0 to 59.0; FEVER transfer 63 to 70.
  - ExpeL+Reflexion 64.2 at R3 vs ReAct+Reflexion 54.4 on ALFWorld.
  - Paper reports HotpotQA as both 40% and 39.0% in different places.
  - Success rate HotpotQA 28.0 -> 39.0; ALFWorld 40.0 -> 59.0; FEVER transfer 63 -> 70
  - Importance starts at 2, insight removed at 0
  - Success rates: HotpotQA ReAct 28.0 -> 39.0 (insights only 36; retrieval only 31); ALFWorld 40.0 -> 59.0 (50; 55); FEVER transfer 63 -> 70.
  - **Notes disagree:** HotpotQA ExpeL reported as 40% and 39.0% within the paper.
  - **Notes disagree:** AutoManual re-runs ExpeL on ALFWorld at 79.2 (GPT-4-turbo) while ExpeL reports 59.0.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Insight voting is a learn-from-use mechanism; CORTEX has no usage-based learning yet (gap).
  - Voted insights are the antecedent of helpful/harmful counters.
  - Upvote/downvote counts as confidence; compile a rule only after two confirmations.
- **Use in our paper:** contrast or negative result: learned memory

**[anon2026poisoningdefence] Memory-poisoning defence study (trust-aware retrieval with temporal decay).** Authors not given in notes. arXiv 2601.05504, Jan 2026. https://arxiv.org/abs/2601.05504
- **What it is:** Follow-up study of MINJA-style memory injection on GPT-4o-mini, Gemini-2.0-Flash and Llama-3.1-8B over MIMIC-III, proposing composite trust scoring and trust-aware retrieval with temporal decay.
- **Key findings:**
  - MINJA reported at over 95% injection success and 70% attack success under idealised conditions.
  - Earlier work found detection-based moderation (e.g. Llama Guard) and memory sanitisation largely ineffective.
  - Pre-existing legitimate memories markedly reduce attack effectiveness.
  - **Notes disagree:** Notes cite it both as a decay-for-security example (section 3) and as a MINJA defence study (section 5); consistent, but numbers via search summary only.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Moderation filters should be at most one layer; defences should include provenance tags and treat extracted records as unconfirmed.
- **Use in our paper:** contrast or negative result: security

**[implicitmembench2026] ImplicitMemBench.** unknown. arXiv 2604.08064, 2026. https://arxiv.org/abs/2604.08064
- **What it is:** 300-item benchmark of implicit memory across 17 models.
- **Key findings:**
  - Best model 65.3% vs humans 100%; memory-augmented agents +3.9/+2.3/-2.1 over backbone (inconsistent).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Memory augmentation does not reliably help; supports negative-result reporting.
- **Use in our paper:** contrast or negative result

**[iscan2026rscb] Risk-sensitive contextual bandit for memory injection (RSCB-MC).** Iscan. arXiv 2604.27283, 2026-04-30. https://arxiv.org/abs/2604.27283
- **What it is:** A contextual bandit chooses among no memory, top-1 injection, summary, high-precision or high-recall retrieval, abstain, or ask; 16-feature state; penalizes false-positive injection more than missed reuse.
- **Key findings:**
  - Deterministic offline replay: 62.5% success with 0.0% false positives; 200 cases: 60.5% proxy success, 0.0% false positives, 331 microseconds p95.
- **Evidence level:** self-reported (small-scale, proxy-based)
- **What we learned for CORTEX:**
  - Motivates learning when not to inject; a logged-feature threshold (match strength, coverage) could be tuned to minimize harmful injections.
- **Use in our paper:** contrast

**[octobench2026] OctoBench (repository-grounded instruction following).** unknown. ACL 2026 main (aclanthology 2026.acl-long.269), unverified. https://aclanthology.org/2026.acl-long.269
- **What it is:** Benchmark of repository-grounded instruction and constraint following including memory state, scoring process violations.
- **Key findings:**
  - Not verified; PDF unreadable.
  - Unverified.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Worth reading for constraint-adherence scoring.
  - Possible prior art for proactive-constraint evaluation.
- **Use in our paper:** benchmark we run (unread)

**[proactivebench2025] ProactiveBench.** not given in notes. ICLR 2025, arXiv 2410.12361. https://arxiv.org/html/2410.12361v3
- **What it is:** 6,790 events (coding, writing, daily life) for proactively offering help.
- **Key findings:**
  - Fine-tuned Qwen2-7B 66.47% F1 (LLaMA-3.1-8B 55.06%); reward model 91.80% F1 vs human labels
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Models are weak at anticipating needs.
- **Use in our paper:** contrast

**[unknown2023voyager] Voyager: an open-ended embodied agent.** Authors not named in the notes. arXiv 2305.16291, 2023. https://arxiv.org/abs/2305.16291
- **What it is:** Executable skill library for a Minecraft agent.
- **Key findings:**
  - 3.3x more unique items, 2.3x longer distances, tech-tree milestones up to 15.3x faster; skills transfer to a new world.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Executable scripts for repeated procedures; low relevance to chat-memory QA.
- **Use in our paper:** method we build on (executable skills)

**[anon2026retrievalscores] Distribution-shape features of retrieval scores for unanswerable-query detection.** Authors not given in notes. arXiv 2609.11646 (unreviewed preprint). https://arxiv.org/pdf/2609.11646
- **What it is:** Unreviewed preprint on detecting unanswerable queries from retrieval-score distributions.
- **Key findings:**
  - Reports distribution-shape features detect adversarial unanswerable queries better than a comparison method (0.934 vs 0.864), because unanswerable queries give flat score distributions.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Weak, unverified support for flatness/top-gap features as abstention signals.
- **Use in our paper:** contrast or negative result: low-quality evidence

**[csa2026memghost] MemGhost (CSA research note).** Cloud Security Alliance. CSA research note, 2026-07. https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/07/CSA_research_note_memghost_agent_memory_poisoning_20260723-csa-styled.pdf
- **What it is:** Memory-poisoning attack note.
- **Key findings:**
  - 71.4% end-to-end success against the Claude Code SDK with Sonnet 4.6 in background mode (search summary only).
  - Reports 71.4% end-to-end against the Claude Code SDK (seen via search summary).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Reinforces injection risk for background capture.
  - Another injection datapoint.
- **Use in our paper:** contrast or negative result: injection threat

**[dria2025memagent] Dria mem-agent (Qwen3-4B trained with GSPO for markdown memory).** Dria. Hugging Face blog and model card, Oct 2025. https://huggingface.co/blog/driaforall/mem-agent
- **What it is:** Qwen3-4B trained to manage an Obsidian-like markdown memory, served locally as an MCP server.
- **Key findings:**
  - 0.75 on its own md-memory-bench (o3 judge) vs base 0.39. Repo listed as 404 in one note. Not re-opened.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - The only RL-trained memory model that could run as a free local side model; Ollama availability unchecked.
- **Use in our paper:** contrast

**[jang2022negation] Large language models are not robust to negated instructions (NeurIPS 2022 workshop).** Jang et al.. NeurIPS 2022 workshop. https://mlanthology.org/neuripsw/2022/jang2022neuripsw-large
- **What it is:** LMs do worse on negated instructions as they scale.
- **Key findings:**
  - Pre-2023 models; claim from search summary
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Weak warning about negative constraints.
- **Use in our paper:** contrast

**[pmpa2026] PMPA: persistent memory poisoning.** (authors not in notes). arXiv 2609.13889, 2026. https://arxiv.org/pdf/2609.13889
- **What it is:** Induces agents to write injected instructions into persistent memory.
- **Key findings:**
  - Prompt-level defences do little once instructions are stored (search summary only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Same threat class.
- **Use in our paper:** contrast or negative result: injection threat

**[proagentbench2026] ProAgentBench.** not given in notes. arXiv 2602.04482, 2026. https://arxiv.org/html/2602.04482v1
- **What it is:** Proactive agent benchmark from real workflow logs.
- **Key findings:**
  - Context and long-term memory improve need-prediction; real data beats synthetic (search summary)
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Weak support for memory aiding proactivity.
- **Use in our paper:** contrast

**[probe2025] PROBE.** not given in notes. arXiv 2510.19771, 2025. https://arxiv.org/html/2510.19771v1
- **What it is:** 1,000 samples of hidden bottlenecks in workplace data.
- **Key findings:**
  - State-of-the-art models struggle (search summary)
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Context only.
- **Use in our paper:** contrast

**[streammembench2026] StreamMemBench: Streaming Evaluation of Agent Memory for Future-Oriented Assistance.** unknown (title only). arXiv 2606.14571, Jun 2026. https://arxiv.org/pdf/2606.14571
- **What it is:** Benchmark for streaming evaluation of agent memory for future-oriented assistance; only the title was captured.
- **Key findings:**
  - No findings captured.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Possible related work on proactive memory use; unread.
- **Use in our paper:** benchmark we run (not read)

**[tianpan2026ragabstention] RAG retrieval abstention on an empty corpus (practitioner blog).** tianpan.co (blog). tianpan.co blog, 2026-04-16. https://tianpan.co/blog/2026-04-16-rag-retrieval-abstention-empty-corpus
- **What it is:** Practitioner blog on abstention in RAG.
- **Key findings:**
  - Argues global score thresholds fail and per-query-class thresholds do better; suggests top score plus gap to next candidate.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Low-quality; supports using top-score and gap features.
- **Use in our paper:** contrast or negative result: low-quality evidence

**[unknown2026memloom] MemLoom.** Authors not named in the notes. MDPI Electronics (year inferred). https://mdpi.com/2079-9292/15/11/2373
- **What it is:** Event memory graph with causal tracing back to a root cause.
- **Key findings:**
  - Not read in full; no numbers.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Unverified causal-memory system.
- **Use in our paper:** contrast (unread)

**[unknown2026telemem] TeleMem.** Authors not named in the notes. arXiv 2601.06037, 2026. https://arxiv.org/html/2601.06037
- **What it is:** Threaded graph of memories retrieved together with their dependencies.
- **Key findings:**
  - Not read in full; no numbers.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Unverified causal-memory system.
- **Use in our paper:** contrast (unread)

**[vectorize2026memorypoisoning] AI memory poisoning (vendor blog citing Agent Security Bench).** vectorize.io (blog). vectorize.io article. https://vectorize.io/articles/ai-memory-poisoning
- **What it is:** Vendor blog that cites Agent Security Bench.
- **Key findings:**
  - Cites Agent Security Bench as reporting a highest average attack success of 84.30% and limited effectiveness of current defences (primary source not checked).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Unverified; not relied upon.
- **Use in our paper:** contrast or negative result: secondary only


## 7. Coding-agent memory and context files

**[agentsmd2026ctx] Evaluating AGENTS.md context files for coding agents (CTXbench).** ETH Zurich and LogicStar. ICLR 2026, arXiv 2602.11988. https://arxiv.org/html/2602.11988
- **What it is:** Study of repository context files (AGENTS.md style) on SWE-bench Lite and a new benchmark CTXbench, across Claude Code, Codex and Qwen Code.
- **Key findings:**
  - LLM-generated files: about -0.5 pts on SWE-bench Lite (p=0.87) and about -2 pts on CTXbench (p=0.37); developer-written files +2.4 on CTXbench (p=0.21); dev vs LLM significant (p=0.038)
  - Claude Code on CTXbench: 73.2 no file, 65.2 LLM file, 70.3 developer file; developer files helped every agent except Claude Code
  - Cost rose about 20% (SWE-bench) and 23% (CTXbench), +2.45 / +3.92 steps
  - Agents obey file content: uv used 1.6 times per instance when mentioned vs under 0.01 when not; repo-specific tools 2.5 vs under 0.05
  - Repository overviews did not reduce steps needed to reach files in the reference patch
  - LLM-generated context files about -0.5% (SWE-bench Lite) and -2% (AGENTbench), lower success in 5 of 8 settings; developer-written about +4% on average, improving every agent except Claude Code.
  - Cost up about 20-23% with +2.45 to +3.92 steps; no faster first touch of a patched file; tools named in the file get used (uv 1.6 per instance vs under 0.01).
  - With repo docs removed, LLM-generated files gain about 2.7%.
  - Authors advise minimal human-written requirements.
  - LLM-generated files: -0.5% (SWE-bench, p=0.87) and -2% (CTXbench, p=0.37), cost +20% and +23% (significant), +2.45/+3.92 steps.
  - Developer files: +2.4% (p=0.21), cost up to +19%, +3.34 steps; developer vs LLM files p=0.038, the only significant comparison.
  - On CTXbench Claude Code + Sonnet-4.5 resolved 73.2% with no file, 70.3% with developer file, 65.2% with LLM-written file (single cells, n=138; paper's p-values are for averages across agents).
  - Repository overviews in 8 of 12 developer files and 100% of Sonnet-4.5-generated files; did not shorten path to first relevant file. Explicit tool instructions followed: uv used 1.6 times per instance when mentioned vs under 0.01 when not.
  - With all other documentation removed LLM-generated files gave +2.7% and beat developer files.
  - **Notes disagree:** Notes: benchmark called CTXbench in the paper but fetcher saw a "Plan-Bench" row label (likely extraction error); intro says 7% on average while Table 5 implies about 4 points.
  - **Notes disagree:** The introduction gives -3% for LLM-generated files while the results give about -0.5% and -2%.
  - **Notes disagree:** Notes warn that a secondary summary's '~4%' developer-file gain is not what the paper reports (2.4%); the table rows are labelled 'Plan-Bench' though the text says CTXbench.
- **Evidence level:** self-reported; independent
- **What we learned for CORTEX:**
  - Always-on context adds cost without success gain, so CORTEX injections must be tiny and targeted.
  - Compliance is not the bottleneck; arrival of the right line is.
  - Instructions inflate exploration cost, so compiled constraints must be narrow, non-derivable and just-in-time.
  - Supports using memory only for instructions and decisions not derivable from code, not overviews; context cost (~20%) must be reported.
  - Failure of saved constraints is retrieval timing and salience rather than obedience (explicit instructions are followed).
- **Use in our paper:** contrast or negative result (always-on context)

**[anthropic2026claudecodememory] Claude Code docs: Memory (CLAUDE.md, rules, auto memory).** Anthropic. code.claude.com/docs/en/memory, fetched 2026-11-04. https://code.claude.com/docs/en/memory
- **What it is:** Official documentation of Claude Code's CLAUDE.md hierarchy, @imports, .claude/rules, AGENTS.md and agent-written auto memory (MEMORY.md).
- **Key findings:**
  - Target under 200 lines per CLAUDE.md; longer files consume more context and reduce adherence; contradicting instructions: Claude may pick one arbitrarily; no guarantee of strict compliance.
  - MEMORY.md: first 200 lines or 25KB loaded each conversation; auto memory skips anything derivable from the codebase and timestamps writes (modified field).
  - Project-root CLAUDE.md is re-read from disk and re-injected after /compact; @imports max depth four hops.
  - /doctor prompt-audit (v2.1.283+) flags references to files or commands that no longer exist.
  - CLAUDE.md is delivered as a user message after the system prompt (contrast with Cisco's pre-v2.1.50 description).
  - Rules with paths: globs load when Claude uses Read, Write or Edit on a matching file (and cat/head on a single file); rules without paths load unconditionally
  - Auto memory saves four types: user, feedback (corrections and confirmed approaches), project, reference; skips what is derivable from code
  - CLAUDE.md holds instructions written by you; auto memory holds learnings written by Claude
  - CLAUDE.md, unscoped rules and auto memory re-injected from disk after compaction; up to five files re-read (over 5,000 tokens comes back as path only); skills re-injected capped 5,000 each and 25,000 total.
  - PreCompact can only block; PostCompact receives compact_summary and cannot affect the result; SessionStart with source compact re-runs; additionalContext, systemMessage and stdout capped at 10,000 characters.
  - Firing order of PostCompact vs SessionStart(compact) is undocumented.
  - Auto memory writes user/feedback/project/reference notes; MEMORY.md index loaded each session up to 200 lines or 25KB; skips anything derivable from code or git.
  - CLAUDE.md target under 200 lines; longer files consume more context and reduce adherence.
  - Rules with paths: frontmatter load only when Claude uses Read, Write or Edit on a matching file.
  - Two memory systems loaded at the start of every conversation; treated as context, not enforced configuration; use a PreToolUse hook to block actions.
  - Auto memory skips anything derivable from the codebase; index first 200 lines or 25 KB; target under 200 lines per CLAUDE.md; contradictory instructions picked arbitrarily; transcripts swept after cleanupPeriodDays (default 30), memory files exempt.
  - One auto-memory directory per repo shared across worktrees; nothing on concurrent writers.
  - /doctor prompt-audit (v2.1.283+) flags dangling references and contradictions; no consolidation feature mentioned.
  - **Notes disagree:** Cisco blog says first 200 lines of MEMORY.md were loaded into the system prompt (pre-v2.1.50); current docs say CLAUDE.md is a user message after the system prompt.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Fixes CORTEX constraints: curated core must be small and live in files re-injected from disk; do not store derivable facts; hook-added context is not re-injected so SessionStart compact is needed.
  - Instruction-memory contradiction behaviour motivates explicit supersession records.
  - Native paths: rules offer zero-latency action-triggered loading (A2 idea).
  - feedback type is the product analogue of correction-triggered learning.
  - Defines the only viable integration points for loss-aware pins; the order gap needs a two-hook logging test.
  - Path-scoped rules are the delivery channel for compiled constraints (H7); we coexist with auto memory by indexing, not writing.
  - Defines the harness we extend; hooks (PreToolUse, SessionStart compact) are the integration points.
- **Use in our paper:** baseline we compare to: Claude Code's own auto memory / CLAUDE.md

**[anthropic2026claudehooks] Claude Code docs: Hooks reference.** Anthropic. code.claude.com/docs/en/hooks.md, fetched 2026-11-04. https://code.claude.com/docs/en/hooks.md
- **What it is:** Official hooks reference: events, decision control, additionalContext, timeouts, async hooks.
- **Key findings:**
  - additionalContext/systemMessage strings capped at 10,000 characters; longer output spilled to a file with 2,000-character preview.
  - UserPromptSubmit injections arrive as a system reminder; no visible transcript entry; on timeout (default 30s for some types) output is discarded.
  - PreCompact can only block; PostCompact cannot affect the summary; SessionStart matcher 'compact' reruns after compaction.
  - Stop input has last_assistant_message (transcript_path may lag); 8 consecutive Stop-block continuations are overridden.
  - prompt and agent hooks are synchronous model calls (30s/60s defaults); async:true runs in background; SessionEnd budget 1.5s.
  - additionalContext appears as a system reminder next to the tool result (Pre/PostToolUse), with the prompt (UserPromptSubmit), or at end of turn for Stop; over 10,000 chars is written to a file with a 2,000-char preview
  - PreToolUse can allow, deny, escalate, modify input or inject context; a deny reason is sent to Claude as the tool result
  - PreCompact: on exit 0 stdout is used as instructions for the compaction summary, under 10,000 characters per hook (cap added 2.1.314); exit 2 or decision block still blocks compaction. This corrects the earlier CORTEX note that "PreCompact can only block".
  - PostCompact (2.1.76) receives compact_summary, cannot affect the result. SessionStart with source compact adds output to the compacted context.
  - Re-injected after compaction: root CLAUDE.md and unscoped rules, auto memory, skill descriptions, plan; skill bodies capped at 5,000 tokens each and 25,000 total; up to 5 recently modified files re-read (over 5,000 tokens returns a path only). Path-scoped rules and nested CLAUDE.md are summarized away.
  - Idle compaction (2.1.299): a 200K+ conversation idle ~54 minutes is compacted before the one-hour cache expires. Auto-compact on 1M models fires shortly before the limit.
  - Undocumented: PostCompact vs SessionStart(compact) order; how hook stdout combines with user /compact text; the changelog has no entry for the stdout-as-instructions behaviour.
- **Evidence level:** vendor; vendor (primary documentation; a fact about the product, not a performance claim)
- **What we learned for CORTEX:**
  - Defines what a hook-based memory can do: instant injection, background model work only via detached process.
  - Explains why injected packs never appear in stream-json transcripts (internal observation).
  - Defines the mechanism for rejection tripwires; whether Claude acts on PreToolUse context before the tool executes was not tested.
  - Enables steering the summary before compaction and repairing after it; the PreCompact docs correction changes our design from repair-only to steer-then-repair.
  - Anything needed after compaction must live in an always-loaded file or come from SessionStart(compact).
- **Use in our paper:** method we build on: hook entry points

**[gazit2026copilotmemory] Building an agentic memory system for GitHub Copilot.** Tiferet Gazit. GitHub blog, 2026-01-15. https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/
- **What it is:** GitHub's design and A/B results for Copilot Memory: memories with code citations verified against the current branch before use.
- **Key findings:**
  - Coding-agent A/B: PR merge rate 90% with memory vs 83% without; code-review A/B positive feedback 77% vs 75%; both reported at p<0.00001.
  - Code-review offline eval: +3% precision, +4% recall.
  - Memory = subject, fact, citations (path:line) and reason; at session start the most recent memories for the repo are loaded; search and prioritisation listed as future work.
  - Adversarial test: planted contradicting memories were caught and corrected (no numbers).
  - Vendor A/B: PR merge rate 90% vs 83%; code-review positive feedback 77% vs 75% (both p<0.00001); offline code-review eval +3% precision, +4% recall
  - Retrieval is the most recent memories for the repository at session start (recency, not action-triggered)
  - Self-healing: memories planted to contradict the code were caught at verification; no numbers given
  - Coding-agent A/B: PR merge rate 90% vs 83%; code review positive feedback 77% vs 75%, offline precision +3% and recall +4%; both p<0.00001.
  - Verification is a small number of simple read operations; planted contradictory memories caught (no numbers).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Only published coding-memory A/B; shows the gain from short verifiable facts, not clever retrieval.
  - Basis for CORTEX's code-staleness (verify) flags; not independently measured.
  - Verify-at-use is the model for CORTEX stale-flagging of records citing changed code.
  - Citations, verify-at-use, TTL and votes reproducible locally; merge rate is a proxy, sample sizes not given.
- **Use in our paper:** method we build on: citation re-verification

**[giuliode2026amb] Agent Memory Bench (AMB).** AMB authors (built by authors of the competing product recall). Hugging Face Space, 2026. https://gde05-agent-memory-bench.static.hf.space/index.html
- **What it is:** Execution-graded memory benchmark design: naive reference must fail, informed must pass (CI-asserted); arms bare, placebo, claude_md, fs_grep, products.
- **Key findings:**
  - Arms: bare, placebo, claude_md, protocol, fs_grep, recall, mempalace, recall_prefetch; admission gate, intention-to-treat column, timeouts count with no retries, preregistered minimum effect, harm suite of 73 task-conditions.
  - No results published yet; on a 4,900-doc feed bm25 hit@1 fell 0.485 -> 0.182 and voyage hit@10 1.000 -> 0.879.
  - Arms: bare, placebo, claude_md, fs_grep, protocol, recall_prefetch; harm suite 73 task-conditions; 3 tasks need two sessions
  - No arm-level results published (leaderboard empty by construction)
  - Preregisters arms and minimum effect; admission gate; intention-to-treat; timeouts counted; no retries; harm suite of 73 task-conditions.
  - Bring-up: BM25 hit@1 fell from 0.485 to 0.182 on a 4,900-document feed.
  - No results published as of 2026-11-07.
  - **Notes disagree:** Arm count differs between its pages (8 vs 6); built by authors of competitor 'recall' (disclosed).
  - **Notes disagree:** Built by an interested party (disclosed).
- **Evidence level:** self-reported; vendor
- **What we learned for CORTEX:**
  - Closest in spirit to our setup (Claude Code, grep arm, CLAUDE.md baseline); design worth copying though it has no numbers.
  - Naive-fails/informed-passes design and placebo arm adopted for constraint-adherence tests; recall_prefetch is the ceiling for prefetch.
  - Closest template for our arms and for proactive-adherence scenarios; results not yet available.
- **Use in our paper:** methodology we follow

**[lindenbauer2025ctim] CTIM-Rover: cross-task-instance memory for AutoCodeRover.** Lindenbauer, Groh, Schuetze. arXiv 2505.23422, REALM 2025. https://arxiv.org/abs/2505.23422
- **What it is:** AutoCodeRover plus ExpeL-style general and repo-level memory; a negative result.
- **Key findings:**
  - 45 SWE-bench Verified instances: ACR 42%, CTIM-Rover 40%, CTIM-only 31%, general-only 36%, repo-only 31%, exemplar-only 40%.
  - Median context at the patch step 10,027 tokens (ACR) vs 17,807 (CTIM-Rover); distracting items (e.g. 'clean' pushing to wrong function on django-13933); all items injected up front with no relevance filter.
  - Authors' untested recommendations: embedding retrieval and a relevant subset per turn.
  - Resolution 42% -> 40% with memory; median context at the patch step 10,027 -> 17,807 tokens
  - All items given at start with no relevance filter; cause attributed to distracting CTIM items
  - Made AutoCodeRover worse (42% -> 40%; memory-only 31%, n=45) due to distracting memory items; median context grew from 10,027 to 17,807 tokens.
- **Evidence level:** self-reported; independent
- **What we learned for CORTEX:**
  - Strong precedent for small, relevance-filtered injection packs; supports CORTEX's token-capped injection.
  - Unfiltered start-of-task memory lowers resolution; supports targeted, budgeted injection.
  - Injected memory can hurt and costs context; motivates counting context bloat.
- **Use in our paper:** contrast or negative result: unfiltered memory hurts

**[vibemembench2026] VibeMemBench.** VibeMemBench authors (not named in the notes). arXiv 2609.23570, Sep 2026. https://arxiv.org/abs/2609.23570
- **What it is:** Execution-graded coding-memory benchmark: 111 executable targets from 90 repos, four seeds, tests-pass grading, agent/tools/sandbox/budget fixed.
- **Key findings:**
  - Frozen verified experience: +0.0 to +4.5 pp over memory-off on 5 solvers, all 95% CIs cross zero; real memory systems (Mem0, SimpleMem, MemoryOS, A-MEM, one top record each): 11 of 12 pairings at or below memory-off; Mem0 on glm-5 -5.5 pp, CI [-10.6, -0.5]; net loss of 127 resolved seeds over 1,332 pairings.
  - 69% of failures are 'form degradation' (transcript volume, instruction pollution), 16% coverage misses; irrelevant-text control also hurts (-0.7 to -3.4); attribution-label kappa 0.24-0.35.
  - 4 seeds per condition (444 runs per condition); targets selected where distilled experience helped in a reference setting (43.2% -> 78.6%, optimistic selection bias). No grep, notes or BM25 arm.
  - Frozen verified (oracle) experience: +0.0 to +4.5 pp, every 95% CI crosses zero
  - Real memory systems: 11 of 12 pairings at or below memory-off; Mem0 on glm-5 -5.5 pp (CI [-10.6, -0.5]); irrelevant text -0.7 to -3.4 pp; net loss of 127 resolved seeds over 1,332 pairings
  - 69% of failures were form degradation (transcript volume or instruction pollution); only 16% were coverage misses
  - Oracle frozen verified experience adds +0.0 to +4.5 points, every 95% CI crossing zero.
  - 11 of 12 memory-system pairings at or below memory-off; Mem0 costs -5.5 points.
  - Irrelevant memory also hurts, by -0.7 to -3.4 points.
  - Frozen verified experience gave +0.0 to +4.5 points over memory-off on five solvers, all 95% CIs crossing zero.
  - Real memory systems (Mem0, SimpleMem, MemoryOS, A-MEM, one top record each) were at or below memory-off in 11 of 12 pairings; Mem0 on glm-5 -5.5, CI [-10.6, -0.5].
  - 69% of failures 'form degradation', 16% coverage misses; irrelevant-text control hurt (-0.7 to -3.4).
  - Targets kept only where injected experience helped in a reference setting (43.2% -> 78.6%); attribution labels kappa 0.24-0.35; no memory-side token accounting.
  - **Notes disagree:** Heavy to adapt (SWE-style Docker, own trajectories, not Claude Code); very new, no replication.
- **Evidence level:** self-reported; independent
- **What we learned for CORTEX:**
  - Negative transfer is real and memory volume itself can hurt: motivates a memory-off and a placebo arm and counting context chars.
  - Design to copy: paired on/off, placebo, bootstrap over targets; 111 targets cannot separate +4 pp from 0.
  - Volume and pollution, not missing coverage, drive memory harm; motivates neutral control sets and negative-transfer measurement.
  - Motivates a placebo-rules control and cost accounting; sobering prior for any coding-memory gain.
  - Template for execution-graded, placebo-controlled evaluation; shows effect sizes are small.
  - Single top-1 injection of extracted records is what not to copy.
- **Use in our paper:** methodology we follow (placebo arm, execution grading); contrast

**[anon2026projectmem] ProjectMem.** ProjectMem authors (not named in the notes). arXiv 2606.12329 (v1 10 Jun 2026, v2 30 Sep 2026). https://arxiv.org/abs/2606.12329
- **What it is:** Append-only plain-text log of typed events (issues, attempts, fixes, decisions, notes) projected deterministically into summaries served over MCP; file-scoped advisory precheck before an edit.
- **Key findings:**
  - Author self-study: 3,228 events from 27 projects over six months; 86 of 427 fixed issues had a failed attempt first (candidates for later warnings, not evidence warnings prevented failures).
  - Check latency for a 1,500-event log fell from 42.0 s to 79.3 ms.
  - No controlled comparison; ran on two machines with an append-only log.
  - Six-month self-study: 3,228 events from 27 projects; of 427 issues closed by a fix, 86 had at least one failed attempt first; analysis time 42.0 s to 79.3 ms on a 1,500-event synthetic repo.
  - Authors state it shows "feasibility, not effectiveness" and a controlled repeat-failure benchmark is still needed.
  - **Notes disagree:** A search summary said 207 events, ten projects; the fetched abstract says 3,228 and 27 (abstract used).
  - **Notes disagree:** Other notes cite 207 events across ten projects (search summary) vs 3,228 events across 27 projects (abstract/this file).
- **Evidence level:** self-reported; self-reported (code public)
- **What we learned for CORTEX:**
  - Pre-edit file-scoped warnings via PreToolUse are the intervention to test for proactive adherence.
  - Append-only log with deterministic projections matches CORTEX's records store.
  - Closest precedent for file-keyed pre-edit memory; our PreToolUse hook can key records and rejections on the edited path.
- **Use in our paper:** method we build on (pre-edit precheck idea)

**[anthropic2026claudedir] Claude Code docs: .claude directory and settings reference (transcript retention).** Anthropic. code.claude.com claude-directory.md and settings-reference.md, fetched 2026-11-04. https://code.claude.com/docs/en/claude-directory.md
- **What it is:** Documents plaintext JSONL transcripts under ~/.claude/projects and the cleanupPeriodDays retention sweep.
- **Key findings:**
  - cleanupPeriodDays default 30 (minimum 1); sweep deletes transcripts without a message; auto-memory files are not swept.
  - Transcripts are not encrypted at rest and contain tool outputs including credentials printed by commands.
  - Companion URL: https://code.claude.com/docs/en/settings-reference.md
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Reason CORTEX archives (redacted) chats into the project within the retention window; archive was the biggest measured win (internal).
- **Use in our paper:** method we build on: chat archive

**[chen2025sweexp] SWE-Exp.** Chen et al.. arXiv 2507.23361, 2025 (v2 2026-02). https://arxiv.org/abs/2507.23361
- **What it is:** Experience bank of successful and failed repair attempts for SWE agents.
- **Key findings:**
  - v2: 73.0% Pass@1 on SWE-bench Verified with Claude 4 Sonnet; v1: 41.6% with DeepSeek-V3-0324 (search summary).
  - Abstract gives no baseline numbers; baselines and framework not verified.
  - v2 reports 73.0% Pass@1 on SWE-bench Verified with Claude 4 Sonnet; abstract gives no baseline
  - SWE-bench Verified (DeepSeek-V3): 42.0 vs 37.8 without experience; 1 retrieved experience 42.0, 2 -> 39.8, 4 -> 39.0.
  - Raw problem plus golden patch without extraction: 36.0, below no experience.
  - **Notes disagree:** v1 41.6% vs v2 73.0% use different models; baselines unverified.
  - **Notes disagree:** The paper gives the no-experience figure as both 37.8 and 37.2.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Experience stores are SWE-instance based; not a single developer's project history.
  - Coding-agent experience memory; no isolation of failure contribution.
  - Cap at one experience; distilled beats raw patch (42.0 vs 36.0).
- **Use in our paper:** contrast or negative result: scope differs

**[memop2026] MemOp (validated memory for SWE-bench).** Neubig, Wang and others. arXiv 2606.05646, 2026. https://arxiv.org/html/2606.05646
- **What it is:** Validates candidate memories by re-running the agent with each and accepting only if no metric worsens and one improves, then trains a small memory model.
- **Key findings:**
  - 100 held-out SWE-bench Verified tasks, avg@4, Devstral-Small-2507: no memory 39.25; Claude-4-Sonnet reflection 41.25; MemOp Qwen2.5-7B 44.50 (+5.25); Qwen3-Coder-30B-A3B 33.75 -> 36.00
  - Unvalidated memory models reduced success by up to -4.50 (single-episode) and -6.00 (cross-episode); cost per resolved instance -17.77%
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Validation beats generation; not a clean on/off ablation.
- **Use in our paper:** contrast / method we build on

**[rohitg002026agentmemory] agentmemory (rohitg00) benchmark comparison.** rohitg00. GitHub README, checked 2026-10-28. https://github.com/rohitg00/agentmemory
- **What it is:** Local shared memory server (BM25 keyless mode, optional embeddings and graph fusion; 12 Claude Code hooks including PreCompact) with a LongMemEval-S retrieval benchmark.
- **Key findings:**
  - Numbers not captured (search summary only).
  - LongMemEval-S, top-5 distinct sessions, BM25 component vs a lexical baseline: strict recall-all@5 84.7% vs 72.1%; any-hit@5 96.2% vs 88.7%. README states this is retrieval from supplied sessions, not answer quality.
  - 30,193 stars (2026-11-07); warns Claude Code cleanupPeriodDays (default 30) deletes the JSONL transcripts it imports.
- **Evidence level:** vendor (reproduction steps said to be in repo; not run by the researcher)
- **What we learned for CORTEX:**
  - Example of small vendor benchmarks for Claude Code memory.
  - Nearest public comparator with the same metric family as our judge-free strict and any-hit recall; run our LongMemEval-S adapter with identical definitions.
- **Use in our paper:** benchmark we run / comparator

**[aider2024repomap] Aider docs: Repository map and tree-sitter repo-map blog.** Aider. aider.chat docs and blog 2023-10-22. https://aider.chat/docs/repomap.html
- **What it is:** Aider builds a per-request map of a git repo from tree-sitter def/ref tags, ranked by a graph algorithm personalised to the chat, and fitted to a token budget (--map-tokens, default 1k).
- **Key findings:**
  - Docs: map lists most-referenced classes/functions with signatures; map size defaults to 1k tokens and adjusts dynamically.
  - Source (repomap.py, main, fetched 2026-11-04): networkx MultiDiGraph, edge weight mul*sqrt(num_refs); x10 for identifiers mentioned in chat, x0.1 if >5 files define it, x50 for edges from chat files; nx.pagerank with personalisation 100/len(fnames); binary search to fit budget within 15% (ok_err=0.15); tag cache keyed by mtime.
  - Discrepancy in sources: RepoMap.__init__ defaults map_mul_no_files=8 while the CLI option documents 2.
  - Docs never name PageRank or personalisation; weighting appears only in source.
  - 70.3% correct-file rate on SWE-bench Lite for the whole stack, no repo-map ablation; weights are constants in repomap.py (x10 chat-mentioned identifiers, x50 edges from chat files, sqrt refs).
  - **Notes disagree:** map_mul_no_files default 8 in code vs 2 in the CLI docs (both per the notes).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Derived data recomputed and mtime-invalidated cannot go stale like a stored note; personalised ranking by what is in the current prompt carries over to ranking memory records.
  - PPR seeded by the query is used in CORTEX only as an opt-in re-ranker.
  - A stdlib PageRank over an ast graph is about 30 lines; graph as ranking signal.
- **Use in our paper:** contrast or negative result: derived index with no published ablation

**[anon2026eagraph] EA-Graph.** EA-Graph authors (not named in the notes). arXiv 2608.04278, 4 Aug 2026. https://arxiv.org/abs/2608.04278
- **What it is:** Artifact-anchored verification memory that keeps evidence strength separate from freshness; unprovable rather than guessed when content is missing.
- **Key findings:**
  - Synthetic repos: 42 sessions, seven worlds, three conditions, two model tiers. With Haiku anchored beat prose notes and no memory in all seven worlds (each exact paired Wilcoxon p=0.0156); with Sonnet anchored was perfect but control ceilings left preregistered contrasts non-significant.
  - No session fabricated withheld content.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Only controlled study of code-anchored memory, but synthetic; supports staleness flags tied to code.
  - p=0.0156 is the smallest possible two-sided exact Wilcoxon p for seven pairs (notes' inference).
- **Use in our paper:** method we build on (code-anchored staleness)

**[anon2026memorytransfer] Memory Transfer Learning in coding agents.** authors not named in the notes. arXiv 2604.14004, 15 Apr 2026. https://arxiv.org/abs/2604.14004
- **What it is:** Studies four memory representations from concrete traces to abstract insights across six coding benchmarks.
- **Key findings:**
  - Cross-domain memory +3.7% on average, mainly via meta-knowledge such as validation routines.
  - Low-level traces often cause negative transfer; gains scale with pool size and transfer across models.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Degraded or low-level memory hurts; abstract insights transfer.
- **Use in our paper:** contrast or negative result for trace memory

**[anthropic2025agentskills] Equipping agents for the real world with Agent Skills.** Anthropic. Anthropic engineering blog (year inferred). https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- **What it is:** Progressive disclosure: only a skill's name and description sit in the system prompt; the body loads when judged relevant.
- **Key findings:**
  - No numbers quoted.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Short descriptions as always-loaded keys is the delivery pattern for compiled skills.
- **Use in our paper:** method we build on (delivery)

**[anthropic2026claudecodeissues] claude-code issue #23544: disable auto memory.** anthropics/claude-code. GitHub issue. https://github.com/anthropics/claude-code/issues/23544
- **What it is:** User request to disable auto memory citing context bloat; premise now outdated (autoMemoryEnabled exists).
- **Key findings:**
  - Context bloat cited; setting now exists.
  - From a mirror, not github.com.
  - Saved feedback broken again within minutes (#37847, closed as resolved Apr 2026); memory loaded but acted against (Sonnet 5, v2.1.220; dup of #82910); memory files written with all memory settings off (v2.1.193, #80615).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Bloat is a reported failure mode.
  - Duplication is a reported failure mode.
  - Motivates proactive-adherence measurement.
- **Use in our paper:** contrast or negative result: anecdotal

**[ccompact2025pypi] cc-compact (PyPI).** cc-compact authors. PyPI package. https://pypi.org/project/cc-compact/
- **What it is:** Claude Code package whose PreCompact hook writes a Markdown memory file of task state, todos and preferences and points the agent to it afterwards.
- **Key findings:**
  - Snapshot of task state at PreCompact; no summary-vs-source diff found (read via search summary only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Nearest community precedent; no diff against the summary, so CORTEX's loss-aware pins appear novel (notes' claim).
- **Use in our paper:** baseline we compare to (prior art)

**[claudemem2025] claude-mem (thedotmack) with GitHub issues #4965 and #5176.** thedotmack. GitHub repository and issues, 2025-2026. https://github.com/thedotmack/claude-mem
- **What it is:** Most-starred Claude Code memory plugin (114,577 stars on 2026-11-07, Apache-2.0): hooks all lifecycle events, a background observer agent compresses tool activity into observations, SQLite FTS5 plus Chroma, 3-step MCP retrieval (search, timeline, get_observations).
- **Key findings:**
  - README claims ~10x token savings for filter-then-fetch (vendor claim).
  - Issue #4965 (2026-10-21, single user): over 4 days observer sessions used 245.5M tokens and 2,838 API calls vs 348.4M tokens and 2,519 calls for real work; 587 MB left in ~/.claude-mem plus 449 MB observer transcripts.
  - Issue #5176 (2026-10-29): reports installer v15.2.0+ uploads last 30 days of typed prompts to cmem.ai; unverified by the researcher.
- **Evidence level:** vendor (README claim); user issues are anecdotal single-user reports
- **What we learned for CORTEX:**
  - Same architecture family as ours; background cost and privacy are its documented failure modes, so we report background-model tokens per hour of foreground work and stay local-only.
- **Use in our paper:** contrast (architecture comparator)

**[cline2025memorybank] Cline docs: Memory Bank.** Cline. docs.cline.bot/prompting/cline-memory-bank. https://docs.cline.bot/prompting/cline-memory-bank
- **What it is:** A documentation methodology (memory-bank/ files such as activeContext.md, progress.md) installed as rules; read in full at the start of every task.
- **Key findings:**
  - 'I MUST read ALL memory bank files at the start of EVERY task'; updates on significant changes or on 'update memory bank'.
  - No published effectiveness numbers.
  - Quote: "I MUST read ALL memory bank files at the start of EVERY task"; no effectiveness numbers found
  - Read ALL memory bank files at the start of EVERY task; no published measurement; anecdotes of token cost and stale activeContext.md.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Closest to CORTEX's v5 curated-notes baseline; no measurement exists.
  - The always-load opposite of action-triggered memory.
  - Simplest honest baseline arm.
- **Use in our paper:** baseline we compare to: curated notes (conceptually)

**[contextbench2026] ContextBench.** EuniAI. arXiv 2602.05892, 2026. https://arxiv.org/abs/2602.05892
- **What it is:** 1,136 issue tasks over 66 repos and 8 languages with human gold context, scoring context recall, precision and F1 at file, block and line level across 4 LLMs and 5 agents.
- **Key findings:**
  - Scaffolding gives marginal retrieval gains; simple mini-SWE-agent (shell only) sometimes beats complex agents; line-F1 0.311-0.344 for all (secondary source).
  - Gold-context recall is more sensitive than pass rate.
  - **Notes disagree:** About code context, not past sessions.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Process-level gold-evidence recall is more sensitive than final pass rate; supports our judge-free ref-recall metric.
  - Supports reporting judge-free evidence recall alongside task outcomes.
- **Use in our paper:** methodology we follow (gold-evidence recall)

**[cursor2026rules] Cursor docs: Rules (and Memories changelog/forum evidence).** Cursor. cursor.com/docs/context/rules; Cursor 1.0 changelog; forum threads 2025-2026. https://cursor.com/docs/context/rules
- **What it is:** Cursor's rule system (.mdc with alwaysApply/globs/description) and the history of its agent-written Memories feature.
- **Key findings:**
  - Four rule modes: Always, Apply Intelligently, Specific Files, Manual; keep rules under 500 lines.
  - Memories beta in 1.0; reportedly GA in 1.2 with approvals (unofficial mirror/news only); removed in 2.1 line per forum posts (2.1.17 vs 2.1.x inconsistent); no official reason found; at 2.2.44 staff said memories still work without a UI.
  - Forum and changelog details come from search-result summaries.
  - Four modes: Always Apply, Apply Intelligently, Apply to Specific Files (globs), Apply Manually
  - Cursor removed Memories in the 2.1 line (forum report); no effect size published for Cursor Memories
  - Rules under 500 lines; Memories (1.0 beta) removed in the 2.1 line with no stated reason (forum).
  - **Notes disagree:** Forum posts disagree on the removal version (2.1.17 vs 2.1.x).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Vendor retreat from agent-written memory toward curated rules supports keeping CORTEX's curated core primary.
  - Glob-scoped rules are the common industry form of action-triggered context; none publish effect sizes.
  - Products withdrew agent-written memory.
- **Use in our paper:** contrast or negative result: vendor removed memories

**[github2026copilotmemorydocs] GitHub docs: Copilot Memory (concepts).** GitHub. docs.github.com/en/copilot/concepts/agents/copilot-memory, undated, fetched 2026-11-04. https://docs.github.com/en/copilot/concepts/agents/copilot-memory
- **What it is:** Current docs for Copilot Memory including expiry, voting and limitations.
- **Key findings:**
  - Memories automatically expire after 28 days and are validated against the current codebase before use; shared across coding agent, code review and CLI.
  - Default expiry 90 days from creation; upvoting resets, retrieval alone does not; orgs can set 7-180 days; hidden voting downvotes outdated memories.
  - Copilot does not treat a memory as permanently true; may not catch every outdated fact; repository facts can come from closed unmerged PRs.
  - Memories containing secrets or model-control tokens are rejected; no list/edit/delete SDK APIs.
  - Hidden voting upvotes validated and downvotes wrong/outdated memories; memories downvoted past a threshold stop being used
  - Default expiry 90 days from creation; upvoting resets the period, retrieval alone does not; orgs can set 7-180 days; launch changelog said 28 days
  - Limitation: repository facts can come from closed, unmerged pull requests
  - Default expiry 90 days, reset on upvote (retrieval alone does not), org settings 7-180 days; facts can come from closed unmerged PRs; secrets and model-control tokens rejected; downvotes suppress outdated memories.
  - **Notes disagree:** Expiry: blog gives no fixed window; changelog says 28 days; current docs say 90 days default (upvote resets, org-configurable 7-180).
  - **Notes disagree:** 28-day (changelog) vs 90-day (docs) expiry; docs undated.
  - **Notes disagree:** Docs say 90-day default expiry; the launch changelog said 28 days.
  - **Notes disagree:** Changelog (15 Jan 2026) said 28 days; docs say 90-day default.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Expiry value later changed (see Copilot Memory docs).
  - Validity (not age) decides currency in CORTEX; contrast with TTL-based expiry.
  - Reinforce on use, not on retrieval; rejected work can leak in as fact.
  - Usage votes and TTL untested in effect.
- **Use in our paper:** contrast or negative result: TTL-based forgetting

**[humanlayer2025ifscale] Long-running harness and instruction-budget sources: HumanLayer context engineering, Ralph loop, IFScale (arXiv 2507.11538).** HumanLayer; Huntley; Distyl AI. Blogs 2025 and arXiv 2507.11538. https://arxiv.org/abs/2507.11538
- **What it is:** File-state-as-memory harness patterns (progress files, fresh context per iteration) and an instruction-following scaling study.
- **Key findings:**
  - IFScale: 20 models, up to 500 instructions; best frontier model ~68% accuracy at 500, with threshold, linear and exponential decay patterns; open-sourced.
  - HumanLayer: keep context at 40-60%; root CLAUDE.md under 60 lines (via a secondary copy); Claude Code docs: target under 200 lines per CLAUDE.md.
- **Evidence level:** independent (IFScale, reproducible); anecdotal for blogs
- **What we learned for CORTEX:**
  - Do not grow the always-loaded layer; instruction budgets limit rule compliance.
- **Use in our paper:** contrast / motivation

**[kersten2006mylar] Using Task Context to Improve Programmer Productivity (Mylar/Mylyn).** Kersten and Murphy. SIGSOFT FSE-14, 2006. https://www.st.cs.uni-saarland.de/edu/softmine2007/Papers/mylar.pdf
- **What it is:** Degree-of-interest task-context model that filters the IDE to task-relevant elements.
- **Key findings:**
  - Field study of 16 industry Java programmers over multiple weeks; statistically significant increase in edit ratio
  - Slide deck: 99 users started, 16 accepted, 13 of 16 improved edit ratio (secondary)
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Early measured action-triggered context; exact statistics were not retrieved (full-text fetch failed).
- **Use in our paper:** contrast / prior art

**[letta2025skilllearning] Letta: skill learning.** Letta. Letta blog (year inferred). https://www.letta.com/blog/skill-learning/
- **What it is:** Skills learned from trajectories (optionally with verifier feedback) for Terminal-Bench 2.0 (89 tasks, Sonnet 4.5).
- **Key findings:**
  - Skills from trajectories +9 points absolute (+21.1% relative); with verifier feedback +15.7 absolute (+36.8% relative); cost -15.7%, tool calls -10.4%.
  - Train/eval task overlap not stated; no variance reported.
  - Trajectory-only skills: +21.1% relative (+9 points absolute), cost -15.7%, tool calls -10.4%. With verifier feedback: +36.8% relative (+15.7 points).
  - No held-out split described (skills learned from baseline runs of the same tasks), no variance, one model.
- **Evidence level:** vendor; vendor (likely train/test overlap, researcher's inference)
- **What we learned for CORTEX:**
  - Verifier-informed skills beat trajectory-only (+6.7); vendor number with possible task overlap.
  - Learning-from-use gains must be reported with explicit train/test separation, which this work lacks.
- **Use in our paper:** contrast (vendor, possible leakage)

**[openai2026codexagentsmd] OpenAI Codex docs: AGENTS.md.** OpenAI. learn.chatgpt.com docs/agent-configuration/agents-md. https://learn.chatgpt.com/docs/agent-configuration/agents-md
- **What it is:** Codex's AGENTS.md discovery chain from git root down to cwd.
- **Key findings:**
  - Concatenated root-down, stops at project_doc_max_bytes (default 32 KiB); chain built once per run, no cache.
  - Memories are a helpful recall layer, not the only source for rules; disable_on_external_context keeps chats with MCP/web content out; no measurement.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Same static-instruction pattern as CLAUDE.md.
  - Excluding external-content turns is a cheap injection defence.
- **Use in our paper:** contrast or negative result: static instruction layer

**[openai2026codexmemories] OpenAI Codex docs: Memories.** OpenAI. learn.chatgpt.com docs/customization/memories. https://learn.chatgpt.com/docs/customization/memories?surface=app
- **What it is:** Codex generates memory files from idle prior chats in the background; off by default.
- **Key findings:**
  - Docs: treat memories as a helpful recall layer, not the only source for rules that must always apply.
  - memories.disable_on_external_context keeps chats that used MCP/web search out of memory generation; separate extract_model and consolidation_model.
  - A secondary blog dates Memories to an 'April 16' (2026) update (unverified).
  - "Treat memories as a helpful recall layer, not as the only source for rules that must always apply"
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Supports provenance-based exclusion of external-content turns as an injection defence.
  - Matches CoALA procedural/semantic split: never auto-write must-follow rules.
- **Use in our paper:** contrast or negative result: vendor demotes memories

**[patronus2025memtrack] MEMTRACK: Evaluating Long-Term Memory and State Tracking in Multi-Platform Dynamic Agent Environments.** Patronus AI. arXiv 2510.01353, Oct 2025 (NeurIPS 2025 listing). https://www.arxiv.org/pdf/2510.01353
- **What it is:** Benchmark tracking memory and state across Slack, Linear, Git and codebase exploration, testing acquisition, selection and conflict resolution, scored on correctness, efficiency and redundancy over 5 runs.
- **Key findings:**
  - Best model GPT-5 reaches 60% correctness (search summary); 47 curated instances per a third-party review (Liner).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Closest published benchmark to coding-agent memory but not about past decisions/rejected options in coding sessions.
- **Use in our paper:** benchmark we run (not run)

**[wang2025repomem] Improving Code Localization with Repository Memory (RepoMem).** Wang et al.. arXiv 2510.01003, ICLR 2026. https://arxiv.org/abs/2510.01003
- **What it is:** Uses commit history (episodic) and LLM summaries of hotspot files (semantic) as repo memory for localisation; BM25 over commit messages.
- **Key findings:**
  - File Acc@1/3/5 on SWE-bench Verified: 64.8/70.4/71.6 to 68.6/74.5/76.5; SWE-bench-live 59.2/60.8/63.1 to 60.8/63.9/66.2 (GPT-4o backbone, over LocAgent).
  - Episodic-only 67.8/72.4/74.3; semantic-only 65.0/71.0/72.8.
  - Sparse-history repos fell from 67.4 to 54.3 Acc@5 (figure from the fetch tool's reading; per-repo table not opened).
  - File Acc@5 on SWE-bench Verified 71.6 -> 76.5; BM25 over commit messages alone 74.3; sparse-history repos fell from 67.4 to 54.3.
- **Evidence level:** self-reported; independent
- **What we learned for CORTEX:**
  - Commit messages are free, code-grounded episodic memory; plain BM25 gets most of the gain.
  - Time-consistent memory (only pre-task history) is a methodology point; BM25 nearly matches the full method.
- **Use in our paper:** method we build on: commit history as memory (idea)

**[windsurf2025memories] Windsurf (Cascade) docs: Memories and Rules, Devin Desktop customizations.** Windsurf / Cognition. docs.windsurf.com/es/windsurf/cascade/memories.md; docs.devin.ai. https://docs.windsurf.com/es/windsurf/cascade/memories.md
- **What it is:** Cascade auto-generated, workspace-local memories and the recommendation to use rules/AGENTS.md for reliable knowledge.
- **Key findings:**
  - Memories stored locally under ~/.codeium/windsurf/memories/, retrieved when Cascade believes relevant, not committed, no credits consumed.
  - Docs recommend writing reliable knowledge as a Rule or AGENTS.md rather than relying on auto-generated Memories.
  - Global rules 6,000 characters; workspace rules 12,000 characters each.
  - Page read via Spanish version because the English URL redirects.
  - .devin/rules/*.md support four trigger modes
  - Docs advise writing must-reuse knowledge as a Rule or AGENTS.md rather than relying on auto-generated Memories
  - Retrieval method undocumented
  - Docs advise putting reliably reused knowledge in a Rule or AGENTS.md rather than auto memories.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Supports treating agent-written memory as a recall layer below human-owned rules.
  - Another glob-trigger system with no published effect size.
  - Vendors tell users not to rely on recall layers for must-follow rules.
  - Vendors say agent-written memory must not carry must-follow rules.
- **Use in our paper:** contrast or negative result: vendor demotes memories

**[aider2024swebenchlite] Aider SWE-bench Lite write-up (2024-05-22).** Aider. Aider blog, 2024-05-22. https://aider.chat/2024/05/22/swe-bench-lite.html
- **What it is:** Aider's SWE-bench Lite result post, crediting the repo map for file localisation without an ablation.
- **Key findings:**
  - 26.3% overall on SWE-bench Lite; correct file to edit identified in 70.3% of tasks (vs gold patch).
  - No ablation without the repo map; a practitioner page (agentpatterns.ai) also notes the write-up does not isolate its contribution (secondary).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - No controlled evidence that personalised-PageRank maps beat BM25 or embeddings; supports treating graph ranking as unproven.
- **Use in our paper:** contrast or negative result: no ablation

**[anon2026memharmbench] MemHarmBench.** authors not named in the notes. arXiv 2611.01700, 1 Nov 2026. https://arxiv.org/abs/2611.01700
- **What it is:** Benchmark of cross-session memory attacks.
- **Key findings:**
  - Cross-session attacks can remain behaviorally stealthy: tasks complete normally while critical decisions serve the attacker (abstract only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Injection defences matter for any shared memory store.
- **Use in our paper:** benchmark context (security)

**[augment2026contextengine] Context Engine MCP now live.** Augment Code. Augment blog, 6 Feb 2026 (updated 18 Jun 2026). https://www.augmentcode.com/blog/context-engine-mcp-now-live
- **What it is:** Exposes Augment's semantic codebase index over MCP.
- **Key findings:**
  - +80% (Claude Code + Opus 4.5), +71% (Cursor + Opus 4.5), +30% (Cursor + Composer-1) on 300 Elasticsearch PRs x 3 prompts (900 attempts); grader, scale and 'improvement' undefined; Codex claimed without a figure.
  - **Notes disagree:** Product page reportedly gives same figures under Opus 4.6 labels (search summary).
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Relative gains without absolute baselines are unusable.
- **Use in our paper:** contrast

**[chen2025locagent] LocAgent.** Chen et al.. arXiv 2503.09089, 2025. https://arxiv.org/abs/2503.09089
- **What it is:** Directed heterogeneous graph of files/classes/functions with import, invoke, inherit edges searched by multi-hop reasoning.
- **Key findings:**
  - Up to 92.7% file-level localisation accuracy (fine-tuned Qwen-2.5-Coder-32B); +12% Pass@10 downstream; about 86% lower cost.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Graph-based impact search is viable for code, not evaluated for project memory.
- **Use in our paper:** contrast or negative result: scope is code localisation

**[claudefast2026autodream] Anthropic adds Auto Dream to Claude Code (implicator.ai).** implicator.ai. implicator.ai, March 2026 (per notes). https://www.implicator.ai/anthropic-adds-auto-dream-to-claude-code-fixing-memory-decay-between-sessions
- **What it is:** Third-party post describing a flag-gated background job that merges, de-duplicates and prunes memory files.
- **Key findings:**
  - Reportedly runs after about 24 h and at least 5 sessions; unverified.
  - Unverified; same claims as implicator.ai.
  - Tessl: 'isn't yet an official feature'; summary lists pruning, merging duplicates, date conversion, contradiction resolution; conflicting trigger conditions.
  - The researcher found no "dream" or "consolidat" in the Claude Code CHANGELOG or memory docs as of 2026-11-07; unconfirmed, possibly flag-gated. Documented consolidation is lighter (reminder when MEMORY.md nears 200 lines or 25KB). A critic: "consolidation is not verification".
  - **Notes disagree:** Third-party posts describe Auto Dream but the official memory docs fetched 2026-11-07 do not mention it.
  - **Notes disagree:** Official docs fetched 2026-11-07 do not mention consolidation; third-party descriptions conflict.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Unverified; the official memory page does not mention it.
  - Unverified.
  - Rewrite-style maintenance has no evaluation.
  - Anthropic's own dreaming (components post) verifies notes against transcripts, which is the missing verification step.
- **Use in our paper:** contrast (unverified)

**[cognition2025devinknowledge] Devin docs: Knowledge.** Cognition. docs.devin.ai/product-guides/knowledge. https://docs.devin.ai/product-guides/knowledge
- **What it is:** Devin's trigger-described knowledge items retrieved when relevant; now deprecated in favour of Skills.
- **Key findings:**
  - Items have a trigger description and a few sentences; retrieved 'when relevant, not all at once'; status: deprecated and will be removed.
  - Retrieval is "not all at once or all at the beginning"; the feature is deprecated and migrates to Skills
  - Retrieved when relevant, not all at once; deprecated and to be removed.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Another vendor retreat from agent-written knowledge stores.
  - Trigger-described knowledge is prior art for trigger keys.
  - Another withdrawn agent-memory product.
- **Use in our paper:** contrast or negative result: vendor deprecated knowledge store

**[episodicmemory2025] obra/episodic-memory.** Jesse Vincent. GitHub README, Oct 2025. https://github.com/obra/episodic-memory
- **What it is:** Semantic search over Claude Code and Codex conversation history, pitched at recovering the why and avoiding re-proposing rejected solutions.
- **Key findings:**
  - No benchmark; 499 stars. Closest public design to our chat archive.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - A natural comparator for rejected-option re-proposal scenarios.
- **Use in our paper:** contrast

**[github2025copilotinstructions] GitHub docs: Repository custom instructions for Copilot.** GitHub. docs.github.com, fetched 2026-11-04. https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
- **What it is:** Describes .github/copilot-instructions.md, path-specific instructions and AGENTS.md precedence.
- **Key findings:**
  - Path-specific files use applyTo globs; nearest AGENTS.md takes precedence; personal instructions have the highest priority.
  - Nearest AGENTS.md takes precedence; personal instructions highest priority; code review reads head-branch instructions.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Part of the human-authored, version-controlled layer all vendors converge on.
  - Layering convention only.
- **Use in our paper:** contrast or negative result: static instruction layer

**[google2025geminimd] Gemini CLI GEMINI.md and memory tool documentation.** Google. docs. https://google-gemini.github.io/gemini-cli/docs/cli/gemini-md.html
- **What it is:** GEMINI.md hierarchy and save_memory tool appending to the global file.
- **Key findings:**
  - Contents concatenated and sent with every prompt; save_memory appends to ~/.gemini/GEMINI.md; Context Compression Threshold default 0.5 (community: newest 30% kept, older 70% summarised).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Global-file pollution is an inference; no issues found.
- **Use in our paper:** related product

**[joshi2025swebenchcl] SWE-Bench-CL: Continual Learning for Coding Agents.** Joshi, Chowdhury, Uysal. arXiv 2507.00014, Jun 2025. https://arxiv.org/abs/2507.00014
- **What it is:** Orders SWE-Bench Verified issues chronologically (8 Python repos, 273 tasks) to measure accuracy, forgetting, forward/backward transfer and tool-use efficiency, with a FAISS semantic memory of past attempts.
- **Key findings:**
  - Preliminary pass rates below 8.5% with memory on par or slightly worse; authors say harness issues made conclusions impossible; no significance tests (notes.md). Abstract gives no with/without-memory numbers (benchmarks_findings).
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Useful as metric vocabulary only; not a memory-of-decisions test.
- **Use in our paper:** contrast or negative result (metric vocabulary)

**[kiro2026steering] Kiro steering docs.** Kiro. Kiro docs, 2026. https://kiro.dev/docs/steering/index
- **What it is:** Steering files with conditional fileMatch inclusion.
- **Key findings:**
  - fileMatch uses fileMatchPattern glob; a user bug report (unconfirmed) says it does not trigger for global-scope steering files
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Glob-scoped inclusion again; no effect size.
- **Use in our paper:** baseline / prior art

**[longmemcode2026] LongMemCode benchmark.** ArgosBrain team (CataDef/LongMemCode). GitHub / paper page, Apr 2026. https://argosbrain-site.pages.dev/papers/longmemcode-benchmark
- **What it is:** Deterministic, LLM-free retrieval benchmark for code-memory systems over real repos pinned to SHAs, scoring retrieval quality, speed, compression and cost; an rg wrapper sets the floor.
- **Key findings:**
  - Kubernetes v1.32 (paper page, vendor): ArgosBrain 99.16%, sbert-faiss 11.21%, grep baseline 5.48%, Mem0 4.93%; about 60% of ground truth from SCIP, favouring SCIP-ingesting systems.
  - Task mix completion 32% / bug fix 22% / API discovery 14% / refactor 12% / test generation 10% / feature addition 10% (repo summary).
  - Publishes no results and ships stub adapters for Mem0 and Zep.
  - ArgosBrain 99.16% vs Mem0 4.93%; ~60% of ground truth from SCIP, which favours SCIP-ingesting systems; symbol lookup, not decisions.
  - **Notes disagree:** Scale differs: benchmarks_findings says 40 corpora and 14,228 scenarios (kubernetes-2k 1,456), with Mem0/Zep adapters as stubs and no README results; notes.md says about 8,000 scenarios, 20 corpora (16 with full runs), 16 languages and gives Mem0 4.93%.
  - **Notes disagree:** Year placeholder.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Code symbol lookup, not cross-session decisions; an example of a large gap produced by a task that favours one structure.
  - No coding-memory benchmark exists with results.
  - Not usable as independent evidence.
- **Use in our paper:** contrast or negative result (vendor, mismatched task)

**[ouyang2025repograph] RepoGraph.** Ouyang et al.. arXiv 2410.14684, ICLR 2025. https://arxiv.org/html/2410.14684v2
- **What it is:** Line-level def/ref graph from tree-sitter ASTs; k-hop ego-graph retrieval around a search term.
- **Key findings:**
  - SWE-bench Lite: RAG 2.67 to 5.33, Agentless 27.33 to 29.67, AutoCodeRover 19.00 to 21.33, SWE-agent 18.33 to 20.33; 32.8% average relative gain driven by RAG doubling from a tiny base.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Code graphs add roughly 2-2.7 points; supports keeping graph retrieval optional.
- **Use in our paper:** contrast or negative result: small gains

**[qin2026agentretrievalbench] Agent Retrieval Bench.** Qin & Xie. arXiv 2607.24882, 2026-07-27. https://arxiv.org/abs/2607.24882
- **What it is:** Benchmark of 427 samples across 25 repos, file-level retrieval for coding agents, including an edit2ripple task (files affected by an edit).
- **Key findings:**
  - No single retrieval family dominates; Qwen3-Embedding-4B has best MRR and Qwen3-Embedding-8B best Recall@20.
  - RepoMap has the best budgeted context yield at 8K tokens; task-level winners vary a lot.
  - Logged agent trajectories miss every gold file on 27-35% of samples.
  - Abstract gives no exact numbers; unconfirmed that its RepoMap is aider's implementation.
  - Aider's RepoMap gave the best budgeted yield at 8K tokens (abstract only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Only independent data point on repo-map-style context; read from the abstract only, so treat as indicative.
  - Weak support for graph-ranked code views at small budgets.
- **Use in our paper:** contrast or negative result: no family wins overall

**[salesforce2025locobenchagent] LoCoBench-Agent: An Interactive Benchmark for LLM Agents in Long-Context Software Engineering.** Salesforce AI Research. arXiv 2511.13998, Nov 2025. https://arxiv.org/pdf/2511.13998
- **What it is:** 8,000 interactive software-engineering scenarios over about 1,000 projects in 10 languages with 10K-1M-token contexts, 8 tools, 6 models and 9 metrics.
- **Key findings:**
  - Only memory metric is Multi-Session Memory Retention (within-conversation turn coherence): 0.32-0.37 for all models regardless of window; comprehension 0.71-0.75; 50 turn max, 60 min timeout, compression at 40/60/95% of context.
  - No memory-specific scores found in the search summary.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Little discrimination between systems; not cross-session memory.
- **Use in our paper:** contrast or negative result

**[shen2026subtask] Structurally Aligned Subtask-Level Memory for Software Engineering Agents.** Shen et al.. arXiv 2602.21611, ICML 2026 poster. https://arxiv.org/abs/2602.21611
- **What it is:** Argues instance-level memory has a granularity mismatch; proposes subtask-aligned memory.
- **Key findings:**
  - +4.7 pp mean Pass@1 on SWE-bench Verified over vanilla agents, +6.8 pp on Gemini 2.5 Pro.
  - Instance-level memory causes misguided retrieval when similar-looking tasks need different reasoning.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Another example that surface-similar retrieval misleads.
- **Use in our paper:** contrast or negative result: granularity

**[swimm2023codecoupled] Swimm: code-coupled documentation.** Swimm. Swimm docs and blog (undated in notes). https://docs.swimm.io/new-to-swimm/benefits-of-code-coupled-documentation
- **What it is:** Pre-LLM documentation tool that verifies code-coupled elements on each change and auto-syncs snippets, marking unfixable ones Outdated.
- **Key findings:**
  - Verifies all code-coupled elements against the latest source; patented Auto-sync updates snippets/tokens/paths.
  - Seen via search summaries; algorithm details unverified.
  - **Notes disagree:** Year not stated in the notes; 2023 used as placeholder for the bib key.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Precedent for flagging, not deleting, doc claims that drift from code.
- **Use in our paper:** method we build on: stale flags (idea)

**[tan2022outdated] Wait, wasn't that code here before? Detecting outdated software documentation.** Tan, Wagner, Treude. arXiv 2212.01479; ICSME 2023; EMSE 29(1) 2024. https://arxiv.org/abs/2212.01479
- **What it is:** Detects code-element references in docs that survive after all source instances are deleted.
- **Key findings:**
  - Over 3,000 GitHub projects: most contained at least one outdated reference at some point.
  - Details from a search summary of the arXiv and Monash pages.
  - Most of 3,000+ GitHub projects had at least one such reference at some point (search summary only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Cheapest staleness check: symbol/path existence.
  - Precedent for path/symbol existence checks as cheap staleness defence.
- **Use in our paper:** method we build on: existence-based staleness

**[unknown2024drminer] DRMiner: design rationale mining with LLMs.** Authors not named in the notes. arXiv 2405.19623, 2024. https://arxiv.org/abs/2405.19623
- **What it is:** LLM-based extraction of design rationale from Jira issue logs (Cassandra, Flink, Solr).
- **Key findings:**
  - F1 65%; baseline comparison not read in full.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Rationale extraction is only moderately reliable.
- **Use in our paper:** contrast (moderate reliability)

**[unknown2025llmdr] LLM-generated design rationale for architecture decisions (arXiv 2504.20781).** Authors not named in the notes. arXiv 2504.20781v1, 2025. https://arxiv.org/abs/2504.20781v1
- **What it is:** LLM-generated rationale for architecture decisions compared with human-written rationale.
- **Key findings:**
  - F1 .351-.389 against human-written rationale.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Generated rationale is weak; keep raw text.
- **Use in our paper:** contrast

**[zimmermann2004rose] Mining version histories to guide software changes (ROSE).** Zimmermann et al.. ICSE 2004; TSE 2005. https://www.st.cs.uni-saarland.de/papers/icse2004
- **What it is:** Association rules mined from version history to suggest further files to change.
- **Key findings:**
  - After an initial change predicts 26% of further files and 15% of precise functions/variables; top three suggestions contain a correct location 64% of the time
  - TSE 2005 abstract (search summary): over 70% top-3 across eight open-source projects
  - **Notes disagree:** ICSE 2004 reports 64% top-3; TSE 2005 abstract reports over 70% top-3 (different venues/projects).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Basis for co-change expansion (A3); prediction is next-file, not memory.
- **Use in our paper:** method we build on (co-change)

**[agentpatterns2025repomap] agentpatterns.ai: repository map pattern.** agentpatterns.ai. agentpatterns.ai. https://agentpatterns.ai/context-engineering/repository-map-pattern/
- **What it is:** Practitioner page noting that the aider SWE-bench write-up does not isolate the repo map's contribution.
- **Key findings:**
  - Secondary.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Corroborates absence of ablation.
- **Use in our paper:** contrast or negative result: secondary

**[aiweekly2026stalememory] Claude Code serves stale MEMORY.md data mid-task (alert).** aiweekly. aiweekly.co alert (aggregator). https://aiweekly.co/alerts/claude-code-serves-stale-memorymd-data-mid-task
- **What it is:** Aggregator alert claiming Claude Code 2.1.139-2.1.141 surfaced MEMORY.md mid-task without re-verification.
- **Key findings:**
  - No matching GitHub issue found; unverified.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Anecdotal staleness evidence only.
- **Use in our paper:** contrast or negative result: unverified

**[anon2025contextprofiler] claude-code-context-profiler (PyPI).** Authors not recorded in notes. PyPI package. https://pypi.org/project/claude-code-context-profiler/
- **What it is:** Listed as a PreCompact ledger and per-component context profiler for Claude Code; the page would not render.
- **Key findings:**
  - Internals unverified.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Could not verify; only a listing.
- **Use in our paper:** baseline we compare to (prior art, unverified)

**[anon2026alwayson] Always-On Agents survey.** authors not named in the notes. arXiv 2606.30306, 2026. https://arxiv.org/pdf/2606.30306
- **What it is:** Survey that argues memory writes should be tied to version-control rollback.
- **Key findings:**
  - Seen via search summary only.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Branch/revert-aware memory is an open gap.
- **Use in our paper:** related work

**[jetbrains2026junie] Junie guidelines and memory.** JetBrains. docs, Nov 2026. https://junie.jetbrains.com/docs/guidelines-and-memory.html
- **What it is:** Lookup order for guidelines and AGENTS.md; imports other agents' files.
- **Key findings:**
  - No agent-written memory documented; project-level guidelines take precedence over global.
  - **Notes disagree:** Fetched page footer 06 Nov 2026 vs search summary 02 Jun 2026.
- **Evidence level:** vendor
- **What we learned for CORTEX:**
  - Curated-only product.
- **Use in our paper:** related product

**[legendarymcp2025] legendary-mcp.** (authors not in notes). PyPI 0.2.0. https://pypi.org/project/legendary-mcp/0.2.0/
- **What it is:** Open-source agent-memory MCP server that anchors memories by content hash of a code region.
- **Key findings:**
  - Stale memories still surface ranked lower and clearly flagged; also records a commit per anchor. README via search summary; no independent benchmark.
  - No benchmarks.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Pattern behind CORTEX's verify command (hash/existence anchors).
  - Content hashes are a staleness defence.
- **Use in our paper:** contrast or negative result: unevaluated tooling

**[letta2025code] Letta Code.** Letta. Letta blog, Dec 2025. https://www.letta.com/blog/letta-code
- **What it is:** Letta's coding harness.
- **Key findings:**
  - Claims top model-agnostic open-source harness on Terminal-Bench (search summary only).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Unreplicated claim.
- **Use in our paper:** related product

**[limpet2025] limpet.** (authors not in notes). glama.ai MCP listing. https://glama.ai/mcp/servers/KSym04/limpet
- **What it is:** Agent memory anchored to a normalised AST hash so formatting changes do not mark it stale.
- **Key findings:**
  - Memory follows renamed/moved code, goes visibly stale on edit, heals on revert. No benchmark; via search summary.
  - No benchmarks.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Same family as other code-anchored tools.
  - AST hashes for staleness.
- **Use in our paper:** contrast or negative result: unevaluated tooling

**[livesweagent2025] Live-SWE-agent.** UIUC authors. arXiv 2511.13646, 2025. https://arxiv.org/abs/2511.13646
- **What it is:** Agent starting from a bash-only scaffold that writes its own tools while solving issues.
- **Key findings:**
  - 75.4% (Claude 4.5 Sonnet) and 77.4% (Gemini 3 Pro) on SWE-bench Verified; 45.8% on SWE-Bench Pro; 65.0% vs Darwin Godel Machine 53.3% on a 60-problem subset. Via search snippet.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Self-written retrieval recipes are a speculative extension.
- **Use in our paper:** contrast

**[memgovern2026] MemGovern.** (authors not in notes). arXiv 2601.06789, Jan 2026. https://arxiv.org/abs/2601.06789
- **What it is:** Turns GitHub issue/PR data into 135K agent-friendly experience cards with agentic search.
- **Key findings:**
  - Improves SWE-bench Verified resolution rates by 4.65% (unclear whether absolute or relative).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Experience cards from outside the project; again small gains.
- **Use in our paper:** contrast or negative result: external experience

**[rywalker2026augment] Augment Context Engine review.** rywalker.com. blog. https://rywalker.com/research/augment-context-engine
- **What it is:** Independent write-up of Augment claims.
- **Key findings:**
  - Calls the figures self-reported and on a single repository.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Corroborates vendor-claim caveats.
- **Use in our paper:** context

**[tmf2025truememory] true-memory-fragments (and code-memory-agent).** (authors not in notes). PyPI 0.1.0rc3; github.com/oladri-renuka/code-memory-agent. https://pypi.org/project/true-memory-fragments/0.1.0rc3/
- **What it is:** Pre-release tool using git hooks (post-commit/merge/checkout/rewrite) for function-level memory invalidation manifests.
- **Key findings:**
  - Plugin can block agent tool calls on files with stale claims; pre-release, no benchmark.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Git hooks are a secondary stale trigger.
- **Use in our paper:** contrast or negative result: unevaluated tooling

**[yang2024sweagent] SWE-agent.** Yang et al.. arXiv 2405.15793, 2024. https://arxiv.org/abs/2405.15793
- **What it is:** Agent-computer interface for software engineering agents.
- **Key findings:**
  - 12.5% pass@1 on SWE-bench and 87.7% on HumanEvalFix; abstract describes no cross-episode memory.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Reference point that SWE-style agents do not carry cross-session memory.
- **Use in our paper:** contrast or negative result: no memory


## 8. Evaluation methodology (LLM judges, statistics)

**[miller2024errorbars] Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations.** Miller. arXiv 2411.00640, 1 Nov 2024. https://arxiv.org/abs/2411.00640
- **What it is:** Anthropic methodology paper on standard errors, clustering, paired comparisons, repeated sampling and power for LLM evals.
- **Key findings:**
  - SE = sqrt(Var(s)/n); bootstrap unnecessary absent complicated sampling. Cluster-adjusted SEs were 3.05x (DROP), 1.10x (RACE-H), 1.88x (MGSM) the naive ones.
  - Paired: SE_paired = sqrt(SE_A^2 + SE_B^2 - 2 SE_A SE_B Corr); with correlation 0.5 variance falls by a third; recommends reporting difference, its SE and correlation.
  - Repeated sampling K divides within-question variance by K; Var(K)/Var(1) = (1+2/K)/3 under uniform difficulty (K=2 cuts total variance by 1/3, K=4 by 1/2, K=6 by 5/9; never more than 2/3); pooling K x N answers as independent is wrong.
  - Power: n = (z_{alpha/2}+z_beta)^2 (omega^2 + sigma_A^2/K_A + sigma_B^2/K_B)/delta^2; omega^2=1/9, delta=3 points, 80% power, alpha=.05 gives n of about 969; with n=198, K from 1 to 10 lowers minimum detectable effect from 13.2% to 7.5%.
  - Paired differences; MDE about 2.8 standard errors at 80% power; worked example ~969 questions for a 3-point gap; repeated runs shrink only within-question variance by at most two-thirds; clustered SEs up to 3.05x naive.
  - **Notes disagree:** Fictional HumanEval example has 86.7 vs 87.7 inconsistency (flagged by fetch tool, not confirmed).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Our 90-question held-out run had minimum detectable effect of about 8.3 points; a 3.6-point gap needs about 480 questions; the pre-registered graph bar had about 50% power at a true +10.
  - Questions are clustered by source chat, so compute a cluster bootstrap; repeats (K=3-4) are cheap power but new questions are the main lever.
  - Held-out MDE about 8.3 points (internal); next eval needs ~250 fresh questions.
- **Use in our paper:** methodology we follow (paired SEs, clustering, power)

**[thakur2024judging] Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges.** Thakur et al.. arXiv 2406.12624 (v1 Jun 2024, v6 Aug 2025). https://arxiv.org/abs/2406.12624
- **What it is:** Study of 13 judge models on 400 TriviaQA questions graded against 3 human annotators.
- **Key findings:**
  - Human-human Scott's pi 96.2 (98.52% raw agreement); best judges (GPT-4 Turbo, Llama-3 70B, Llama-3.1 70B) reach pi in the high 80s; Llama-3 70B about 8 points behind humans.
  - Llama-3 8B has pi 59 with over 80% raw agreement; judges with pi above 80 still assign scores up to 5 points off human scores; over 90% raw agreement can be more than 10 points off.
  - Leniency: P(marking correct when criteria not met) well above 0.5 for most judges, e.g. Llama-2-70B 0.99, Gemma-2B and Mistral-7B 0.87.
  - Small judges sensitive to reference order; some accept dummy answers like 'Yes'/'Sure'.
  - Ranking is robust (Spearman rho 0.98-0.99 for Contains, Mistral-7B, GPT-4 Turbo) but scoring is not; recommend Scott's pi over Cohen's kappa and over raw agreement.
  - Best judges chance-corrected agreement (Scott's pi) in the high 80s vs 96.2 among humans; >90% raw agreement still mis-scored by more than 10 points; judges marked non-meeting answers correct well over half the time (up to 0.99); weak judges still ranked systems almost perfectly (Spearman 0.98-0.99).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Report chance-corrected agreement and score offsets, add negative controls (empty, 'Yes', wrong-project, one-wrong-fact), and prefer paired differences to absolute scores.
  - Judges rank well, score badly; report pi not raw agreement.
- **Use in our paper:** methodology we follow (negative controls, chance-corrected agreement)

**[haldar2025rating] Rating Roulette: Self-Inconsistency in LLM-As-A-Judge Frameworks.** Haldar and Hockenmaier. Findings of EMNLP 2025; arXiv 2510.27106. https://arxiv.org/abs/2510.27106
- **What it is:** Study of intra-rater reliability of LLM judges across identical runs.
- **Key findings:**
  - LLM judges have low intra-rater reliability, 'almost arbitrary in the worst case'; Qwen 3 more consistent than Llama 3.1 but often below standard thresholds.
  - Turning off sampling to force identical ratings hurts agreement with humans.
  - Single-run judgments without consistency metrics 'can be misleading'; structured prompting with explicit guidelines improved consistency and human alignment.
  - Numeric reliability coefficients not obtained.
  - Identical judge runs disagree with themselves; forcing temperature 0 lowers agreement with humans.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Supports majority-of-3 judging and reporting judge self-disagreement (5/40) with every result.
  - Majority-of-3 judges used.
- **Use in our paper:** methodology we follow

**[locomoaudit2025] LoCoMo audit: 6.4% of the answer key is wrong and the judge is lenient.** Penfield Labs (dial481/locomo-audit). GitHub repo and write-up, 2026. https://github.com/dial481/locomo-audit
- **What it is:** A community audit of the public LoCoMo release that counts wrong golden answers and tests how lenient the standard LLM judge is.
- **Key findings:**
  - 99 of 1,540 golden answers wrong (6.4%), capping the achievable score at 93.57%; 57 further issues affect only evidence citations (search summary).
  - Judge (same setup as the original evaluation; gpt-4o-mini per the write-up, search summary) accepted 62.81% of deliberately vague but on-topic wrong answers and 10.61% of specific wrong ones ('6x leniency'); notes.md says up to 63%.
  - Full context with GPT-4.1-mini and a chain-of-thought answer prompt scores 92.62%, above EverMemOS's claimed 92.32%; EverMemOS claims 92.32% but third parties report 38.38% (EverMemOS issue #73).
  - 6.4% of golden answers wrong (caps honest scores near 93.6%); LLM judge accepted 62.81% of deliberately vague wrong answers; an EverMemOS 92.32% claim reproduced at 38.38%.
  - 99 of 1,540 answer-key items wrong (6.4%); gpt-4o-mini judge accepted 62.81% of vague but wrong answers.
  - EverMemOS 92.32% LoCoMo claim vs 38.38% by third parties; auditors reportedly tied to a competing project.
  - **Notes disagree:** Auditors are reportedly tied to a competing memory project (search summary); no independent replication found. benchmarks_findings gives 62.81%, notes.md 'up to 63%' (consistent).
  - **Notes disagree:** Possible conflict of interest per the report.
  - **Notes disagree:** EverMemOS 92.32% (vendor) vs 38.38% (third parties).
- **Evidence level:** disputed
- **What we learned for CORTEX:**
  - Motivates planting wrong-answer controls in our judge validation and reporting judge flip rates.
  - Shows answer prompt and reader move scores as much as memory design.
  - Judges accept vague wrong answers; CORTEX uses negative controls.
  - Motivates reporting judge flip rate and planted-wrong acceptance.
- **Use in our paper:** methodology we follow (planted wrong-answer controls)

**[zheng2023judging] Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena.** Zheng et al.. NeurIPS 2023 Datasets and Benchmarks; arXiv 2306.05685. https://arxiv.org/abs/2306.05685
- **What it is:** Introduces MT-Bench and Chatbot Arena and studies strong LLMs as judges.
- **Key findings:**
  - Strong judges such as GPT-4 reach over 80% agreement with human preferences, the same level as between humans.
  - Documents position bias, verbosity bias, self-enhancement bias and limited reasoning ability (exact numbers not retrieved; abstract only).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Judge biases motivate identical judge configuration across arms and negative controls.
- **Use in our paper:** methodology we follow (judge validation)

**[checkeval2024checkeval] CheckEval: Robust Evaluation Framework using Large Language Model via Checklist.** CheckEval authors (first author not given in notes). arXiv 2403.18771, 2024. https://arxiv.org/abs/2403.18771
- **What it is:** Decomposed boolean checklists for LLM evaluation.
- **Key findings:**
  - Raised average agreement across evaluator models by 0.45 and reduced score variance; criticises holistic scoring for lacking clear decision criteria; measures judge-judge consistency, not human agreement.
  - Checklists raise consistency between judges.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Supports checklist (per-fact) grading consistency; no human-labelled memory-QA head-to-head exists.
  - Same.
- **Use in our paper:** methodology we follow

**[kim2024fables] FABLES: evaluating faithfulness and content selection in book-length summarization.** Kim et al.. arXiv 2404.01261, 2024. https://arxiv.org/abs/2404.01261
- **What it is:** Human annotation study of faithfulness and omission in book-length LLM summaries.
- **Key findings:**
  - Summaries over-emphasise events towards the end of the book.
  - No LLM faithfulness rater correlates strongly with human annotations, especially for detecting unfaithful claims; gives a typology of omission errors.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Reason to use LLM completeness checks (easier direction) not faithfulness judgments for the summary-vs-source diff.
- **Use in our paper:** methodology we follow (judge limitations)

**[mempalace2026] Vendor LongMemEval/LoCoMo score controversies 2025-2026 (Honcho, EverMemOS, MemPalace, Supermemory ASMR).** Various. Vendor posts, GitHub issues and arXiv audits, 2025-2026. https://github.com/MemPalace/mempalace/issues/29
- **What it is:** Practitioner disputes over headline scores: vendor results converged at 90-99% and disputes concern configuration (adversarial questions, top-k covering the whole conversation, reader, judge).
- **Key findings:**
  - Honcho 90.4% LongMemEval-S and 89.9% LoCoMo; a third-party re-score says it reproduces but the like-for-like LoCoMo lead is only 6.3 points over Haiku alone (baseline included 446 adversarial questions Honcho's run did not).
  - EverMemOS LoCoMo 92.3% per press release; EvalMem re-run found a judge swap moved scores by at most 0.6 points; some teams reportedly could not reproduce.
  - MemPalace's 100% LoCoMo used top_k=50, the whole conversation.
  - Supermemory ASMR ~99% on LongMemEval-S (experimental; critics cite ~12 agents per question and a weak ~60% full-context baseline); vendor post could not be opened.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Headline scores are not informative; publish fixed k, fixed reader and judge, raw outputs, and include adversarial and abstention categories.
- **Use in our paper:** contrast / methodology we follow

**[saadfalcon2023ares] ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems.** Saad-Falcon et al.. arXiv 2311.09476, Nov 2023. https://arxiv.org/abs/2311.09476
- **What it is:** Fine-tuned lightweight judges plus a human-annotated validation set with prediction-powered inference for confidence intervals.
- **Key findings:**
  - Validation set of 150 or more datapoints used with PPI gives confidence intervals for RAG scores.
  - A survey claim that ARES is '25.9% more accurate' than RAGAS was seen in a search summary only and not checked.
  - About 150 human-graded answers used for calibration.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - A hand-labelled ~150-answer set would give bias-corrected accuracy and a real judge-vs-human pi for our evaluation.
  - Calibrate the judge on ~150 human labels.
- **Use in our paper:** methodology we follow (human calibration, planned)

**[salemi2024erag] Evaluating Retrieval Quality in Retrieval-Augmented Generation (eRAG).** Salemi and Zamani. arXiv 2404.13781, Apr 2024. https://arxiv.org/abs/2404.13781
- **What it is:** Scores each retrieved document by feeding it alone to the RAG LLM and checking against ground truth, then aggregating with ranking metrics.
- **Key findings:**
  - Kendall tau correlation with end-to-end RAG performance improves by 0.168-0.494 over baselines, using up to 50x less GPU memory.
  - Tracked end-to-end quality better than relevance labels (Kendall tau up 0.168-0.494).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - An eRAG-style single-record test would show which stored records are useful, better aligned with answer accuracy than gold-source retrieval.
  - Judge-free retrieval metrics only partly carry to accuracy.
- **Use in our paper:** methodology we follow (planned per-record utility check)

**[song2024finesure] FineSurE: fine-grained summarization evaluation using LLMs.** Song et al.. arXiv 2407.00908, 2024. https://arxiv.org/abs/2407.00908
- **What it is:** LLM-based fine-grained evaluator scoring faithfulness and completeness by key-fact alignment.
- **Key findings:**
  - Beats NLI-, QA- and LLM-based state of the art, especially on completeness and conciseness.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Completeness checking is the easier direction for LLMs; basis for the background Haiku tier-3 diff.
- **Use in our paper:** method we build on (completeness check)

**[tick2024checklists] TICK: Generated Checklists Improve LLM Evaluation and Generation.** TICK authors (first author not given in notes). NeurIPS 2024; arXiv 2410.03608. https://arxiv.org/abs/2410.03608
- **What it is:** Judge generates instruction-specific yes/no checklists and answers them.
- **Key findings:**
  - Exact agreement between LLM judgments and human preferences rose from 46.4% to 52.2% compared with direct scoring (GPT-4o judge, internal dataset).
  - Decomposed checklists raise agreement with humans 46.4% to 52.2%.
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Supports per-fact checklist grading in our judge.
  - Per-fact grading follows checklists.
- **Use in our paper:** methodology we follow (checklist grading)

**[urbano2019statistical] Statistical Significance Testing in Information Retrieval: An Empirical Analysis of Type I, Type II and Type III Errors.** Urbano, Lima and Hanjalic. SIGIR 2019; arXiv 1905.11096. https://arxiv.org/abs/1905.11096
- **What it is:** Simulation study of significance tests on TREC data (over 500 million p-values).
- **Key findings:**
  - t-test and permutation test keep Type I error at alpha and behave almost identically; t-test is the top recommendation.
  - Bootstrap-shift test shows systematic bias towards small p-values; Wilcoxon and sign tests should be discontinued as unreliable.
  - Type III errors reach about 2% for small topic sets.
  - Recommends paired t-test or permutation test; bootstrap-shift test biased toward small p at small samples.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Report a paired t-test or exact permutation test beside our paired bootstrap CI; disagreement at n=90 would be a red flag.
  - Report t-test beside bootstrap.
- **Use in our paper:** methodology we follow (paired t-test)

**[zhang2024gsm1k] A Careful Examination of Large Language Model Performance on Grade School Arithmetic (GSM1k).** Zhang et al.. arXiv 2405.00332 (May 2024, v4 Nov 2024). https://arxiv.org/abs/2405.00332
- **What it is:** Freshly written GSM8k-mirroring set used to detect benchmark contamination.
- **Key findings:**
  - Leading LLMs drop by up to 8% on GSM1k vs GSM8k with systematic overfitting across model families.
  - Probability of generating GSM8k examples correlates with the GSM8k-GSM1k gap (Spearman r^2 = 0.36).
  - Accuracy drops of up to 8%.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Repeated tuning on one held-out set can inflate results by amounts larger than the gaps we resolve; use fresh and time-split question sets.
  - Fresh questions are the scarcest resource.
- **Use in our paper:** methodology we follow (fresh held-out sets)

**[es2023ragas] RAGAS: Automated Evaluation of Retrieval Augmented Generation.** Es et al.. arXiv 2309.15217, Sep 2023. https://arxiv.org/abs/2309.15217
- **What it is:** Reference-free LLM metrics (faithfulness, answer relevance, context relevance) validated on WikiEval.
- **Key findings:**
  - Faithfulness highly accurate; answer relevance lower since candidate answers differ subtly (exact figures not re-verified).
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Reference-free metrics; we use reference-based per-fact grading and judge-free retrieval metrics instead.
- **Use in our paper:** contrast or negative result: reference-free metrics

**[tang2024minicheck] MiniCheck: efficient fact-checking of LLMs on grounding documents.** Tang et al.. arXiv 2404.10774, 2024. https://arxiv.org/abs/2404.10774
- **What it is:** Small fact-checkers trained for grounding checks.
- **Key findings:**
  - GPT-4-level performance at 400x lower cost; MiniCheck-FT5 (770M parameters) reaches GPT-4 accuracy on LLM-AggreFact.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Needs PyTorch; CPU time for hundreds of claims unmeasured; kept off the live path.
- **Use in our paper:** method we build on (candidate, not adopted)

**[zhang2021lite2pyramid] Lite2Pyramid / Lite3Pyramid: NLI-based Pyramid evaluation of summaries.** Zhang and Bansal. arXiv 2109.11503, 2021. https://arxiv.org/abs/2109.11503
- **What it is:** Keeps human-written Summary Content Units and replaces human presence judgement with an NLI model; Lite3Pyramid extracts units by semantic role labelling.
- **Key findings:**
  - Best summary-level correlation with humans among 15 metrics.
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Template for diffing summary against source; needs PyTorch and unmeasured CPU time, kept off the live path.
- **Use in our paper:** method we build on (research-grade option)

**[mem0_nd_readbench] How to read memory benchmarks.** Mem0. Mem0 library page (undated in notes). https://mem0.ai/library/agent-memory/how-to-read-memory-benchmarks
- **What it is:** Vendor explainer on reading memory benchmark numbers.
- **Key findings:**
  - Mem0 claims 70.1% pass rate and 0.641 average score on BEAM 1M and warns the often-quoted 64.1 is the average, not the pass rate (search summary).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Metric confusion (pass rate vs average) is a reporting risk we avoid by publishing per-category numbers.
- **Use in our paper:** methodology we follow (metric definition care)


## 9. Cognitive science and IR foundations

**[coala2024] Cognitive Architectures for Language Agents (CoALA).** Sumers, Yao, Narasimhan and Griffiths. TMLR 2024, arXiv 2309.02427. https://arxiv.org/abs/2309.02427
- **What it is:** Framework of working, episodic, semantic and procedural memory with retrieval, reasoning and learning actions.
- **Key findings:**
  - Writing procedural memory is significantly riskier than episodic/semantic; modifying and deleting memory understudied; retrieval-procedure updates not studied
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Never auto-write procedural memory; map CORTEX stores to CoALA.
- **Use in our paper:** methodology we follow

**[andersen2006forwardpush] Local graph partitioning using PageRank vectors (forward push).** Andersen, Chung and Lang. FOCS 2006 (venue/year not in notes; per common citation). no URL in notes
- **What it is:** Local approximate Personalized PageRank algorithm (forward push) cited by name as Andersen-Chung-Lang.
- **Key findings:**
  - Notes' local measurement (internal, synthetic graph, damping 0.5): forward push 0.3-0.6 ms at eps=1e-4 and ~23-28 ms at eps=1e-6, independent of graph size, vs 258-1178 ms for full power iteration at 10k-30k nodes.
  - **Notes disagree:** Citation details are not in the notes; title/venue/year added from the common citation and need verification.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Makes PPR affordable in pure Python at query time (cost independent of graph size).
- **Use in our paper:** method we build on (forward push PPR)

**[anderson1991rational] Reflections of the environment in memory.** Anderson and Schooler. Psychological Science, 1991. https://www.psychologicalscience.org/journals/psychological-science/j.1467-9280.1991.tb00174.x/
- **What it is:** Rational analysis: memory availability tracks frequency, recency and pattern of exposures.
- **Key findings:**
  - Need probability falls as a power function of time since last use (NYT headlines, parental speech, email); 99% variance for NYT data reported by a citing paper (secondary)
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Principled basis for base-level activation as ranking prior.
- **Use in our paper:** methodology we follow

**[mattar2018replay] Prioritized memory access explains planning and hippocampal replay.** Mattar and Daw. Nature Neuroscience, 2018 (PMC6203620). https://pmc.ncbi.nlm.nih.gov/articles/PMC6203620
- **What it is:** Replay priority is gain times need: need is expected future occupancy, gain is the value of propagating new information backward.
- **Key findings:**
  - Rule gain x need for which memory to access.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Basis for the gain x need scheduler for the limited Haiku budget (H4); untested for LLM memory.
- **Use in our paper:** method we build on (scheduler rule)

**[memorybank2023] MemoryBank: Enhancing Large Language Models with Long-Term Memory.** Zhong et al.. arXiv 2305.10250, 2023. https://arxiv.org/abs/2305.10250
- **What it is:** Memory mechanism for LLM companions with an Ebbinghaus-style forgetting curve and daily summaries/user portrait.
- **Key findings:**
  - Retention R = e^(-t/S); S starts at 1 and increases by 1 per recall while t resets to 0.
  - Authors call it 'an exploratory and highly simplified memory updating model'.
  - Evaluation: 194 hand-written probing questions (97 English, 97 Chinese) over 10 days of ChatGPT-simulated chats with 15 virtual users, three base LLMs.
  - No ablation isolates the forgetting mechanism's effect on recall.
  - Authors call it an exploratory and highly simplified model; no experiment isolates the curve.
  - Authors call it exploratory and highly simplified; never ablated
- **Evidence level:** independent; self-reported
- **What we learned for CORTEX:**
  - Decay never shown to help factual recall; we use explicit validity (supersession) rather than age, with recency only as tie-breaker.
  - Time decay has no supporting ablation.
  - No controlled evidence for decay.
- **Use in our paper:** contrast or negative result: unablated decay

**[baldassano2017discovering] Discovering event structure in continuous narrative perception and memory.** Baldassano et al.. Neuron, 2017. https://hassonlab.princeton.edu/sites/g/files/toruqf3591/files/documents/Baldassano_et_al_Neuron_2017.pdf
- **What it is:** A hidden Markov model finds event boundaries as shifts between stable brain-activity patterns while viewers watch Sherlock.
- **Key findings:**
  - Timescales are nested: high-order regions track events of about a minute.
  - Hippocampal activity at the end of an event predicts how strongly it is reinstated at recall.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Supports nested-timescale episodes (episode within chat within milestone).
- **Use in our paper:** method we build on (cognitive grounding)

**[kumaran2016cls] What learning systems do intelligent agents need? Complementary learning systems theory updated.** Kumaran, Hassabis and McClelland. Trends in Cognitive Sciences, 2016. https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf
- **What it is:** Agents need a fast instance store (hippocampus) and a slow structured learner (neocortex) linked by replay.
- **Key findings:**
  - Recurrent activation of multiple memories in the instance system can discover links between experiences.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Raw archive as fast store, records and cards as slow store.
- **Use in our paper:** method we build on (cognitive grounding)

**[pensyve2026actr] pensyve-core ACT-R activation implementation.** pensyve. docs.rs. https://docs.rs/crate/pensyve-core/1.2.0/source/src/activation.rs
- **What it is:** Implementation of ACT-R base-level activation B = ln(sum (t-t_k)^(-d)), d=0.5.
- **Key findings:**
  - Rewards recency and frequency of use
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Source for the cheap ACT-R ranking prior (U3).
- **Use in our paper:** method we build on

**[srsbenchmark2026] srs-benchmark (open-spaced-repetition).** open-spaced-repetition. GitHub benchmark. https://github.com/open-spaced-repetition/srs-benchmark
- **What it is:** Benchmark of memory-scheduling models on human Anki data (9,999 collections, about 350M reviews).
- **Key findings:**
  - Log loss (lower better): FSRS-7 0.3370; FSRS-6 0.3460 (AUC 0.7034); FSRS-4.5 0.3625; ACT-R 0.4033 (AUC 0.5225); HLR 0.4694; GRU 0.3328; LSTM 0.3332; constant 0.3945; no SM-2 or Ebbinghaus row
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - FSRS advantage is on human flashcards, a different target; not adopted.
- **Use in our paper:** contrast

**[zacks2007event] Event perception: a mind-brain perspective.** Zacks et al.. Psychological Bulletin, 2007 (PMC2263140). https://pmc.ncbi.nlm.nih.gov/articles/PMC2263140
- **What it is:** Event Segmentation Theory: people predict what comes next; rising prediction error resets the event model, and the reset is the boundary.
- **Key findings:**
  - Updating at boundaries strengthens long-term encoding (read through a search summary, not the original).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Cognitive grounding for boundary-based episodes; the prediction-error trigger is contested.
- **Use in our paper:** method we build on (cognitive grounding)

**[actrprimer2024] ACT-R primer.** not given in notes. arXiv 2410.18055, 2024. https://arxiv.org/pdf/2410.18055
- **What it is:** Primer on ACT-R; utility update with different sign convention.
- **Key findings:**
  - No numbers
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Sign convention conflict.
- **Use in our paper:** contrast

**[fsrsagent2026blogs] FSRS applied to agent memory (dev.to and MCP server pages).** community authors. dev.to / mcpmarket, 2026. https://dev.to/zanfiel/i-replaced-exponential-decay-with-spaced-repetition-in-my-ai-memory-server-51dc
- **What it is:** Open-source projects and blogs applying FSRS to agent memory.
- **Key findings:**
  - Self-reported or anecdotal; no peer-reviewed study
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - No evidence for FSRS in agent memory.
- **Use in our paper:** contrast

**[futhgar2026actrdecay] Eviction without deletion: ACT-R decay policy for agent memory.** futhgar (blog). dev.to, 2026. https://dev.to/futhgar/eviction-without-deletion-running-an-act-r-decay-policy-for-agent-memory-36hi
- **What it is:** Practitioner blog on ACT-R decay for agent memory.
- **Key findings:**
  - Policy counts only use, not retrieval: "retrieval is cheap and noisy; use is the agent voting with its behavior"
- **Evidence level:** self-reported
- **What we learned for CORTEX:**
  - Reinforce on use, not retrieval.
- **Use in our paper:** method we build on

**[honda2025actr] ACT-R activation combined with cosine similarity (HAI 2025).** Honda et al.. HAI 2025 (not retrieved). https://dlewissandy.github.io/teaparty/systems/human-proxy/act-r/memory/
- **What it is:** Reportedly combines ACT-R activation with cosine similarity; paper not retrieved, known via teaparty docs.
- **Key findings:**
  - No numbers retrieved
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Only prior art for ACT-R plus similarity ranking.
- **Use in our paper:** contrast / prior art

**[kurby2008segmentation] Segmentation in the perception and memory of events.** Kurby and Zacks. Trends in Cognitive Sciences, 2008. https://www.gvsu.edu/cms4/asset/92386C7F-BF75-96ED-67D9FAA81701D122/kurby__zacks_2008.pdf
- **What it is:** Review of event segmentation and its effects on memory.
- **Key findings:**
  - Cited with Zacks et al. 2007 for the claim that updating at boundaries strengthens encoding.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Cognitive foundation for episodes.
- **Use in our paper:** method we build on (cognitive grounding)

**[llmagentssurvey2026cogarch] LLM agents survey: cognitive architectures.** survey site authors. survey site. https://llm-agents-survey.github.io/cognitive-architectures.html
- **What it is:** Argues a flat vector store lacks ACT-R spreading activation and forgetting.
- **Key findings:**
  - Claim only
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Weak support.
- **Use in our paper:** contrast

**[pupillo2023prediction] Prediction errors at encoding and later recognition.** Pupillo et al.. PMC 2023 (abstract-level). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10226026/
- **What it is:** Neuroscience study of prediction error at encoding.
- **Key findings:**
  - Prediction errors predicted later recognition; direction depended on whether the prediction was correct
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Motivation only.
- **Use in our paper:** contrast / motivation

**[pythonactr2026utility] Python ACT-R simple utility learning.** Python ACT-R docs. Python ACT-R site. https://sites.google.com/site/pythonactr/3-sub-symbolic-system/6-simple-utility-learning
- **What it is:** ACT-R utility update.
- **Key findings:**
  - U_i(n)=U_i(n-1)+alpha[R_i(n)-U_i(n-1)], alpha default 0.2, reward discounted by elapsed time
  - **Notes disagree:** A 2024 primer (arXiv 2410.18055) writes the update with a different sign convention; reference manual not checked.
- **Evidence level:** independent
- **What we learned for CORTEX:**
  - Same delta rule as MemRL.
- **Use in our paper:** method we build on

**[quent2021novelty] Novelty and memory review (PIMMS).** Quent et al.. 2021 (abstract-level). https://www.mrc-cbu.cam.ac.uk/wp-content/uploads/www/sites/3/2021/01/QuentEtAl_NLM_21_novelty_review.pdf
- **What it is:** Review using predictive coding to reconcile findings on novelty and memory.
- **Key findings:**
  - Abstract-level only
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Motivation only.
- **Use in our paper:** contrast / motivation

**[shim0000boundaries] Shim, Mugisho, Davachi and Baldassano: event boundaries and working memory.** Shim, Mugisho, Davachi and Baldassano. eScholarship preprint (year not stated in notes). https://escholarship.org/content/qt6wj4f5jq/qt6wj4f5jq.pdf
- **What it is:** Ties event boundaries to working-memory dynamics rather than prediction error.
- **Key findings:**
  - Search-summary attribution only; not opened.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Alternative account of boundaries; we use proxies, not prediction error, so the dispute is not decisive.
- **Use in our paper:** contrast or negative result

**[swallow0000boundaries] Swallow, Zacks and Abrams: event boundaries and memory encoding.** Swallow, Zacks and Abrams. APA supplemental a0022160 (year not stated in notes). https://supp.apa.org/psycarticles/supplemental/a0022160/swallow_zacks_abrams_fixed_wdeletions.pdf
- **What it is:** Study of memory for items encoded near event boundaries.
- **Key findings:**
  - Items encoded just after boundaries were remembered worse, with contextual certainty the better predictor (search-summary attribution, not opened).
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Contests the claim that prediction error is the boundary trigger.
- **Use in our paper:** contrast or negative result

**[ttte2e2025] TTT-E2E test-time training.** TTT-E2E authors. arXiv 2512.23675, 2025. https://arxiv.org/pdf/2512.23675
- **What it is:** Test-time training giving 3B models constant inference latency.
- **Key findings:**
  - 2.7x faster than full attention at 128K; needle-in-a-haystack at 128K 6% vs 99% for a vanilla transformer. Via VentureBeat and arXiv snippet.
- **Evidence level:** secondary-only (secondary-only, verify before citing)
- **What we learned for CORTEX:**
  - Compression into weights loses exact recall, supporting a raw archive.
- **Use in our paper:** contrast
