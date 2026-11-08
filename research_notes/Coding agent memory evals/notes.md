# Memory evals that discriminate between methods (research notes, 2026-11-07)

Method: web search + fetch of arXiv HTML/abstract pages and project pages. Pages fetched through a summarising tool, so quoted numbers are as extracted; items marked (unverified) were not checked against the paper table. Several pages were truncated (noted).

## A. Coding-agent memory / long-horizon benchmarks

### VibeMemBench (arXiv 2609.23570, Sep 2026, CC BY 4.0) - most relevant design for "does memory change repo outcomes"
- 111 executable coding targets from 90 SWE-rebench V2 repos (56 Python), plus 3,634 history trajectories. Each target run memory-off vs memory-on, same agent/tools/sandbox/budget; only memory condition changes. Success = tests pass (no LLM judge). 4 seeds/condition (444 runs per condition).
- Targets kept only if injecting distilled experience improved outcome in a reference setting (selection bias, authors admit; optimistic 43.2% -> 78.6%).
- Arms: frozen verified experience (oracle-ish), irrelevant-text control, Mem0, SimpleMem, MemoryOS, A-MEM (each retrieves ONE top record). No grep / notes / BM25 arm.
- Results: oracle experience +0.0 to +4.5 pp over memory-off on 5 solvers (open models: deepseek-v4-pro, glm-5, kimi-k2.7-code, qwen3.8-max...), ALL 95% CIs cross zero. Real memory systems: 11 of 12 pairings <= memory-off; Mem0 on glm-5 -5.5 pp (CI [-10.6,-0.5]). Net loss of 127 resolved seeds over 1,332 pairings. 69% of failures = "form degradation" (transcript volume / instruction pollution), only 16% coverage misses.
- Lessons: irrelevant memory also hurts (-0.7 to -3.4); negative transfer must be measured; effect sign depends on solver strength; 111 targets cannot separate +4 pp from 0. Attribution-label kappa 0.24-0.35 (weak).
- Data/code: github.com/AlibabaResearch/DAMO-ConvAI (VibeMemBench). Heavy to adapt (SWE-style Docker per target, own trajectories, not Claude Code).
- Self-reported; very new; no replication.

### Agent Memory Bench (AMB) - GiulioDER/agent-memory-bench (Apache-2.0), page https://gde05-agent-memory-bench.static.hf.space/index.html
- Preregistered, execution-graded: real Claude Code sessions in real repos where success depends on something learned in an earlier session. 34 tasks, each with a "naive" reference that must FAIL and an "informed" reference that must PASS (asserted in CI). 3 tasks need combining two sessions.
- Arms: bare, placebo, claude_md (main honest baseline), protocol, fs_grep, recall, mempalace, recall_prefetch (oracle_memory excluded). Each memory product via its own Claude Code plugin/MCP/hooks. All adapters ingest same recorded session transcripts. Admission gate drops cells where treatment can't be proven applied; intention-to-treat column; timeouts count, no retries; deltas below preregistered minimum effect = noise; harm suite (negative transfer, 73 task-conditions).
- NO results published yet (leaderboard empty; only bring-up). Corpus difficulty: on 4,900-doc feed bm25 hit@1 fell 0.485 -> 0.182, voyage hit@10 1.000 -> 0.879 (scaling distractors does separate retrievers).
- Caveat: built by authors of competitor `recall`; discloses it. Arm count differs between pages (8 vs 6). Closest in spirit to the user's setup (Claude Code + fs_grep arm + CLAUDE.md baseline); design is worth copying even if numbers don't exist yet.

