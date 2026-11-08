# Temporal / multi-event retrieval: methods and tests for CORTEX (2026-11-08)

Grades: independent = third-party replication; self-reported = authors' own numbers; secondary-only = seen in search snippets/summaries, verify before citing. Fetched = read in the paper text by me (still self-reported unless stated).

## Key point up front
No paper I found measures evidence retrieval for questions naming 2-3 separate events at fixed text budget. Closest evidence: LongMemEval Table 4 (temporal subset), decomposition-for-RAG papers (multi-hop, not temporal), and event-calendar systems (Chronos, TReMu). Everything below is transferable idea, not a direct number for CORTEX's gap.

## 1. LongMemEval time-aware indexing + query expansion (Wu et al., ICLR 2025) https://arxiv.org/abs/2410.10813 (html v2 fetched)
- Mechanism: at index time attach timestamps to keys; at query time an LLM (M_T) extracts a time range from the question and retrieval is filtered to it. Separate: fact-augmented keys (extracted facts appended to the key).
- Numbers (fetched, Table 4, temporal-reasoning subset of LongMemEval_M, dense Stella V5 1.5B, Recall@5/NDCG@5): session value K=V .639/.630; +QE GPT-4o .654/.660; +QE Llama-3.1-8B .624/.627; K=V+fact .684/.688; +QE GPT-4o .722/.732; +QE Llama-8B .677/.688. Round value: K=V .421/.462; +GPT-4o .451/.565; +Llama-8B .384/.448; +fact .489/.500; +fact+GPT-4o .526/.548; +fact+Llama-8B .481/.532. Text claim: average recall +11.3% (rounds), +6.8% (sessions).
- Reading: gain needs a strong LLM; 8B model sometimes hurts. Range filtering helps when the question has an explicit time window ("last month"), which is NOT the two-event case. Self-reported.
- CORTEX test: only helps "N days ago / in March" questions; skip for event-pair questions.

## 2. Zep / Graphiti bi-temporal graph (Rasmussen et al.) https://arxiv.org/abs/2501.13956 (fetched)
- Mechanism: episodes -> entities/edges with valid-from/valid-to and ingest time; contradiction expires old edge; hybrid cosine+BM25+graph BFS retrieval.
- Numbers (Table 3, LongMemEval, accuracy by LLM judge): temporal-reasoning gpt-4o-mini 36.5% full-context vs 54.1% Zep; gpt-4o 45.1% vs 62.4%. Multi-session gpt-4o 44.3% vs 57.9%; mini 40.6% vs 47.4%. Latency 2.58-3.20 s vs ~29-31 s. Self-reported (vendor); graph build uses LLM extraction per episode (costly offline).
- CORTEX test: not worth a graph; borrow only "event node = (entity, verb, date)" as index key rows (see idea 2).

## 3. Chronos (Sen et al., arXiv 2603.16862, Mar 2026, under review) https://arxiv.org/abs/2603.16862
- Mechanism: LLM extracts event records with resolved datetimes + entity aliases into an event calendar, plus a raw turn calendar; parallel retrieval over both; dynamic prompting for the question.
- Numbers: LongMemEval-S 92.60% (Low) / 95.60% (High), claimed +7.67 over prior best; event calendar ablation +58.9% over turn-only. Secondary-only (abstract/summary pages; SOTAVerified marks unverified). Self-reported, needs LLM extraction offline and a strong answer model.
- Relevance: closest published match to our failure (events as separately indexed units). Verify full text for per-type recall before citing.

## 4. TReMu (Ge et al., Findings ACL 2025) https://arxiv.org/abs/2502.01630
- Mechanism: per-session timeline summaries with inferred dates as retrievable memory; at query time LLM writes Python to compute intervals/precedence.
- Numbers: GPT-4o 29.83 (standard prompting) -> 77.67 with TReMu on their LoCoMo-derived multiple-choice temporal set (search snippet; verify which metric). Secondary-only for the number. Self-reported.
- Relevance: the arithmetic ("how many days between") is better done by code than by the retriever; retrieval need is just both event dates visible.

