# Context economy and compaction survival: most useful evidence per token, and an LLM coding agent that survives context compaction (research notes for CORTEX, 2026-11-07)

Tags used on every number: **[reported]** = from the cited paper or doc; **[vendor]** = a vendor's claim with no public data; **[measured locally]** = measured on this machine's data, with the script cited; **[calculation]** = arithmetic from cited prices; **[hypothesis]** = untested. The new local measurement in this note is [bench/compaction_loss.py](bench/compaction_loss.py). It is stdlib only, runs over the 29 real compactions in `tests/eval-data/compaction/`, prints aggregates only, and never opens the question files. Each section puts (a) mechanism and (b) evidence under Cited Findings, and (c) build, (d) test and (e) impact/cost under Inferences.

## 1. Packing under a budget: submodular coverage, knapsack, MMR, query-aspect coverage, "sufficient context" detection

### Takeaway
A July 2026 paper independently confirms CORTEX's central finding. Answer accuracy is predicted by whether the answer-bearing text survives into the packed context ("answer-in-context"), not by retrieval recall. In that paper, budgeted submodular packing beats top-k truncation and LLMLingua-2, but only matches a tuned query-focused heuristic, and CORTEX's coverage-aware selection already is such a heuristic. A better packer should therefore give low single-digit gains. Larger gains are likely from two cheaper levers: a budget that adapts to a sufficiency signal, and per-aspect coverage where Claude itself names the aspects.

