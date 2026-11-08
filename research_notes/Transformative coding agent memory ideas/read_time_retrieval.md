# Read-time retrieval mechanisms for implicit, associative, causal and temporal evidence (CORTEX research notes, 2026-11-07)

Scope: what can run when a question is asked (per message, under ~0.5 s, local CPU, no LLM except the calling agent) to surface evidence that shares no keywords with the question, and whether it can beat an agent that greps the raw chat archive 3–7 times. Method: arXiv, Hugging Face and vendor pages fetched through a summarising tool, so numbers are **as extracted** and tables were not hand-checked unless stated. Items already in the 2026-11-04 notes ([prior notes](<research_notes/Coding agent memory techniques/retrieval_algorithms.md>)) are reused with their original citations, marked *(prior notes)*, and were not re-fetched. Labels: **[measured]** = a published number or a measurement on this machine; **[self-reported]** = a vendor's or author's claim with no independent check; **[hypothesis]** = my inference, untested. For each mechanism, (a) how it works and (b) the evidence are under *Cited Findings*. (c) build, (d) test and (e) impact/cost are under *Inferences*. Those three are my inference, not sourced. CORTEX's own numbers come from [PROGRESS.md](tests/PROGRESS.md), [EXPERIMENTS.md](research/EXPERIMENTS.md) and the code.

## 1. Agentic or iterative retrieval inside the tool (IRCoT, Self-Ask, FLARE, Search-o1/R1, decomposition with a sufficiency check): can a deterministic or small-model loop replace the agent's 3–7 passes?

### Takeaway
Published iterative-retrieval gains are real, but every one of them puts an LLM in the loop:
- IRCoT reports up to +21 retrieval points and +15 QA points on multi-hop sets.
- IRCoT over BM25 lifts R@5 by 3.5 to 13.7 points over one-shot BM25.
- Search-R1 reports +20% to +41% over RAG baselines.

Each method runs an LLM at every step, which costs about 1.2–2.4 s per query even through a fast API, so none fits a 0.5 s tool call on this CPU. LongMemEval also shows that an 8B model used as a query planner can *lower* recall.

The grep baseline is strong but depends on the harness. On LongMemEval-S, grep with inline results beat inline vector search in 10 of 10 model–harness pairs. Yet vector search beat grep in 18 of 25 session-limited cells of the custom Chronos harness and in 5 of 10 file-based pairs. Inside Claude Code specifically, the session-limited runs put vector search 12–22 points behind grep with Opus and 32–40 behind with Haiku. The inline full-haystack table shows much smaller Claude Code gaps (1.7 and 11.2). Two harnesses tie for the top inline-grep score (93.1). The Chronos one greps raw turns plus an LLM-extracted, dated event calendar. The paper does not say whether Codex CLI's grep also saw event text.

The closest working "small-model loop" is SWE-grep [self-reported]. It is an RL-trained subagent that makes up to 8 parallel grep/glob/read calls per turn for 4 turns, served at 650–2,800 tokens/s on Cerebras. It cannot run on a local CPU, but its precision-weighted reward (F0.5, because context pollution hurt more than missing context) is a design lesson.

The buildable path is a deterministic, gated multi-pass inside `memory_search`:
- the passes: query variants, consensus PRF, vector Rocchio, a temporal pass and an exact-line strip, fused by RRF;
- the output: windows plus next-query hints, so one call carries the evidence of 3–4 grep passes.

**[hypothesis]** This must be tested with `ablate.py` and the 3-call budget arms.

### Cited Findings