### LongMemCode (ArgosBrain, Apr 2026; https://argosbrain-site.pages.dev/papers/longmemcode-benchmark)
- Retrieval component only, deterministic scoring, ~8,000 scenarios, 20 corpora (16 with full runs), 16 languages, real repos pinned to SHAs; categories Completion 28%, BugFix 18%, Refactor 10%...; exact_symbol/in_top_k/exact_set scoring, pass at 0.999.
- Kubernetes v1.32: ArgosBrain (structural) 99.16%, sbert-faiss 11.21%, grep-baseline 5.48%, Mem0 4.93%. Huge gaps, but SELF-REPORTED by vendor; ~60% of ground truth from SCIP (favours SCIP-ingesting systems); it is code symbol lookup, NOT cross-session decisions. Low relevance to chat-log memory; useful only as an example of "large gap" produced by a task that favours one structure.

### SWE-Bench-CL (arXiv 2507.00014, CC BY 4.0 paper; github.com/thomasjoshi/agents-never-forget)
- 8 Python repos, 273 tasks from SWE-Bench Verified in chronological order; FAISS memory of past attempts; metrics ACC, forgetting, forward/backward transfer, AULC, tool-use efficiency, CL-Score.
- Preliminary: pass rates < 8.5%, memory on par or slightly worse; authors say harness issues made conclusions impossible; no significance tests. Useful as a metric vocabulary only. Not a memory-of-decisions test.

### LoCoBench-Agent (arXiv 2511.13998, Salesforce; github.com/SalesforceAIResearch/LoCoBench-Agent)
- 8,000 scenarios, ~1,000 projects, 10 languages, 10K-1M token contexts, 8 tools, 6 models, 50 turn max, 60 min timeout, compression at 40/60/95% of context. 9 metrics.
- Only memory metric is Multi-Session Memory Retention (MMR), which is within-conversation turn coherence, not cross-session; MMR 0.32-0.37 for all models regardless of window. Other metrics clustered (comprehension 0.71-0.75). Little discrimination; judge procedure unclear. Low usefulness for our purpose.

### ContextBench (arXiv 2602.05892; github.com/EuniAI/contextbench; HF Contextbench/ContextBench)
- 1,136 issue tasks, 66 repos, 8 languages, human gold context; context recall/precision/F1 at file/block/line; compares 4 LLMs x 5 agents. Findings: scaffolding gives marginal retrieval gains; simple mini-SWE-agent (shell only) sometimes beats complex agents; line-F1 0.311-0.344 for all (secondary source). Relevant lesson: process-level retrieval metrics (gold evidence recall) are more sensitive than final pass rate. About code context, not past sessions.

### Others noted
- OctoBench (ACL 2026 main, aclanthology 2026.acl-long.269 - unverified, PDF unreadable): repository-grounded instruction/constraint following incl. memory state; scores process violations. Worth reading; not verified.
- LoCoMo-Plus (arXiv 2602.10715; github.com/xjtuleeyf/Locomo-Plus): implicit constraints, cue-trigger semantic disconnect (the later query shares no surface words with the earlier cue). Judge agreement with humans 0.80-0.82 (humans 0.90); judge swap shifts up to 3.3 pts. See section B.
- ImplicitMemBench (arXiv 2604.08064): 300 items, 17 models, best 65.3%, humans 100%; memory-augmented agents +3.9/+2.3/-2.1 over backbone (inconsistent).
- "Are We Ready For An Agent-Native Memory System?" (arXiv 2606.24775; github.com/OpenDataBox/MemoryData): 12 memory systems + 2 baselines, 5 workloads, 11 datasets; "no single architecture wins everywhere"; hybrid/graph more stable (summary, unverified numbers). A ready testbed.
- Community "agent breaks its own earlier decision mid-session" benchmark (Reddit May 2026): informal, unvalidated. The commonly cited failure: rule retrieved correctly, violated three edits later.
- I did NOT find a published benchmark that tests rejected approaches / proactive surfacing of past decisions in coding sessions. The user's task-scenario idea is a gap, not a duplicate.
- Agent Workflow Memory, SWE-agent memory ablations, MemoryOS etc: not examined in depth (no discriminating evidence gathered).

## B. General conversational memory benchmarks