### Cited Findings
**The objective: answer-in-context (= CORTEX's "evidence seen")**
- (a) "Answer-in-context" measures whether a gold answer survives into the packed context. The authors argue it is the quantity budgeted RAG should optimise. (b) It adds ΔR² = 0.17–0.27 over recall across three multi-hop datasets. Among questions where all gold was retrieved, whether packing keeps the answer separates exact match by 4.6×. A packing change that raised document coverage without raising answer-in-context left accuracy flat, and compression that destroyed the answer span lowered both — [arXiv 2607.00725](https://arxiv.org/abs/2607.00725) [reported]
- Same paper: casting context construction as budgeted submodular maximisation gives a packer that beats deployed top-k truncation and LLMLingua-2 compression across three reader families, four scales and four budgets, at equal or lower token cost. Against a hand-tuned query-focused heuristic ("which we show approximates the same objective") it only reaches parity, winning outright only where evidence density is the binding constraint — [arXiv 2607.00725](https://arxiv.org/abs/2607.00725) [reported]
- Its Hugging Face summary gives up to +5.1 F1 over a focused heuristic, MMR and naive packing on HotpotQA at a 160-token budget with a 3B reader, over three seeds — [HF paper page](https://huggingface.co/papers/2607.00725) [reported, seen via search summary only; small reader and tiny budget, so treat as an upper bound]
- CORTEX: answer score is a step function of how much cited evidence text the agent saw. Evidence-first packing (raw passages under their record) raised evidence seen by 7.7 pts at an equal 8k-character budget — CORTEX's own measurement, reported in the research brief and recorded in [local: commit d7e611a](../../.git) ("v9: evidence-first pack (kept: +7.7 evidence seen pooled)") [measured locally]
- Evidence-window curve, dev set of 64 questions (share of must_include tokens visible, average characters shown): current pack .690 at 5,567 characters; windows 6×≤600 .725 at 5,229; 10×≤1,200 .782 at 8,915; whole passages .824 at 15,174 — [local: tests/PROGRESS.md, 2026-11-04](../../tests/PROGRESS.md) [measured locally]
- Pure grep vs CORTEX, same dev set, strict ±3 lines: grepping every question word reaches recall .985 at 309,084 characters per question; ranked grep cut at 9k characters .560; CORTEX v8.1 + all-minilm .791 at 7,426 characters — [local: tests/PROGRESS.md, 2026-11-05](../../tests/PROGRESS.md) [measured locally]

**Submodular, knapsack, MMR**
- (a) AdaGReS: a set-level objective of query–chunk relevance minus intra-set redundancy, with greedy selection under a token budget using marginal gains, and a closed-form, instance-adaptive relevance/redundancy trade-off (no manual λ). The objective is proven ε-approximately submodular under practical embedding-similarity conditions, so greedy is near-optimal. (b) The abstract reports "consistent improvements" on Natural Questions and a high-redundancy drug corpus, with no headline numbers — [arXiv 2512.25052](https://arxiv.org/abs/2512.25052)
- RCD (ACL Findings 2026): knapsack-constrained subset selection with a monotone submodular relevance + coverage + diversity objective. Positional heuristics work best at low budgets on extractive tasks, while MMR improves LLM generation — [ACL Anthology 2026.findings-acl.2114](https://aclanthology.org/2026.findings-acl.2114/) [reported; read via search summary only]
- TREC RAG 2025 (WING-II): a greedy submodular objective picks K=24 segments from a pool of up to 100, balancing coverage, relevance and domain diversity. The authors conclude that upstream evidence selection matters more than surface rewriting for answer quality — [TREC paper](https://trec.nist.gov/pubs/trec34/papers/WING-II.rag.pdf) [read via search summary only]
- Greedy maximisation of a monotone submodular function under a cardinality constraint is within about 63% (1 − 1/e) of the optimum — [Mixpeek guide](https://www.mixpeek.com/guides/diversity-aware-retrieval-mmr-dpp) (general result, not a RAG measurement)
- Distractors hurt: "the retriever's highest-scoring documents that are not directly relevant to the query… negatively impact the effectiveness of the LLM". Adding random documents improved accuracy by up to 35% in that setup — [Power of Noise, arXiv 2401.14887](https://arxiv.org/abs/2401.14887) [reported; the random-document result is counter-intuitive and setup-specific, so flag it as hype until replicated]
- More passages is not monotone: output quality "initially improves first, but then subsequently declines" as retrieved passages increase, with retrieved "hard negatives" a key cause — [arXiv 2410.05983](https://arxiv.org/abs/2410.05983). OP-RAG shows the same inverted U as chunks increase — [arXiv 2409.01666](https://arxiv.org/abs/2409.01666)
- Even one distractor lowers performance against a needle-only baseline, and four lower it further — [Chroma Context Rot](https://www.trychroma.com/research/context-rot)

**Query-aspect coverage**
- (a) SETR identifies a query's information requirements with chain-of-thought, then selects a set of passages that collectively satisfy them, replacing per-passage reranking. (b) It outperforms proprietary LLM-based rerankers and open-source baselines on multi-hop RAG in answer correctness and retrieval quality; the abstract gives no numbers — [arXiv 2507.06838](https://arxiv.org/abs/2507.06838)

**Sufficient-context detection (Google, ICLR 2025)**
- (a) The paper defines "sufficient context" and builds an autorater that classifies whether the retrieved context holds enough to answer. (b) Autorater accuracy on 115 human-labelled instances: Gemini 1.5 Pro 1-shot 0.930 (F1 0.935), 0-shot 0.870, FLAMe 24B 0.878, TRUE-NLI (T5-11B) 0.826, and a contains-ground-truth baseline 0.809 — [arXiv 2411.06037v3](https://arxiv.org/html/2411.06037v3) [reported]
- "Larger models with higher baseline performance (Gemini 1.5 Pro, GPT 4o, Claude 3.5) excel at answering queries when the context is sufficient, but often output incorrect answers instead of abstaining when the context is not" — [arXiv 2411.06037](https://arxiv.org/abs/2411.06037)
- Claude 3.5 Sonnet on the human-annotated subset: with sufficient context 85.7% correct, 11.1% abstain, 3.2% hallucinate; with insufficient context 9.6% correct, 53.8% abstain, 36.5% hallucinate. Comparable figures for GPT-4o with insufficient context: 23.1 / 61.5 / 15.4 — [arXiv 2411.06037v3](https://arxiv.org/html/2411.06037v3) [reported]
- State-of-the-art LLMs are still correct 35–62% of the time with insufficient context — [arXiv 2411.06037v3](https://arxiv.org/html/2411.06037v3)
- Selective generation (a logistic regression on the sufficiency label plus self-rated confidence) raises the fraction of correct answers among those given by 2–10% for Gemini, GPT and Gemma. It gave no benefit for Gemma 27B on Musique — [arXiv 2411.06037v3](https://arxiv.org/html/2411.06037v3)
- Sufficiency varies by dataset: FreshQA 77.4% sufficient, Musique about 44.6%. Context lengths of 2,000, 6,000 and 10,000 tokens were tested — [arXiv 2411.06037v3](https://arxiv.org/html/2411.06037v3)

### Inferences
**Explicit budgeted packer**
- (c) Build: replace the "skip covered passages" rule with an explicit greedy over about 50 candidate windows from the FTS5 + embedding RRF list. Objective: F(S) = Σ over aspects a of w_a · max over p in S of rel(p, a), plus μ × (rare query terms covered), minus λ × redundancy (line-range overlap, cosine > 0.9 to an already chosen window). Select by marginal gain per character until the budget is spent, then check the best single item (the standard knapsack guard). This is stdlib only, the all-minilm vectors already exist, and the 50×10 score matrix takes milliseconds. Query-variant embeddings cost about 70 ms each (hybrid search 158 ms vs keyword 84 ms, [PROGRESS 2026-11-05](../../tests/PROGRESS.md)), so cap them at 3 to stay under 0.5 s.
- (d) Test: arms are current, MMR (λ = .5 and .7) and the submodular packer. Measure evidence seen at 4k, 8k and 12k characters, tune on the tuning sets (dev 64 + bb19), then freeze and confirm on held-out D-shop/D-hack. Success = at least +3 pts at 8k with no loss at 4k.
- (e) Impact: expect +1–4 pts evidence seen [hypothesis], because a tuned query-focused heuristic already reaches parity (2607.00725). Cost: about one day, plus about 10 ms latency.

**Sufficiency-adaptive budget (likely the bigger lever) [hypothesis]**
- (c) Build: compute a per-query sufficiency proxy, the share of query aspects (Claude's `--alt` variants plus each part of a multi-part question) and rare terms covered by at least one strong window. Combine it with the existing strong/partial/weak match strength and missing-terms note. Spend about 4k characters when every aspect is strongly covered, 8k by default, and 12–15k when coverage is partial or weak. End the pack with an explicit line such as `covered: A, B; missing: C (try memory_grep "C")`.
- (d) Test, two parts. (1) Judge-free: fixed 8k vs adaptive on the same sets. Success = fixed-8k evidence seen at ≤75% of the mean characters, or +3 pts at equal mean characters. (2) Predictive validity on existing graded runs, with no new runs: the AUROC of match strength and the coverage proxy for per-question correctness, and separately for the abstention items.
- (e) Impact: the local curve shows evidence seen rising from .690 to .782 to .824 as characters go 5.6k → 8.9k → 15.2k, so the marginal evidence per character roughly halves past about 9k. Spending the extra characters only where coverage is incomplete should save a sizeable share of characters at equal evidence [hypothesis]. Cost: 1–2 days.

**Aspect coverage written by Claude itself (zero extra model calls) [hypothesis]**
- (c) Build: let `memory_search` accept `aspects: [...]`; Claude already writes query variants. The packer then guarantees at least one window per aspect, round-robin by marginal gain. This gets SETR's set selection without a reranker LLM in the loop.
- (d) Test: the minimum over aspects of evidence seen, on multi-part questions, plus per-fact completeness from the judge.
- (e) Impact: moderate on multi-part, cross-chat and summary questions; nil on single-fact questions.

**Using sufficiency for abstention**
- Claude 3.5 Sonnet hallucinated 36.5% of the time on insufficient context, and models are right 35–62% of the time even then. So show the weak flag and require one more search and grep before abstaining, rather than abstaining on the flag alone. The v9 rules already say "abstain only after two searches and two greps".
- A per-message Haiku sufficiency judge is out of budget: a nested `claude -p --model haiku` call took 5–7 s ([PROGRESS 2026-11-02](../../tests/PROGRESS.md)). Use it only as an explicit tool or in background jobs.

### Gaps
- I found no study of submodular packing over conversational or agent memory, or with frontier readers at 4–15k-character budgets. The reported gains come from small readers and tiny budgets.
- I read the RCD and WING-II results only via search summaries, not the full papers.
- No published CPU latency for SETR-style selection.
- The sufficient-context autorater was validated on only 115 instances.

## 2. Context compression: LLMLingua 1/2, LongLLMLingua, RECOMP, Selective Context, gist tokens; does it keep accuracy; CPU options

### Takeaway
Token-level pruning works on redundant prompts (few-shot demos, chain-of-thought exemplars, long prose). Independent comparisons favour extractive selection, and the 2026 answer-in-context study shows that compression which cuts answer spans lowers accuracy; its packer beat LLMLingua-2. CORTEX's evidence is mostly exact strings (paths, numbers, identifiers), where deleting tokens is risky. Its own experiments already found shortening evidence neutral to harmful: one-sentence records lost to raw passages, and a line-level view was neutral with two regressions. Soft-prompt methods (gist tokens, ICAE) need model weights and cannot be used with Claude. The compression worth having is restorable: drop bulk, keep a pointer.

### Cited Findings
- (a) Selective Context prunes low self-information content using a small causal LM. (b) A 50% reduction in context cost gives 36% less inference memory and 32% less inference time, with only −0.023 BERTScore and −0.038 faithfulness across four tasks (arXiv papers, news, long conversations) — [arXiv 2310.06201](https://arxiv.org/abs/2310.06201) [reported]
- (a) LLMLingua: a coarse-to-fine budget controller, iterative token-level compression with a small LM, and instruction-tuned distribution alignment. (b) Up to 20× compression "with little performance loss" on GSM8K, BBH, ShareGPT and Arxiv-March23 — [arXiv 2310.05736](https://arxiv.org/abs/2310.05736) [reported; these are mostly redundant ICL/CoT prompts, so flag 20× as hype for evidence QA]
- (a) LongLLMLingua: question-aware compression plus reordering against position bias. (b) Up to +21.4% on NaturalQuestions with about 4× fewer tokens (GPT-3.5-Turbo), 94.0% cost reduction on LooGLE, and 1.4–2.6× end-to-end speed-up when compressing about 10k-token prompts at 2–6× — [arXiv 2310.06839](https://arxiv.org/abs/2310.06839) [reported; the method explicitly targets position bias as one of its three goals, so part of the gain may come from countering a 2023 model's position bias rather than from compression itself (my inference)]
- (a) LLMLingua-2: token classification with a bidirectional encoder (XLM-RoBERTa-large or mBERT) trained on GPT-4-distilled labels. It only deletes tokens, so output stays faithful to the input. (b) 3–6× faster than prior compressors, with 1.6–2.9× lower end-to-end latency at 2–5× compression, on MeetingBank, LongBench, ZeroScrolls, GSM8K and BBH — [arXiv 2403.12968](https://arxiv.org/abs/2403.12968) [reported]
- (a) RECOMP: a trained extractive sentence selector and an abstractive summariser. The compressor can return an empty string when the documents are irrelevant ("selective augmentation"). (b) A compression rate as low as 6% with minimal loss on language modelling and open-domain QA — [arXiv 2310.04408](https://arxiv.org/abs/2310.04408) [reported]
- Independent comparison: "extractive compression often outperforms all the other approaches, and enables up to 10x compression with minimal accuracy degradation", and "token pruning methods often lag behind extractive compression" — [arXiv 2407.08892](https://arxiv.org/abs/2407.08892). Its search summary adds that query-aware abstractive summaries gain up to 10 points on multi-document QA at 30×, and that LongLLMLingua variants often behaved worst — [arXiv 2407.08892 (via search summary)](https://huggingface.co/papers/2407.08892)
- (a) Provence frames context pruning as sequence labelling unified with reranking, and detects how much to prune per context. (b) Pruning with "negligible to no drop in performance, in various domains and settings, at almost no cost in a standard RAG pipeline" — [arXiv 2501.16214](https://arxiv.org/abs/2501.16214)
- A budgeted packer beats LLMLingua-2 compression at equal or lower token cost; "prompt compression that destroys the answer span lowers both" answer-in-context and accuracy — [arXiv 2607.00725](https://arxiv.org/abs/2607.00725)
- Gist tokens: a model trained to compress prompts into cacheable gist tokens reaches up to 26× compression, up to 40% fewer FLOPs and 4.2% wall-time speed-up (LLaMA-7B, FLAN-T5-XXL). It requires fine-tuning the model — [arXiv 2304.08467](https://arxiv.org/abs/2304.08467)
- ICAE: about 1% extra parameters gives 4× context compression on Llama. It requires model weights — [arXiv 2307.06945](https://arxiv.org/abs/2307.06945)
- Restorable compression in production: "the content of a web page can be dropped from the context as long as the URL is preserved", and a document's contents can be omitted "if its path remains available in the sandbox" — [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)
- Anthropic: agents keep "lightweight identifiers (file paths, stored queries, web links, etc.)" and load data just in time; Claude Code uses head/tail on large data "without ever loading the full data objects into context" — [Anthropic engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Local evidence on shortening evidence: appending record statements to their source passages hurt (.754 → .724, strict, with PPR), and coverage-aware selection helped — [PROGRESS 2026-11-04](../../tests/PROGRESS.md). A line-level view "dropped by the rule: neutral, two regressions" — [local: commit d7e611a](../../.git) [measured locally]

### Inferences
- (c) CPU options in this stack:
  - **Query-focused line trimming** (stdlib + the existing Ollama embeddings): score each line of a window by BM25 term hits and embedding similarity, keep matched lines ±1 plus the window header, and mark elisions as `…(L1203–L1240)` so they can be restored. This is the extractive family with the best independent evidence, but CORTEX's line-level view was already neutral at the 8k budget. Revisit only for small budgets (the ≤300-token inject, the 4k tier) [hypothesis].
  - **LLMLingua-2 / Provence** need PyTorch plus an encoder model, which breaks the stdlib-only rule. The abstracts give no CPU latency, and adding the dependency needs the user's OK. Treat them as an offline experiment only.
  - **Structural, restorable compression at archive time** (safe): collapse tool-output bulk in archived passages (progress bars, repeated log lines, base64, long JSON, lockfiles) into `[elided N lines: Lx–Ly]`, while the index keeps the full text. This costs nothing at query time and raises distinct evidence per character.
- (d) Test, offline and judge-free: at equal 4k and 8k budgets, compare raw windows, line-trimmed windows, archive-elided windows and (if the dependency is approved) LLMLingua-2 at 2×. Metrics: must_include exact-token survival (evidence seen), plus answer score on a 40-question subset. Kill rule: drop any arm that lowers evidence seen at equal budget.
- (e) Impact: token pruning should be neutral to negative on CORTEX's exact-string evidence [hypothesis, backed by 2607.00725 and the local records-vs-passages result]. Archive-time elision should be small but positive at small budgets [hypothesis]; it is about half a day of work with no query-time latency.
- Novel combination [hypothesis]: a **two-resolution pack**. The top 2–3 windows go in raw; the next 5–10 appear only as one-line pointers (record statement + `chat:L-range`) that the agent can open. This only pays if the agent opens pointers: in the v8 held-out run Claude opened them in about 25 of 90 questions ([PROGRESS 2026-11-04](../../tests/PROGRESS.md)). So measure the open rate alongside evidence seen.

### Gaps
- No CPU latency figures for LLMLingua-2 or Provence in the sources read.
- I found no compression study on coding-agent transcripts, where paths, identifiers and numbers dominate.
- I did not read the full per-task tables of Jha et al. (2407.08892).

## 3. Position effects: "lost in the middle" and ordering of long tool outputs

### Takeaway
LLMs use the start and end of long inputs best and the middle worst, and the same bias shows up in what LLM summaries keep. The most actionable result for a retrieval pack is order-preserving RAG: chunks kept in their original document order scored 6–7 points higher than relevance order. For Claude specifically, Anthropic advises data first and the query last. CORTEX's archive is a narrative, so the default to test is chronological order within subject groups, with the newest evidence last; the alternatives are best-first and "sandwich" (best at both ends). Our compaction measurement shows a strong recency bias in Claude Code's own summaries.

### Cited Findings
- Lost in the Middle: on multi-document QA and key-value retrieval, "performance is often highest when relevant information occurs at the beginning or end of the input context, and significantly degrades when models must access relevant information in the middle", even for explicitly long-context models — [arXiv 2307.03172](https://arxiv.org/abs/2307.03172)
- The cause is a U-shaped attention bias that favours the beginning and end "regardless of their relevance". Calibrating it ("found-in-the-middle") improves RAG by up to 15 points, but needs access to model internals — [arXiv 2406.16008](https://arxiv.org/abs/2406.16008)
- Retrieval reordering is a "simple yet powerful training-free optimization" against the long-context RAG decline caused by hard negatives — [arXiv 2410.05983](https://arxiv.org/abs/2410.05983)
- OP-RAG keeps retrieved chunks in their original order ("j_l > j_m ⇔ l > m"). On EN.QA it scored 44.43 F1 vs 38.40 for relevance-ordered RAG (128 chunks); on EN.MC 88.65 vs 81.22 (192 chunks). With 48K tokens it scored 47.25 F1 vs 34.26 for Llama3.1-70B reading 117K tokens without RAG — [arXiv 2409.01666v1](https://arxiv.org/html/2409.01666v1) [reported]
- Anthropic: "Place your long documents and inputs near the top of your prompt, above your query", and "Queries at the end can improve response quality by up to 30 percent in tests, especially with complex, multidocument inputs". It also advises asking Claude to quote the relevant parts first ("ground responses in quotes") — [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) [vendor]
- Chroma (18 models, 194,480 calls, 8 input lengths × 11 needle positions): shuffled haystacks beat coherent ones for all 18 models. Focused LongMemEval prompts (about 300 tokens) beat full ones (about 113k tokens) for every model, and the gap was largest for Claude, driven by abstentions — [Chroma Context Rot](https://www.trychroma.com/research/context-rot) [reported]
- With minimal lexical overlap between question and needle, 11 of 13 models fall below 50% of their short-context baseline at 32K, and GPT-4o drops from 99.3% to 69.7% — [NoLiMa, arXiv 2502.05167](https://arxiv.org/abs/2502.05167)
- Summaries show the same U: "LLMs faithfully summarize the beginning and end of documents but neglect middle content", and prompting can direct attention to specific positions — [arXiv 2410.23609](https://arxiv.org/abs/2410.23609). Book-length summaries show "a systematic over-emphasis on events occurring towards the end of the book" — [FABLES, arXiv 2404.01261](https://arxiv.org/abs/2404.01261)
- In 29 real Claude Code compactions, specifics whose **last** mention fell in the newest fifth of the replaced segment were kept verbatim in the summary 43.0% of the time, against 9.2% for the oldest fifth (the fifths in between: 10.5%, 13.8%, 20.9%). By **first** mention: 17.6 / 12.2 / 16.1 / 20.9 / 39.0%, a slight U dominated by recency — [bench/compaction_loss.py](bench/compaction_loss.py) [measured locally]
- Manus "recitation": constantly rewriting a todo.md "pushes the global plan into the model's recent attention span" to avoid lost-in-the-middle and goal drift, over about 50 tool calls per task — [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)

### Inferences
- (c) Candidate orders, each an O(n) sort with no added latency:
  1. best-first;
  2. chronological (archive order) within subject groups, with groups ordered by best score;
  3. sandwich (strongest windows first and last);
  4. a one-line header (coverage and newest-evidence date) on top, evidence in chronological order, newest last.
- In an agent loop the question sits earlier in context and the tool result comes after it, the reverse of "query last". Echoing the question's aspects at the end of the tool output ("Aspects: …; answer from the lines above; quote them") would recreate Claude's preferred layout for a few dozen tokens [hypothesis]. Generation starts right after the tool result, so its end is the recency slot: put the newest dated evidence there, since "latest dated evidence beats a record" is already a v9 rule.
- (d) Test: identical packs in the 4 orders plus the echo variant, on dev and held-out sets, paired, 2 runs, per-fact judge. Evidence seen is identical across arms by construction, so this isolates position. Report overall answer score, and separately the current-state-after-churn and temporal categories and the count of stale-record answers.
- (e) Impact: expect 0–5 pts overall, more on churn and temporal questions [hypothesis; OP-RAG's +6–7 F1 is the prior]. Cost: hours.
- For compaction: summaries keep recent specifics, so pins should favour OLD ones. The oldest 40% of a replaced span keeps at most 10.5% of its specifics.

### Gaps
- I found no study of ordering within a single long tool result in an agent loop, and no published position curves for current Claude models. The "up to 30%" figure is vendor-only.
- I did not check whether the "random documents help" result (Power of Noise) has been replicated.

## 4. Compaction and summarisation loss; agent context management; the "loss-aware compaction memory" idea

### Takeaway
Summaries lose detail in a predictable way. They keep recent, repeated and assistant-stated material and drop old, once-mentioned and user-stated specifics: in our 29 real Claude Code compactions only 19% of unique specifics survive verbatim. The research and practitioner consensus (MemGPT, ReadAgent, Manus, JetBrains, Anthropic) is to keep the raw history outside the context and make compression restorable through pointers, which CORTEX already does. I found no published precedent for loss-aware compaction memory (diff the summary against the replaced span, pin the dropped specifics with line pointers, re-anchor after compaction). It combines MemGPT recall storage, ReadAgent gist-plus-lookup, Manus restorable compression and Pyramid/FineSurE-style coverage checking. Theory supports the hybrid: pure selection can be strictly worse than a generated summary, so keep the summary and add a selected pin set. In Claude Code it can only run after the fact: PreCompact cannot steer the summary, PostCompact receives it, and SessionStart(compact) can inject up to 10,000 characters. The diff should be tiered:
- regular expressions for specifics: exact and free;
- existing records plus a lexical check, with background Haiku as arbiter, for decisions, rejections and corrections;
- no CPU entailment model on the live path.

### Cited Findings
**How Claude Code compacts (official sources)**
- Claude Code passes the message history to the model to summarise. It keeps "architectural decisions, unresolved bugs, and implementation details", discards redundant tool outputs and messages, and continues with the summary plus "the five most recently accessed files". Anthropic's advice is to "Start by maximizing recall… then iterate to improve precision", and it warns that "overly aggressive compaction can result in the loss of subtle but critical context". Tool-result clearing is "one of the safest lightest touch forms of compaction". Sub-agents return condensed summaries of 1,000–2,000 tokens — [Anthropic engineering, 2025-09-29](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- What survives compaction:
  - CLAUDE.md, unscoped rules and auto memory are re-injected from disk.
  - Up to five read or edited files are re-read; a file over 5,000 tokens comes back as a path only.
  - Skill bodies are re-injected, capped at 5,000 tokens each and 25,000 in total.
  - "Context that hooks added earlier" is summarised with the rest.
  - SessionStart hooks matching `compact` run again, and their output is added.
  — [context-window docs](https://code.claude.com/docs/en/context-window.md), as recorded in [prior notes](<../Coding agent memory techniques/coding_agent_memory.md>)
- User controls: users can steer compaction with `/compact <focus>`, summarise part of a conversation with `/rewind`, set the auto-compact threshold with `/autocompact`, and enable idle compaction — [context-window docs](https://code.claude.com/docs/en/context-window.md), as recorded in [prior notes](<../Coding agent memory techniques/coding_agent_memory.md>)
- PreCompact: matchers are `manual` and `auto` (auto includes idle compaction). Its input carries `trigger` and `custom_instructions` (the `/compact` text; always null for auto). It can only block, with exit 2 or `"decision": "block"`. Blocking a proactive auto-compaction skips it; blocking a compaction that recovers from a context-limit error surfaces that error and the request fails. Claude Code discards its `systemMessage` and `continue` fields — [hooks docs](https://code.claude.com/docs/en/hooks)
- PostCompact receives `compact_summary` and has no decision control: it "can't affect the compaction result but can perform follow-up tasks" — [hooks docs](https://code.claude.com/docs/en/hooks)
- Exit-0 stdout reaches Claude only for UserPromptSubmit, UserPromptExpansion, SessionStart and PostModelSwitch. For other events Claude Code writes it to the debug log — [hooks docs](https://code.claude.com/docs/en/hooks)
- `additionalContext`, `systemMessage` and plain stdout are each capped at 10,000 characters. Longer output is saved to a file, and Claude gets the path plus a preview of up to 2,000 characters. The docs also say "PreCompact stdout is exempt from the file-saving behavior", without saying why — [hooks docs](https://code.claude.com/docs/en/hooks.md)
- SessionStart input has `source: "compact"` but no summary field. The lifecycle text lists "…Stop or StopFailure, followed by TeammateIdle, PreCompact, PostCompact, and SessionEnd…". It gives no order between PostCompact and SessionStart(compact) — [hooks docs](https://code.claude.com/docs/en/hooks.md)
- `async: true` runs a command hook in the background with no timeout enforced; `asyncRewake` wakes Claude on exit 2 and shows the hook's stderr as a system reminder — [hooks docs](https://code.claude.com/docs/en/hooks.md)
- 27 of the 29 real summaries contain Claude Code's template sections, including "Primary Request and Intent" and "All user messages" — [bench/compaction_loss.py](bench/compaction_loss.py) [measured locally]
- The Claude API's server-side compaction (`compact_20260112`, beta `compact-2026-01-12`):
  - It triggers at 150,000 input tokens by default.
  - `instructions` "completely replace the default prompt".
  - `pause_after_compaction` returns the compaction block, so the client can append content before continuing.
  - On Claude 5.1+ the summariser sees only the visible conversation, not earlier thinking.
  — [Claude API compaction docs](https://platform.claude.com/docs/en/build-with-claude/compaction-threshold); [Messages beta reference](https://platform.claude.com/docs/en/api/beta/messages)
- Context editing (tool-result clearing) alone gave +29%, and with the memory tool +39%, on an internal agentic-search eval. In a 100-turn web-search eval it cut token use by 84% — [Claude blog, 2025-09-29](https://claude.com/blog/context-management) [vendor; internal eval, no public data]

**What real Claude Code summaries drop (29 events)** — [bench/compaction_loss.py](bench/compaction_loss.py) [measured locally] unless marked otherwise
- Scale: summaries 11.6k–37.5k bytes (median 20.5k) replaced 41k–403k bytes of readable text (median 139k), measured as the size of each event's `summary.md` and `lost.txt`. The selection step's own `lost_chars` field gives 24k–230k characters (median 77k) and `summary_chars` 12.0k–37.6k (median 20.9k) — [local, git-ignored: tests/eval-data/compaction/events.json](../../tests/eval-data/compaction/events.json). The two "replaced" figures differ because `lost.txt` also carries `[L<n> date time ROLE]` block headers and formatting; the research brief's "25–400k characters" spans both measures. Pre-compaction contexts were 163,141–997,761 tokens, median 560,484 — [local, git-ignored: tests/eval-data/compaction/pre_context_tokens.json](../../tests/eval-data/compaction/pre_context_tokens.json) (events built by `tests/tools/compaction_set.py`).
- 12,784 unique specifics appeared in the replaced segments; **19.2% occur verbatim in the summary** (per-event median 20.9%). By type:

| Type | Kept verbatim | Note |
|---|---|---|
| Numbers | 13.1% | |
| Paths | 14.6% | 48.4% if the basename alone counts |
| Filenames | 30.0% | |
| Identifiers | 22.8% | |
| CLI flags | 24.1% | |
| Hex hashes | 20.9% | per-event median 8.4% |
| URLs | 10.0% | per-event median 0% |

- By mention count: mentioned once, 13.4% kept; 2–3 times, 17.4%; 4 or more times, 35.7%.
- By who first mentioned it: user 12.8%, assistant 27.0%, tool output 19.8%, sub-agent or agent messages 8–13%. Specifics first seen in an **earlier compaction summary** inside the span kept 21.2%, so loss cascades across successive compactions.
- User messages: the first 60 characters appear verbatim in the summary for 52.9% of 847 messages. User messages with correction or negation cues (n=183) have median distinctive-word coverage of 33%, with 38% below 25%. Messages without cues (n=150) have a median of 100% but 30% below 25%: a bimodal split, kept verbatim or dropped.
- Assistant sentences that state decisions or rejections (n=277): median distinctive-word coverage 12%, with 62% below 25%. This lexical proxy undercounts paraphrase.
- Pin-list size per event, with a pointer per item:

| Pin set | Items, median (p90) | Characters, median (p90) |
|---|---|---|
| All dropped specifics | 292 (642) | 10.4k (19.2k) |
| Salient (mentioned ≥2 times or user-originated) | 159 (290) | 5.4k (9.5k) |
| From user/assistant prose, mentioned ≥2 times | 32 (131) | 0.8k (2.5k) |

- Speed: the unoptimised research script processed all 29 events (4.33 MB) in 16.3 s, about 0.4 s per 100k characters.
- Caveats: verbatim matching undercounts paraphrased retention. Many specifics in tool output are irrelevant. The count ignores what Claude Code re-injects besides the summary (CLAUDE.md, up to 5 files, skills). All events come from one user's projects.
- After compaction, either memory arm re-added a median of about 3–4k tokens to answer a question about lost details, keeping about 95% of the compression. Grep's tail is heavier: p90 10k vs 6k tokens. This is CORTEX's own compaction-survival run on these 29 events, reported in the research brief (harness: [tests/tools/compaction_set.py](../../tests/tools/compaction_set.py)) [measured locally].

**Research on summary loss and raw-history alternatives**
- MemGPT, deep memory retrieval. Fixed-context baselines "see a lossy summarization of the past five conversations to mimic an extended recursive summarization procedure"; MemGPT pages over the full history instead:

| Model | Accuracy, lossy summary | Accuracy, MemGPT | ROUGE-L, lossy summary → MemGPT |
|---|---|---|---|
| GPT-3.5 Turbo | 38.7% | 66.9% | .394 → .629 |
| GPT-4 | 32.1% | 92.5% | .296 → .814 |
| GPT-4 Turbo | 35.3% | 93.4% | .359 → .827 |

  — [arXiv 2310.08560v2](https://arxiv.org/html/2310.08560v2) [reported; the authors designed the task]
- ReadAgent stores gist memories and "take[s] actions to look up passages in the original text". It extends effective context 3.5–20× and beats retrieval, full-context and gist-only baselines on QuALITY, NarrativeQA and QMSum — [arXiv 2402.09727](https://arxiv.org/abs/2402.09727)
- Parallel Context Compaction (May 2026): summarisation "is inherently lossy", and the blocking call "stalls agent inference for tens of seconds". Prompt instructions on summary volume "are largely ignored", and as context grows, output length and "the information it retains fluctuate substantially from run to run" — [arXiv 2605.23296](https://arxiv.org/abs/2605.23296)
- Context Compaction Theory (Aug 2026) defines two games: a selection game (keep a subset of state) and a generation game (a bounded summary). Generation is equivalent to one-way communication complexity, and selection is a restricted class of protocols. "There exists a set of queries for which generation needs strictly less budget than selection." It includes a case study of Anthropic's compaction endpoint on set-membership queries — [arXiv 2608.01326](https://arxiv.org/abs/2608.01326)
- ACE names "brevity bias, which drops domain insights for concise summaries" and "context collapse, where iterative rewriting erodes details over time". It replaces them with structured incremental updates: +10.6% on agents, +8.6% on finance — [arXiv 2510.04618](https://arxiv.org/abs/2510.04618)
- JetBrains, "The Complexity Trap" (SWE-agent on SWE-bench Verified, 5 model configurations). Observation masking keeps the last M=10 observations, replaces older ones with placeholders and keeps reasoning and actions. It halves cost vs the raw agent and matches LLM summarisation (N=21 turns summarised at a time, the last 10 kept):

| Model | Raw agent | Observation masking | LLM summary |
|---|---|---|---|
| Qwen3-Coder 480B | 53.4% at $1.29 | 54.8% at $0.61 | 53.8% at $0.64 |
| Gemini 2.5 Flash (thinking) | 40.4% | 36.4% | 31.4% |

  - Summaries lengthened trajectories by about 13–15%: summaries "act as a reinforcing signal, encouraging the agent to keep going", and may mask failure signals.
  - Summary calls cost up to 7.2% of the instance cost.
  - A hybrid cut cost a further 7% vs masking and 11% vs summarisation.
  — [arXiv 2508.21433v3](https://arxiv.org/html/2508.21433v3). OpenHands and Cursor use LLM summarisation — [abstract](https://arxiv.org/abs/2508.21433) [reported]
- ACON refines natural-language compression guidelines "based on failure analysis", comparing runs where the full context succeeds and the compressed one fails. It cuts peak tokens 26–54% while improving task success over compression baselines (AppWorld, OfficeBench, Multi-objective QA), distils the compressor into smaller models, and lifts small agents by up to 46% — [arXiv 2510.00615](https://arxiv.org/abs/2510.00615). A secondary summary adds that distilled compressors keep over 95% of the teacher's accuracy, and that history compression can raise API cost by breaking KV-cache reuse — [MSR page via search summary](https://www.microsoft.com/en-us/research/?p=1173094) [secondary]
- Manus: restorable compression (see §2), recitation (see §3), and "keep the wrong stuff in": "Erasing failure removes evidence" — [Manus, 2025-07-18](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)
- Cognition uses a separate LLM to "compress a history of actions & conversation into key details, events, and decisions", and fine-tuned a smaller model for it ("this is in fact something we've done at Cognition"). It publishes no numbers — [Cognition, 2025-06-12](https://cognition.com/blog/dont-build-multi-agents)
- Multi-turn use costs a 39% average drop vs single-turn across six tasks, and "when LLMs take a wrong turn in a conversation, they get lost and do not recover". This is why corrections are worth pinning — [arXiv 2505.06120](https://arxiv.org/abs/2505.06120)
- Recursive summarisation makes long dialogues more consistent and complements long-context and retrieval models — [arXiv 2308.15022](https://arxiv.org/abs/2308.15022)

**Ways to diff a summary against its source**
- Lite2Pyramid keeps human-written Summary Content Units and replaces the human presence judgement with an NLI model. It has the best summary-level correlation with humans among 15 metrics. Lite3Pyramid extracts the units automatically with semantic role labelling — [arXiv 2109.11503](https://arxiv.org/abs/2109.11503)
- FineSurE, an LLM-based fine-grained evaluator, scores completeness by key-fact alignment and beats NLI-, QA- and LLM-based state of the art, "especially on the completeness and conciseness dimensions" — [arXiv 2407.00908](https://arxiv.org/abs/2407.00908)
- MiniCheck builds small fact-checkers "that have GPT-4-level performance but for 400x lower cost"; MiniCheck-FT5 (770M parameters) reaches GPT-4 accuracy on LLM-AggreFact — [arXiv 2404.10774](https://arxiv.org/abs/2404.10774)
- FABLES found that no LLM faithfulness rater "correlates strongly with human annotations, especially with regard to detecting unfaithful claims". It also gives a typology of omission errors — [arXiv 2404.01261](https://arxiv.org/abs/2404.01261)

**Prior art in the Claude Code ecosystem**
- cc-compact: a PreCompact hook writes a Markdown memory file (task state, in-progress todos, user preferences), and a second hook points the agent to it after compaction — [PyPI cc-compact](https://pypi.org/project/cc-compact/) [read via search summary only]
- claude-code-context-profiler is listed as a "PreCompact ledger and per-component context profiler for Claude Code"; the page would not render — [PyPI](https://pypi.org/project/claude-code-context-profiler/)
- Secondary claims I could not trace to a primary source:
  - "multi-session information retention of only 37%" for summarisation — [Morph](https://www.morphllm.com/compaction-vs-summarization)
  - compaction-induced policy violation rates above a no-policy baseline — [SoftwareSeni](https://www.softwareseni.com/what-context-compaction-throws-away-and-how-to-measure-the-loss/)
  - [unverified; flagged as hype]

### Inferences
**Prior work.** The nearest designs:
- MemGPT: evict to recall storage, keep a summary, page back in;
- ReadAgent: gist plus page lookup;
- Manus: drop content, keep the path;
- ACON: learn what compression loses from failures;
- cc-compact: snapshot task state at PreCompact.

None that I found computes the summary-vs-source difference and pins only what the summary dropped, so this is a novel combination [hypothesis]. Context Compaction Theory argues for the hybrid rather than replacing the summary: keep Claude Code's generated summary, add a selected pin set, and keep everything restorable through `memory_open` pointers.

**(c) Build in CORTEX**
1. **PreCompact** (synchronous, under about 200 ms; it can only block, so never block). Record the replaced span: transcript path, last line, and the previous compact boundary (CORTEX already parses `isCompactSummary` and `compact_boundary` in [cortex_status.py](../../skills/cortex/scripts/cortex_status.py)). Then spawn detached jobs: archive and index catch-up for the span (`cortex_archive.py --index`, already started from SessionStart in [cortex_hook.py](../../skills/cortex/scripts/cortex_hook.py)), and, only if Stop-capture did not run, a Haiku extraction of the span's claims with the shared extraction guide. In the Parallel Compaction paper's own 8B–120B serving setup, the blocking summarisation call stalls inference for tens of seconds (2605.23296). Claude Code's compaction time was not measured here, but it is also a blocking LLM call, so these jobs can run in parallel with it.
2. **PostCompact** (`async: true`; it has `compact_summary`). Two tiers:
   - Tier 1: regex specifics in the span checked against the summary, using the logic of [bench/compaction_loss.py](bench/compaction_loss.py): numbers matched with boundaries, paths leniently by basename. The output is a dropped list with first and last line, mention count, the role that first said it, and the source line text.
   - Tier 2: this chat's records whose source lines fall inside the span (decision, rejection, preference, open, status, corrections). A record counts as covered if at least half its distinctive words appear in the summary; otherwise it is uncovered.
   - Write the pins as records (provenance `compaction-diff`, with chat and line) plus a per-chat pin file.
3. **SessionStart(compact)**. The order relative to PostCompact is undocumented, so wait at most 1–2 s for the pin file. If it is missing, diff against the newest `isCompactSummary` entry in `transcript_path`; if that fails too, fall back to today's `reanchor()` ([cortex_tools.py](../../skills/cortex/scripts/cortex_tools.py), the last 10 decision/rejection/open/status/preference records of this chat). Inject at most about 4k characters, well under the 10k cap, in this order:
   1. uncovered rejections, corrections and user constraints first, since these are preserved worst (assistant decision sentences 12% coverage, user correction messages 33%);
   2. open items;
   3. dropped specifics, each with a `chat:Lnnnn` pointer, ranked user-originated > mentioned ≥2 times > older position (the summary keeps recent ones) > type;
   4. one closing line: "N more dropped specifics: memory_open compaction:<id>".
4. **Cascade.** At the next compaction the previous pins are hook-added context and get summarised away, so keep a cumulative per-chat pin ledger and re-diff it each time. Only 21.2% of specifics first seen in an earlier summary survive the next one.
5. **Tier 3 (background only, optional).** One Haiku call per compaction asks "which of these candidate claims are not stated or implied by this summary?" (FineSurE-style completeness). Deliver the result at the next UserPromptSubmit, or via `asyncRewake`. Keep CPU entailment models (MiniCheck, Lite2Pyramid) off the live path: they need PyTorch, and their CPU time for hundreds of claims is unmeasured.

**How the diff should work** (the key question):
- **Specifics** (numbers, paths, identifiers, hashes, flags, URLs): use keyword/regex coverage. Paraphrase rarely applies to these, so the check is near-exact, cheap and deterministic, and it matches the must_include metric.
- **Prose claims** (decisions, rejections, corrections): run lexical coverage first, then use an LLM completeness check (Haiku, in the background) as the arbiter. Completeness checking is the easier direction for LLMs (FineSurE); detecting *unfaithful* claims is where LLM raters fail (FABLES).
- **NLI or entailment models** are the research-grade middle option (Lite2Pyramid, MiniCheck), but they cost a dependency and CPU time.

**(d) Tests**
- **Offline, blind.** A grader script, not the builder, computes for each compaction-set question whether its must_include tokens appear in:
  - the summary alone;
  - the summary plus pins at 2k, 4k and 8k characters;
  - the summary plus today's `reanchor()`.

  The builder sees aggregates only. Success threshold: at least +20 pts coverage at 4k vs summary-only [hypothesis threshold].
- **Online.** Rerun the compaction Q&A arms with pins. Metrics: answer score, tokens re-added (median, p90), tool calls before answering, wrong abstentions. Success = equal or better score with a lower p90 of re-added tokens.
- **Behavioural (new).** Build continuation scenarios from real events: after compaction, a task prompt tempts the agent to re-propose a rejected option, re-run a failed command, or ask something the user already answered. Metric: violation rate with vs without pins.
- **Pin precision.** The share of pins the agent opens or reuses in later turns, read from transcripts.

**(e) Impact and cost**
- **Cost.** Tiers 1–2 need no model calls. The research version runs at about 0.4 s per 100k characters unoptimised (16.3 s for 29 events). Tier 3 is one Haiku call per compaction over the span's tokens, in the background; its price was not measured.
- **Impact.**
  - Pins arrive exactly when context is smallest, and they turn unknown losses into pointers the agent can follow.
  - Expected to cut the recovery tail (grep p90 10k tokens) and re-proposals; the size of the gain is unknown [hypothesis].
  - Risk: pins act as distractors (Chroma: one distractor already lowers performance), so keep them ranked and at most about 4k characters.

**Other compaction-side mechanisms**
- **Pointer-rich outputs [hypothesis].** Specifics mentioned 4 or more times survive 2.7× more often than single mentions (35.7% vs 13.4%), and recency dominates. Put short, stable pointers (record IDs, `chat:L` ranges) in CORTEX tool outputs and in Claude's replies ("cite the pointer when you use evidence"). Summaries then keep the pointer even when they drop the text.
- **Small outputs as built-in masking [inference].** Observation masking matched summarisation at half the cost in SWE-agent. Claude Code hooks cannot mask old tool outputs, but CORTEX outputs that are already small and pointer-rich act like their own masked form.
- **API compaction for a future harness [hypothesis].** The API's `instructions` plus `pause_after_compaction` is the right integration point for a future Agent SDK harness: compute a must-keep list before compaction and insert pins on pause. The Claude Code CLI does not offer this.
- **A focus string for manual compaction [hypothesis].** `/compact <focus>` takes instructions, but only for manual compaction (auto passes null). CORTEX could print a ready-made focus string listing the top uncovered rejections and specifics when the context is large, for the user to paste.

### Gaps
- The firing order of PostCompact vs SessionStart(compact) is undocumented. Test it with two logging hooks.
- What "PreCompact stdout is exempt from the file-saving behavior" implies is unclear. Test: a PreCompact hook prints a unique marker; check whether it appears in the summary or reaches Claude.
- I read only the abstracts of Context Compaction Theory and Parallel Compaction, so their case-study and retention numbers are missing here.
- I found no published system that diffs summaries against their source to pin dropped details. I could not verify the community tools' internals (one PyPI page would not render).
- Claude Code's compaction prompt is not published. Its structure is inferred from the 27 of 29 summaries that carry the template headings.
- The Haiku cost of a Tier-3 check per compaction, and Tier-1 latency in an optimised implementation, were not measured.

## 5. Memory as weights / test-time training: Titans, TTT layers, MemoryLLM, memory layers, per-project LoRA, cache-augmented generation, KV-cache memory

### Takeaway
None of Titans, TTT layers, MemoryLLM, memory layers, gist tokens, ICAE, Cartridges, MEM1 or per-project LoRA can be applied to Claude through the API: they all need access to weights or the KV cache. **Flag: not usable.** The only bridges available through the API are prompt caching, which is provider-side KV reuse of an exact prefix (the API form of cache-augmented generation), and sleep-time compute, which precomputes text in background jobs. Even CAG should not be scaled to the whole archive: focused context beats full context.

### Cited Findings
- Titans: a neural long-term memory module that "learns to memorize historical context" at test time. It beats Transformers and modern linear recurrent models and scales beyond a 2M-token context with higher needle-in-haystack accuracy — [arXiv 2501.00663](https://arxiv.org/abs/2501.00663) [requires its own architecture and training]
- TTT layers make the hidden state a model updated by self-supervised learning on the test sequence. At 125M–1.3B parameters, TTT-Linear and TTT-MLP keep reducing perplexity with more context, while Mamba cannot after 16k — [arXiv 2407.04620](https://arxiv.org/abs/2407.04620)
- MemoryLLM adds a fixed-size memory pool in the transformer's latent space that updates itself, with no performance degradation "even after nearly a million memory updates" — [arXiv 2402.04624](https://arxiv.org/abs/2402.04624)
- Memory Layers at Scale: trainable key-value lookup with up to 128B memory parameters. It beats dense models with more than twice the compute budget, especially on factual tasks — [arXiv 2412.09764](https://arxiv.org/abs/2412.09764)
- Cartridges train a small KV cache per corpus offline ("self-study" with a context-distillation objective). They match in-context learning with 38.6× less memory and 26.4× higher throughput, extend effective context from 128k to 484k tokens on MTOB, and can be composed at inference time — [arXiv 2506.06266](https://arxiv.org/abs/2506.06266) [needs open weights and GPU training]
- MEM1 (an RL-trained constant-size internal state) improves performance 3.5× and cuts memory 3.7× vs Qwen2.5-14B-Instruct on a 16-objective multi-hop QA task — [arXiv 2506.15841](https://arxiv.org/abs/2506.15841) [needs training]
- Cache-augmented generation (CAG) preloads all relevant resources into the extended context, "caching its runtime parameters". For a constrained knowledge base it removes retrieval latency and gives "comparable or superior results" to RAG — [arXiv 2412.15605](https://arxiv.org/abs/2412.15605)
- Prompt Cache reuses precomputed attention states for repeated "prompt modules", cutting time-to-first-token 8× on GPU and 60× on CPU without changing model parameters — [arXiv 2311.04934](https://arxiv.org/abs/2311.04934)
- Anthropic: for a knowledge base "smaller than 200,000 tokens", put all of it in the prompt; prompt caching cuts latency more than 2× and cost by up to 90% — [Anthropic contextual retrieval](https://www.anthropic.com/news/contextual-retrieval), as recorded in [prior notes](<../Coding agent memory techniques/retrieval_algorithms.md>) [vendor]
- Every model did better on focused LongMemEval prompts (about 300 tokens) than on full ones (about 113k) — [Chroma Context Rot](https://www.trychroma.com/research/context-rot)
- Sleep-time compute: the model "thinks" about the context offline before queries arrive.
  - It needs about 5× less test-time compute for the same accuracy.
  - Accuracy rises by up to 13% (Stateful GSM-Symbolic) and 18% (Stateful AIME) with more sleep-time compute.
  - Amortised over related queries, the average cost per query falls 2.5×.
  - It works best when queries are predictable; the paper includes an agentic SWE case study.
  — [arXiv 2504.13171](https://arxiv.org/abs/2504.13171) [reported; math-heavy evals]

### Inferences
- Usable with Claude:
  1. Prompt caching as KV memory for a stable prefix: CLAUDE.md, GRAPH.md, rules, a project brief.
  2. Sleep-time compute as Haiku background jobs that write text: per-subject briefs, the decision log, likely-question Q&A. These are retrieved, or loaded into the cached prefix.
- **CAG for CORTEX.** The curated core (INDEX, GRAPH, DECISIONS) is CAG-sized and already loaded. Preloading the whole record store (about 1.6k records in the D-bb corpus) or the archive would be cheap with caching (see §6). But the context-rot evidence (Chroma focused vs full, NoLiMa) and CORTEX's own result say it would hurt answers and bring compaction forward: grep reached recall .985 at 309k characters per question and still lost on delivery. Don't do it.
- Open-weight methods (Cartridges, LoRA, Titans-style memory) would apply only to a local helper model. An Intel laptop CPU cannot train them, and helper models are not the bottleneck. Not usable.
- (d) Test for sleep-time briefs: Haiku writes ≤600-character briefs for the top 30 subjects. Arm A is the current pack; arm B adds the matching brief. Measure evidence seen, answer score on rationale and cross-chat-summary questions, and characters shown. (e) Expect help on summary and rationale questions and little on specifics [hypothesis]. Cost: a one-off Haiku batch per project, then incremental updates.

### Gaps
- I found no source in this session on fine-tuning access to current Claude models. Treat per-project LoRA of the agent model as unavailable.
- I found no evaluation of Cartridges, Titans or MemoryLLM on coding-agent memory.

## 6. Prompt caching economics: a stable cached memory prefix vs per-turn injection

### Takeaway
Everything CORTEX adds to a conversation is cached from the next turn on, so appending per-turn hints does not break the cache. Their cost is accumulation: each injected token is written once at 1.25× and then re-read every later turn until the next compaction, at 0.05× base price on Opus 5.5 and Sonnet 5.5, and each one brings compaction closer. In dollars this is small next to re-reading a 560k-token conversation every turn; in context load it is the real cost. The economical pattern:
- stable memory in the cached prefix, re-read from disk at start and after compaction;
- small query-specific hints per turn;
- retrieval on demand, with pointer-rich outputs;
- the large re-anchor right after compaction, when the conversation cache is being rebuilt anyway and the context is at its smallest.

### Cited Findings
- Multipliers on base input price:
  - 5-minute cache write 1.25×;
  - 1-hour cache write 2×;
  - cache read 0.1×, except 0.05× on Claude Opus 5.5 and Sonnet 5.5 and 0.025× on Fable 5.1 and Mythos 5.1.

  Caching "pays off after one cache read for the 5-minute duration… or after two cache reads for the 1-hour duration". Automatic caching uses one top-level `cache_control`; explicit breakpoints are the alternative. The multipliers stack with Batch discounts — [pricing](https://platform.claude.com/docs/en/about-claude/pricing); [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- List prices: Opus 5.5 is $4.00/MTok input, $0.20 cache read, $20.00 output — [cost example](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence). A cache hit on Sonnet 5.5 is $0.10/MTok — [pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- Manus, 2025-07-18:
  - "The KV-cache hit rate is the single most important metric for a production-stage AI agent."
  - The average input-to-output ratio is about 100:1.
  - With Claude Sonnet, cached input cost $0.30/MTok vs $3 uncached (10×).
  - Keep the prefix stable (no timestamps), keep context append-only, serialise deterministically, put a breakpoint at least at the end of the system prompt, and mask tools rather than removing them.

  — [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)
- "Don't Break the Cache" (DeepResearch Bench, 500+ agent sessions, 10,000-token system prompts; OpenAI, Anthropic, Google): caching cuts API cost 41–80% and time-to-first-token 13–31%. Placing dynamic content at the end of the system prompt, avoiding dynamic function calling and excluding dynamic tool results gives more consistent benefits than naive full-context caching, "which can paradoxically increase latency". Benefits are linear above the provider's caching minimum — [arXiv 2601.06007](https://arxiv.org/abs/2601.06007) [reported]
- For `resume` and `fork` sources, Claude Code's SessionStart input includes `context_tokens`, `prompt_cache_likely_expired` and `estimated_cache_write_usd` (v2.1.251+). `prompt_cache_likely_expired` is true "when the last response is older than the session's prompt cache lifetime or a later compaction replaced the cached conversation" — [hooks docs](https://code.claude.com/docs/en/hooks)
- CLAUDE.md is delivered as a user message after the system prompt. UserPromptSubmit injections arrive as a system reminder and leave no visible transcript entry. Hook-added context is summarised at compaction, while CLAUDE.md and its imports are re-injected from disk — [prior notes](<../Coding agent memory techniques/coding_agent_memory.md>) (from [memory docs](https://code.claude.com/docs/en/memory), [hooks docs](https://code.claude.com/docs/en/hooks.md), [context-window docs](https://code.claude.com/docs/en/context-window.md))
- Claude Code transcripts record per-message `usage` with `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens` and `output_tokens` — local check of `~/.claude/projects/*.jsonl` [measured locally, field presence only]
- Anthropic's own memory and context features are append- or clear-based: context editing clears stale tool results, and the memory tool keeps files outside the window — [Claude blog](https://claude.com/blog/context-management)

### Inferences
- [calculation] A k-token block added at some turn costs k × p × (1.25 + r × R), where p is the base input price, r the read multiplier and R the number of later turns before compaction or the end of the session. On Opus 5.5 (p = $4/MTok, r = 0.05) with R = 100 the factor is 6.25:

| Item | Cost |
|---|---|
| One 300-token inject | about $0.0075 |
| 100 such injects in a session | about $0.75 |
| One 2k-token search result | about $0.05 |

  At r = 0.1 (other models) the factor is 11.25.
- [calculation] For scale: re-reading a cached 560k-token conversation (the median pre-compaction context) costs about $0.11 per turn on Opus 5.5. Rewriting it after a 5-minute cache expiry costs about 560k × $5/MTok ≈ $2.80. Both are orders of magnitude above any CORTEX injection.
- So the variable to optimise is context load (evidence per token, how often compaction comes, context rot), not the dollar cost of injection.
- (c) Placement rules for CORTEX:
  1. **Stable, slowly changing memory** (rules, GRAPH.md, a DECISIONS digest) belongs in CLAUDE.md imports, which form the cached prefix. They refresh from disk at compaction for free, so mid-session re-renders are harmless but take effect only then.
  2. **Per-turn inject**: keep the ≤300-token cap and stay silent when nothing is relevant (both exist). It is appended at the end, so it doesn't break the cache [inference from prefix caching; Claude Code's request layout is undocumented].
  3. **Retrieval** stays pull-based through MCP, with pointer-rich outputs of 4–8k characters.
  4. **The big re-anchor** (loss-aware pins, §4) goes at SessionStart(compact).
  5. **Cache-aware resume [hypothesis]**: when SessionStart(resume) reports `prompt_cache_likely_expired` with large `context_tokens`, print `estimated_cache_write_usd` and suggest `/compact`, which then triggers the loss-aware re-anchor. Rewriting a 560k-token context costs about 700k token-equivalents at 1.25×, against a compacted context of tens of thousands.
- (d) Test, offline over existing transcripts:
  - Decompose per-session cost from the usage fields.
  - Attribute tokens to CORTEX MCP results from the transcript. Hook injections leave no transcript entry, so attribute those from CORTEX's own inject log.
  - Simulate per-turn inject vs stable prefix vs pull.
  - Metrics: $ per session, CORTEX's share of context at compaction, and compactions per 1,000 turns.
- (e) Expected outcome: CORTEX's dollar cost is negligible next to conversation reads, and its share of context is the number to watch. Cost: about half a day.

**Across all six questions: build order by expected impact and cost**
1. **Loss-aware compaction pins** (§4 tiers 1–2): it targets a measured 81% verbatim loss and has no published precedent. About 2–3 days; run the offline blind test first.
2. **Sufficiency-adaptive budget plus an explicit coverage line** (§1): uses signals that already exist. 1–2 days.
3. **Ordering test** (§3): chronological-newest-last vs best-first vs sandwich, plus the aspect echo. Hours.
4. **Pointer-rich outputs for compaction survival** (§4): output format and rules. Hours.
5. **Claude-written aspects plus a submodular packer** (§1): 1–2 days, small expected gain.
6. **Archive-time elision of boilerplate** (§2): half a day.

Skip: token-level compression of evidence, memory-as-weights methods, and CAG over the whole archive or record store.

### Gaps
- The sources I read don't document which TTL Claude Code uses per plan, the minimum cacheable prompt length for current models, or where hook-injected context sits relative to cache breakpoints in Claude Code's requests.
- I found no study of caching economics specific to Claude Code sessions. The 41–80% figure is from a web-research agent with 10k-token system prompts.