#### The baseline to beat: agents iterating grep or file tools
- **"Is Grep All You Need?" setup.** arXiv 2605.15184v1 (Sen, Kasturi, Lumer, Gulati, Subbiah; 14 May 2026) — [arXiv](https://arxiv.org/html/2605.15184):
  - Data and harnesses: a 116-question subset of LongMemEval-S covering six categories. Harnesses are Chronos (custom, LangChain-based, with a "structured-event pipeline"), Claude Code, Codex CLI and Gemini CLI.
  - Models: Claude Opus 4.6, Claude Haiku 4.5, GPT-5.4, Gemini 3.1 Pro and Gemini 3.1 Flash-Lite. GPT-4o grades.
  - Grep tool: regex over raw turn and event text, scored by match count.
  - Vector tool: a per-question ANN index plus a reranking step. The embedding model, chunking and default top-k are not stated. Chronos starts from a top-15 vector block.
  - Results are delivered either "inline" (in the tool message) or "programmatic" (written to files the agent must read).
- **Experiment 1 (Table 1, overall accuracy %, as extracted).** Columns are inline grep / inline vector / programmatic grep / programmatic vector — [arXiv](https://arxiv.org/html/2605.15184):

  | Model | Harness | grep | vector | grep prog. | vector prog. |
  |---|---|---|---|---|---|
  | Opus 4.6 | Chronos | 93.1 | 83.6 | 80.2 | 81.9 |
  | Opus 4.6 | Claude Code | 76.7 | 75.0 | 68.1 | 79.3 |
  | Haiku 4.5 | Chronos | 83.6 | 76.7 | 83.6 | 81.9 |
  | Haiku 4.5 | Claude Code | 55.2 | 44.0 | 37.1 | 32.8 |
  | GPT-5.4 | Chronos | 89.7 | 81.9 | 87.1 | 75.0 |
  | GPT-5.4 | Codex CLI | 93.1 | 75.9 | 55.2 | 67.2 |
  | Gemini 3.1 Pro | Chronos | 91.4 | 82.8 | 79.3 | 76.7 |
  | Gemini 3.1 Pro | Gemini CLI | 81.9 | 75.0 | 81.0 | 82.8 |
  | Flash-Lite | Chronos | 86.2 | 62.9 | 85.3 | 72.4 |
  | Flash-Lite | Gemini CLI | 87.1 | 67.2 | 68.1 | 74.1 |

  Inline grep beats inline vector in all 10 pairs, by 1.7 to 23.3 points. Programmatic vector matches or beats programmatic grep in 5 of 10.
- **Experiment 2 (session-limited haystacks s5…s30 and full).** The direction flips by harness — [arXiv](https://arxiv.org/html/2605.15184):
  - **Chronos:** vector beats grep in 18 of 25 cells (my count from the extracted table). Haiku: vector 87.1–90.5 vs grep 83.6–86.2, ahead in all 5 cells. GPT-5.4: 82.8–94.0 vs 78.5–83.2, ahead in all 5. Opus: vector ahead at s5–s20 and full.
  - **Claude Code:** grep wins by a wide margin. Opus: grep 90.5–95.7 vs vector 72.4–78.4. Haiku: grep 80.2–89.7 vs vector 44.0–50.9.
  - **Gemini CLI with Gemini Pro:** vector ahead in all 5 cells (82.8–89.7 vs 74.7–79.2).
- **The two tables disagree for the nominal "full" condition** (as extracted). Opus/Claude Code grep is 76.7 in Table 1 and 94.0 in the Experiment 2 "full" column; Haiku/Claude Code grep is 55.2 vs 81.9. The extraction does not explain the difference. Treat cross-table comparisons as unresolved — [arXiv](https://arxiv.org/html/2605.15184).
- **The authors' explanations, which they label hypotheses:**
  - LongMemEval answers often rest on literal spans (dates, counts, preferences) that grep surfaces directly.
  - Grep "punishes vocabulary mismatch".
  - Dense retrieval "admits topical false friends" as sessions accumulate.
  - Weaker models refine queries less consistently.
  - File-based delivery can invert the lexical advantage (GPT-5.4/Codex: 93.1 inline grep vs 55.2 programmatic grep).
  - They "do not claim that grep 'beats' vector in general".
  - No tool-call counts, tokens, cost or latency are reported, and there is no per-category grep-vs-vector split.

  — [arXiv](https://arxiv.org/html/2605.15184)
- **Letta, file tools on LoCoMo [self-reported, vendor].** A GPT-4o-mini agent was given `grep`, `search_files` (semantic) and `open`/`close` over one file holding the conversation, with a rule to start with `search_files` and keep searching until it calls `answer_question`. It scored **74.0%** on LoCoMo, against Mem0's reported 68.5% for its best graph variant. Letta concludes that "even simple filesystem tools are sufficient" and that whether an agent remembers depends mainly on how well it uses retrieval tools. The setups differ, and Letta could not verify Mem0's numbers — [Letta](https://www.letta.com/blog/benchmarking-ai-agent-memory)
- **Cursor, semantic search added to grep [self-reported, vendor].** Results are on the internal "Cursor Context Bench" across frontier models and Composer:
  - **+12.5% accuracy on average (6.5%–23.5% by model)**; whether points or relative is not stated.
  - Online A/B test: code retention +0.3% overall and +2.6% on codebases of 1,000+ files. Dissatisfied follow-up requests were 2.2% higher when semantic search was unavailable.
  - The embedding model was trained from agent traces: an LLM ranked what would have helped at each step.
  - "The combination of these two [grep and semantic search] leads to the best outcomes". No separate numbers are given for the combination.

  — [Cursor](https://cursor.com/en-US/blog/semsearch)
- **SWE-grep and SWE-grep-mini (Cognition) [self-reported, vendor]** — [Cognition](https://cognition.com/blog/swe-grep):
  - What they are: fast models for context retrieval that power Windsurf's "Fast Context" subagent. Model sizes are not stated.
  - How they search: up to 8 parallel tool calls per turn, at most 4 turns (3 exploration + 1 answer), restricted to grep, glob and file reads. They output files with line ranges.
  - Training: multi-turn RL with a reward of weighted F1 over file and line retrieval. The weighting favours precision (F-β, β=0.5) because "context pollution" hurt the main agent more than missing context. The models learned to make more tool calls during training without being rewarded for it.
  - Speed: over 2,800 tokens/s (mini) and over 650 tokens/s on Cerebras, against Haiku 4.5's 140 tokens/s.
  - Claim: "an order of magnitude faster than frontier models, while matching or outperforming them at context retrieval" on the internal Cognition CodeSearch Eval. The F1 and latency numbers are only in charts.
  - On embeddings, the authors say they are fast but "can be inaccurate for complex queries that require jumping across a codebase".
- **CORTEX's own measurements [measured]** — [PROGRESS.md](tests/PROGRESS.md):
  - **Held-out (90 questions):** grep over notes + chat archive scored .903, against v8's .797.
  - **Search behaviour:** v8 Claude opened pointers in about 25 of 90 questions and grepped `memory/chats/` in 7. The grep arm grepped the archive about twice per question.
  - **Failure analysis:**
    - no alternative wordings in 63 of 147 searches;
    - no search at all in 25–32% of shop runs;
    - false abstention 7–10% (grep arm 2–5%);
    - the score is a step function of evidence seen: none ≈ .40, half or more ≈ .90.
  - **Root cause in production:** Claude Code's Bash grep honoured `memory/chats/.gitignore` and returned 0 lines from the archive.
  - The brief adds three measurements not re-verified here: grep agents make 3–7 reformulated passes, the CORTEX agent makes 0.7–1.1 searches, and ranked memory beats grep by about 9 points when the agent is limited to 3 tool calls.

#### LLM-in-the-loop iterative retrieval (bounds on what a loop can recover)
- **IRCoT** interleaves chain-of-thought sentences with retrieval: each new reasoning sentence becomes the next query. It "substantially improves retrieval (up to 21 points)" and "downstream QA (up to 15 points)" on HotpotQA, 2WikiMultihopQA, MuSiQue and IIRC. Gains hold out of distribution and with Flan-T5-large without training — [IRCoT](https://arxiv.org/abs/2212.10509)
- **IRCoT over BM25 vs one-shot BM25, R@5 *(prior notes)*:** MuSiQue 44.7 vs 41.2 (+3.5), 2Wiki 75.6 vs 61.9 (+13.7), HotpotQA 79.0 vs 72.2 (+6.8). The cost is $1–3 and 20–40 min per 1,000 queries with GPT-3.5, about 1.2–2.4 s per query, against HippoRAG's ~3 min and ColBERTv2's ~1 min per 1,000 — [HippoRAG](https://arxiv.org/html/2405.14831)
- **FLARE** predicts the upcoming sentence and retrieves only when it contains low-confidence tokens, then regenerates the sentence. It reports "superior or competitive performance" on 4 long-form knowledge-intensive tasks; no numbers were extracted from the abstract — [FLARE](https://arxiv.org/abs/2305.06983)
- **Search-R1** trains the LLM with RL to interleave search calls with reasoning. It reports +41% (Qwen2.5-7B) and +20% (Qwen2.5-3B) "over various RAG baselines under the same setting" on 7 QA datasets (v5, 5 Aug 2025). The abstract does not say whether these are relative or absolute — [Search-R1](https://arxiv.org/abs/2503.09516)
- **Adaptive-RAG** uses "a smaller LM trained to predict the complexity level" of each query and routes it to no retrieval, single-step or iterative retrieval. The abstract's efficiency and accuracy claim is qualitative — [Adaptive-RAG](https://arxiv.org/abs/2403.14403)
- **Small models as query planners fail in a measurable way.** In LongMemEval's time-aware expansion, Llama-3.1-8B "often invented a range" for questions with no time reference, which pruned relevant memory. Round-level R@5 on temporal questions fell from .421 to .384, while GPT-4o raised it to .451 — [LongMemEval](https://arxiv.org/html/2410.10813)
- **Self-Ask** has the model ask and answer explicit follow-up questions before answering, and a search engine can be plugged in to answer them. The abstract's result is qualitative: in GPT-3 models, single-hop QA improves faster with size than multi-hop QA, so the "compositionality gap" does not shrink. No Bamboogle or 2Wiki numbers were extracted — [Self-Ask](https://arxiv.org/abs/2210.03350)
- **Search-o1** adds agentic search to a large reasoning model's chain whenever it hits uncertain knowledge. A separate "Reason-in-Documents" module condenses what was retrieved before it enters the chain. It is evaluated on science, math and coding tasks plus six open-domain QA benchmarks, with no numbers in the abstract — [Search-o1](https://arxiv.org/abs/2501.05366)
- **Sufficient context (Google; arXiv 2411.06037, v3 Apr 2025).**
  - Large models (Gemini 1.5 Pro, GPT-4o, Claude 3.5) "often output incorrect answers instead of abstaining when the context is not" sufficient.
  - Selective generation driven by a sufficient-context signal "improves the fraction of correct answers among times where the model responds by 2–10%".
  - The abstract describes only "a method to classify instances". The classifier's type and accuracy were not extracted.

  — [Sufficient Context](https://arxiv.org/abs/2411.06037)

#### Deterministic feedback loops (no LLM)
- **RM3 and Rocchio over BM25 *(prior notes)*.** On MS MARCO dev, RR@10 falls from 0.1840 to 0.1566 with RM3 (about −15%), while R@1k rises from 0.8526 to 0.8606. On TREC DL19, AP rises from 0.3013 to 0.3416 and nDCG@10 from 0.5058 to 0.5216 — [Pyserini 2CR](https://castorini.github.io/pyserini/2cr/msmarco-v1-passage.html)
- **Vector PRF with dense retrievers** (Li, Mourad, Zhuang, Koopman, Zuccon; TOIS) — [Li et al.](https://arxiv.org/abs/2108.11044):
  - Vector-based PRF "enhanced the effectiveness" of both deep rerankers and dense retrievers.
  - It worked best when the original query kept the majority or an equal weight, and with shallow feedback (few top passages).
  - Text-based PRF (concatenating PRF passages to the query) gave "mixed" results.
  - The authors call the method "computationally efficient" but give no latency figures.
- **RRF** (k=60) needs no score calibration, and k between 20 and 100 changes MAP by under .002 *(prior notes)* — [Cormack et al.](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf)
- **CORTEX already ships a consensus PRF pass as idea #9 (`CORTEX_PASS2`), currently under test.** When the top 5 hits miss some of the question's rare words, it re-queries with up to 6 rare terms that at least 2 of the top hits share (idf ≥ 2.5), fuses the result at half weight by RRF, and returns those terms as `memory_grep` hints — [cortex_search.py](skills/cortex/scripts/cortex_search.py), [EXPERIMENTS.md](research/EXPERIMENTS.md)

### Inferences
- **Why the agent's loop wins (my reading of the measurements).** Each grep pass is *informed*: the agent reads the hits and chooses new literal strings. That is relevance feedback with an LLM in the loop, and IRCoT is its formal version. The agent also reads 25–95-line windows and gets results inline, which matches the inline-vs-file effect in "Is Grep All You Need?".
  - A tool can only emulate informed reformulation with deterministic feedback (PRF, Rocchio, identifier bridging). That raises recall but drifts (RM3: −15% RR@10).
  - So every extra pass must be **gated, consensus-limited and fused at reduced weight**, never a replacement for the first pass. That is why the prior notes advised against RM3 as a default, and why #9 is built the way it is.
- **A small-model loop inside the tool does not fit the constraints.** Haiku is reserved for background jobs. A local 3B model (`qwen2.5:3b-instruct` is installed in Ollama) would need seconds per rewrite on this CPU. I did not measure this, because the machine's load average was about 40 from running evals. LongMemEval shows an 8B planner hurting recall.
  - **Conclusion [hypothesis]:** the only LLM in the read-time loop should be Claude itself. The tool's job is to make Claude's next pass informed: return hint terms, related identifiers and dated anchors, and run several deterministic passes per call.
- **Two design lessons from the industrial loops [hypothesis].**
  - **Precision over recall in what reaches the agent.** SWE-grep's reward is F0.5 because context pollution hurt the main agent. This matches CORTEX's step-function finding: evidence must *reach* the agent within a budget. Extra passes should therefore add windows only when they agree (consensus) or when the first pass is weak, never pad the pack.
  - **One of the two top grep scores includes a structured index.** The 93.1 Opus/Chronos score is grep over raw turns *plus* an LLM-extracted, dated event calendar (section 4). GPT-5.4/Codex CLI ties at 93.1, and the paper does not state whether its grep saw event text. In the Chronos rows, then, "grep vs vector" is partly "dated events + grep vs vector". A CORTEX pass that greps dated records and windows may inherit part of that advantage.
- **Selective answering is a separate lever from retrieval.** The sufficient-context result (+2–10% correct among answered questions) and CORTEX's false abstention (7–10% vs grep's 2–5%) point the same way. The tool should report *how well the evidence covers the question* (rare-term coverage, match strength). That makes abstention a calibrated decision, not a reflex after one weak search.
- **M1.1 Gated consensus PRF (#9, already built).**
  - (c) Two extra FTS5 queries at about 10 ms each from a built index (measured BM25 ~10 ms/query, [PROGRESS.md](tests/PROGRESS.md)).
  - (d) `ablate.py` stage 1: pooled evidence seen at 8,000 characters against the accepted bundle, with any-evidence and latency. Stage 2 is needed for the hints, since only an agentic run can show whether Claude uses them.
  - (e) Expect small pooled gains concentrated on the semantic sets (D-bb, D-shop, D-hack), with drift risk on single-episode questions.
- **M1.2 Vector Rocchio pass (new) [hypothesis].**
  - (c) q′ = q + 0.5·mean(top-3 dense vectors of the first-pass windows), renormalised. The query keeps the larger weight and the feedback is shallow, per Li et al.'s guidance. This reuses the stored all-MiniLM vectors and `cortex_embed`'s numpy `mat @ q` path, with no second Ollama call. Estimated cost: one matrix–vector product over ≤30k×384 float32, about 1–5 ms (arithmetic, not measured).
  - (d) Add a flag (e.g. `CORTEX_ROCCHIO=1`) to `ablate.py`. Target set: D-bb semantic, where judge-free strict ±3 is keyword .154, hybrid .333 and embeddings-only .513. The pooled guard is no set's upper bound below 0.
  - (e) Expect +0–3 points of evidence seen on low-overlap sets, and nothing on literal sets. Very cheap.
- **M1.3 Identifier/entity bridge pass (new) [hypothesis].**
  - (c) The deterministic analogue of IRCoT's next-step query. From the top 3–5 windows, collect identifiers (paths, function or flag names, ticket numbers, versions, quoted names) and subjects that appear in at least 2 windows but not in the question. Re-query FTS5 with them, fuse at weight 0.5, and show them as "related: …" hints.
  - (d) The `ablate.py` target is D-bb-graph (relational) plus the planned "implicit evidence" class (v10); the guard is D-bb-lit.
  - (e) This should help two-hop questions ("what broke after we changed X"). The IRCoT+BM25 gain (+3.5 to +13.7 R@5) is an upper bound reached *with* an LLM choosing the bridge.
- **M1.4 Sufficiency gate (new; replaces an LLM sufficiency check) [hypothesis].**
  - (c) Rare-term coverage of the top windows is already computed for the adaptive embedding weight. Add the dense top-1 cosine and the margin between ranks 1 and 5, and reuse the existing match-strength label (strong, partial, weak). Run passes M1.1–M1.3 only when the match is partial or weak, so p50 latency stays at the current ~70–160 ms. On weak matches, add an explicit next step: "not found as worded; try `memory_grep '<hint1>|<hint2>'`".
  - (d) Gate calibration: on the dev sets, measure how often a weak or partial label precedes zero evidence seen, giving precision and recall of the gate. Then run the R3-A budget-3 agentic arms and count searches per question and evidence seen per answer.
  - (e) This is mainly a latency and noise control. It does not add evidence by itself.
- **M1.5 Fan-out inside one call [hypothesis].**
  - (c) Run the agent's `--alt` variants, the deterministic variants above, and a temporal pass (section 4) in one process. Fuse by RRF and fill the character budget with windows, not snippets.
  - (d) The primary metric is accuracy at a 3-call budget (R3-A), where ranked memory already leads grep by about 9 points (per the brief). Secondary: evidence seen per call.
  - (e) This targets the regime where the agent will not iterate. If the agent makes only 0.7–1.1 searches, each search must carry 3–4 passes' worth of evidence.
- **Suggested test order across sections (my ranking by expected impact over cost) [hypothesis].**
  1. **M6.1 multi-key, single-value index.** It fixes a measured problem: the line view helped on LongMemEval but its fused form regressed D-bb. Cost: 10–30 ms.
  2. **M4.1 rule-based time parser plus M4.2 as-of view.** The literature shows +7 to +17 R@10 on temporal questions with a good range extractor. CORTEX's failure analysis lists stale and temporal errors. Cost: under 1 ms.
  3. **M1.2 vector Rocchio plus the M1.4 gate.** Nearly free; aimed at low-overlap sets, where dense retrieval already wins.
  4. **One extended Haiku extraction job for M2.1 question keys, M4.4 dated events and M3.1 typed edges.** This needs the v10 implicit-evidence set before it can be judged.
  5. **M5.2 deterministic rerankers** (same-chat proximity, episode mentions), before any neural reranker.
  6. **M5.1 gated TinyBERT or MiniLM cross-encoder,** only after an idle-machine latency check.
  7. **M2.2 inference-free sparse and M2.4 ColBERT:** defer.

  Each step goes through `ablate.py` stage 1 (pooled evidence seen at 8,000 characters, the pre-registered keep/drop rule). Steps 1, 3 and 4 also need a stage-2 agentic run at budget 3 to show that the extra evidence changes answers.

### Gaps
- "Is Grep All You Need?" reports no tool-call counts, tokens or per-category grep-vs-vector numbers, and its two tables disagree for the "full" condition (as extracted). Its vector tool's embedding model and chunking are unstated, so it cannot say whether a better first-stage ranker would close the Claude Code gap.
- No paper found evaluates a deterministic (no-LLM) multi-pass loop against an LLM agent's own iterative search on conversational memory.
- Adaptive-RAG's, FLARE's, Self-Ask's and Search-o1's numbers were not extracted (abstracts only). SWE-grep's F1 and latency are only in charts, and its benchmark is internal.
- Search-R1's percentages are not stated as relative or absolute in the abstract.

## 2. Bridging vocabulary mismatch without an LLM at query time (RM3, embedding-neighbour expansion, SPLADE/uniCOIL on CPU, ColBERT/PLAID on CPU)

### Takeaway
Without an LLM at query time, the best-evidenced bridges are built at index time:
1. **Fact or record keys.** On LongMemEval, BM25 round-level R@5 rises from .472 to .554 and session-level from .634 to .683.
2. **Document expansion.** doc2query-- lifts RR@10 from 0.185 to 0.323 in-domain; docT5query gains only +1.6% out of domain.
3. **Inference-free learned sparse retrieval.** SPLADE-doc reaches RR@10 0.322 with a tokenizer-only query side. OpenSearch doc-v3-distill (67M) averages BEIR-13 nDCG@10 51.7, with the query built from a tokenizer and an IDF table, against BM25's 45.6 on the same 13 sets. That equals full SPLADE-v3 (51.7), which needs a query encoder.

Query-time PRF is nearly free but risky for precision. ColBERT late interaction is the strongest small model (answerai-colbert-small, 33M: BEIR 53.79 vs bge-small 51.68). It needs a query encoder and stored token vectors, so on a ≤30k-passage archive it fits only as a reranker over a small candidate set.

CORTEX already has dense vectors that beat BM25 by 52–89% on low-overlap questions. A learned-sparse model would therefore be a third RRF channel, not a replacement.

### Cited Findings

#### Pseudo-relevance feedback
- **RM3 and Rocchio** numbers are in section 1 *(prior notes)*. RM3 on top of doc2query-expanded documents cut RR@10 from 0.2723 to 0.2139 while raising DL19 R@1k from 0.8310 to 0.8863 — [Pyserini 2CR](https://castorini.github.io/pyserini/2cr/msmarco-v1-passage.html)
- **Vector PRF** helps dense retrievers when the query keeps at least equal weight and feedback is shallow — [Li et al.](https://arxiv.org/abs/2108.11044)
- **Embedding-neighbour expansion: local beats global.** Diaz, Mitra and Craswell (ACL 2016) show that word2vec/GloVe embeddings trained globally "underperform corpus- and query-specific embeddings" for query expansion, because global embeddings reflect the corpus's dominant topics. Their method retrains embeddings on documents related to each query's topic. Exact NDCG numbers were not extracted — [Diaz et al.](https://arxiv.org/abs/1605.07891)

#### Learned sparse retrieval (SPLADE, uniCOIL, inference-free variants)
- **SPLADE v2 family, MS MARCO dev MRR@10 *(prior notes)*:** BM25 0.184; doc2query-T5 0.277; SPLADE 0.322; **SPLADE-doc 0.322** (no query encoder; "everything can be pre-computed offline"); DistilSPLADE-max 0.368. Dense TAS-B scores 0.347 — [SPLADE v2](https://arxiv.org/pdf/2109.10086)
- **Current SPLADE models need a neural query encoder** (SPLADE++ 0.38, SPLADE-v3 0.40 RR@10) *(prior notes)* — [Pyserini 2CR](https://castorini.github.io/pyserini/2cr/msmarco-v1-passage.html)
- **Efficient SPLADE** (L1 query regularisation, separate query and document encoders, FLOPS-regularised middle training, faster query encoders) reports "similar latency (less than 4ms difference) as traditional BM25" with "less than 10% MRR@10 reduction" against state-of-the-art single-stage neural rankers, in-domain only — [Efficient SPLADE](https://arxiv.org/abs/2207.03834)
- **OpenSearch `neural-sparse-encoding-doc-v3-distill`** — [HF card](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill):
  - Model: 67M parameters. Documents are encoded to 30,522-dimensional sparse vectors with a BERT forward pass and `log(1+log(1+relu))`.
  - Queries need no model: "it just use[s] a tokenizer and a weight look-up table". The code builds a one-hot vector of token ids times an IDF vector from `idf.json`.
  - BEIR average nDCG@10 over 13 datasets: **0.517** (avg FLOPS 1.8). doc-v3-gte (133M) scores 0.546, doc-v2-distill 0.504, doc-v1 0.490.
  - Per dataset, e.g. FiQA 0.356, SciFact 0.708, NQ 0.544, HotpotQA 0.694.
  - The card gives no BM25 row and no latency.
- **BEIR-13 average nDCG@10, one table** — [SBERT sparse models](https://sbert.net/docs/sparse_encoder/pretrained_models.html):
  - BM25 45.6;
  - full SPLADE (needs a query encoder): splade-v3 51.7 (109M; MS MARCO MRR@10 40.2), splade-cocondenser-selfdistil 50.7, -ensembledistil 50.5;
  - inference-free: opensearch doc-v3-gte 54.6 (137M), **doc-v3-distill 51.7 (67M)**, doc-v2-distill 50.4 (67M), doc-v2-mini 49.7 (23M), doc-v1 49.0 (133M), naver splade-v3-doc 47.0 (109M).
  - "Inference-free" means the query side is a `SparseStaticEmbedding` that "just returns a pre-computed score for every token in the query", so query expansion is lost but query inference is "near instant". Sparsity and retrieval FLOPS are not in the table.
  - The OpenSearch card gives doc-v3-gte as 133M; SBERT says 137M.
- **Newer inference-free models.** Geng et al. (arXiv 2411.04403) report +3.3 average nDCG@10 over SPLADE-v3-Doc on 13 BEIR sets. Li-LSR (arXiv 2505.01452) reports +1.8 over SPLADE-v3-Doc. Both figures come from a search summary, not read in full — [Geng et al.](https://arxiv.org/pdf/2411.04403), [Li-LSR](https://arxiv.org/pdf/2505.01452)

#### Late interaction (ColBERT, PLAID)
- **PLAID** cuts ColBERTv2 search latency by up to 7× on GPU and up to 45× on CPU "without impacting quality". It reaches tens of ms on GPU and "tens to a few hundred milliseconds" on CPU at large scale, up to 140M passages — [PLAID](https://arxiv.org/abs/2205.09707)
- **answerai-colbert-small-v1** — [HF card](https://huggingface.co/answerdotai/answerai-colbert-small-v1):
  - Quality: 33.4M parameters, BEIR average **53.79**, against snowflake-s 51.99, bge-small-en 51.68, bge-base-en (109M) 53.25 and ColBERTv2.0 50.02.
  - Usage: suggested `query_maxlen=32` and `doc_maxlen=512` for indexing with `nbits=2`. Usable as a reranker through the `rerankers` library.
  - Claim [self-reported]: it "vastly outperforms cross-encoders its size".
  - No CPU latency is given; ONNX weights are provided.

#### Index-time keys and expansion, measured on conversational memory
- **LongMemEval Table 9, recall by retriever (K = V, i.e. the raw value is the key)** — [LongMemEval](https://arxiv.org/html/2410.10813):
  - Session level R@5: BM25 .634, Contriever .723, Stella V5 1.5B .720.
  - Round level R@5: BM25 .472, Contriever .589, Stella .660.
- **Same table with fact-expanded keys (K = V + fact):**
  - Session level R@5: BM25 .683, Contriever .762, Stella .732.
  - Round level R@5: BM25 .554, Contriever .612, Stella .644.
  - Fact expansion helps BM25 most (round R@5 +8.2 points). Stella's session NDCG@5 drops from .594 to .520 with it.
  - The paper reports an average +9.4% recall@k and +5.4% final accuracy from fact-augmented keys.

  — [LongMemEval](https://arxiv.org/html/2410.10813)
- **Condensed keys alone underperform raw values.** Session R@5 is .572 for summary keys, .642 for fact keys and .482 for keyphrase keys, against .706 for K = V (Stella) — [LongMemEval](https://arxiv.org/html/2410.10813)
- **doc2query-- *(prior notes)*.** BM25 RR@10 on MS MARCO dev goes from 0.185 to 0.323 when filtered generated queries are appended at index time. docT5query out of domain on BEIR: +1.6% on average, better than BM25 on 11 of 18 sets — [doc2query--](https://arxiv.org/abs/2301.03266), [BEIR](https://arxiv.org/html/2104.08663)
- **Contextual BM25 *(prior notes)*.** Adding contextual BM25 on top of contextual embeddings moved the top-20 failure rate from 3.7% to 2.9%. No figure exists for contextual BM25 alone — [Anthropic](https://www.anthropic.com/news/contextual-retrieval)

#### CORTEX's own measured numbers
- **Judge-free evidence on low-overlap questions (bb19, strict ±3)** — [PROGRESS.md](tests/PROGRESS.md):
  - keyword .154 (7,689 characters shown);
  - hybrid at w=1 .333;
  - embeddings only .513 (4,813 characters);
  - grep with its 3 rarest words .256 (29k characters).
- **On the keyword-heavy dev set (64 questions):** keyword .746, embeddings only .724, hybrid w=1 .791. The frozen adaptive rule (cov≥1.0 → w1, else w4) scores .754 on dev and .513 on bb19 — [PROGRESS.md](tests/PROGRESS.md)
- **The prototype contradicts LongMemEval's key-expansion gain.** Appending records' statements to the transcript passages they came from *hurt*: .754 → .724 with PPR, and .709 → .672 with BM25 only. v8 indexes record statements as passage keys instead — [PROGRESS.md](tests/PROGRESS.md)

### Inferences
- **The conflict between LongMemEval's +9.4% from fact keys and CORTEX's −3 to −4 points has a plausible cause [hypothesis].** Appending facts to the passage text changes BM25 length normalisation and duplicates records that also compete as separate documents. LongMemEval's keys point to the value without becoming a competing document.
  - The design implication: keys should be **separate fields or separate key rows that map to the same window** (multi-key, single value; section 6), not text appended to the window.
- **M2.1 Haiku "question keys" (doc2query-- with Claude Haiku, background) [hypothesis].**
  - (c) For each window, a background Haiku job writes 3–5 questions a user might later ask, deliberately paraphrased: the decision, its reason, its consequence, "why did X break". Each generated question is kept only if the current hybrid search ranks its source window in the top 10. This self-retrieval filter is the lexical stand-in for doc2query--'s ELECTRA filter (prior notes).
  - The kept questions are stored as key rows in their own FTS5 column and embedded too, all pointing to the window id.
  - Cost: one Haiku pass over the archive, comparable to the existing backfill (39 min for 1,653 records); no query-time cost.
  - (d) `ablate.py` pooled evidence seen at 8,000 characters. Targets: D-bb semantic and the v10 implicit-evidence class. Guards: the abstention items (false hits) and D-bb-lit.
  - (e) This is the strongest index-time lever for "no shared keywords" questions. The risk is hallucinated keys raising false matches, which is why the filter and abstention guard are required.
- **M2.2 Inference-free learned sparse channel (OpenSearch doc-v3-distill) [hypothesis].**
  - (c) Run the 67M document encoder in a background helper. torch 2.2.2 and transformers 4.56.0 exist for `/usr/bin/python3` (3.9) on this machine (measured). Keep the stdlib scripts unchanged and treat the helper like `cortex_embed`.
  - Store `(token_id, window_id, weight)` in SQLite with an index on `token_id`. At query time, WordPiece-tokenise (the `tokenizers` 0.22 package is present, or a stdlib WordPiece over `vocab.txt`), weight by `idf.json`, and score with `SELECT window_id, SUM(w*idf) … WHERE token_id IN (…) GROUP BY window_id`.
  - Estimated 10–40 ms for about 10 query tokens over ≤30k windows (not measured). Document encoding of a 67M BERT on this CPU is likely tens of documents per second, similar to all-MiniLM via Ollama (measured 10–20 documents/s).
  - (d) Judge-free `eval_retrieval.py` strict ±3 on bb19 (keyword .154 / embeddings .513), then `ablate.py` pooled with the channel added to RRF.
  - (e) Uncertain. It is MS MARCO-style training on chat and code text, and dense already covers semantics. Its distinct value would be learned expansion of identifiers and short terms. Medium build cost.
- **M2.3 Embedding-neighbour term expansion [hypothesis].**
  - (c) In the background, embed each distinct archive term with idf ≥ 2 once, using all-MiniLM. Store each term's top-3 neighbours with cosine ≥ τ that also occur in the archive.
  - At query time, add the neighbours of the question's rare terms as OR terms at weight 0.3 in a second FTS5 query, fused by RRF at weight 0.5. Cost about 1 ms from a precomputed table.
  - (d) The same `ablate.py` targets as M2.1. Compare against #9, since both add terms.
  - (e) Cheap. It bridges synonyms ("cache" → "redis") but not implicit reasoning. Diaz et al. found global embeddings (which all-MiniLM is) weaker for expansion than corpus-local ones. The cheaper, stdlib-only variant is probably the better first test: neighbours by co-occurrence statistics (PMI) computed over the project's own archive.
- **M2.4 ColBERT (answerai-colbert-small-v1) as a reranker over ≤50 windows [hypothesis].**
  - (c) ONNX Runtime 1.20.1 is present for `python3` 3.13 (measured).
  - A query-time document encoding of 50 windows of about 256 tokens with a 33M encoder costs about as much as a same-size cross-encoder. By FLOP arithmetic, assuming a bge-small-like encoder (12 layers, 384 wide, about 22M non-embedding parameters; unverified), the cost is 2 × 22M × 12.8k tokens ≈ 0.55 TFLOP. That is roughly 2–5 s on a laptop CPU at 100–300 GFLOP/s effective throughput, which is over budget.
  - Precomputing document token vectors avoids that cost. Uncompressed fp16 storage would be about 30k windows × 200 tokens × 96 dims × 2 bytes ≈ 1.1 GB (arithmetic); PLAID-style 2-bit residuals cut this by roughly 8×. Query encoding plus MaxSim over 100 precomputed candidates is then likely tens of ms.
  - (d) Use the reranker tests in section 5.
  - (e) Defer until the cheaper channels are measured.
- **Do not add RM3 as a default.** Keep PRF behind the sufficiency gate (section 1); the prior notes' precision finding still stands.

### Gaps
- uniCOIL was not researched; like current SPLADE it needs a query encoder at search time, unlike SPLADE-doc and the OpenSearch doc models.
- No source measures SPLADE-doc, OpenSearch inference-free models or uniCOIL on conversational or chat-log retrieval.
- No CPU latency is published for answerai-colbert-small or for PLAID at small corpus sizes (≤100k passages).

## 3. Associative and causal retrieval (HippoRAG 2, GraphRAG local, LightRAG, graphs of meaning): why co-occurrence PPR failed and what works

### Takeaway
Graph retrieval helps when the answer sits one hop beyond what the question names, *and* when both seeds and edges carry meaning. HippoRAG 2's own ablations make the point:
- Changing only how the query is linked to the graph swings average recall@5 by 27.5 points (query-to-triple 87.1 vs query-to-node 59.6).
- Dropping passage nodes costs 6.1 points.

CORTEX's co-occurrence PPR has the configuration those ablations penalise: subject-name seeds, edges with no meaning, and hub nodes.

Independent evaluations agree:
- Graph-RAG is equal to or below vanilla RAG on single-hop and fact questions, and only about 65.8% of answer entities even appear in an LLM-built KG.
- On GraphRAG-Bench, vanilla RAG with reranking matches or beats graph methods on fact retrieval (Novel set: 60.92 vs HippoRAG2 60.14 and MS-GraphRAG 49.29). HippoRAG2 leads on complex reasoning (53.38 vs 42.93) at almost the same prompt size (1,008 vs 879 tokens), while LightRAG and MS-GraphRAG cost 39k–331k tokens per query.
- LightRAG collapses in reproduction.
- Gains concentrate on multi-hop, temporal and summarisation questions.

What works in memory systems is a graph of time-stamped *facts* used as one extra channel beside BM25 and cosine. Zep's version gains 17 points on LongMemEval temporal reasoning but loses 7–14 points on assistant-turn recall.

For CORTEX, the testable successor to PPR is typed "meaning edges" between windows and records, such as decision→reason, problem→fix, rejected-for and supersedes. They would be extracted at write time and followed one hop from the top hits as **evidence expansion**, not as a ranker.

### Cited Findings

#### HippoRAG 1 and 2: mechanism and the ablations that matter *(prior notes)*
- **HippoRAG 1** — [HippoRAG](https://arxiv.org/html/2405.14831):
  - Graph: phrase nodes come from LLM OpenIE triples, plus synonym edges at cosine > 0.8.
  - Seeds: query entities found by an LLM, linked to graph nodes by embedding.
  - Scoring: PPR with damping 0.5 and restart weights scaled by node specificity 1/|P_i| (fewer passages → higher weight).
  - Results: strong where a bridge entity is needed (2Wiki R@5 89.5 vs ColBERTv2 68.2), weak on simple QA (NQ R@5 44.4 vs dense 75.4).
- **HippoRAG 2** — [HippoRAG 2](https://arxiv.org/html/2502.14802):
  - Graph: passage nodes are added, connected to their phrases by context edges.
  - Seeds: the whole query is embedded and matched against triples; an LLM filters the matched triples. All passage nodes are also seeds, weighted by dense similarity × 0.05.
  - Fallback: if no triple survives the filter, dense results are returned directly.
  - Recall@5 averages 78.2, against NV-Embed-v2's 73.4.
- **HippoRAG 2 ablations, recall@5 average over MuSiQue, 2Wiki and HotpotQA (Table 4):**
  - full system 87.1;
  - NER-to-node linking 74.6;
  - **query-to-node 59.6**;
  - **no passage nodes 81.0**;
  - no triple filter 86.4.

  — [HippoRAG 2](https://arxiv.org/html/2502.14802)
- **Cost:** about $15 and 60 min per 10,000 passages to index with GPT-3.5, and one LLM call per query — [HippoRAG](https://arxiv.org/html/2405.14831)

#### Independent evaluations of graph RAG *(prior notes unless stated)*
- **HippoRAG 2's re-runs (F1 averaged over 7 sets):** NV-Embed-v2 57.0, GraphRAG 49.6, RAPTOR 48.8, LightRAG 6.6 — [HippoRAG 2](https://arxiv.org/html/2502.14802)
- **Systematic RAG vs GraphRAG comparison** — [RAG vs GraphRAG](https://arxiv.org/html/2502.11371):
  - On NQ (F1): RAG 64.78, Community-GraphRAG (Local) 63.01, HippoRAG2 61.03.
  - Only about 65.8% of answer entities appear in the constructed KG (HotpotQA).
  - Triplet-only retrieval scores 39.20 vs RAG's 88.60.
  - Concatenating both contexts ("Integration") gains +6.4%.
- **LazyGraphRAG** builds a noun-phrase co-occurrence graph with no LLM at index time and defers all LLM use to query time [self-reported, Microsoft] — [LazyGraphRAG](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/)
- **GraphRAG-Bench ("When to use Graphs in RAG", arXiv 2506.05690v3; GPT-4o-mini; accuracy on the Novel set by task: fact retrieval / complex reasoning / contextual summarise / creative generation)** — [GraphRAG-Bench](https://arxiv.org/html/2506.05690v3):
  - RAG without rerank: 58.76 / 41.35 / 50.08 / 41.52
  - **RAG with rerank: 60.92 / 42.93 / 51.30 / 38.26**
  - MS-GraphRAG: 49.29 / 50.93 / 64.40 / 39.10
  - HippoRAG: 52.93 / 38.52 / 48.70 / 38.85
  - **HippoRAG2: 60.14 / 53.38 / 64.10 / 48.28**
  - LightRAG: 58.62 / 49.07 / 48.85 / 23.80
  - Fast-GraphRAG: 56.95 / 48.55 / 56.41 / 46.18
  - RAPTOR: 49.25 / 38.59 / 47.10 / 38.01
  - Lazy-GraphRAG: 51.65 / 49.22 / 58.29 / 43.23
  - On the Medical set, HippoRAG2's fact-retrieval score is 66.28, against 64.73 for RAG with rerank.
- **GraphRAG-Bench costs and evidence** — [GraphRAG-Bench](https://arxiv.org/html/2506.05690v3):
  - Average prompt tokens per query (Novel set): vanilla RAG 879, HippoRAG2 1,008, RAPTOR 3,441, Fast-GraphRAG 4,204, HippoRAG 7,208, MS-GraphRAG local 38,707, LightRAG 100,832, MS-GraphRAG global 331,375.
  - Evidence recall favours graph methods on multi-hop and summarisation questions; HippoRAG reaches 87.9–90.9% on Novel complex reasoning and summarise.
  - The paper says basic RAG "is comparable to or outperforms GraphRAG in simple fact retrieval tasks", and that graph advantages "emerge clearly as questions grow more complex".
  - The extraction found inconsistencies between the paper's prose and its tables (e.g. a token figure for global GraphRAG).

#### Graphs of meaning (facts, time, links) in memory systems
- **Zep/Graphiti** — [Zep](https://arxiv.org/html/2501.13956):
  - Three subgraphs: raw episodes (a "non-lossy data store"), entities with **fact edges**, and communities.
  - Fact edges are bi-temporal. An LLM invalidates contradicted edges.
  - Search runs three channels: cosine, BM25 and breadth-first search over n hops. Rerankers available: RRF, MMR, episode-mentions, node-distance and cross-encoder. Top 20 edges and nodes are returned.
- **Zep on LongMemEval-S [self-reported; latency includes the network]** — [Zep](https://arxiv.org/html/2501.13956):
  - gpt-4o: 60.2% full context → **71.2%**, with 115k → 1.6k context tokens and 28.9 s → 2.58 s latency.
  - gpt-4o-mini: 55.4% → 63.8%.
  - Per category, gpt-4o-mini → gpt-4o:
    - temporal reasoning 36.5 → 54.1 / 45.1 → 62.4;
    - multi-session 40.6 → 47.4 / 44.3 → 57.9;
    - preference 30.0 → 53.3 / 20.0 → 56.7;
    - **single-session-assistant 81.8 → 75.0 / 94.6 → 80.4 (worse)**;
    - knowledge-update 76.9 → 74.4 (worse) / 78.2 → 83.3.
- **A-MEM (NeurIPS 2025)** writes a structured note (context, keywords, tags) for each memory, following "the basic principles of the Zettelkasten method".
  - An LLM links it to historical memories "where meaningful similarities exist".
  - New memories can update older notes' attributes ("memory evolution").
  - It reports "superior improvement against existing SOTA baselines" on six foundation models; numbers were not extracted.
  - LLM work happens at write time — [A-MEM](https://arxiv.org/abs/2502.12110)
- **CausalRAG (Findings of ACL 2025)** builds a causal graph from documents, matches the query to graph nodes, follows causal paths and summarises them for the generator. It claims better faithfulness, context recall and context precision than regular and graph RAG. Numbers were not extracted, and an LLM is used at query time — [CausalRAG](https://arxiv.org/html/2503.19878v3)

#### CORTEX's own graph results [measured]
- **Held-out graph test:** graph minus no-graph on relational questions was +.046 [−.021, +.117] and on control −.062, which failed the pre-registered bar. Graph queries fired 0 of 90 times before the fixes and 39 of 90 after. The graph added only +.012 relational recall — [PROGRESS.md](tests/PROGRESS.md)
- **PPR over subjects↔passages:** +5.2 points on the dev set, +0 on held-out (.609 both). It doubled latency and was turned off by default. Measured cost: +80–150 ms — [PROGRESS.md](tests/PROGRESS.md)
- **Seeding in the shipped code:** PPR seeds are linked subject names (`'s:' + s`) plus first-pass BM25 hits, and the PPR ranking is fused with lexical results by RRF — [cortex_search.py](skills/cortex/scripts/cortex_search.py)

### Inferences
- **Why co-occurrence PPR gave no held-out gain (diagnosis from the ablations above) [hypothesis]:**
  1. **Seeds.** Seeds come from subject-name linking, the analogue of HippoRAG 2's NER-to-node and query-to-node linking (74.6 and 59.6 against 87.1 for query-to-triple). Paraphrased questions link to the wrong subject or to none.
  2. **Meaning-free edges.** Co-occurrence connects everything mentioned together. Project-wide hubs such as the project name, "eval" or "memory" absorb probability mass. HippoRAG needed node specificity (1/|P_i|) to counter exactly this, and CORTEX's PPR has no equivalent. That is unverified: I did not read `R.ppr`.
  3. **Coverage.** Extraction drops details. CORTEX's failure analysis found dropped list items, caveats and two-hop consequences, and Han et al. found 65.8% answer-entity coverage. A graph cannot route to evidence it does not contain.
  4. **Question mix.** Most held-out questions are answerable by direct lexical or dense match (on the graph set, grep scored .875). PPR then mostly reshuffles evidence that is already found, and the step-function finding says reshuffling inside the pack is worth little.
- **M3.1 Typed meaning edges extracted at write time; one-hop evidence expansion at read time [hypothesis].**
  - (c) Extend the Haiku extractor with edges *between windows and records*: `decided-because` (decision → reason window), `fixed-by` (problem → fix), `rejected-for`, `supersedes`, `caused`/`broke`, `depends-on`. Each edge cites both line ranges.
  - At read time, for the top 3 windows, append the partner window of each typed edge (with a short "linked as: reason/fix/superseded-by" label) within the character budget. Expansion is capped at 2 partners per hit.
  - Cost: one SQLite lookup per hit, under 5 ms. No PPR.
  - (d) The planned v10 "implicit evidence" class: evidence shares no content word with the question and is not adjacent to a lexical hit. Metric: evidence seen at 8,000 characters. Guards: D-bb-lit and D-shop/D-hack controls via `ablate.py`'s pooled rule.
  - (e) Large on implicit and causal questions if extraction recall is good; neutral elsewhere. Cost: one more extraction field in the existing Haiku job.
- **M3.2 HippoRAG 2-style seeding, if PPR is kept at all [hypothesis].**
  - (c) Seed from *records matched by embedding the whole query against record statements* (the query-to-triple analogue) plus first-pass windows weighted by their scores (passage nodes, weight about 0.05 relative). Remove subject-name seeds, and add node specificity to the restart vector.
  - (d) `ablate.py` against the accepted bundle with PPR on.
  - (e) Expect at most a few points on relational sets, at +80–150 ms. Lower priority than M3.1.
- **GraphRAG global/local and LightRAG do not fit.** All need LLM calls at query time, and LightRAG's reproductions collapse. LazyGraphRAG's co-occurrence graph is what CORTEX already has, and it works only with an LLM at query time.

### Gaps
- No published ablation tests PPR seeded by BM25 alone on conversational memory.
- No paper found measures "typed causal edges as one-hop evidence expansion" against plain retrieval on chat logs. M3.1 is untested.

## 4. Temporal retrieval (time-aware query expansion, bi-temporal graphs, "as of" reconstruction, current state after many changes)

### Takeaway
Temporal questions are where keyword retrieval is weakest.
- LongMemEval's naive round-level recall on temporal-reasoning questions is the lowest in its tables (R@5 .421).
- A GPT-4o time-range filter combined with fact keys lifts round-level R@10 from .499 to .722.
- The same filter driven by Llama-3.1-8B *lowers* recall, because the model invents ranges.
- Zep's bi-temporal fact edges show the largest per-category gains on temporal reasoning (+17 points) and mixed results on knowledge updates.
- Chronos, a dated event calendar of subject–verb–object tuples beside the raw turns, searched by an agent with dense and grep tools, reports 92.6–95.6% on LongMemEval-S [self-reported]. Its event calendar "accounts for a 58.9% gain on the baseline", the largest single component.

For CORTEX the cheap path is deterministic:
- parse explicit dates and relative expressions with rules, and return "no time" when there are none;
- use `valid_from`/`valid_to` and chat timestamps to filter or boost;
- for current-state questions, return the latest dated evidence with its supersession chain;
- show a date on every pointer (idea #12);
- add a Chronos-style dated event index built by Haiku in the background, since an LLM is allowed at index time.

### Cited Findings
- **LongMemEval time-aware query expansion (Table 4, temporal-reasoning subset)** — [LongMemEval](https://arxiv.org/html/2410.10813):
  - Session values, R@10: K=V .651; with GPT-4o expansion .707; K=V+fact .721; with GPT-4o expansion **.797**.
  - Round values, R@10: K=V .499; with GPT-4o expansion .495; K=V+fact .550; with GPT-4o expansion **.722**.
  - Round values, R@5: K=V .421; with GPT-4o expansion .451; with Llama-3.1-8B expansion **.384**.
  - Reported average recall gains: 11.3% at round level and 6.8% at session level.
- **How the expansion works** — [LongMemEval](https://arxiv.org/html/2410.10813):
  - At index time, Llama-3.1-8B extracts dated events (`{"date": "YYYY/MM/DD", "event": …}`) from user messages and skips events whose date cannot be inferred.
  - At query time, an LLM infers a start and end date from the question and the question date, or returns N/A; both prompts use 10 in-context examples.
  - GPT-4o correctly returned no range for questions without a time reference. Llama-3.1-8B often invented one and pruned relevant memory.
- **Commercial assistants are weak on temporal reasoning.** In LongMemEval's human study (TR column), ChatGPT with GPT-4o scored .435, ChatGPT with GPT-4o-mini .652, and Coze .043–.391 — [LongMemEval](https://arxiv.org/html/2410.10813)
- **Zep bi-temporal model** — [Zep](https://arxiv.org/html/2501.13956):
  - Each fact edge carries t_valid/t_invalid (when the fact held) and t′_created/t′_expired (when the system recorded or retired it).
  - On a contradiction with overlapping time, the older edge's t_invalid is set to the new edge's t_valid, and new information wins on the T′ timeline.
  - LongMemEval temporal reasoning: 36.5 → 54.1 (gpt-4o-mini) and 45.1 → 62.4 (gpt-4o). Knowledge update: 76.9 → 74.4 and 78.2 → 83.3 [self-reported].
- **CORTEX's failure analysis lists "stale/wrong-episode on current-state/temporal" answers as a cause.** CORTEX already has `valid_from`/`valid_to` and supersession chains in records. Idea #12 (dates on every evidence pointer, `CORTEX_DATES`, default on in code) is under test — [PROGRESS.md](tests/PROGRESS.md), [cortex_search.py](skills/cortex/scripts/cortex_search.py)
- **Chronos (arXiv 2603.16862, Mar 2026; the same group as "Is Grep All You Need?") [self-reported]** — [Chronos](https://arxiv.org/abs/2603.16862):
  - Index: dialogue becomes "subject-verb-object event tuples with resolved datetime ranges and entity aliases" (about 105 characters each), kept in a structured event calendar beside a turn calendar that preserves full context.
  - Query: dynamic prompting produces per-question retrieval guidance, then the agent runs "an iterative tool-calling loop over both calendars".
  - Results on LongMemEval-S (500 questions): 92.60% (Low) and 95.60% (High), "an improvement of 7.67% over the best prior system". Ablation: "the events calendar accounts for a 58.9% gain on the baseline"; other components 15.5–22.3%.
  - Secondary summaries say Low = GPT-4o and High = Claude Opus 4.6 (unverified) — [emergentmind](https://www.emergentmind.com/papers/2603.16862)
- **TReMu (Findings of ACL 2025).** Uses "time-aware memorization": session events are summarised with their inferred dates. The LLM then writes Python code to do the temporal arithmetic and pick the answer. On the authors' LoCoMo-derived multiple-choice temporal benchmark, GPT-4o went from 29.83 (standard prompting) to 77.67. These numbers come from the abstract via a search summary — [TReMu](https://arxiv.org/html/2502.01630v2)
- **Hindsight / TEMPR (arXiv 2512.12818) [self-reported, vendor].**
  - Results: with an open 20B model, accuracy rises from 39% (full context) to 83.6%. A larger backbone reaches 91.4% on LongMemEval and 89.61% on LoCoMo, against 75.78% for the strongest prior open system — [Hindsight](https://arxiv.org/abs/2512.12818)
  - TEMPR is described in the press as four parallel searches (semantic vectors, BM25, graph traversal over shared entities, temporal filtering) merged by RRF. The paper's own description and ablations were not read — [VentureBeat](https://venturebeat.com/data/with-91-accuracy-open-source-hindsight-agentic-memory-provides-20-20-vision)

### Inferences
- **M4.1 Rule-based time-range parser, no LLM [hypothesis].**
  - (c) Stdlib regex for ISO and slash dates, month and weekday names, "yesterday/last week/N days ago/earlier this month", "before/after/since/until", and "first/last/latest/most recent", resolved against the question date (now, or the asking chat's date). It returns N/A when no expression matches. That is the property GPT-4o had and Llama-8B lacked.
  - With a range, either filter candidates to windows dated inside the range ± slack, or boost them by RRF. With "before/after <event>", resolve the event's date from the first-pass top hit, then filter. That is a deterministic two-step.
  - Cost: under 1 ms, plus an SQL date filter.
  - (d) LME-dev100 by `question_type` (temporal-reasoning and knowledge-update) with `ablate.py` evidence seen; guard the other types. Then the D-shop/D-hack current-state items.
  - (e) Expected gains are concentrated on temporal subsets, where LongMemEval saw +7 to +17 R@10 points with a good range extractor. Precision depends on how well relative dates resolve; chat timestamps exist, so they are resolvable.
- **M4.2 "As of" / current-state view [hypothesis].**
  - (c) For queries with "currently/now/still/latest/what do we use", group candidate records and windows by subject. Lead with the latest-dated evidence per subject, then the supersession chain (old → new with dates), and mark superseded windows. `valid_to` and `supersedes` already exist. For "as of <date>", reconstruct state by taking, per subject, the last record with `valid_from ≤ date` and `valid_to` empty or after the date.
  - (d) The current-state category of D-shop/D-hack and the compaction "state at the boundary" items (test set; only after freezing).
  - (e) Mainly fixes stale-answer errors. Cheap.
- **M4.3 Timeline output for order/duration questions [hypothesis].** `memory_timeline` exists. Feed its date-ordered list into the pack whenever the parser sees ordering words, so the agent can do the arithmetic. This is the step TReMu-style methods hand to code.
- **M4.4 Dated event index built in the background (Chronos-style) [hypothesis].**
  - (c) Extend the Haiku extractor to emit, per window, short dated event tuples (subject, verb, object, resolved absolute date range, aliases). Index time is where an LLM is allowed. Resolve relative dates ("yesterday", "last sprint") against the chat timestamp at extraction.
  - Store them in a separate FTS5 table plus date columns. Each tuple points back to its window, as a key view under M6.1. Query time stays deterministic: the M4.1 parser plus FTS5 and a date filter, about 5–10 ms.
  - (d) LME-dev100 temporal-reasoning and multi-session evidence seen, against the accepted bundle (`ablate.py`), with the other question types as guards.
  - (e) Chronos attributes its largest gain to this component, but in an agent loop with frontier models. Expect the largest temporal gain of anything in this section. Cost: one more field in the Haiku job.

### Gaps
- LongMemEval does not give the exact filtering mechanics (hard filter vs boost) in the extracted text.
- No source evaluates a rule-based (non-LLM) time-range parser on LongMemEval.

## 5. Rerankers usable locally on CPU (bge-reranker-v2-m3, ms-marco-MiniLM): do they beat RRF fusion on conversational memory, and at what latency?

### Takeaway
Cross-encoders add the most on top of first-stage lexical retrieval in published IR:
- BEIR: +11% average over BM25.
- Anthropic: reranking on top of contextual hybrid search cut top-20 failures from 2.9% to 1.9%.

I found no controlled result showing a cross-encoder beating RRF fusion on conversational memory. Zep/Graphiti includes one but reports no isolated ablation, and Hindsight's channels are fused by RRF (secondary sources). On GraphRAG-Bench (documents, not chats), adding a reranker raised fact-retrieval evidence recall from 61.37 to 83.21 but answer accuracy only from 58.76 to 60.92.

The only clean CPU measurement found is Qdrant's [vendor]: MiniLM-L6 over ONNX Runtime took p99 36–51 ms per request of about 30 pairs, but on an Apple M4 Max with short documents. Scaled by FLOP arithmetic to this 2019 i9 and to 128–256-token windows, bge-reranker-v2-m3 (0.6B) is out of reach within 0.5 s and MiniLM-L6 (22.7M) is borderline for 20 windows. TinyBERT-L2 (about 4 MB) fits; it scores 69.84 nDCG@10 on DL19 against MiniLM-L6's 74.30.

Ollama has no rerank endpoint: `POST /api/rerank` returns 404 on version 0.31.1 (measured here). A reranker therefore needs ONNX Runtime (present for python3.13) or torch (present for `/usr/bin/python3` 3.9), outside the stdlib scripts.

The step-function finding limits the upside: a reranker only helps if it moves evidence from ranks 9–20 into the budgeted top 6–8. It cannot recover evidence that first-stage retrieval missed.

### Cited Findings
- **Sentence-Transformers MS MARCO cross-encoders.** Columns are nDCG@10 on TREC DL19 / MRR@10 on MS MARCO dev / docs per second; the page does not state the hardware for docs per second — [SBERT](https://www.sbert.net/docs/cross_encoder/pretrained_models.html):
  - TinyBERT-L2-v2: 69.84 / 32.56 / 9,000
  - MiniLM-L2-v2: 71.01 / 34.85 / 4,100
  - MiniLM-L4-v2: 73.04 / 37.70 / 2,500
  - **MiniLM-L6-v2: 74.30 / 39.01 / 1,800**
  - MiniLM-L12-v2: 74.31 / 39.02 / 960
  - electra-base: 71.99 / 36.41 / 340
- **Other rerankers are listed with no numbers on the same page:** bge-reranker (base, large, v2-m3, v2-gemma, v2-minicpm-layerwise), jina-reranker v1-tiny and turbo, mxbai-rerank xsmall/base/large, and gte-reranker-modernbert-base — [SBERT](https://www.sbert.net/docs/cross_encoder/pretrained_models.html)
- **bge-reranker-v2-m3** — [HF card](https://huggingface.co/BAAI/bge-reranker-v2-m3):
  - Size: 0.6B parameters (F32), built on bge-m3 and multilingual. The example uses `max_length=512`.
  - Speed claims are qualitative only ("lightweight", "fast inference"). The fp16 tip and the layerwise example are GPU-oriented.
  - Benchmarks appear only as images.
- **BEIR *(prior notes)*.** BM25 plus cross-encoder averages +11% over BM25, but costs 6,100 ms per query on CPU against 450 ms on GPU (DBPedia, 1M documents), versus 20 ms for BM25 alone — [BEIR](https://arxiv.org/html/2104.08663)
- **Anthropic contextual retrieval *(prior notes)*.** Reranking the top 150 to the top 20 with Cohere cut the top-20 failure rate from 2.9% to 1.9%. In the cookbook's code set, Pass@10 went from 92.34% to 95.26% and Pass@20 from 94.29% to 97.45%. Rerank latency was *estimated* at 100–200 ms — [Anthropic](https://www.anthropic.com/news/contextual-retrieval), [Cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/capabilities/contextual-embeddings/guide.ipynb)
- **FlashRank** — [FlashRank](https://github.com/PrithivirajDamodaran/FlashRank):
  - Models: default ms-marco-TinyBERT-L-2-v2 (about 4 MB), ms-marco-MiniLM-L-12-v2 (about 34 MB), rank-T5-flan (about 110 MB), ms-marco-MultiBERT-L-12 (about 150 MB), and the listwise rank_zephyr_7b (about 4 GB GGUF).
  - "No Torch or Transformers needed. Runs on CPU."
  - No CPU timings ("Detailed benchmarking, TBD").
- **answerai-colbert-small-v1 as a reranker.** At 33.4M parameters it reports BEIR 53.79 and claims to beat cross-encoders its size [self-reported] — [HF card](https://huggingface.co/answerdotai/answerai-colbert-small-v1)
- **Ollama has no rerank endpoint.** On this machine, Ollama 0.31.1 answered `POST /api/rerank` with HTTP 404 [measured, 2026-11-07]. Installed models are nomic-embed-text, mxbai-embed-large, all-minilm:l6-v2, qwen2.5:3b-instruct and qwen3.5:9b; no reranker.
  - A third-party guide says standard Ollama "has no direct reranking API" and scores pairs through the embeddings endpoint as a workaround — [glukhov.org](https://glukhov.org/fr/rag/reranking/reranking-with-ollama-qwen3-reranker-golang/)
  - Converted reranker models such as bge-reranker-v2-m3 circulate for Ollama, with no documented endpoint — [CodeWords](https://www.codewords.ai/blog/ollama-reranker)
- **Local runtime facts [measured, 2026-11-07]:**
  - CPU: Intel Core i9-9880H, 16 logical CPUs.
  - `/usr/bin/python3` 3.9 has torch 2.2.2, transformers 4.56.0 and tokenizers 0.22.0. `python3` 3.13 has onnxruntime 1.20.1 and numpy 2.2.2. Neither has sentence-transformers, fastembed or flashrank installed.
  - all-MiniLM query embedding over Ollama HTTP: 2.24 s and 2.06 s on the first two (cold) calls, then 0.41, 0.13 and 0.12 s, with a load average of about 40 from concurrent evals.
  - `cortex_embed.py` notes "~50–150 ms on a laptop CPU" per query embedding — [cortex_embed.py](skills/cortex/scripts/cortex_embed.py)
- **Zep/Graphiti lists the cross-encoder as its "most sophisticated and most computationally expensive" reranker,** beside RRF, MMR, episode-mentions and node-distance. No ablation is extracted — [Zep](https://arxiv.org/html/2501.13956)
- **Qdrant's CPU cross-encoder benchmark [vendor-measured]** — [Qdrant](https://qdrant.tech/blog/oxidizing-cross-encoders/):
  - Setup: Apple M4 Max with 48 GB RAM, "using all 14 CPU cores", `mteb/scidocs-reranking` with about 30 query-document pairs per request. Document length is not reported.
  - Runtimes: cross-encode-rs (Rust, ONNX Runtime), fastembed and sentence-transformers (both ONNX Runtime, CPU provider).
  - MiniLM-L6 (Xenova ONNX export), p99 per request: 36 ms (Rust), 49 ms (fastembed), 51 ms (sentence-transformers). The sentence-transformers p50 was 29 ms on the CPU provider and 213 ms when CoreML was picked.
  - jina-reranker-v2-base-multilingual, p50 per request: 131–191 ms.
  - Model session load: about 34–38 ms.
- **Other latency figures (secondary, search summary).** A Metarank JVM benchmark took 740 ms to encode 100 pairs with ce-msmarco-MiniLM-L6-v2 (about 7 ms per pair). Blog rules of thumb of "100–200 ms per document" conflict with the measurements and are unreliable — [Metarank](https://github.com/metarank/metarank/blob/stabledoc/doc/guide/search/cross-encoders.md)
- **Reranking in GraphRAG-Bench (documents; reranker model not given in the extraction)** — [GraphRAG-Bench](https://arxiv.org/html/2506.05690v3):
  - Evidence recall without → with rerank (Novel set): fact retrieval 61.37 → 83.21, complex reasoning 59.80 → 64.47, summarise 69.08 → 73.38.
  - Accuracy: fact retrieval 58.76 → 60.92, complex reasoning 41.35 → 42.93, creative generation 41.52 → 38.26 (worse).
- **RMM, Reflective Memory Management (ACL 2025).** "Retrospective Reflection" refines retrieval online with reinforcement learning, using the evidence the LLM actually cites as the signal; this is a learned reranking signal, though the abstract does not call it a reranker. It reports "more than 10% accuracy improvement over the baseline without memory management" on LongMemEval, with no isolated reranker number in the abstract — [RMM](https://arxiv.org/abs/2503.08026)
- **The Hindsight reranker leaderboard page returned HTTP 404 when fetched,** so no memory-benchmark reranker comparison could be read — [Hindsight leaderboard](https://benchmarks.hindsight.vectorize.io/leaderboard/reranker)

### Inferences
- **Latency by FLOP arithmetic [hypothesis, not measured; the machine was too loaded to benchmark]:**
  - **Per-token cost.** MiniLM-L6 has about 10.6M non-embedding parameters (6 layers of 384 hidden units and 1,536 FFN units), so roughly 21 MFLOP per token.
  - **MiniLM-L6:** reranking 20 windows of 128 tokens (2,560 tokens) is about 54 GFLOP, roughly 0.2–0.5 s at 100–300 GFLOP/s effective throughput on this CPU. Fifty windows of 256 tokens is about 270 GFLOP, roughly 1–3 s.
  - **TinyBERT-L2** (2 layers; about 4 MB in FlashRank) runs at 5× MiniLM-L6's throughput in the SBERT table (9,000 vs 1,800 docs/s), and is probably cheaper still by FLOPs. 50×256 tokens is therefore likely 0.2–0.5 s or less.
  - **bge-reranker-v2-m3** (XLM-R-large-sized, about 300M non-embedding parameters) is about 28× MiniLM-L6, so 20×128 tokens takes about 5–15 s. It is not viable per message on CPU.
  - Calibration against Qdrant's measurement: about 30 pairs in about 29–51 ms on a 14-core M4 Max implies short documents. SciDocs reranking items are, to my understanding, paper titles (unverified). For 128–256-token windows on an 8-core 2019 i9, expect several times that per request, which is consistent with the 0.2–0.5 s estimate above.
  - Verify these on an idle machine before any decision.
- **M5.1 Gated small cross-encoder rerank of the top 20 windows [hypothesis].**
  - (c) Run the reranker only when the match is partial or weak (the M1.4 gate) and the RRF top 20 contains more than one episode. Use ONNX Runtime for TinyBERT-L2 or MiniLM-L6, exported weights, and a WordPiece tokenizer. Hard-stop at 250 ms and fall back to RRF order.
  - Combine as RRF(RRF-list, CE-list) rather than replacing the order, because MS MARCO cross-encoders have never seen chat or code text.
  - It runs as a helper process (persistent, or an MCP-server-resident model so it is not reloaded per call), because the scripts are stdlib only.
  - (d) An `ablate.py` flag `CORTEX_RERANK=tinybert|minilm6` against the accepted bundle. Measure pooled evidence seen at 8,000 characters, any-evidence, and p50/p95 latency on an idle machine. Targets: D-bb semantic and LME-dev100. Per-set regressions flagged.
  - (e) Likely small. The packs are budget-cut, so reordering inside the top 20 only matters when evidence sits at ranks 9–20, and recall misses stay misses. Medium build cost: a new runtime dependency and a resident process.
- **M5.2 Cheaper "rerankers" that need no model [hypothesis].** Zep's episode-mentions reranker (boost windows whose subjects recur across many hits) and node-distance reranker (boost windows near the top hit in time or in the graph) are deterministic and fit stdlib. A **temporal-proximity rerank** fits too: boost windows from the same chat and nearby lines as the top-2 hits. That brings in the "next turn" evidence a grep agent sees by reading ±40 lines.
  - (d) The same `ablate.py` protocol. (e) Cheap; plausibly worth as much as a MiniLM cross-encoder on this data, untested.

### Gaps
- No controlled cross-encoder vs RRF comparison on conversational memory (LongMemEval, LoCoMo) was found.
- No published CPU latency for MiniLM-L6, TinyBERT-L2 or bge-reranker-v2-m3 at the relevant sizes (20–50 pairs of 128–256 tokens on an x86 laptop) was found. Qdrant's numbers are for an M4 Max with unreported, probably short, documents, and the SBERT throughput table states no hardware.
- No local measurement: the machine's load average was about 40 during this research.

## 6. Multi-vector or multi-view indexes (turn vs passage vs episode; small-to-big / parent-document retrieval)

### Takeaway
Granularity moves conversational-memory results by 5–14 points:
- **SeCom:** topical segments beat turn-level units by +6.0 GPT4Score with BM25 on LOCOMO and session-level units by +8.4, and BM25 beat MPNet at every granularity there.
- **LongMemEval:** round-level values with fact-expanded keys gave the best GPT-4o reading accuracy (top-10 .720), session-level keys gave the best recall, and summaries or keyphrases used as standalone keys were worse than raw text.
- **Dense X:** proposition-sized keys add +10.1 R@20 for unsupervised dense retrievers but only +2.7 for supervised ones. Finer keys help most when the retriever is weak or out of domain.

The consistent pattern is "match on small or expanded keys, return the larger raw unit" (small-to-big).

CORTEX's own results fit this:
- Evidence windows beat snippets at equal size.
- The evidence-first pack was kept (+7.7 evidence seen).
- The fused line view was dropped because line units crowded out passages.

The line view should become a *pointer into windows*, not a competing unit.

### Cited Findings
- **LongMemEval value granularity.** Decomposing sessions into rounds "significantly enhances reading performance" with GPT-4o and is similar with Llama-3.1-8B. Replacing values with summaries or facts "negatively impacts QA performance due to information loss", except on multi-session reasoning, where fact decomposition "consistently improves performance" — [LongMemEval](https://arxiv.org/html/2410.10813)
- **LongMemEval Table 3 (LongMemEval-M, Stella).** Columns are R@5, R@10, then GPT-4o accuracy at top-5/top-10 — [LongMemEval](https://arxiv.org/html/2410.10813):
  - round K=V: .582, .692; .615/.670
  - round K=V+fact: .644, .784; .657/**.720**
  - session K=V: .706, .783; .670/.676
  - session K=V+fact: .732, .862; **.714**/.700
- **Reading strategy.** A suboptimal reading strategy costs "up to a 10-point absolute performance drop" for GPT-4o, and Chain-of-Note with JSON formatting "consistently benefits" readers — [LongMemEval](https://arxiv.org/html/2410.10813)
- **SeCom (arXiv 2502.05589v3), LOCOMO at about a 4k-token budget, GPT4Score** — [SeCom](https://arxiv.org/html/2502.05589v3):
  - turn-level: BM25 65.58, MPNet 57.99;
  - session-level: BM25 63.16, MPNet 51.18;
  - SumMem 53.87; ConditionMem 65.92; MemoChat 65.10;
  - **SeCom (segments): BM25 71.57, MPNet 69.33**.
- **SeCom on Long-MT-Bench+ (about 1k tokens):** turn-level MPNet 84.91, session-level BM25 81.27, SeCom MPNet 88.81 — [SeCom](https://arxiv.org/html/2502.05589v3)
- **SeCom setup and denoising** — [SeCom](https://arxiv.org/html/2502.05589v3):
  - Segmentation: GPT-4 does the segmenting zero-shot; Mistral-7B and a RoBERTa model are the smaller alternatives.
  - Compression denoising (LLMLingua-2 at 75%) raised LOCOMO GPT4Score from 59.87 to 69.33 (MPNet).
  - Retrievers: BM25 and multi-qa-mpnet-base-dot-v1.
- **RAPTOR *(prior notes)*.** BM25 over RAPTOR's summary tree raised NarrativeQA ROUGE from 23.52 to 27.93 — [RAPTOR](https://arxiv.org/html/2401.18059)
- **Dense X Retrieval, propositions as retrieval units (Table 3, R@5 / R@20 averaged over 5 open-domain QA sets; passage → proposition)** — [Dense X](https://arxiv.org/html/2312.06648):
  - SimCSE 34.3/49.1 → 46.3/61.7;
  - Contriever 43.0/62.8 → 52.7/70.5;
  - DPR 57.3/69.5 → 59.9/72.2;
  - GTR 65.2/76.6 → 68.0/79.2.
  - The paper summarises this as +10.1 R@20 for unsupervised retrievers and +2.7 for supervised ones.
  - Downstream exact match at a 500-token budget (LLaMA-2-7B): +2.7 to +4.1.
  - Gains are largest on long-tail entities and on sets the supervised retrievers were not trained on (DPR on EntityQuestions: R@5 47.5 → 59.4). For supervised retrievers on NQ, TQA and WebQ the gains are small, and DPR is slightly worse on three of them.
- **Late chunking** runs the long-context embedding model over the whole text, then mean-pools per chunk, so each chunk's vector "keep[s] context from surrounding text". No training is needed, but it requires "long context embedding models". The abstract gives no numbers — [Late chunking](https://arxiv.org/abs/2409.04701)
- **Mix-of-Granularity** trains a router (with a soft-label loss) to pick the chunk granularity per query. MoGG treats documents as graphs to retrieve "distantly situated snippets". The abstract gives no numbers — [MoG](https://arxiv.org/abs/2406.00456)
- **CORTEX evidence-window experiment (dev, 64 questions; share of `must_include` tokens visible, characters per question)** — [PROGRESS.md](tests/PROGRESS.md):
  - snippet pack .690 at 5,567 characters;
  - 6 windows of ≤600 characters .725 at 5,229;
  - 10 windows of ≤1,200 characters .782 at 8,915;
  - whole passages .824 at 15,174.
- **Idea ledger** — [EXPERIMENTS.md](research/EXPERIMENTS.md):
  - #2, the evidence-first pack, was kept: +0.077 [+0.059, +0.098] pooled evidence seen.
  - #3, the line view fused by RRF, was dropped: −0.014 [−0.036, +0.007], with regressions on D-bb literal (−0.112) and graph (−0.048) and +72 ms.
  - The next variant listed is a "matched-line strip appended instead of fused".
- **LongMemEval-S (judge-free, evidence seen)** — [PROGRESS.md](tests/PROGRESS.md):
  - CORTEX keyword v8 pack .609 at 4.5k characters; v9 pack .638 at 5.6k;
  - grep ranked@6000 .770 at 5.9k; grep all-words .924 at 79k;
  - v9 plus the line view .685 at 5.0k (175 ms).

### Inferences
- **M6.1 Multi-key, single-value index (small-to-big) [hypothesis].**
  - (c) Keep the *value* unit as a topical window (passage or segment). Index several *key* views that each point to a window id:
    - matched lines/turns (the coordination view);
    - record statements;
    - Haiku question keys (M2.1);
    - dense vectors of the window;
    - an episode summary (Haiku, background) for multi-session questions.
  - Rank windows by RRF over views (each view's list mapped to window ids, max-pooled), then dedupe. Lines and records never compete with windows for slots; they only vote for them. This turns the dropped #3 into a key view instead of a value.
  - Cost: a few extra FTS5 lookups and dict merges, about 10–30 ms.
  - (d) `ablate.py` pooled evidence seen at 8,000 characters against the accepted bundle. Targets: LME-dev100 (where the line view helped) and D-bb-lit (where it hurt). Both must be ≥0.
  - (e) Expected to keep the LongMemEval gain without the D-bb regression. That is the most direct fix of a measured problem.
- **M6.2 Topical segmentation of chats at archive time, no LLM [hypothesis].**
  - (c) Split each chat at turn boundaries where the cosine similarity between adjacent turns' MiniLM vectors dips (a TextTiling-style valley), or where there is a time gap or a tool-use boundary. Cap segments at about 40–95 lines, the window size grep agents read.
  - SeCom used GPT-4 to segment. A Haiku background segmentation is the higher-quality option.
  - (d) The same `ablate.py` protocol, plus characters per question.
  - (e) The SeCom data suggest +6 to +8 points over turn- or session-level units on LOCOMO, but that is with GPT-4 segments and a different benchmark.
- **Late chunking would need a model and runtime change [hypothesis].** It needs a long-context embedding model and token-level outputs. all-MiniLM is a short-context model; to my knowledge it truncates at 256 word pieces, and Ollama's embed endpoint returns one pooled vector per input (both unverified here). The installed nomic-embed-text is the long-context candidate, measured on this CPU at about 2–5 docs/s through Ollama. Late chunking would need transformers or ONNX directly, so it is not a near-term option.
- **M6.3 Episode/summary keys only as keys, never as delivered values [hypothesis].** LongMemEval shows summary keys alone underperform but help multi-session questions as expansions. Summaries should route the search to windows, not replace them in the pack.
- **Small-to-big / parent-document retrieval.** The cited evidence for "match small, return big" is indirect (LongMemEval keys→values, SeCom segments, CORTEX windows). Vendor write-ups of "sentence-window" and "parent document" retrievers carry no controlled numbers that I found.

### Gaps
- No controlled published comparison of small-to-big vs fixed chunks on conversational memory was found; the evidence is indirect (above).
- SeCom's retrieval-recall-by-granularity numbers are only in figures and were not extracted.
