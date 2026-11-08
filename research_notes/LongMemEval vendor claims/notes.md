# LongMemEval / LoCoMo vendor claims: evidence-graded survey (2026-11-07)

Method: web search + page fetches, one pass. "(snippet)" = seen only in a search-result summary, secondary-only, verify before citing. No third-party leaderboard found; every headline below is vendor self-reported unless stated.

## 1. Sibyl Memory (resolved: real, but weakly evidenced)
Terms tried: "Sibyl Memory LLC", "Sibyl Memory LongMemEval 95%", "Sibyl Labs LLC". No entity named "Sibyl Memory LLC" exists; the company is **"Sibyl Labs, LLC", "formed April 2026"** ([product page](https://sibyllabs.org/products/memory)). It also sells a **$SIBYL crypto token on Base** (staking 100k tokens = free Pro) and an "autonomous agent on Base" ([same page](https://sibyllabs.org/products/memory); [agent page](https://sibyllabs.org/agent)).

| Item | Finding | Source |
|---|---|---|
| Headline | 95.6% (Claude Opus 4.6), 93.6% (Sonnet 4.6), "#2 overall" (unnamed #1 at 96.2%) | [docs benchmarks](https://docs.sibyllabs.org/benchmarks) |
| Variant | **Oracle** (only the evidence sessions given), NOT S or M. Oracle is the easy setting: the paper's GPT-4o gets 87.0% with no memory system at all | docs benchmarks; paper below |
| Metric / judge | Not stated on the page. Independent repro says "rule-based judge" | docs; product page |
| Plugin | 95.1% on Sonnet 4.5 **excluding 30 preference questions** (447/470); **90.6% over all 500** | docs; product page |
| Date | Page updated 2026-06-29; run date not given | docs |
| Repro | "Outside tester ~95.2% (bounty B003, 2026-06-26)", unnamed, vendor-published bounty. Plugin/CLI/MCP open source (GitHub org Sibyl-Labs; license not named). Engine stores locally; "no vector database, no embeddings" (snippet, [Dawid095/Sibyl-Memory](https://github.com/Dawid095/Sibyl-Memory), repo page itself 404 on fetch) | product page |
| Other claims | Own "agent-bench.xyz" 350-question test (Sibyl 344 answered, Mem0 105, Hindsight 152); vs Honcho 97.2 vs 85.6 on 250 q. All vendor-run, "answered" undefined | docs |

Grade: **vendor self-reported, thin methodology; Oracle-variant headline is not comparable to S/M leaderboards**; ~5-point gap between headline (Opus, Oracle, with preference) and plugin (all 500, Sonnet) is itself a tell. Not to be confused with **hyperb1iss/sibyl** (different project, Stefanie Jane, Apache-2.0, SurrealDB graph): it reports retrieval-only LongMemEval-S (500/500 hit@5, 96.96% strict R@5, 98.90% R@10), explicitly withdrew an earlier headline and says "does not currently publish a citable LongMemEval-S number" ([landscape page](https://hyperb1iss.github.io/sibyl/testing/ai-memory-landscape.html)). Dexscreener token pages repeat "#2 at 95.6%" (snippet). Also a third unrelated 0pfleet/sibyl (snippet).

## 2. LongMemEval paper baselines (primary)
[Wu et al., arXiv 2410.10813](https://arxiv.org/html/2410.10813): 500 questions; S ~115k tokens (~50 sessions), M ~1.5M tokens (500 sessions); judge gpt-4o-2024-08-06 (>97% agreement with humans claimed). Long-context, no memory system: **GPT-4o oracle 0.870 vs S 0.606** (with Chain-of-Note 0.924 / 0.640); Llama-3.1-70B 0.744 / 0.334. No long-context number for M. Note: Zep's reported "full-context gpt-4o 60.2%" and Emergence's 63.8% match this ([Zep post](https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/), Emergence via snippet).

## 3. Survey table (claims; all self-reported unless noted)
| System | Claim | Setup | Repro / disputes | Grade |
|---|---|---|---|---|
| Mem0 | LME 94.4% (500 q), LoCoMo 92.5% (1,540), ~6.8-7.0k tokens/query, p50 ~1 s; Apr 2026 algorithm update; earlier 67.8 / 71.4 | judge GPT-4o per LME repo; reader model **not named** | Own page: [ai-memory-benchmarks-2026](https://mem0.ai/library/agent-memory/ai-memory-benchmarks-in-2026). Mem0 issue #3944 non-reproducibility (snippet) | vendor |
| Supermemory | "97% overall" LME-S, gpt-4o; gpt-5 84.6, gemini-3-pro 85.2; table also by cat (KU 100, temporal 95, multi-session 96) | page conflates "Recall@20 with aggregation" and "LLM-as-judge"; no date | atomic memories + source chunks, update/extend/derive links, dual dates; code on GitHub org; no run logs stated. [page](https://supermemory.ai/research/longmembench). Other listings give 81.6-85.4 (landscape page) | vendor, internally ambiguous |
| Zep/Graphiti | LME 71.2% (gpt-4o) vs full-ctx 60.2%; LoCoMo corrected 75.14 +/-0.17 (Mem0 had 65.99); 2026 claim 94.7 LoCoMo (snippet) | temporal KG | **Vendor-vs-vendor dispute**: Zep says Mem0 mis-set roles, timestamps, serial latency; Cat. 5 excluded by both; GitHub zep-papers #5 recomputes 84% to 58.44 incl. adversarial (snippet). [Zep](https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/) | vendor + partial independent (academic reuse of 71.2, snippet) |
| Letta/MemGPT | LoCoMo 74.0% with plain files + GPT-4o-mini vs Mem0 graph 68.5; **no LME score** | filesystem agent | Letta says Mem0 never explained its MemGPT numbers. [Letta](https://www.letta.com/blog/benchmarking-ai-agent-memory) (snippet) | vendor; important baseline |
| Hindsight (Vectorize) | LME 91.4% (larger backbone, "Gemini-3" per repo), 83.6% with 20B OSS (full-ctx same model 39%); LoCoMo 89.61 | 4 networks, retain/recall/reflect. [arXiv 2512.12818](https://arxiv.org/abs/2512.12818) | "independent reproduction" by Virginia Tech / WaPo asserted in own README only (snippet); competitor numbers self-reported (snippet) | vendor paper, collaborators |
| EverMemOS/EverMind | LoCoMo 92.32%, LME-S subset 82% (Dec 2025) | GPT-4.1-mini, internal framework | eval code public ([repo](https://github.com/EverMind-AI/EverMemOS/tree/main/evaluation), snippet). **Audit: LoCoMo ceiling 93.57% due to 99/1,540 wrong keys; its single-hop/multi-hop scores exceed category ceilings** ([dial481 audit](https://github.com/dial481/locomo-audit)) | vendor; plausibly inflated by key errors |
| Backboard | LoCoMo 90.1% (GPT-4.1 judge, scripts on GitHub); LME 93.4% run by "New Math Data" | vendor says its score is a "lower bound" after joint review | report "forthcoming" ([BetaKit](https://betakit.com/backboard-io-claims-its-ai-has-a-better-memory-than-yours/), snippet) | vendor + paid/affiliated evaluator |
| Emergence | 86% LME-S, GPT-4o RAG; full-ctx 63.8, oracle 82.4 | (via landscape page; Emergence URL 404) | none found | vendor (secondary-only) |
| Mastra Observational Memory | 94.87% (gpt-5-mini), 84.23% (gpt-4o, beats oracle), avg ~30k ctx | memory built at ingest, only actor varies; Observer/Reflector gemini-2.5-flash | [Mastra](https://mastra.ai/research/observational-memory); repeated by The Decoder/VentureBeat (not re-run) | vendor, open harness (@mastra/longmemeval) |
| ByteRover / OMEGA / Memoria / Exabase | 92.8 / 95.4 / 88.78 / 96.4 LME-S | per landscape page: ByteRover Gemini 3.1 Pro reader, Gemini 3 Flash judge; OMEGA GPT-4.1 reader; Exabase "top-50 retrieval" (snippet) | none found; OMEGA source not found | secondary-only |
| MemOS, Memobase, MemoryOS | LoCoMo ~75.8 / ~72.0 / lower; LME 77.8 / 72.4 (MemTensor's own HF eval repo) | | [HF](https://huggingface.co/datasets/MemTensor/MemOS_eval_result/blob/main/README.md) (snippet) | vendor |
| TiMem | LoCoMo LLJ 75.30 +/-0.16, LME-S ~79 | [arXiv 2601.02845](https://arxiv.org/pdf/2601.02845) (snippet) | academic paper, own runs | paper, self-run |
| MemPalace / agentmemory / Memweave | R@5 96.6 (raw) / 95.2 / 98.0, recall_any, retrieval only; MemPalace hybrid 100% called overfit, held-out 98.4 | | landscape page | retrieval lane only |

## 4. Cross-cutting problems (why 90-97% numbers are not comparable)
1. **Three lanes mixed**: (a) retrieval recall (recall_any is easier than strict recall_all), (b) QA accuracy S/M, (c) Oracle. Sibyl's 95.6% is lane (c).
2. **Reader model dominates**: Supermemory's own page goes 97 (gpt-4o) to 84.6 (gpt-5); Mastra 84 (4o) vs 95 (gpt-5-mini). Judge varies (GPT-4o, GPT-5.x, Gemini).
3. **Judge leniency**: LoCoMo audit: vague-but-topical wrong answers accepted 62.81% of the time; 6.4% wrong keys; 22.5% adversarial questions unevaluated ([audit](https://github.com/dial481/locomo-audit)). LoCoMo full-context ~73% shows low discrimination (secondary).
4. **Exclusions** (Sibyl drops 30 preference q; Mem0/Zep drop LoCoMo cat. 5).
5. No independent run on a common harness was found for any system; "independent" claims (Sibyl bounty, Hindsight VT, Backboard New Math) are vendor-published.

## 5. Transferable to CORTEX (local, free) and judge-free tests
- **Raw text as value, atomic facts as keys** (Supermemory source-chunk retention; Sibyl "session entities keep original content"): already v8's design.
- **Dual timestamps (document date + event date) and update/extend links** (Supermemory, Zep): matches CORTEX dates/supersession; test with knowledge-update and temporal categories using evidence-seen at fixed chars.
- **Ingest-time compression with cheap model, reader sees small stable context** (Mastra OM ~30k ctx; Mem0 ~7k tokens): maps to Haiku background jobs; test as accuracy-vs-context curve.
- **Plain files + grep baseline** (Letta 74% vs Mem0 68.5): supports CORTEX's grep-first finding; always report grep with same budget.
- **Retrieval lane with strict recall_all@k, no LLM** (hyperb1iss, MemPalace): judge-free, exactly our evidence-seen/recall@k; report strict and any, plus chars shown.
- Anything needing an LLM judge: use LME `question_type` with evidence-session ids (`answer_session_ids`) to score retrieval without a judge; for answers use exact-match on the short-answer subset only as a co-metric.

## 6. Bottom line
Sibyl's "95%" is a real self-reported figure from Sibyl Labs LLC but on Oracle, undisclosed judge, with an all-500 plugin score of 90.6%; the company also markets a crypto token. Treat all >90% vendor claims as unverified marketing-grade until re-run on a pinned harness. Open item: LongMemEval paper table cell values read via arXiv HTML (first 100k chars only); fine for the figures cited.