### LongMemEval (arXiv 2410.10813, ICLR 2025; github.com/xiaowu0162/LongMemEval; code MIT, data MIT planned)
- 500 questions, 7 types (single-session user/assistant/preference, multi-session, knowledge update, temporal reasoning, abstention incl. 30 false-premise). _S ~115k tokens (~50 sessions); _M 500 sessions ~1.5M tokens. Judge GPT-4o, >97% agreement with human experts (authors' number).
- Gaps: long-context LLMs lose 30-66% vs oracle-evidence input (GPT-4o 0.870 -> 0.606; Llama-3.1-70B 0.744 -> 0.334). Commercial: ChatGPT 0.577, Coze 0.330 vs offline reading 0.918 (97-q subset, 3-6 sessions).
- Retriever table (Session R@5, K=V): BM25 0.634, Contriever 0.723, Stella-1.5B 0.720; round-level R@5: BM25 0.472, Contriever 0.589, Stella 0.660. Fact-augmented keys (K=V+fact): BM25 0.683 (session), 0.554 (round): +5 to +8 pts for BM25; avg +9.4% recall / +5.4% accuracy. End-to-end _M, GPT-4o top-10: round K=V 0.670, +fact 0.720. Time-aware query expansion +6.8 to +11.3 recall. Chain-of-Note+JSON reader ~+10 under oracle retrieval.
- Takeaway: retrieval method gaps are about 5-15 points in recall, reading strategy about 10 points; per-type breakdown (knowledge-update, temporal) is where methods differ, but I did not get the per-type tables.

### "Is Grep All You Need?" (arXiv 2605.15184, May 2026) - directly on your question
- 116-question LongMemEval-S subset; agents Claude Code, Codex CLI, Gemini CLI + custom harness; grep vs vector; inline vs file-based delivery; GPT-4o judge.
- Inline grep beat inline vector in all 10 harness-model pairs, e.g. Opus-4.6/Chronos 93.1 vs 83.6; GPT-5.4/Codex 93.1 vs 75.9; Flash-Lite/Chronos 86.2 vs 62.9; Haiku-4.5/Claude Code 55.2 vs 44.0. File-based ("programmatic") delivery reversed it in 5/10 pairs (Codex GPT-5.4: grep 93.1 -> 55.2).
- Harness effect ~ retriever effect: Opus inline grep 93.1 (Chronos) vs 76.7 (Claude Code). Full haystack (39-66 sessions): Claude Code Opus grep 94.0 vs vector 72.4; Haiku 81.9 vs 44.0; but Gemini CLI Pro favours vector (78.5 vs 89.7). Session-limit scaling is non-monotone (Opus grep peaks at s20: 90.5, s30: 85.3), i.e. noise ~ 5 pts.
- Not reported: tool-call budgets, token cost, code links. Authors do not claim grep generally wins. Tiny n (116) so single-cell differences < ~8 pts are noise.

### MemoryAgentBench (arXiv 2507.05257, ICLR 2026; github.com/HUST-AI-HYZ/MemoryAgentBench; HF ai-hyz/MemoryAgentBench; MIT code, CC BY 4.0 data stated)
- 4 competencies: Accurate Retrieval, Test-Time Learning, Long-Range Understanding, Selective Forgetting (conflict resolution; FactConsolidation single/multi-hop built on counterfactual edit pairs). 2,071 questions, contexts 103K-1.44M tokens, fed incrementally. Accuracy/Recall@5/F1.
- Averages (AR / TTL / LRU / SF / Overall): BM25 60.5/44.5/35.6/25.5/41.5; Text-Embed-3-Small 53.8/42.7/36.3/15.5/37.1; Qwen3-Emb-4B 54.7/45.1/37.0/16.0/38.2; Contriever 33.9/29.8/29.8/12.5/29.8; GPT-4o 58.1/50.0/54.9/32.5/48.8; Claude-3.7-Sonnet long-context 59.7/53.9/62.2/22.5/49.6; MemGPT 34.3/40.8/22.4/15.5/28.3; MIRIX 47.5/24.1/25.4/8.0/26.2.
- BM25 beats dense on AR (+6.7 over Text-Embed-3-Small), long-context wins LRU/TTL by 18-26 pts; ALL methods fail multi-hop conflict resolution (<=7%). SF is where everything collapses: no discrimination because floor effect. Authors note budget limited which agents they could run.
- Adaptable: yes, data is plain text contexts + QA; can be turned into a folder of chunks and run with claude -p. Contexts are huge (up to 1.4M tokens), cost is high.

### BEAM (arXiv 2510.27246, ICLR 2026; github.com/mohammadtavakoli78/BEAM)
- 100 conversations, 2,000 validated questions, 10 abilities (abstention, contradiction resolution, event ordering, info extraction, instruction following, knowledge update, multi-hop, preference following, summarization, temporal), tiers 100K/500K/1M/10M. Nugget-based LLM judge (0/0.5/1); Kendall tau for ordering. Human-validated questions; judge reliability not shown.
- Scores (Vanilla/RAG/LIGHT, Llama-4-Maverick): 100K .240/.323/.358; 1M .259/.307/.336; 10M .104/.249/.266. Qwen2.5-32B 10M .133/.211/.238. Gaps grow with scale: vanilla vs RAG +15 pts at 10M. LIGHT (method authors' own) +3.5 to +12.7%; Contradiction Resolution weakest for all; Abstention highest for all (easy -> low discrimination); largest relative gains Summarization (+160%) and Preference Following (+76%). Synthetic LLM-generated conversations (realism caveat).

### HaluMem (arXiv 2511.03506; github.com/MemTensor/HaluMem)
- Operation-level (extraction, update, QA); Medium and Long (>1M tokens) datasets, ~3.4-3.5k questions; tests Mem0, Supermemory, Memobase. Finding: extraction omissions/hallucinations propagate; I did not get per-system numbers. Useful for scoring the extractor separately from the QA.

### LoCoMo (Maharana et al. 2024) - saturated, disputed
- Audit (Penfield Labs / dial481/locomo-audit, community, not peer reviewed): 99 wrong answer-key items of 1,540 (6.4%; ceiling ~93.6%); gpt-4o-mini judge accepted up to 63% of intentionally wrong answers.
- Letta (self-reported, Aug 2025): plain file + grep/search_files/open agent with GPT-4o-mini = 74.0% vs Mem0 graph 68.5% (Mem0's own number; Mem0 has since claimed higher, unverified; Mem0/Zep numbers famously disputed).
- LoCoMo-Plus: same systems fall from 37-72 (LoCoMo) to 11-26 (Plus); gap 23-46 pts; RAG with text-embedding-large 15.55, Mem0 15.80, A-Mem 17.20, gemini-2.5-pro 26.06 - everything converges low (floor), so it ranks poorly even though it changes the task type.
- MemoryArena (arXiv 2602.16313, ICML 2026; memoryarena.github.io; license not seen): 701 task groups, ~4,850 subtasks, ~57 action steps, 5 domains (web shopping, group travel, progressive search, math, physics formal reasoning), interdependent subtasks across sessions. Success rate: long-context 0.09-0.19; external memory (Letta .14, Mem0 .13, Mirix .13); RAG BM25 .17, text-embedding-3-small .20, GraphRAG .17. Everything between .09 and .20: a floor effect; authors say agents near-saturated on LoCoMo do poorly here. Not coding.
- MemBench (arXiv 2506.21605, ACL Findings 2025; github.com/import-myself/Membench): factual vs reflective memory, participation vs observation, effectiveness/efficiency/capacity. Results not read.

## C. What the evidence says about discrimination

1. When the agent can search freely with a strong model, retrievers converge: LongMemEval/Claude Code runs vary 5-10 pts from harness and delivery mode alone, comparable to the retriever effect (2605.15184). Your "within a few points" result is the expected default.
2. Method gaps become large only when something is constrained or scaled:
   - Corpus size/distractors: BEAM vanilla vs RAG gap grows 0.24->0.10 vs 0.32->0.25 as 100K -> 10M; AMB bring-up: BM25 hit@1 0.485 -> 0.182 at 4,900 docs; MAB long-context vs RAG flips by competency.
   - Query-cue lexical disconnect (LoCoMo-Plus; your own finding that keyword collapses on low-overlap questions): dense/hybrid vs keyword. But LoCoMo-Plus shows a floor (everything 11-26).
   - Delivery path/budget: file-based vs inline delivery flips grep vs vector (2605.15184). One-record top-1 budget in VibeMemBench.
   - Knowledge update/contradiction: MAB conflict resolution <=7% multi-hop; BEAM contradiction resolution weakest. Floors again => report as headroom, not as discrimination, unless the method is built for supersession.
   - Behaviour (apply a constraint, do not re-propose a rejected option): only AMB/VibeMemBench-style paired designs measure it, and neither has published a decisive result yet.
3. Floor and ceiling effects ruin discrimination (MemoryArena .09-.20, LoCoMo-Plus 11-26, BEAM abstention high, LoCoMo saturated). Aim for a baseline accuracy around 40-70%.
4. Judges: LongMemEval GPT-4o 97% agreement with humans; LoCoMo-Plus judge 0.80-0.82 and backbone swap shifts up to 3.3 pts; LoCoMo judge accepts wrong answers up to 63% (audit); VibeMemBench label kappa 0.24-0.35. Prefer execution/deterministic checks (AMB, VibeMemBench, LongMemCode) or per-fact grading with reported flip rates.
5. Budget limits: only LoCoBench-Agent (50 turns, 60 min), MemoryArena (30 steps travel) and VibeMemBench (shared context budget; memory-side tokens not recorded; Mem0 budget curve 1-5 records) state them; MemoryAgentBench limited by cost. Almost nobody reports memory-side tokens - a metric opening for you.
6. Negative transfer: VibeMemBench shows irrelevant or voluminous memory lowers success (-0.7 to -5.5 pp; net -127 seeds): include a placebo/irrelevant-memory arm and a memory-off arm.

## D. Statistical power (my own calculation, not from a paper)
- Paired binary outcomes, McNemar-style. SE of paired difference ~ sqrt(p_d/n), p_d = discordant fraction. 80% power, alpha .05 two-sided: n ~ 7.85*p_d/delta^2.
  - p_d=0.25: delta=10 pts -> ~200 questions; delta=5 pts -> ~785.
  - p_d=0.15 (graded by deterministic checks): 10 pts -> ~120; 5 pts -> ~470.
  - p_d=0.35: 10 pts -> ~275; 5 pts -> ~1,100.
- Your own measurement: 15/40 questions flipped between two identical runs (p_d ~ .375 from noise). Repeats and 3-judge majorities cut that part of the variance; the question-sampling part needs more questions. Cluster by corpus/project (questions from one project are correlated), use paired bootstrap at question level (VibeMemBench: 10,000 resamples, target-level).
- Evidence from papers: VibeMemBench n=111 targets x 4 seeds gave CIs of about +/-5 pp and no significant result; 2605.15184 n=116 cannot resolve < 8 pts. So 80-100 questions per corpus only detects ~12-15 pt gaps.
- Cheaper gains in power: (a) pick items where methods disagree (adaptive/stratified selection, e.g. questions where grep and CORTEX differ on a pilot, but then use a fresh held-out set); (b) deterministic checks lower p_d; (c) multi-seed runs help noise, not question sampling; (d) many short items per project beat few long tasks.

## E. Methodology checklist for a decisive result (synthesis)
1. Fix the budget: max turns/tool calls and a cap on tokens read from memory; report accuracy vs tokens (curve) rather than a point. Include a "no memory" and a "placebo memory" arm.
2. Scale the corpus: same questions at 20 / 100 / 500+ sessions (distractors). Expect gaps to open at the large end (BEAM, AMB corpus-scale note).
3. Include low-lexical-overlap queries (LoCoMo-Plus style), vague/temporal references (LongMemEval temporal), knowledge-update with several superseding versions, and abstention with false premises (LongMemEval's 30).
4. Proactive tests: give a task whose correct solution depends on a past decision/rejection NOT mentioned in the prompt; score by deterministic check (diff touches/doesn't touch X, test that fails if rejected approach used), as in AMB's naive-fails/informed-passes pair design. Count violations/re-proposals and negative transfer.
5. Separate harness effects: same model, same harness, same delivery mode across arms (2605.15184 shows harness ~ retriever effect).
6. Report judge reliability: flip rate on re-grading, agreement with a second judge/human subsample, controls with planted wrong answers (LoCoMo audit: 63% false accept).
7. Preregister arms, minimum effect, and exclusion rules (AMB); publish ITT numbers and timeouts.
8. Treat vendor self-reports skeptically: LongMemCode (ArgosBrain), AMB (recall author), LIGHT (BEAM authors), Letta 74%, Mem0 numbers.

## F. Adaptation notes for Claude Code (claude -p) over a folder of chat transcripts
- LongMemEval: sessions as JSON -> convert each haystack to a folder of per-session text/jsonl files; 500 q (use 100-200 subset incl. knowledge-update + temporal + abstention); S is ~115k tokens/question (50 sessions) - cheap-ish. _M (1.5M) very costly. GPT-4o judge -> replace with local/Haiku and report agreement. Already precedent: 2605.15184 ran it through Claude Code.
- MemoryAgentBench: AR (EventQA, LongMemEval-S*) and FactConsolidation (conflict resolution) subsets are text + QA; FactConsolidation gives clean supersession scoring without a judge (exact-match accuracy). Contexts 6K-262K tokens; scalable.
- BEAM: 100K/500K tiers are tractable (100 conversations, 10 abilities); nugget judge needs an LLM.
- LoCoMo-Plus: small, implicit-constraint questions; cheap; floor effect risk but a good diagnostic for lexical disconnect.
- AMB: harness is Claude Code-based already (plugins/MCP/hooks); adding a new arm = adapter; tasks 34; closest to the target. Need to read repo for license of task data and runtime cost.
- VibeMemBench: needs SWE-rebench Docker + trajectories; adapt only the paired on/off + placebo design.
- Sizes: not downloaded. LongMemEval data on HF/GitHub (S about tens of MB; M much larger - unverified); MemoryAgentBench HF ai-hyz/MemoryAgentBench; BEAM GitHub; SWE-Bench-CL small.

## Sources
- https://arxiv.org/abs/2609.23570 , https://arxiv.org/html/2609.23570
- https://gde05-agent-memory-bench.static.hf.space/index.html , https://github.com/GiulioDER/agent-memory-bench
- https://argosbrain-site.pages.dev/papers/longmemcode-benchmark
- https://arxiv.org/abs/2507.00014 , https://arxiv.org/abs/2511.13998 , https://arxiv.org/abs/2602.05892 , https://arxiv.org/abs/2602.16313
- https://arxiv.org/abs/2507.05257 , https://arxiv.org/abs/2410.10813 , https://arxiv.org/abs/2510.27246 , https://arxiv.org/abs/2511.03506 , https://arxiv.org/abs/2506.21605
- https://arxiv.org/abs/2605.15184 , https://www.letta.com/blog/benchmarking-ai-agent-memory
- https://penfieldlabs.substack.com/p/we-audited-locomo-64-of-the-answer , https://arxiv.org/abs/2602.10715 , https://arxiv.org/abs/2604.08064 , https://arxiv.org/abs/2606.24775