## 5. TimeR4 (Qian et al., EMNLP 2024) https://aclanthology.org/2024.emnlp-main.394 ; TempRALM (Gade & Jetcheva) https://arxiv.org/abs/2401.13222
- TimeR4: retrieve facts, rewrite implicit-time question into explicit timestamps, retrieve again, rerank with time penalty; reported +47.8% / +22.5% relative on two TKGQA sets (secondary-only). Needs a fine-tuned retriever; KG not chat text.
- TempRALM: re-score retrieved docs by semantic + temporal proximity to query time; "up to 74%" over ATLAS (abstract; secondary-only per-dataset). Query-time-relative scoring is irrelevant for our archive (no "now" anchor beyond session date).
- Low transfer; mention only for the retrieve-rewrite-retrieve loop (use first hit to ground "it").

## 6. MemoryBank (Zhong et al., AAAI 2024) https://arxiv.org/abs/2305.10250: Ebbinghaus-style decay/reinforcement; no multi-event retrieval mechanism; not relevant to our gap (not read in this pass).

## 7. Decomposition with coreference
- Self-Ask (Press et al. 2022, https://arxiv.org/abs/2210.03350), Least-to-Most (Zhou et al. 2022, https://arxiv.org/abs/2205.10625), DecompRC (Min et al. ACL 2019, https://arxiv.org/abs/1906.02916): sequential or span-based decomposition; sub-question n+1 is written after answer n so referents are filled in. Numbers not re-verified here (not cited).
- Ammann, Golde, Akbik, "Question Decomposition for RAG" https://arxiv.org/abs/2507.00355: LLM sub-queries, per-sub-query retrieval, merged and cross-encoder reranked; MultiHop-RAG/HotpotQA, MRR@10 +36.7%, F1 +11.6% over standard RAG (search summary, secondary-only); decomposition alone only +4.4 pt Hits@4 -> the merge+rerank step carries most of the gain. Needs an LLM per query.
- Lee & Lim, EMNLP Findings 2026 "Dual Entity Recovery" https://aclanthology.org/2026.findings-emnlp.1068.pdf: targets sub-questions that lose entities; secondary-only.
- Lesson matching our failed rule-based attempt: referent loss is the known failure; remedies are (a) LLM rewrite with the entity inlined, (b) use the question's own anaphora resolution via the full question as context, (c) never replace the full-question query, only add to it. Per-sub-query result merging with round-robin (each event gets a guaranteed share) is the retrieval-side fix independent of how decomposition is done.
- Classical IR lineage (verify): coordination-level / "distinct query terms matched" ranking, and result diversification (MMR, Carbonell & Goldstein 1998; xQuAD, Santos et al. WWW 2010) treat each sub-need as an aspect with its own budget share.

## Ranked, testable ideas (metric: share of cited evidence lines visible at 8,000 chars, by question type, LongMemEval dev100; judge-free)
1. Aspect-covering selection (xQuAD-style, no LLM): split the question into content-word clusters by cheap rules (noun phrases/verbs around "and", "between", "first", dates); score each candidate line by coverage of uncovered clusters; greedy select with each cluster guaranteed >= 1/k of the budget. Keeps the full-question ranking as the base list (avoids referent loss; "it" simply remains in the full query). Compare to current strip on temporal-multi-event only; guard other types for no regression.
2. Event-key rows at index time (one cheap background call per session, or rules): lines containing a purchase/receive/visit verb + object + session date stored as extra key rows pointing at the source passage (fact-augmented keys gave +.04-.07 R@5 on the temporal subset in LongMemEval Table 4). Test keyword and dense separately; budget cost = one Haiku call per session offline.
3. One cheap background rewrite per question (Haiku, or Llama-8B-class local): produce 2-3 self-contained sub-queries with referents inlined ("when I received the tennis racket") and use them only as added probes in RRF with the original query. Expect gain only if rewrite is self-contained; LongMemEval shows 8B models can hurt on time-range extraction, so pre-register an 8B vs Haiku comparison.
4. Date-anchored pairing: for the top-1 hit of each cluster (idea 1), also surface that session's date line and the neighbour +-2 lines, since answers need both dates; measure whether cited lines (the date-bearing ones) become visible.
5. Time-range filter (LongMemEval QE) only for questions with explicit windows ("last month"); rule-based parser, evaluate on the subset with such phrases; low expected value for the event-pair class.

Statistical note: report per-type with paired bootstrap; temporal-multi-event dev subset is small, so claim only when CI excludes 0.
