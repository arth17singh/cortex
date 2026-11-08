# Write-time understanding and consolidation for coding-agent memory: what to compute offline so keyword-free questions still reach the evidence

Compiled 2026-11-07 for CORTEX v10 planning (the v9 plan defers "write-time topic dossiers / episode segmentation, associative graph expansion, LLM reranking" to v10 — [v9 plan](../../docs/v9-plan.md)). Format: the researcher template (Takeaway / Cited Findings / Inferences / Gaps) for each key question. **Deliberate deviation:** one extra key question (Q7) holds untried combinations as labelled hypotheses. For each mechanism, (a) how it works and (b) the evidence are in Cited Findings; (c) build, (d) test and (e) impact, cost and verdict are in Inferences.

**Tags.** [IND] = independent result (benchmark authors or third-party re-run). [SELF] = reported by the method's own authors. [VEN] = the authors sell the product. [PRIOR] = taken from the earlier CORTEX notes in `research_notes/Coding agent memory techniques/` and `research_notes/Coding agent memory evals/`, primary URL given, not re-fetched today. [CORTEX] = measured in this repo; the links are repo-relative, and several targets (`tests/PROGRESS.md`, `tests/HANDOFF.md`, `tests/results/`) are git-ignored and private, so they won't resolve outside this machine. The numbers are quoted inline. [UNVERIFIED] = secondary sources only. [LEX] = shown with BM25/keyword retrieval. [DENSE] = shown only with embeddings. Pages were read through a summarising fetch tool, so numbers are as extracted. Where a paper's text and tables disagree, these notes say so.

**The bar, from CORTEX's own measurements [CORTEX]:**
- **LongMemEval-S, judge-free, 500 questions** — [keyword.md](../../tests/results/2026-11-07/longmemeval-retrieval/keyword.md); [grep.md](../../tests/results/2026-11-07/longmemeval-retrieval/grep.md):
  - CORTEX keyword: evidence seen .609 at 4,463 characters shown.
  - grep ranked, cut at 6k characters: .770 at 5,938. Cut at 9k: .796 at 8,872.
  - grep all words: .924 at 78,836.
  - By category, CORTEX keyword vs grep ranked@6k: multi-session .501 vs .667; knowledge-update .749 vs .926. CORTEX keyword scores .333 on single-session-preference.
- **Low-overlap development sets, offline evidence seen at an 8,000-character budget (v9 pack):** D-shop .112, D-hack .202, D-bb .103, LME-dev100 .649; all sets pooled .318 — [ablation summary](../../tests/results/ablation/summary.md).
- **bb19 tuning set (strict recall, judge-free):**
  - keyword .154 at 7,689 characters;
  - hybrid .333;
  - embeddings only .513 at 4,813;
  - grep rarest-3 words .256 at ~29k;
  - grep all words .846 at 266k.
  - [PROGRESS.md](../../tests/PROGRESS.md)
- **Answer quality depends on evidence text seen, not retrieval method:**
  - Answer score is a step function of how much cited evidence text the agent saw: about .40 with none, about .90 with half or more.
  - CORTEX agents saw no evidence in 21–36% of runs, against 9–24% for grep agents.
  - grep agents make 2.7–3.7 search passes; CORTEX agents make 0.7–1.1.
  - 25–32% of CORTEX runs did no search at all.
  - [v9 plan](../../docs/v9-plan.md)
- **What "beat grep at far lower context" means, operationally:**
  1. On the low-overlap development sets, raise offline evidence seen at ≤8k characters from .10–.20 to ≥.50 (the knee of the step function).
  2. On LongMemEval-S, match or beat ranked grep at equal characters (.77 at 6k).
  3. In the no-search regime (UserPromptSubmit injection, SessionStart, the re-anchor after compaction, proactive constraints), deliver the needed evidence before any search, within a few hundred tokens.
- **Measured search does not erase this regime.** The sleep-time compute paper's software-engineering case found that precomputation helps only at low test-time budgets (see Q4). That matches the CORTEX finding that method differences vanish under free agentic search, so write-time work should be judged mainly in regimes 1–3.

---

## Q1. Anticipatory keys / document expansion (doc2query, doc2query--, HyQE / HyPE, "questions this passage answers", contextual chunk prefixes, LongMemEval fact-augmented keys K = V + fact)

### Takeaway
Index-time expansion has the best evidence of any family here and costs nothing at query time. The size of the gain depends on the setup:
- **Trained generator, in domain:** doc2query-- lifts BM25 from MRR@10 .185 to .323 on MS MARCO.
- **Zero-shot LLM generator, out of domain:** gains are small, about +2–20% relative nDCG@10 over BM25 across five BEIR sets for Doc2Query++. Naive zero-shot LLM expansion ties plain BM25 on one of the five and falls below it on another.
- **Multi-session memory:** fact-augmented keys gave +9.4% recall@k and +5.4% accuracy on LongMemEval.

Keys made only from summaries or keyphrases do not help (LongMemEval; Anthropic). Contextual chunk prefixes cut top-20 retrieval failures by 35–49% (vendor result).

No published result tests expansion on questions built to share no rare words with their evidence, which is what our semantic sets are. That is the bet to measure. Cost on our archive is small: roughly 10 background Haiku calls per 1,000 archive lines if passages are batched about 10 per call.

### Cited Findings
**doc2query / doc2query-- (ECIR 2023) [PRIOR][IND][LEX]**
- (a) **How it works.** A T5 model generates 80 queries per passage. doc2query-- scores each one with a relevance model (ELECTRA or MonoT5) and keeps about the top 30%. The kept queries are appended to the passage before BM25 indexing — [doc2query--](https://arxiv.org/abs/2301.03266)
- (b) **MS MARCO dev, RR@10:** BM25 0.185, doc2query with n = 80 0.279, filtered 0.323. The filtered index is also smaller (0.95 GB vs 1.41 GB) and faster (23 ms vs 30 ms) — [doc2query--](https://arxiv.org/abs/2301.03266)
- (b) Filters built on the generator's own probabilities "were ineffective". Unfiltered doc2query needs ≥2.9× the GPU time to match the filtered version — [doc2query--](https://arxiv.org/abs/2301.03266)

**LLM-generated expansion with BM25: Doc2Query++ (arXiv Oct 2025) [SELF][LEX]**
- (a) **How it works.** LLaMA-3.1-8B-Instruct writes 30 queries per document, 3 per prompt, steered by BERTopic topics and 10 LLM-selected keywords. Dense retrieval keeps text and queries in two indexes fused with α = 0.5 — [Doc2Query++](https://arxiv.org/html/2510.09557v1)
- (b) **BM25 nDCG@10**, in the order original / docT5query / Doc2Query-- / zero-shot LLM / Doc2Query++:

  | Dataset | Original | docT5query | Doc2Query-- | Zero-shot LLM | Doc2Query++ |
  |---|---|---|---|---|---|
  | NFCorpus | .3223 | .3338 | .3334 | .3221 | .3415 |
  | SCIDOCS | .1430 | .1495 | .1487 | .1398 | .1568 |
  | FiQA | .2466 | .2786 | .2771 | .2828 | .2972 |
  | ArguAna | .3437 | .3475 | .3312 | .3558 | .3561 |
  | SciFact | .6776 | .6927 | .6893 | .6878 | .6945 |

  Unguided zero-shot LLM expansion is at or below plain BM25 on NFCorpus (.3221 vs .3223, a tie) and below it on SCIDOCS. Topic recall correlates with dense gains, but the correlation is weak or negative for BM25 — [Doc2Query++](https://arxiv.org/html/2510.09557v1)
- (b) **Cost.** The paper doesn't give calls per document. The procedure implies about 10 generation calls plus 1 keyword call (fetch-tool estimate). Evidence is limited to one LLM, one dense model and five BEIR subsets — [Doc2Query++](https://arxiv.org/html/2510.09557v1)

**Hypothetical-question keys for dense retrieval [SELF][DENSE]**
- (a) **HyQE.**
  - **Scoring:** an LLM writes several short questions per context, offline. A context's score is sim(q, c) + λ·max sim(q̂, q) over its generated questions.
  - **Cost:** at least one call per context; nothing at query time.
  - **Inconsistency:** Algorithm 1 places generation inside the query loop, which contradicts the caching description.
  - [HyQE](https://arxiv.org/html/2410.15262)
- (b) **HyQE results, nDCG@10:**
  - Contriever on DL19: 44.54 → 53.97 with GPT-4o questions;
  - bge-base on COVID: 69.96 → 80.29;
  - bge-base on Touche: 18.99 → 21.36 with Mistral-7B questions.
  - **Limitations:** questions must be regenerated whenever chunking changes, and stored questions cost memory.
  - [HyQE](https://arxiv.org/html/2410.15262)
- (b) **HyPE** (IEEE Access, 2025):
  - **Method:** embed 3–5 generated questions per chunk instead of the chunk, so search becomes question-to-question matching.
  - **Reported gains:** up to +42 points of context precision and up to +45 points of claim recall on six datasets.
  - **Caveat:** abstract-level only; the method details were not verified [UNVERIFIED].
  - [HyPE record](https://library.kab.ac.ug/Record/doaj-art-b20a51ff6c854ed6927e6b35c567f094/Description); [HyPE note](https://dltlt.famnit.upr.si/?p=2089)

**Contextual chunk prefixes: Anthropic Contextual Retrieval (19 Sep 2024) [VEN][LEX+DENSE]**
- (a) **How it works.**
  - **What is generated:** Claude 3 Haiku sees the whole document (prompt-cached) plus one chunk and writes 50–100 tokens that situate the chunk. The prefix is added before both embedding and BM25 indexing.
  - **Retrieval with reranking:** top 150 → Cohere rerank → top 20.
  - **Cost:** $1.02 per million document tokens, for 800-token chunks and 8k-token documents.
  - [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)
- (b) **Top-20 retrieval failure (1 − recall@20):**
  - baseline 5.7%;
  - contextual embeddings 3.7% (−35%);
  - plus contextual BM25 2.9% (−49%);
  - plus reranking 1.9% (−67%).
  - The test data covered codebases, fiction, arXiv papers and science papers.
  - **Negative results:** generic document summaries gave "very limited gains", and summary-based indexing "low performance".
  - **Caveat:** query counts and dataset sizes are not stated.
  - [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)

**Fact-augmented keys in multi-session memory: LongMemEval (ICLR 2025) [IND]**
- (a) **How it works.** Llama 3.1 8B Instruct extracts user facts, keyphrases and summaries per session or per round. The key is the raw value plus the extracted text, and only user-side turns are kept in keys. The main experiments use the Stella V5 dense retriever. The paper doesn't state the number of extraction calls — [LongMemEval](https://arxiv.org/html/2410.10813)
- (b) **LongMemEval_M, Table 3 [DENSE]:**

  | Value | Key | R@5 | R@10 | GPT-4o QA top-10 |
  |---|---|---|---|---|
  | Round | Raw | .582 | .692 | .670 |
  | Round | Raw + fact | .644 | .784 | .720 |
  | Round | Raw + keyphrase | .478 | — | — |
  | Session | Raw | .706 | .783 | — |
  | Session | Raw + fact | .732 | .862 | — |
  | Session | Raw + summary | .689 | — | — |
  | Session | Raw + keyphrase | .710 | — | — |

  The paper reports an average of +9.4% recall@k and +5.4% accuracy. The fetch tool could not reproduce how that average was computed — [LongMemEval](https://arxiv.org/html/2410.10813)
- (b) **BM25 appendix [PRIOR][LEX]:** keyphrase keys don't help (Recall@5 .632 on sessions, .453 on rounds), and fact expansion "consistently improves" over the raw key — [LongMemEval](https://arxiv.org/html/2410.10813)
- (b) **Time-aware query expansion** is query-time, so it is out of scope. It lifts temporal-subset Recall@5 by about 11.3% (rounds) and 6.8% (sessions), but only with GPT-4o; Llama 8B "often hallucinat[es] or miss[es] temporal cues" — [LongMemEval](https://arxiv.org/html/2410.10813)

**Write-time attribute annotation: MemInsight (Amazon, 2025) [SELF][DENSE]**
- (a) An LLM annotates each turn or session with attribute–value pairs, which can be ordered by priority. Embeddings use Titan v2 with FAISS — [MemInsight](https://arxiv.org/html/2503.21760)
- (b) **Retrieval:** LoCoMo Recall@5 60.5 against 26.5 for a DPR RAG baseline (a weak baseline) — [MemInsight](https://arxiv.org/html/2503.21760)
- (b) **QA and recommendations:** QA F1 29.1–30.1 against 26.1–28.7. Highly persuasive recommendations rise from 13.0% to 20.4% — [MemInsight](https://arxiv.org/html/2503.21760)
- (b) The authors' own limitation: generic annotations reduce specificity — [MemInsight](https://arxiv.org/html/2503.21760)

**Pre-storage reasoning: PREMem (EMNLP 2025 Findings) [SELF][DENSE]** (also relevant to Q6)
- (a) **How it works.**
  - **Extraction:** an LLM extracts factual, experiential and subjective fragments with normalised dates.
  - **Linking:** fragments are clustered by embedding. An LLM labels cross-session cluster pairs with an evolution pattern: extension, accumulation, specification, transformation or connection.
  - [PREMem](https://arxiv.org/html/2509.10852v1); [ACL Anthology](https://preview.aclanthology.org/new-sigs/2025.findings-emnlp.1204/)
- (b) **Scores (LLM judge, Qwen2.5-14B):**
  - LongMemEval: PREMem 64.7, A-Mem 50.3, HippoRAG-2 44.7, turn-level 39.7, session-level 29.0.
  - LoCoMo: PREMem 68.0, HippoRAG-2 61.7, turn-level 61.6, SeCom 60.4.
  - **Context size:** about 2,032 tokens, against about 6,199 for A-Mem and about 18,691 for full context.
  - [PREMem](https://arxiv.org/html/2509.10852v1)
- (b) **Ablation:**
  - Removing extraction costs −51.8% on LongMemEval and −34.6% on LoCoMo.
  - Removing the cross-session reasoning step costs nothing on LongMemEval (65.0 vs 64.7) and −5.3% on LoCoMo.
  - It stores extracted fragments instead of the original messages, so wording is lost, and it is weaker on single-hop questions.
  - [PREMem](https://arxiv.org/html/2509.10852v1)

**Precedents for learning keys from usage [IND, abstract-level]**
- **Query association (web IR, Scholer, Williams and Turpin, JASIST 2004).** Past queries associated with a document are added to it as a surrogate, for up to a 7% accuracy gain on web topic finding — [Scholer et al. 2004](https://ideas.repec.org/a/bla/jamist/v55y2004i7p637-650.html)
- **Associated-query expansion (Billerbeck et al., CIKM 2003).** Expansion terms drawn from associated past queries gave +26–29% over unexpanded retrieval and +18–20% over an optimised conventional expansion — [Billerbeck et al. 2003](https://ir.webis.de/anthology/2003.cikm_conference-2003.2)
- **Round-trip consistency filtering (Promptagator).** A generated query is kept only if its source passage appears in a retriever's top-K. The InPars toolkit found K = 1 best on MS MARCO — [Promptagator](https://arxiv.org/pdf/2209.11755); [InPars Toolkit](https://arxiv.org/pdf/2307.04601). A 2025 study reports filtering raising average NDCG@10 from 44.7 to 46.0 (search summary [UNVERIFIED]) — [2025 study](https://arxiv.org/html/2510.02241v1)
- **Citation-trained reranker (RMM's "retrospective reflection").** A reranker is trained with +1 for memories the LLM cites and −1 for those it doesn't. On LongMemEval with Contriever, Recall@5 goes from 54.3 to 58.8 with the reranker alone [SELF] — [RMM](https://arxiv.org/html/2503.08026)

**CORTEX's own evidence [CORTEX]**
- **Facts as keys already exist.** The index files every chat passage (whole blocks of ≤1,200 characters) under the statements and subjects of the records drawn from its lines — [cortex_index.py](../../skills/cortex/scripts/cortex_index.py)
- **A prototype found expansion can hurt.** On the dev set (strict ±3 lines), appending records' statements to their passages lowered recall from .754 to .724 with PPR and from .709 to .672 with BM25 only, because passages and their records competed for slots. Coverage-aware selection then reached .791 — [PROGRESS.md](../../tests/PROGRESS.md)
- **Throughput and cost for budgeting.**
  - **Haiku calls:** 5–7 s and $0.0003–0.003 per call; nested `claude -p` calls take 5–14 s.
  - **Embeddings:** all-MiniLM ran at about 15 documents/s (3,193 documents in 214 s).
  - **Extraction windows:** the backfill used 56 windows for 6,107 transcript lines, about 9 per 1k lines.
  - **Search latency:** p50 about 70 ms.
  - [PROGRESS.md](../../tests/PROGRESS.md); [HANDOFF.md](../../tests/HANDOFF.md)

### Inferences
- **(c) Build: "anticipatory key" job.**
  - **When it runs:** in the background, off the existing Stop hook, on the archive increments, or as a catch-up job.
  - **Batching:** about 10 consecutive passages per Haiku call, plus about 2k characters of surrounding chat as context.
  - **One call returns, per passage:**
    1. a one-line *context prefix* that resolves references (in the style of Contextual Retrieval; for example, "it" → "the Redis cache");
    2. 3–5 questions a teammate might ask months later *in different words from the passage*;
    3. the decision, rejection or problem it records, if any.
  - **Storage:** keep these in a separate key field or table (`keys(did, kind, text)`), scored inside the existing Python BM25 rescoring with a lower weight than raw text. Optionally embed the questions as extra vectors pointing to the passage (max-sim, HyQE-style).
  - **Latency guard:** separate question vectors multiply the dense candidate set about 5×. Hybrid search already takes about 158 ms on CPU in stdlib Python ([PROGRESS.md](../../tests/PROGRESS.md)), against the 0.5 s limit. Prefer one concatenated question vector per passage, or score question vectors only for candidates the BM25 or passage-vector pass already found, and measure p50/p95 before adopting.
  - **Display rule:** keys are never shown as evidence; the pack still shows raw text. That avoids the duplicate-competition failure the prototype hit and keeps any LLM-written text that looks like an injection out of the agent's view.
- **(c) Cost per 1k archive lines** (my estimate: about 26 tokens or about 105 characters per line, so about 100 passages):
  - about 10 Haiku calls, about $0.003–0.03 at the measured price, and about 15–30 s wall time with 6 workers;
  - embedding 5 questions per passage separately adds about 500 vectors, about 35 s at about 15/s;
  - embedding one concatenated vector per passage adds about 7 s;
  - query time is unchanged.
- **(d) Test.**
  - **Primary metric:** offline evidence seen at 8k characters on D-shop, D-hack and D-bb, and judge-free on LongMemEval-S, per category.
  - **Arms:** raw; raw + facts (current); + context prefix; + questions; + questions with filter (see Q7, H2).
  - **Secondary metric:** pointer recall at ±2 lines.
  - **Leakage control:** the generator sees only the archive, never the eval questions. Also report the generated keys' word overlap with the eval questions; LLM-written questions may "agree" with LLM-written keys more than real users' wording would (a validity threat for the LLM-written semantic sets). Confirm on LongMemEval-S and on real logged user prompts.
- **(e) Impact and verdict.**
  - **What the literature supports:** +5–20% relative for BM25 out of domain and about +9% recall in multi-session memory.
  - **Expected effect on our floor sets (my estimate):** where keyword evidence seen sits at .10–.20, questions and prefixes could add +.05 to +.15 absolute. That would close part of the gap to the dense path (bb19 embeddings-only .513) inside BM25, and complement dense.
  - **LongMemEval-S:** the largest deficits are multi-session and preference, exactly where fact and preference keys are reported to help most (Q4: Zep reports +23–37 points on preference; MAGMA 73.3% vs 6.7% for full context; Mastra 73–100%).
  - **Verdict:** this is the most defensible write-time investment for regimes 1–2, and it keeps context low by construction. No source shows it beating an iterating grep agent on keyword-free questions; that has to be measured.

### Gaps
- No source reports doc2query-style expansion on queries built to have low lexical overlap with their evidence, or on chat transcripts or coding sessions.
- The number of HyPE questions, its datasets and its baselines were not verified from the full text.
- The LongMemEval BM25 key-expansion appendix table was not re-read today (only the prior notes' extract).
- No measured cost for LongMemEval's or PREMem's extraction calls.
- No head-to-head of "prefix only" vs "questions only" vs "both" on the same corpus.

---

## Q2. Episodic segmentation (EM-LLM surprise boundaries, event segmentation theory, topic-shift detection): do episode units with cards as keys and raw text as values beat fixed passages?

### Takeaway
Five self-reported results agree that topic- or event-bounded units beat fixed windows by about 1–6 points:
- ReadAgent: LLM-chosen pages +1.1 on QuALITY.
- Nemori: adaptive episodes vs fixed 20-message chunks, +5.0 and +5.1 on LoCoMo.
- LightMem: removing topic segmentation costs 5.4–6.3% accuracy.
- SeCom: segments vs turns 71.57 vs 65.58 with BM25 on LOCOMO.
- EM-LLM: surprise boundaries sit closest to human boundaries, and fixed-size segmentation does worse than random.

The closest published analogue of "card as key, raw as value" is ReadAgent. Short gists choose pages and the raw pages are re-read; that beat both full text and BM25 top-4 on QuALITY, while gists alone lost about 8 points. Nobody has tested episode keys on coding chats or keyword-free questions. Cognitive science suggests boundaries should come from prediction failure or context shifts and that consolidation should happen at boundaries, but whether prediction error is the trigger is contested.

### Cited Findings
**EM-LLM (ICLR 2025) [SELF]**
- (a) **How it works.**
  - **Boundaries:** a token opens a boundary when its surprise (negative log-likelihood) exceeds a moving-window threshold. Boundaries are then refined with graph modularity or conductance over key similarity.
  - **Retrieval:** k-NN over events plus a contiguity buffer of neighbouring events.
  - It works inside the model's KV cache.
  - [EM-LLM](https://arxiv.org/html/2407.09450)
- (b) **Against RAG:** with LLaMA 3.1-8B, +30.5% over an NV-Embed-v2 RAG on LongBench and +11.5% on ∞-Bench, and 100% passkey retrieval up to 10.2M tokens — [EM-LLM](https://arxiv.org/html/2407.09450)
- (b) **Against InfLLM:** improvements on about 80% of LongBench task groups, but some averages are lower (LLaMA 3: 40.6 vs 43.7) — [EM-LLM](https://arxiv.org/html/2407.09450)
- (b) **Boundaries and components:**
  - Surprise-only boundaries match human podcast boundaries most closely, and fixed-size segmentation is worse than random.
  - Refinement is best in about 60% of tasks and the contiguity buffer in about 44%.
  - Many task-level differences are not significant.
  - [EM-LLM](https://arxiv.org/html/2407.09450)

**SeCom (ICLR 2025) [SELF][LEX+DENSE]**
- (a) GPT-4 segments each session into topical segments, zero-shot. LLMLingua-2 then compresses the segments at a 75% rate before retrieval with BM25 or MPNet — [SeCom](https://arxiv.org/html/2502.05589)
- (b) **LOCOMO, GPT4Score:**

  | Unit | BM25 | MPNet |
  |---|---|---|
  | Turn | 65.58 | 57.99 |
  | Session | 63.16 | 51.18 |
  | Segment (SeCom) | 71.57 | 69.33 |
  | Segment, small RoBERTa segmenter | — | 61.84 |

  On Long-MT-Bench+: turn 84.91, session 73.38, SeCom 88.81 — [SeCom](https://arxiv.org/html/2502.05589)
- (b) **Retriever sensitivity.** Switching between BM25 and MPNet moves turn- and session-level results by up to 11.98 points; SeCom varies less — [SeCom](https://arxiv.org/html/2502.05589)
- (b) **Segmentation quality and cost:**
  - Zero-shot segmentation F1: DialSeg711 .888, SuperDialSeg .758, TIAGE .596.
  - Per question: 1,722 input tokens vs 3,642 for session-level.
  - The judge is GPT-4, and the LOCOMO QA pairs are GPT-4-generated.
  - [SeCom](https://arxiv.org/html/2502.05589)

**Nemori (2025) [SELF]**
- (a) **How it works.**
  - An LLM partitions buffered messages into episodes at topic or intent shifts.
  - Each episode becomes a narrative plus a retrieval cue, merged with a related earlier episode when one exists.
  - Semantic memory comes from "prediction-error distillation": the system predicts what the episode should contain and keeps only what deviates.
  - [Nemori](https://arxiv.org/html/2508.03341)
- (b) **LoCoMo, LLM judge (gpt-4o-mini / gpt-4.1-mini):** Nemori 73.0 / 80.8, full context 72.3 / 80.6, Mem0 61.3 / 66.3, Zep 58.5 / 61.6, RAG-4096 30.2 / 32.9 — [Nemori](https://arxiv.org/html/2508.03341)
- (b) **Ablations (gpt-4o-mini / gpt-4.1-mini):** fixed 20-message chunks 68.0 / 75.7 (−5.0 / −5.1); direct distillation without prediction error 52.0 / 65.5 — [Nemori](https://arxiv.org/html/2508.03341)
- (b) **Cost:**
  - Tokens per query: 2,745 against 23,653 for full context.
  - Build: 373.2 LLM calls (units as printed) against 920.6 for LangMem; the baseline build figures were taken from another paper.
  - [Nemori](https://arxiv.org/html/2508.03341)
- (b) **LongMemEval-S, own run:** 64.2 vs 55.0 for full context (gpt-4o-mini) and 74.6 vs 65.6 (gpt-4.1-mini), using about 3.7–4.8K tokens against about 101K — [Nemori](https://arxiv.org/html/2508.03341)
- (b) **Conflict:** MAGMA's run gives Nemori 56.2 on LongMemEval-S (gpt-4o-mini) against the same 55.0 full-context figure — [MAGMA](https://arxiv.org/html/2601.03236v1)

**ReadAgent (2024): gist as key, raw page as value [SELF]**
- (a) **How it works.**
  - **Write time:** the LLM picks pause points to form pages and writes a short gist for each page.
  - **Question time:** it looks up raw pages from the gists, in parallel or one at a time, and answers.
  - [ReadAgent](https://arxiv.org/html/2402.09727)
- (b) **QuALITY dev (PaLM 2-L):**
  - ReadAgent-S (1–6 pages) 87.17 and ReadAgent-P 86.91;
  - full raw text 85.83; gists only 77.52;
  - BM25 top-4 84.42; neural retrieval top-4 84.88.
  - **Pagination:** LLM-chosen breakpoints 86.83 vs fixed pages 85.71.
  - [ReadAgent](https://arxiv.org/html/2402.09727)
- (b) **NarrativeQA (Gutenberg):** +12.97% LLM rating and +31.98% ROUGE-L over the best retrieval baseline, at about 20× effective context — [ReadAgent](https://arxiv.org/html/2402.09727)
- (b) **QMSum:** 46.57 vs 40.81 rating — [ReadAgent](https://arxiv.org/html/2402.09727)
- (b) **Limitation:** gists omit details, and the model may hallucinate the missing ones — [ReadAgent](https://arxiv.org/html/2402.09727)

**LightMem segmentation ablation [SELF][DENSE]**
- **Effect:** removing topic segmentation "slightly improves efficiency but significantly harms accuracy": −6.3% (GPT) and −5.4% (Qwen) on LongMemEval — [LightMem](https://arxiv.org/html/2510.18866)
- **How boundaries are found:** user turns only. A boundary needs both an attention peak from LLMLingua-2 layers 8–11 and a similarity drop below τ — [LightMem](https://arxiv.org/html/2510.18866)
- **Summarisation calls:** 25.67 for the online GPT setting against 986.55 for A-MEM (units as printed) — [LightMem](https://arxiv.org/html/2510.18866)
- **Compression loses the assistant's side [PRIOR]:** LightMem scores 32.14 on single-session-assistant questions, against 98.21 for NaiveRAG — [LightMem](https://arxiv.org/html/2510.18866)

**Granularity evidence for values [PRIOR][IND]**
- **LongMemEval:** with Stella, round values give better GPT-4o QA than session values (top-10 .720 vs .700, both with raw + fact keys), even though sessions have higher recall — [LongMemEval](https://arxiv.org/html/2410.10813)
- **MemoryAgentBench:** smaller chunks help accurate retrieval, larger chunks help long-range understanding — [MemoryAgentBench](https://arxiv.org/html/2507.05257)

**Cognitive science**
- **Event Segmentation Theory.**
  - People continuously predict what comes next. When prediction error rises, the event model resets, and the reset is the boundary.
  - Updating at boundaries strengthens long-term encoding — [Zacks et al. 2007](https://pmc.ncbi.nlm.nih.gov/articles/PMC2263140); [Kurby & Zacks 2008](https://www.gvsu.edu/cms4/asset/92386C7F-BF75-96ED-67D9FAA81701D122/kurby__zacks_2008.pdf)
- **Contested points** (search-summary attribution, not opened):
  - Swallow, Zacks and Abrams found items encoded just after boundaries remembered worse, with contextual certainty the better predictor — [Swallow et al.](https://supp.apa.org/psycarticles/supplemental/a0022160/swallow_zacks_abrams_fixed_wdeletions.pdf)
  - Shim, Mugisho, Davachi and Baldassano tie boundaries to working-memory dynamics rather than prediction error — [eScholarship PDF](https://escholarship.org/content/qt6wj4f5jq/qt6wj4f5jq.pdf)
- **Baldassano et al. (Neuron 2017).**
  - A hidden Markov model finds event boundaries as shifts between stable brain-activity patterns while viewers watch *Sherlock*.
  - Timescales are nested: high-order regions track events of about a minute.
  - Hippocampal activity at the end of an event predicts how strongly it is reinstated at recall.
  - [Baldassano et al. 2017](https://hassonlab.princeton.edu/sites/g/files/toruqf3591/files/documents/Baldassano_et_al_Neuron_2017.pdf)

**CORTEX state [CORTEX]**
- **Passage format:** chat passages are whole blocks of ≤1,200 characters — [cortex_index.py](../../skills/cortex/scripts/cortex_index.py)
- **Windows vs whole passages:** six windows of ≤600 characters gave .725 at 5,229 characters; whole passages gave .824 at 15,174 — [PROGRESS.md](../../tests/PROGRESS.md)
- **Long chats:** the v9 plan lists cited lines deep inside 19k-line chats as a failure (fix #10: coarse-to-fine, chat first) — [v9 plan](../../docs/v9-plan.md)

### Inferences
- **(c) Build: a deterministic boundary detector at archive time (no LLM).** It produces nested episodes (episode ⊂ chat ⊂ milestone). The boundary score combines:
  1. a drop in MiniLM cosine similarity between consecutive user turns (LightMem's similarity boundary);
  2. a *working-set shift*: the Jaccard distance between files read or edited and commands run in adjacent windows. This is a cheap proxy for "prediction error" in coding chats;
  3. git commit or branch events, a test that turns red then green, and TodoWrite task transitions;
  4. time gaps;
  5. compaction events;
  6. explicit user pivots ("ok, next", "let's move on").
- **(c) Build: episode cards.** Haiku then writes one card per episode, 3–5 episodes per call:
  - goal; outcome; decisions; rejected options; files; exact error strings;
  - 3 vague-wording questions.
  - The card is stored as **keys** over the episode's line range.
- **(c) Build: retrieval.** "Small-to-big": match on cards or windows, return the best *window* inside the episode with the card's one-line goal as a header, plus its neighbour windows. This keeps values fine-grained, which LongMemEval and MemoryAgentBench favour for accurate retrieval, and also fits v9 fix #10 (episode first, then window).
- **(d) Test.**
  1. **Boundary quality:** hand-label boundaries in 10 chats and score with Pk / WindowDiff / F1, as SeCom does.
  2. **Evidence co-location:** the share of questions whose cited lines fall inside one unit (fixed passages vs episodes).
  3. **Main metric:** offline evidence seen at 8k characters for fixed passages, episode-keyed windows, and episode-keyed windows plus cards, on D-shop, D-hack and D-bb, plus the compaction set (199 questions).
  4. **Negative control:** LongMemEval-S, whose session boundaries are given and whose sessions are short; expect little gain.
- **(e) Impact and verdict.**
  - **Expected effect:** the literature suggests +1–6 points from boundaries alone, mostly by co-locating evidence. For keyword-free questions, the card's vocabulary (goal and outcome in summary words) is the bigger lever (my estimate).
  - **Cost:** boundaries are almost free (embeddings already exist when the dense layer is on). Cards take about 2–5 Haiku calls per 1k lines.
  - **Verdict:** likely helps "what happened when we…" and long-chat questions at low context. On its own it won't beat an iterating grep agent on facts that grep can find.

### Gaps
- No source measures episode keys over raw chat text with BM25 at a fixed character budget.
- No segmentation benchmark for coding-agent transcripts (tool calls and file edits) was found.
- EM-LLM's surprise needs token log-probabilities from a local model. Whether the installed Ollama build exposes them was not checked, so the working-set and similarity proxies are hypotheses.
- Nemori's LongMemEval-S result conflicts across papers (64.2 vs 56.2).
- The original Zacks et al. 2007 paper and the contested studies were read only through search summaries.

---

## Q3. Hierarchical summaries (RAPTOR, MemTree, GraphRAG community summaries, LightRAG): when do summary layers help holistic "what happened overall" questions without losing details?

### Takeaway
Summary layers help when the answer is spread over many places and the judge rewards coverage:
- GraphRAG global search wins 72–83% of LLM-judged comprehensiveness comparisons.
- RAPTOR adds +2–4 points even with BM25.
- MemTree matches RAPTOR on MultiHop-RAG while inserting online with about 3 LLM calls per item.

They lose when the question needs a detail:
- LoCoMo session summaries have the highest recall but low QA.
- LongMemEval summary keys don't raise recall.
- In MemoryAgentBench, RAPTOR scores 27.0 and GraphRAG 23.4 overall against BM25's 41.5.
- HippoRAG 2's re-runs put both below dense retrieval on simple QA.

Holistic questions remain hard for everyone: on SummHay, even oracle retrieval reaches a joint score of 42–45 against 56 for humans. The safe pattern is summaries as *navigation keys and briefs* over raw leaves, never as the only value.

### Cited Findings
**RAPTOR [PRIOR][SELF][LEX+DENSE]**
- (a) **How it works.** It recursively clusters 100-token chunks and summarises each cluster, building a tree. Retrieval searches all layers at once ("collapsed tree") within 2,000 tokens; 18.5–57% of retrieved nodes come from non-leaf layers — [RAPTOR](https://arxiv.org/html/2401.18059)
- (b) **With BM25:** NarrativeQA ROUGE 23.52 → 27.93 and QuALITY +2.2 points — [RAPTOR](https://arxiv.org/html/2401.18059)
- (b) **With SBERT:** QuALITY 56.6 vs 54.9 without the tree — [RAPTOR](https://arxiv.org/html/2401.18059)
- (b) **Clustering vs recency:** a tree built from recency windows instead of clusters gives 55.8 vs 56.6, so the summaries matter more than how they are clustered — [RAPTOR](https://arxiv.org/html/2401.18059)

**MemTree (ICLR 2025) [SELF][DENSE]**
- (a) **How it works.** A new item descends from the root while its similarity to a child exceeds a depth-adaptive threshold, θ(d) = 0.4·e^(0.5d); otherwise it becomes a new leaf. The LLM then rewrites the summaries of the item's ancestors. Retrieval is collapsed-tree cosine search — [MemTree](https://arxiv.org/html/2410.14052v3)
- (b) **Insertion cost:** 3.27 ± 2.38 LLM calls and about 10 s per insertion, against about 3,753 (RAPTOR) and 3,858 (GraphRAG) calls to rebuild; cumulative cost is about 1.4× RAPTOR's — [MemTree](https://arxiv.org/html/2410.14052v3)
- (b) **MultiHop-RAG, overall:**

  | System | Overall | Comparison | Temporal |
  |---|---|---|---|
  | RAPTOR | 81.0 | — | — |
  | MemTree | 80.5 | 73.9 | 68.4 |
  | GraphRAG | 78.3 | — | — |
  | MemoryStream (flat) | 74.7 | 64.8 | 59.3 |

  [MemTree](https://arxiv.org/html/2410.14052v3)
- (b) **QuALITY:** full text 65.1, GraphRAG 62.8, MemTree 59.8, RAPTOR 59.0 — [MemTree](https://arxiv.org/html/2410.14052v3)
- (b) **MSC-E:** full history 84.5, MemTree 82.1. The paper's text claims MemTree beats the naive baseline overall, which conflicts with its own table — [MemTree](https://arxiv.org/html/2410.14052v3)

**GraphRAG / LightRAG and independent re-runs [PRIOR]**
- **GraphRAG's own evaluation:** global search wins 72–83% of comprehensiveness comparisons against vector RAG, judged by an LLM, on generated "sensemaking" questions — [GraphRAG](https://arxiv.org/html/2404.16130)
- **GraphRAG-Bench (prompt tokens per query):** a GraphRAG global query costs 331,375 prompt tokens, against 879 for vanilla RAG. The paper says "basic RAG is comparable to or outperforms GraphRAG in simple fact retrieval tasks" [IND] — [GraphRAG-Bench](https://arxiv.org/html/2506.05690)
- **HippoRAG 2's re-runs (average F1):** NV-Embed-v2 57.0, GraphRAG 49.6, RAPTOR 48.8, LightRAG 6.6. The authors blame "LLM-generated noise" from summarisation and graph construction [IND] — [HippoRAG 2](https://arxiv.org/html/2502.14802)
- **LightRAG reproductions disagree:** 6.6 F1 in HippoRAG 2's run against 58–63 in GraphRAG-Bench's — [GraphRAG-Bench](https://arxiv.org/html/2506.05690)

**Summaries lose details [PRIOR][IND]**
- **LoCoMo:** session summaries reach 90.7 recall at top-10, yet the best QA F1 is 32.5, which the authors attribute to information lost in summarising — [LoCoMo](https://arxiv.org/html/2402.17753)
- **MemoryAgentBench, overall:** BM25 41.5, HippoRAG-v2 41.6, RAPTOR 27.0, GraphRAG 23.4. Long context is best on long-range understanding, and RAG suffers from "retrieving only partial information" — [MemoryAgentBench](https://arxiv.org/html/2507.05257)
- **Anthropic:** summary-based indexing showed "low performance" — [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)

**SummHay (Salesforce 2024): holistic summarisation over about 100 documents (about 93k tokens), each insight repeated in ≥5 documents [IND benchmark]**
- **Joint score (coverage × citation):**

  | Setting | Claude 3 Opus | GPT-4o | Gemini 1.5 Pro |
  |---|---|---|---|
  | Long context, no retrieval | 18.0 | 11.4 | 37.8 |
  | Keyword retriever | 28.6 | 27.3 | 30.8 |
  | Rerank3 | 31.9 | 30.8 | 36.0 |
  | Oracle retrieval | 42.5 | 43.4 | 44.6 |

  Estimated human performance is 56.1 — [SummHay](https://arxiv.org/html/2407.01370v1)

**An always-loaded log instead of retrieval: Mastra Observational Memory [VEN]** (details in Q4)
- **How it works:** a background observer replaces raw messages with dated, prioritised observations, and a reflector merges them when they grow — [Mastra OM](https://mastra.ai/research/observational-memory)
- **LongMemEval-S (gpt-4o):** 84.23, against full context 60.20, Mastra's own RAG 80.05 and oracle sessions 82.40 — [Mastra OM](https://mastra.ai/research/observational-memory)
- **Context cost:** about 30k tokens of context per question — [Mastra OM](https://mastra.ai/research/observational-memory)

### Inferences
- **For a coding project, "what happened overall" means project or session recaps, decision timelines and "what did we try for X".** CORTEX already has the curated map (INDEX.md, never regenerated by scripts), DECISIONS.md, the timeline, the catch-up brief and the re-anchor after compaction.
- **(c) Build: an incremental two-level tree** (episode cards → chat summaries → milestone summaries), built the MemTree way (insert, then update ancestors; about 3 Haiku calls per new episode).
  - **Role 1, keys:** in a collapsed-tree index where every node points to leaf line ranges; the value served is raw windows.
  - **Role 2, briefs:** script-owned inputs to the SessionStart brief and the re-anchor.
  - The curated map stays untouched, per the 2026-11-02 decision.
- **(d) Test.** Add a "holistic" question class: evolution, timeline, and "every approach we tried and why each failed". Grade per fact against evidence cited in multiple locations, and measure *multi-location evidence coverage* at 8k characters. Arms: flat index vs collapsed tree. Control: single-fact questions, to catch detail loss (the expected regression if summaries compete with raw text for budget).
- **(e) Impact and verdict.**
  - **Expected effect:** positive for holistic and timeline questions and for briefs (the no-search regime), neutral to negative for detail questions.
  - **Cost:** about 3 Haiku calls per episode plus a re-render of the top levels at sleep time.
  - **Verdict:** this beats grep only where grep would need the "all words" mode (about 79k–309k characters) to cover a whole topic. That is plausible but unmeasured. Mastra's about 30k tokens per question is the opposite of "far lower context".

### Gaps
- No benchmark of holistic questions over *coding* histories was found.
- SummHay uses news and conversation documents, not agent transcripts.
- MemTree's token cost per insertion is not reported.
- No study isolates "summary as key, raw as value" against "summary as value" at equal budget, beyond ReadAgent (Q2) and LongMemEval's negative K = summary result.

---

## Q4. Sleep-time compute and consolidation (Letta sleep-time agents, A-MEM note evolution, Generative Agents reflection, MemoryOS, LightMem, Mastra, Hindsight; hippocampal replay and complementary learning systems)

### Takeaway
The best-controlled evidence for offline consolidation is narrow:
- **Math:** the sleep-time compute paper reports about 5× less test-time compute at equal accuracy and +13% / +18% accuracy.
- **Software engineering:** on SWE-Features, F1 is higher only at low test-time budgets (about 1.5× fewer tokens). At high budgets, ordinary test-time exploration wins.

That is CORTEX's own pattern: consolidation pays where the agent has not searched, or searches little. That means injection, SessionStart, the re-anchor after compaction, and proactive constraints.

Self-reported consolidation systems claim LoCoMo and LongMemEval gains, but these shrink when re-checked:
- LightMem's own offline update adds +0.4 points for +47k tokens.
- MemoryOS scores below full text on LongMemEval-S in others' runs.
- A-MEM's re-runs are lower than its own numbers.
- On real coding targets, memory systems are at or below no memory (VibeMemBench).

Vendor claims (Mastra 84–95%, Hindsight 91.4% on LongMemEval) are unreplicated. Complementary learning systems and prioritised replay supply a usable rule for *which* passages get the limited background-model budget: priority = gain × need.

### Cited Findings
**Sleep-time compute (Lin et al., Apr 2025; co-authors from Letta) [SELF]**
- (a) **How it works.** Offline, before a query arrives, the model reasons about a context and writes a re-represented context c′ holding anticipated inferences. At test time it answers from c′ with less reasoning, and c′ can be reused across queries about the same context — [Sleep-time compute](https://arxiv.org/html/2504.13171)
- (b) **Stateful GSM-Symbolic and AIME:** about 5× less test-time compute at equal accuracy, and +13% / +18% accuracy when sleep-time compute is scaled — [Sleep-time compute](https://arxiv.org/html/2504.13171)
- (b) **Multi-query amortisation:** with 10 queries per context, cost per query falls by up to 2.5×, assuming test-time tokens cost 10× sleep-time tokens — [Sleep-time compute](https://arxiv.org/html/2504.13171)
- (b) **Predictability:** the gain grows with how predictable the question is (log p(question | context) under Llama2-70B, in quantile bins; no correlation coefficient given) — [Sleep-time compute](https://arxiv.org/html/2504.13171)
- (b) **SWE-Features case study:**
  - **Setup:** 33 pull requests (18 from Aider, 15 from ComfyUI), each touching ≥3 files and adding a new feature. A sleep-time agent explores the repo and summarises related PRs before it sees the target PR.
  - **Metric:** F1 between the files the agent edited and the files the real PR changed.
  - **Result:** sleep-time wins at *low* test-time budgets, with up to about 1.5× fewer test-time tokens; at high budgets, standard test-time compute does better. Exact F1 values appear only in a figure.
  - [Sleep-time compute](https://arxiv.org/html/2504.13171)
- (b) **Limitations:** the study assumes one sleep phase followed by one test phase; real use has many rounds and variable idle time — [Sleep-time compute](https://arxiv.org/html/2504.13171)
- **Letta's implementation [PRIOR][VEN]:** the primary agent has no tools to edit core memory; a sleep-time agent edits its memory blocks asynchronously. Benefits were shown only on math — [Letta sleep-time post](https://www.letta.com/blog/sleep-time-compute)

**Reflective Memory Management (RMM, ACL 2025) [SELF][DENSE]**
- (a) **How it works.** *Prospective reflection*, at session end, writes topic-based summaries and adds or merges them into the memory bank. *Retrospective reflection* trains a reranker online with a reward of +1 for memories the LLM cites and −1 for those it doesn't — [RMM](https://arxiv.org/html/2503.08026)
- (b) **LongMemEval, with Contriever:**

  | Configuration | Recall@5 | Accuracy |
  |---|---|---|
  | RAG | 54.3 | 58.8 |
  | + prospective reflection only | 57.4 | 59.6 |
  | + retrospective reflection with reranker only | 58.8 | 60.2 |
  | Full RMM | 60.4 | 61.2 |

  With GTE, full RMM reaches 69.8 Recall@5 and 70.4 accuracy, against 62.4 / 63.6 for RAG. Oracle retrieval reaches 90.2 accuracy — [RMM](https://arxiv.org/html/2503.08026)

**A-MEM note evolution [PRIOR][SELF]**
- **Own ablation (multi-hop F1):** no links and no evolution 9.65; links 21.35; full A-MEM 27.02 — [A-MEM](https://arxiv.org/html/2502.12110)
- **Competitor re-runs are lower:** Mem0's run gives A-MEM a judge score of 48.38 overall — [Mem0 paper](https://arxiv.org/html/2504.19413). MemoryOS counts 13.0 LLM calls per response for A-MEM — [MemoryOS](https://arxiv.org/html/2506.06326)

**Generative Agents reflection [PRIOR][IND, peer-reviewed UIST '23]**
- **How it works:** reflection fires when the importance of recent events sums past 150. The model asks 3 salient questions and writes 5 insights with citations to the source records — [Generative Agents](https://arxiv.org/html/2304.03442)
- **Evaluation:** human-rated believability (TrueSkill μ): full architecture 29.89, no reflection 26.88, no reflection or planning 25.64. This measures believability, not retrieval accuracy — [Generative Agents](https://arxiv.org/html/2304.03442)

**MemoryOS / LightMem / Nemori / MAGMA (offline consolidation stages)**
- **MemoryOS [PRIOR]:** heat-based promotion into a persona and knowledge base. In LightMem's run on LongMemEval-S it scores 44.80, below full text at 56.80 [IND re-run] — [LightMem](https://arxiv.org/html/2510.18866)
- **LightMem's own "sleep-time" update ablation [SELF]** (gpt-4o-mini): online only 64.29 accuracy (30.81k tokens, 302.69 s); with the offline parallel update 64.69, adding 47.02k tokens and taking 342.63 s. That is +0.40 points for about 2.5× the tokens — [LightMem](https://arxiv.org/html/2510.18866)
- **MAGMA's slow path [SELF]:** consolidation runs in the background. Each queued node gets one LLM call over its 2-hop neighbourhood to infer causal and entity edges. Build time is 0.39 h, against 1.01 h for A-MEM and 0.29 h for Nemori. On LongMemEval-S (gpt-4o-mini) it averages 61.2, against 55.0 for full context, using 0.7–4.2K tokens — [MAGMA](https://arxiv.org/html/2601.03236v1)

**Vendor consolidation systems [VEN]**
- **Mastra Observational Memory:**
  - **Method:** observer and reflector agents run in the background with gemini-2.5-flash during ingestion. Raw messages are dropped and replaced by dated observations with emoji priority tags, and there is no retrieval.
  - **LongMemEval-S:** 84.23 (gpt-4o) and 94.87 (gpt-5-mini). Average context is about 30k tokens; compression is about 3–6× on text.
  - **Caveats:** single-session-preference has only 30 questions. No independent replication.
  - [Mastra OM](https://mastra.ai/research/observational-memory)
  - **Secondary reports:** observation blocks the conversation while it runs, and Claude 4.5 models didn't work as observer or reflector at the time [UNVERIFIED] — [The Decoder](https://the-decoder.com/mastras-open-source-ai-memory-uses-traffic-light-emojis-for-more-efficient-compression/); [VentureBeat](https://venturebeat.com/data/observational-memory-cuts-ai-agent-costs-10x-and-outscores-rag-on-long)
- **Hindsight** (three of its authors are at Vectorize.io, which hosts the code):
  - **Write time:** facts are classified into world, experience, opinion and observation networks and linked (temporal, semantic, entity, causal). Observations are "produced via background synthesis and regenerated when underlying facts change".
  - **LongMemEval-S:** OSS-20B 83.6 vs 39.0 for full context on the same backbone. OSS-120B reaches 89.0 and Gemini-3 91.4, with no same-backbone baseline for either.
  - **LoCoMo:** 83.18 / 85.67 / 89.61.
  - **No component ablation** is reported.
  - [Hindsight](https://arxiv.org/html/2512.12818v1)
- **Zep / Graphiti [PRIOR][VEN]:** raw episodes are kept, with a bi-temporal fact graph on top; contradicted facts are marked invalid instead of deleted. On LongMemEval_S, Zep scores 71.2 vs 60.2 for full context (gpt-4o) and 63.8 vs 55.4 (gpt-4o-mini). The largest gains are single-session-preference (+23.3 / +36.7 points) and temporal reasoning (+17.6 / +17.3) — [Zep](https://arxiv.org/html/2501.13956)
- **Preference questions, across systems:**
  - **MAGMA:** 73.3% on LongMemEval-S single-session-preference, against 6.7% for full context (gpt-4o-mini) — [MAGMA](https://arxiv.org/html/2601.03236v1)
  - **Mastra OM:** 73.3–100% on the same category, depending on model — [Mastra OM](https://mastra.ai/research/observational-memory)
  - All are self-reported. They are cited here because preference is CORTEX keyword's weakest LongMemEval-S category (.333 evidence seen).
- **BEAM's LIGHT [SELF]:** three memory systems: long-term episodic memory, short-term working memory, and "a scratchpad for accumulating salient facts". It reports "an average improvement of 3.5%–12.69% over the strongest baselines, depending on the backbone LLM", on conversations of up to 10M tokens — [BEAM](https://arxiv.org/abs/2510.27246)
- **Anthropic memory tool + context editing** (29 Sep 2025, internal agentic-search evaluation):
  - Memory tool plus context editing: +39% over baseline. Context editing alone: +29%.
  - In a 100-turn web-search test, context editing cut tokens by 84%.
  - The baseline and the metric are not defined.
  - [Anthropic context management](https://claude.com/blog/context-management)
- **Claude Code auto memory (official docs):**
  - Claude writes notes of four kinds: user, feedback, project, reference.
  - A `MEMORY.md` index is loaded at every session start, up to 200 lines or 25KB; topic files are read on demand.
  - Claude Code reminds Claude to merge or drop stale entries when the index nears its limit.
  - It skips anything derivable from the code or git history.
  - [Claude Code memory docs](https://code.claude.com/docs/en/memory)
- **Claude Code "Auto Dream"** [UNVERIFIED]: third-party posts from March 2026 describe a flag-gated background job (`/dream`) that merges, de-duplicates and prunes memory files, reportedly after about 24 h and ≥5 sessions. The official memory page fetched 2026-11-07 doesn't mention it — [implicator.ai](https://www.implicator.ai/anthropic-adds-auto-dream-to-claude-code-fixing-memory-decay-between-sessions); [claudefa.st](https://claudefa.st/blog/guide/mechanics/auto-dream)

**Outcome tests on coding [PRIOR][IND, very new]**
- **VibeMemBench** (111 coding targets, 4 seeds per condition):
  - Oracle "frozen verified experience" adds +0.0 to +4.5 points, with every 95% CI crossing zero.
  - Real memory systems: 11 of 12 pairings are at or below memory-off; Mem0 costs −5.5 points.
  - Irrelevant memory also hurts, by −0.7 to −3.4 points.
  - [VibeMemBench](https://arxiv.org/abs/2609.23570)

**Neuroscience analogues**
- **Complementary learning systems:** an agent needs a fast instance store (hippocampus) and a slow structured learner (neocortex), linked by replay interleaved with other experiences. Recurrent activation of multiple memories in the instance system can "discover links between experiences" — [Kumaran, Hassabis & McClelland 2016](https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf)
- **Prioritised replay:** which memory is accessed is ranked by gain × need. Need is the expected future occupancy of a state; gain is the value of propagating new information backward, for example after an unexpected outcome — [Mattar & Daw 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6203620)

### Inferences
- **(c) Build: a budgeted "sleep" queue.**
  - **Host:** existing hooks only. Stop spawns a detached job, and SessionStart runs a catch-up, so no new global hooks are needed.
  - **Budget:** fixed per day, in Haiku calls.
  - **Priority = need × gain:**
    - **need** = recency and frequency of the subject; open items; files named in the passage that still exist; whether the passage was opened or cited by the agent;
    - **gain** = contradiction with a current record, a new decision or rejection, a reversal across chats, or *low key coverage* (rare vocabulary that no current key reaches).
  - **Jobs, in priority order:**
    1. anticipatory keys and context prefixes (Q1);
    2. episode cards (Q2);
    3. Zep-style invalidation checks: does a new decision supersede an old record? (v9 notes that no script sets `valid_to` today);
    4. refresh the SessionStart brief and the re-anchor after compaction;
    5. a *predictable-question precompute* (Q7, H8).
- **(d) Tests.**
  - **Zero-search evidence seen:** the share of the needed evidence present in what is injected *before* any tool call, on proactive tasks (27) and on the first question after a compaction (199-question set).
  - **Re-proposal rate** of rejected options on proactive tasks.
  - **Arms:** no consolidation; random priority at the same budget; gain × need priority.
  - **Also measure:** Haiku calls per day and injected tokens.
- **(e) Impact and verdict.**
  - **Free search:** expect little, as in the SWE-Features high-budget result and CORTEX's free-search runs.
  - **No-search regime:** potentially large. 25–32% of CORTEX runs never searched, and those runs see only what was injected.
  - **Cost:** bounded by design. For example, 200 calls per day is about $0.06–0.6 per day at the measured price (my arithmetic).
  - **Verdict:** this is how a memory system beats grep at very low context: by being there before grep is ever called. It won't beat grep once the agent iterates.
- **(e) Per mechanism.** Regimes: 1 = fixed-budget retrieval, 2 = low-overlap questions, 3 = no-search (inject, SessionStart, re-anchor after compaction, proactive). The take/skip calls are my judgement from the findings above.

  | Mechanism | Take / skip for CORTEX | Regime | Cost |
  |---|---|---|---|
  | Sleep-time compute (Lin et al.) | Take: precompute for *predictable* questions (H8); expect gains only at low test-time budgets | 3 | Budgeted Haiku calls |
  | Letta sleep-time agents | Take the split: the primary never edits core memory; a background job rewrites bounded blocks (CORTEX already works this way) | 3 | Background |
  | RMM prospective reflection | Take: topic summaries at session end, used as card **keys**, not values | 1–2 | About 1 call per session |
  | RMM retrospective reflection | Take the signal (what the model cites) as H1 query-log keys, without the RL reranker | 1–2 | No LLM |
  | A-MEM note evolution | Skip rewriting neighbours (gains unreplicated; 13 LLM calls per response in a re-run); links only as bridge keys (Q6) | — | High if adopted |
  | Generative Agents reflection | Take "insights with citations" for briefs; skip per-memory importance scores (later systems dropped them) | 3 | 1 call per reflection |
  | MemoryOS heat | Take visits + recency as the *need* term in H4; skip persona promotion | 1, 3 | No LLM |
  | LightMem | Take append-only soft updates and hybrid boundaries (Q2); skip the offline update (+0.4 for about 2.5× tokens) | 1–2 | Low |
  | Nemori | Take predict-then-calibrate for cards (H5) | 1–3 | Like cards |
  | MAGMA fast/slow path | Take: no LLM at ingest, per-node background consolidation; skip policy traversal (query-time) | 1–2 | 1 call per node |
  | Mastra Observational Memory | Skip as a retrieval replacement (drops raw text; about 30k tokens per question); take the dated, prioritised observation format for the SessionStart brief | 3 | Background |
  | Hindsight | Nothing specific to take (no ablation); its background "observations" match H5 | — | — |
  | Zep invalidation | Take: set `valid_to` on supersession and show the latest dated state for knowledge-update questions (CORTEX keyword .749 vs ranked grep .926) | 1 | 1 judge call per conflict |
  | BEAM LIGHT scratchpad | Matches the existing always-loaded overlay (GRAPH.md); no new action | 3 | — |
  | Claude Code auto memory / "Auto Dream" | Coexist: index MEMORY.md topic files as notes, never write to them; Auto Dream unverified | 3 | None |
  | Complementary learning systems and prioritised replay | Take gain × need as the scheduler rule (H4); raw archive = fast store, records and cards = slow store | all | None |

### Gaps
- No exact F1 for SWE-Features.
- No independent replication of Mastra, Hindsight or Anthropic's +39%.
- No ablation that isolates "consolidation" from "extraction" in Nemori or MAGMA (MAGMA reports a graph ablation only; see Q6).
- No component ablation for Hindsight, and no same-backbone baseline for its 89.0 and 91.4 results.
- The BEAM abstract does not describe how LIGHT's scratchpad is built or updated, and the per-ability BEAM numbers were not read.
- "Auto Dream" is not in official documentation.
- No study tests gain × need prioritisation for LLM memory.

---

## Q5. Memory compilers: distilling experience into always-loaded instructions (CLAUDE.md-style rules, Voyager skill libraries, Agent Workflow Memory, Dynamic Cheatsheet, ExpeL, ACE, ReasoningBank; coding-specific tests)

### Takeaway
Compiled guidance gives large gains on *repetitive task families with feedback*:
- Dynamic Cheatsheet: Claude 3.5 Sonnet AIME 2024 23.3 → 50.0; GPT-4o Game of 24 10 → 99.
- ACE: AppWorld 42.4 → 59.5.
- AWM: WebArena 23.5 → 35.5.
- ExpeL: ALFWorld 40 → 59.
- ReasoningBank: SWE-bench Verified 34.2 → 38.8 and 54.0 → 57.4.
- SWE-Exp: 37.8 → 42.0.
- Letta skills: Terminal-Bench +15.7 points absolute (vendor).

On real repositories the evidence is negative or null:
- LLM-generated context files lower success by about 0.5–2% and raise cost by 20–23%. Developer-written ones add about 4% on average, but not for Claude Code.
- In VibeMemBench, memory systems are at or below no memory.

Known failure modes:
- context collapse on wholesale rewrites (ACE: 18,282 → 122 tokens, accuracy 66.7 → 57.1);
- self-curation without feedback can drop below the base model (DC on finance: 65.4 vs 69.1);
- more than one retrieved experience adds noise (SWE-Exp);
- faulty heuristics persist (DC).

For CORTEX, a compiler should emit only narrow, still-valid, non-derivable constraints, delivered just in time (path-scoped rules or hook context), never a growing CLAUDE.md.

### Cited Findings
**Dynamic Cheatsheet (2025) [SELF]**
- (a) **How it works.** A curator keeps, revises or prunes short strategies and code snippets in a persistent memory, with no ground-truth labels. DC-Cu updates memory after answering; DC-RS retrieves the 3 most similar past examples and curates before answering — [DC](https://arxiv.org/html/2504.07952)
- (b) **Claude 3.5 Sonnet:**

  | Task | Baseline | DC-Cu | DC-RS |
  |---|---|---|---|
  | AIME 2024 | 23.3 | 50.0 | — |
  | AIME 2025 | 6.7 | 36.7 | — |
  | GPQA-Diamond | 59.6 | — | 68.7 |
  | Math Equation Balancer | 44.8 | 100 | — |

  [DC](https://arxiv.org/html/2504.07952)
- (b) **GPT-4o:** Game of 24 10.0 → 99.0 (DC-RS), but MMLU-Pro Engineering 53.2 → 44.0 (DC-Cu) — [DC](https://arxiv.org/html/2504.07952)
- (b) **Full history is not enough:** appending the whole history instead gave GPT-4o AIME 2024 13.3, below its 20.0 baseline — [DC](https://arxiv.org/html/2504.07952)
- (b) **Smaller and reasoning models:** GPT-4o-mini drops on AIME 2024 (16.7 → 13.3); R1 and o1 show "minimal or inconsistent improvements" — [DC](https://arxiv.org/html/2504.07952)
- (b) **Limitations:** faulty heuristics can persist and spread to similar queries — [DC](https://arxiv.org/html/2504.07952)

**ACE: Agentic Context Engineering (2025) [SELF]**
- (a) **How it works.** A generator, a reflector and a curator produce *itemised delta updates* to a "playbook". Non-LLM code merges them, and a grow-and-refine step de-duplicates. The method targets "brevity bias" and "context collapse" — [ACE](https://arxiv.org/html/2510.04618)
- (b) **AppWorld (DeepSeek-V3.1):**

  | Method | Score |
  |---|---|
  | ReAct base | 42.4 |
  | + ICL | 46.0 |
  | + GEPA | 46.4 |
  | + DC, online | 51.9 |
  | + ACE, offline | 59.4 |
  | + ACE, online, no labels | 59.5 |

  [ACE](https://arxiv.org/html/2510.04618)
- (b) **Finance benchmarks:** base 69.1, ACE offline with labels 81.9. DC online without labels scores 65.4, *below* the base model — [ACE](https://arxiv.org/html/2510.04618)
- (b) **Context collapse:** a monolithic rewrite shrank the context from 18,282 to 122 tokens and dropped accuracy from 66.7 to 57.1, below the 63.7 no-adaptation baseline — [ACE](https://arxiv.org/html/2510.04618)
- (b) **Cost:** latency −82.3% against GEPA (offline) and −91.5% against DC (online) — [ACE](https://arxiv.org/html/2510.04618)

**Agent Workflow Memory (2024) [SELF]**
- (a) An LM induces reusable workflows from past trajectories, with example values abstracted away. Offline induction uses training examples; online induction uses test trajectories that a judge rated successful — [AWM](https://arxiv.org/html/2409.07429)
- (b) **WebArena (GPT-4):** success rate 35.5 vs 23.5 for BrowserGym (+51.1% relative), and above SteP's human-written workflows (33.0). Steps per task fall to 5.9 — [AWM](https://arxiv.org/html/2409.07429)
- (b) **Mind2Web (cross-task):** step success 36.2 → 45.1, but action F1 drops from 60.6 to 57.3 — [AWM](https://arxiv.org/html/2409.07429)
- (b) **Limitations:** online induction can learn from wrong trajectories, and combining offline and online workflows is not additive — [AWM](https://arxiv.org/html/2409.07429)

**ExpeL (AAAI 2024) [SELF]**
- (a) **How it works.**
  - **Experience pool:** Reflexion retries fill a pool of successful and failed trajectories.
  - **Insight list:** maintained with ADD / EDIT / UPVOTE / DOWNVOTE operations.
  - **Retrieval:** similar successful trajectories are retrieved as examples.
  - [ExpeL](https://arxiv.org/html/2308.10144)
- (b) **Success rates:**
  - HotpotQA: ReAct 28.0 → 39.0 (insights only 36; retrieval only 31).
  - ALFWorld: 40.0 → 59.0 (insights only 50; retrieval only 55).
  - FEVER transfer: 63 → 70.
  - [ExpeL](https://arxiv.org/html/2308.10144)

**Coding-specific [SELF]**
- **ReasoningBank:**
  - **Method:** distils memory items (title, description, content) from successful *and failed* trajectories, labelled by an LLM judge, and retrieves the single most similar item (top-1).
  - **SWE-bench Verified resolve rate:** Gemini 2.5 Flash 34.2 → 38.8, with average steps 30.3 → 27.5; Gemini 2.5 Pro 54.0 → 57.4.
  - **Including failures:** on WebArena-Shopping, adding failure trajectories lifts ReasoningBank from 46.5 to 49.7 but lowers AWM from 44.4 to 42.2.
  - [ReasoningBank](https://arxiv.org/html/2509.25140)
- **SWE-Exp:**
  - **Method:** an experience bank of comprehension and modification lessons drawn from past trajectories.
  - **SWE-bench Verified (DeepSeek-V3):** 42.0 vs 37.8 without experience.
  - **Number of experiences:** 1 retrieved = 42.0; 2 = 39.8; 4 = 39.0.
  - **Raw problem plus golden patch, without extraction:** 36.0, below no experience.
  - **Inconsistency:** the paper gives the no-experience figure as both 37.8 and 37.2.
  - [SWE-Exp](https://arxiv.org/html/2507.23361)
- **Letta skill learning [VEN]:**
  - **Terminal-Bench 2.0** (89 tasks, Sonnet 4.5): skills from trajectories +9 points absolute (+21.1% relative); skills from trajectories plus verifier feedback +15.7 absolute (+36.8% relative).
  - **Efficiency:** cost −15.7% and tool calls −10.4%.
  - **Caveats:** whether the learning and evaluation tasks overlap is not stated, and no variance is reported.
  - [Letta skill learning](https://www.letta.com/blog/skill-learning/)
- **Voyager:** an executable skill library gives 3.3× more unique items, 2.3× longer distances and tech-tree milestones up to 15.3× faster, and the skills transfer to a new world — [Voyager](https://arxiv.org/abs/2305.16291)

**Repository context files: "Evaluating AGENTS.md" (ETH Zurich / LogicStar, Feb 2026) [IND of the agents tested; LogicStar.ai builds coding tools]**
- (b) **Effect on success:**
  - LLM-generated context files: about −0.5% (SWE-bench Lite) and −2% (AGENTbench, 138 instances from 12 repos); they lower success in 5 of 8 settings.
  - Developer-written files: about +4% on average, improving every agent except Claude Code.
  - **Inconsistency:** the introduction gives −3% for LLM-generated files.
  - [AGENTS.md eval](https://arxiv.org/html/2602.11988v1)
- (b) **Effect on cost and behaviour:**
  - Cost rises about 20–23%, with +2.45 to +3.92 steps.
  - Context files don't shorten the time to first touching a file the real patch changed, but they increase testing and exploration.
  - Tools named in the file get used: `uv` 1.6 times per instance when mentioned vs under 0.01 when not.
  - With the repo's docs removed, LLM-generated files gain about 2.7%: they mostly duplicate existing docs.
  - [AGENTS.md eval](https://arxiv.org/html/2602.11988v1)
- (b) **Authors' advice:** include only minimal human-written requirements, such as repo-specific tooling — [AGENTS.md eval](https://arxiv.org/html/2602.11988v1)

**Claude Code delivery mechanisms (official documentation)**
- **CLAUDE.md size:** target under 200 lines; longer files "consume more context and reduce adherence" — [Claude Code memory docs](https://code.claude.com/docs/en/memory)
- **Path-scoped rules:** a rule with `paths:` frontmatter loads only "when Claude uses the Read, Write, or Edit tool on a matching file" — [Claude Code memory docs](https://code.claude.com/docs/en/memory)
- **Agent Skills, progressive disclosure:** only each skill's name and description sit in the system prompt at startup. The skill body and linked files load when Claude judges them relevant — [Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)

### Inferences
- **(c) Build: a "constraint compiler", deterministic first.**
  - **Inputs:** records that are still valid (not superseded) of type rejection, preference or convention, or lessons confirmed in ≥2 chats.
  - **Outputs:**
    1. path-scoped rule files keyed by the file globs those records name. Each line carries its source pointer, so the constraint arrives exactly when Claude opens the file; there is no retrieval and no always-on cost;
    2. a ≤30-line "never again / always" block in the always-loaded overlay;
    3. optionally, AWM-style skills for procedures repeated across chats (deploy, test, data refresh), with one-line descriptions as the always-loaded keys.
  - **Update discipline:** itemised delta updates only, as in ACE, with de-duplication and hard caps; never rewrite whole files, to avoid context collapse.
  - **Consent:** writing under `.claude/rules/` changes project configuration, so it needs the user's opt-in.
- **(d) Test.** On proactive-constraint tasks (27, low power): re-proposal rate of rejected options, adherence, and steps and tokens (the AGENTS.md study shows instructions inflate exploration cost about 20%). Arms: none; compiled rules; a **placebo** of irrelevant rules of equal length (per VibeMemBench); compiled rules plus injection. Also run SWE-style outcome checks if any exist.
- **(e) Impact and verdict.**
  - **Expected effect:** positive on proactive constraints and re-proposals (where compilers are claimed to help); neutral on QA; a risk of cost inflation and of over-applying stale rules.
  - **Cost:** near zero (deterministic from records), or one Haiku call per subject for wording.
  - **Verdict:** this doesn't help find evidence. It can make some evidence unnecessary to find, at a context cost of a few lines per file touched.
- **(e) Per mechanism** (same regime codes as Q4; my judgement):

  | Mechanism | Take / skip for CORTEX | Regime | Cost |
  |---|---|---|---|
  | Dynamic Cheatsheet | Skip self-curation without feedback (finance 65.4 vs base 69.1; faulty heuristics persist); take "concise strategies, not transcripts" | 3 | 1–2 calls per task |
  | ACE | Take itemised delta updates, de-duplication and no wholesale rewrites (avoids context collapse) | 3 | 1 call per update batch |
  | Agent Workflow Memory | Take workflow induction for procedures repeated across chats, only from verified successful runs, emitted as skills | 3 | 1 call per workflow |
  | ExpeL | Take UPVOTE/DOWNVOTE counts as confidence; compile a rule only after ≥2 confirmations | 3 | Low |
  | ReasoningBank | Take failed attempts as sources of lessons, and top-1 retrieval | 3 | 1 call per trajectory |
  | SWE-Exp | Take the cap of one experience (2+ added noise); for procedural guidance, distilled beats raw patch (36.0 vs 42.0) | 3 | 1 call per trajectory |
  | Voyager | Take executable scripts for repeated procedures (deploy, test); low relevance to chat-memory QA | 3 | Low |
  | Letta skill learning | Take verifier-informed skills (test output beats trajectory-only, +6.7); vendor number, possible task overlap | 3 | Background |
  | AGENTS.md study | Skip LLM-generated overviews (−0.5 to −2%, +20% cost); take minimal repo-specific tooling lines | 3 | — |
  | Path-scoped rules / Skills progressive disclosure | Take as delivery channels (H7): just-in-time constraints, short descriptions as always-loaded keys | 3 | Deterministic |

### Gaps
- No study compiles memory into *path-scoped* or just-in-time instructions and measures the effect.
- ReasoningBank's SWE-bench table has no AWM or Claude rows.
- The AGENTS.md paper's per-agent rates appear only in a figure.
- The Letta skills result may overlap train and test tasks.
- No compiler result exists on multi-session coding projects with human users.

---

## Q6. Causal / rationale linking at write time (decision → reason, problem → fix, cause → effect between passages)

### Takeaway
The evidence is thin and almost all self-reported:
- **MAGMA:** removing causal links lowers its LoCoMo judge score from 0.700 to 0.644.
- **ActMem:** causal edges raise QA, but its retrieval recall is *below* naive RAG's (71.66 vs 85.57). The gain is in reasoning over retrieved facts, not in reaching evidence that shares no keywords with the question.
- **PREMem:** its cross-session "evolution" links add nothing on LongMemEval and about 5% on LoCoMo.
- **A-MEM:** links help in its own ablation but not in re-runs.
- **CORTEX:** typed-graph PPR gave no held-out gain.

Rationale extraction from software discussions is only moderately reliable (DRMiner F1 65%). Problem → fix experience reuse helps coding agents a little: +3.4 to +4.6 points (ReasoningBank) and +4.2 with exactly one experience (SWE-Exp). The promising version for CORTEX is not graph traversal. It is *bridge keys* (the reason's words indexed on the decision passage and vice versa) plus neighbour windows. Implicit-cue benchmarks (LoCoMo-Plus) show every current system near the floor.

### Cited Findings
**MAGMA (Jan 2026) [SELF][DENSE]**
- (a) **How it works.**
  - **Graphs:** each memory item sits in four graphs: semantic, temporal, causal and entity.
  - **Causal edges:** inferred in the background slow path, one LLM call per node over its 2-hop neighbourhood, "to support 'Why' queries".
  - **Retrieval:** a policy-guided traversal over the graphs.
  - [MAGMA](https://arxiv.org/html/2601.03236v1)
- (b) **LoCoMo, judge (gpt-4o-mini):** MAGMA 0.700, Nemori 0.590, A-MEM 0.580, MemoryOS 0.553, full context 0.481. Mem0 was not evaluated — [MAGMA](https://arxiv.org/html/2601.03236v1)
- (b) **Ablation (judge score):** no traversal policy 0.637; no causal links 0.644; no temporal backbone 0.647; no entity links 0.666 — [MAGMA](https://arxiv.org/html/2601.03236v1)
- (b) **Cost:** 3.37k tokens and 1.47 s per query — [MAGMA](https://arxiv.org/html/2601.03236v1)

**ActMem (Feb 2026) [SELF][DENSE]**
- (a) **How it works.** Atomic facts get semantic edges (cosine > 0.3) and LLM-proposed causal edges, kept only if they pass a PMI check under GPT2-Large (γ = 0.2). At query time it adds a counterfactual commonsense query and expands to graph neighbours — [ActMem](https://arxiv.org/html/2603.00026)
- (b) **ActMemEval** (327 questions; DeepSeek-V3):

  | Method | Retrieval | QA |
  |---|---|---|
  | ActMem | 71.66 | 76.52 |
  | NativeRAG | 85.57 | 61.79 |
  | Mem0 | 78.07 | 41.80 |

  With GPT-4o-mini, removing causal edges *improves* retrieval over the full model. On LoCoMo with GPT-4o-mini it reaches 83.57% — [ActMem](https://arxiv.org/html/2603.00026)

**CausalRAG (2025) [SELF]**
- (a) An LLM turns documents into a graph at index time. At query time, an LLM traces causal paths and writes a causal summary, so it needs LLM calls at query time — [CausalRAG](https://arxiv.org/html/2503.19878)
- (b) **Ragas metrics (gpt-4o-mini):** context precision 92.86 vs 89.18 for GraphRAG-Local, and context recall 49.46 vs 41.54. The test set is LLM-generated questions on academic papers — [CausalRAG](https://arxiv.org/html/2503.19878)

**PREMem's cross-session links [SELF]**
- **Ablation:** removing the reasoning step that labels extension, transformation and similar links leaves LongMemEval unchanged (65.0 vs 64.7) and costs 5.3% on LoCoMo. Extraction is what drives the gains (−51.8% without it) — [PREMem](https://arxiv.org/html/2509.10852v1)

**Rationale extraction in software engineering [SELF]**
- **DRMiner:** LLM-based extraction of design rationale from Jira issue logs (Cassandra, Flink, Solr) reaches F1 65% — [DRMiner](https://arxiv.org/abs/2405.19623)
- **LLM-generated rationale for architecture decisions:** F1 .351–.389 against human-written rationale — [LLM DR generation](https://arxiv.org/abs/2504.20781v1)

**Problem → fix experience for coding agents [SELF]**
- **SWE-Exp:** +4.2 points with exactly one experience. Using the raw golden patch without extraction is worse than no experience — [SWE-Exp](https://arxiv.org/html/2507.23361)
- **ReasoningBank:** +4.6 (Flash) and +3.4 (Pro) points on SWE-bench Verified — [ReasoningBank](https://arxiv.org/html/2509.25140)

**Graphs that don't help retrieval [PRIOR][CORTEX]**
- **CORTEX:** personalized PageRank (PPR) over the subject graph gave +0 on the held-out set (.609 both ways), so it is off by default — [PROGRESS.md](../../tests/PROGRESS.md)
- **Graph coverage:** HippoRAG-style graphs cover only about 65.8% of answer entities (HotpotQA) — [RAG vs GraphRAG](https://arxiv.org/html/2502.11371)
- **A-MEM:** its link gains (multi-hop F1 9.65 → 21.35) were not reproduced in competitors' runs — [A-MEM](https://arxiv.org/html/2502.12110); [Mem0 paper](https://arxiv.org/html/2504.19413)

**Implicit-cue questions [PRIOR][IND]**
- **LoCoMo-Plus:** the later question shares no surface words with the earlier cue. The same systems fall from 37–72 on LoCoMo to 11–26. RAG with text-embedding-large scores 15.55, Mem0 15.80, A-Mem 17.20 and gemini-2.5-pro 26.06 — [LoCoMo-Plus](https://arxiv.org/abs/2602.10715)

**Other causal-memory systems [UNVERIFIED]**
- **TeleMem:** a threaded graph of memories that are retrieved together with their dependencies — [TeleMem](https://arxiv.org/html/2601.06037)
- **MemLoom:** an event memory graph with causal tracing back to the root cause — [MemLoom](https://mdpi.com/2079-9292/15/11/2373)
- Neither was read in full.

### Inferences
- **(c) Build: link extraction inside the episode-card call (Q2).** It adds no extra calls. Haiku emits typed links between line ranges, within or across chats:
  - decision → reason; problem (exact error string) → fix (patch or commit);
  - cause → effect; rejection → chosen alternative.
  - Each link carries a one-line gloss.
  - **Deterministic links on top:** the same error string recurring across chats; the same file plus "revert / instead / switched to" words.
- **(c) Build: use links as text, not as a graph walk.**
  1. **Bridge keys:** index each gloss on *both* endpoints, so a question in the reason's vocabulary reaches the decision and vice versa.
  2. **Evidence completion:** when a hit lands on one endpoint, attach the other endpoint's window as a bounded neighbour (v9 neighbour windows, made cross-chat).
  - Typed relations and records stay optional (see the v9 records ablation).
- **(d) Test.** Use "why", "what broke" and "what replaced X" questions, plus a LoCoMo-Plus-style implicit-cue set written blind.
  - **Metric:** *both-halves evidence seen*, the share of questions where the decision and its reason lines are both shown, at 8k characters, then per-fact answer score.
  - **Negative control:** single-hop facts, to catch noise from the added neighbours.
- **(e) Impact and verdict.**
  - **Expected effect (hypothesis):** moderate on why and consequence questions. grep needs the reason's exact words, and agents rarely open the neighbouring turns (pointers were opened in 14–39% of runs).
  - **Cost:** about 0 extra calls if folded into the card pass.
  - **Verdict:** this is the strongest candidate for beating grep on the "implicit evidence" class at low context, but nothing published measures it. MAGMA's −5.6 judge points without causal links is the only quantitative hint, and it is self-reported.

### Gaps
- No study measures whether write-time causal links make keyword-free *evidence* reachable at a fixed budget. ActMem suggests they may not, since its retrieval recall fell.
- No coding-agent benchmark for rationale retrieval was found.
- DRMiner's baseline comparison was not read in full.
- The TeleMem, MemLoom and MAGMA causal-edge thresholds and LLM costs are unreported.

---

## Q7. Which untried combinations could let CORTEX beat a grep agent at far lower context? (hypotheses with test designs)

### Takeaway
The strongest new bets reuse signals CORTEX already has but nobody has indexed:
- the agent's own grep and search strings and the lines it then opened or cited (query association, applied to agent memory);
- Claude Code's compaction summaries;
- tool-state changes as event boundaries;
- path-scoped delivery of rejected options;
- a gain × need scheduler for the limited background-model budget.

Each has a published precedent for its component idea, none for the combination (in the sources read). All are hypotheses until measured on the instruments named below.

### Cited Findings
(Precedents only; the combinations themselves are untested.)
- **Query association / associated-query expansion:** +7% (Scholer 2004) and +26–29% over no expansion (Billerbeck 2003), abstract-level — [Scholer et al. 2004](https://ideas.repec.org/a/bla/jamist/v55y2004i7p637-650.html); [Billerbeck et al. 2003](https://ir.webis.de/anthology/2003.cikm_conference-2003.2)
- **Learning from what the model cites:** RMM's citation-reward reranker lifts Recall@5 from 54.3 to 58.8 — [RMM](https://arxiv.org/html/2503.08026)
- **Round-trip filtering of generated queries:** Promptagator and InPars — [Promptagator](https://arxiv.org/pdf/2209.11755); [InPars Toolkit](https://arxiv.org/pdf/2307.04601)
- **Prediction-error distillation:** without it, Nemori drops from 73.0 to 52.0 on LoCoMo (gpt-4o-mini) — [Nemori](https://arxiv.org/html/2508.03341)
- **Prioritised replay (gain × need):** [Mattar & Daw 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6203620)
- **Predictable questions benefit most from sleep-time compute:** [Sleep-time compute](https://arxiv.org/html/2504.13171)
- **Compaction summaries:** a compaction replaces 25–400k characters with a 12–38k-character summary that drops specifics (29 real compactions) — [cortex_compact.py](../../skills/cortex/scripts/cortex_compact.py)
- **Path-scoped rules** load on Read, Write or Edit of a matching file — [Claude Code memory docs](https://code.claude.com/docs/en/memory)
- **The agent's search logs exist:** grep agents make 2.7–3.7 passes per question, and searches are logged (v9's alternatives logging and replay_searches) — [v9 plan](../../docs/v9-plan.md)

### Inferences
Each hypothesis lists its mechanism, test and cost. All effect sizes are guesses to be falsified.

- **H1. Agent query-log keys** ("query association for agents").
  - **Mechanism:**
    - **Harvest:** at Stop, collect every `memory_search`, `memory_grep` and Bash grep string from the session, and the archive lines the agent then opened and *cited*.
    - **Store:** the strings, minus stopwords, become low-weight keys on those line ranges.
    - **Damp:** lines that were opened but not cited get no key, and weights decay over time.
  - **Why it might work:** the agent's 3–7 rewordings in user vocabulary are free paraphrase keys aimed at exactly the passages that later mattered.
  - **Test:** a time split. Learn keys from sessions before date T; measure evidence seen at 8k characters on questions after T (held-out). Control: the same number of keys attached to random lines.
  - **Risk:** self-reinforcing wrong associations. Mitigate with a cap and cited-only harvesting.
  - **Cost:** no LLM calls.
- **H2. Vocabulary-disjoint anticipatory questions with a complementarity filter.**
  - **Mechanism:**
    - Haiku writes 5 questions per passage that must not reuse the passage's rare words (synonyms, intent, consequence).
    - Keep a question only if MiniLM retrieves the source passage in its top-k (semantic validity, round-trip style) *and* BM25 over raw text does not (it adds bridging vocabulary).
  - **Test:** offline evidence seen at 8k characters on D-shop, D-hack, D-bb and bb19. Arms: unconstrained doc2query; disjoint without filter; disjoint with filter. Report the word overlap of kept questions with the eval questions as a leakage diagnostic.
  - **Cost:** about 10 calls per 1k lines.
- **H3. Compaction summaries as free episode keys.**
  - **Mechanism:**
    - Split each compaction summary into its sections.
    - Map each section to its pre-compaction line range using the specifics it shares with the transcript (`cortex_compact.py` already computes specifics).
    - Index the sections as keys over those ranges, and use summary boundaries as episode boundaries (Q2).
  - **Test:** the compaction set (199 questions): evidence seen and answers. Compare raw only vs raw plus summary keys, using answer-mode evidence seen and characters.
  - **Cost:** no LLM calls.
- **H4. Gain × need scheduler for the Haiku budget.**
  - **Mechanism:** spend the fixed daily budget on passages in order of need × gain, as defined in Q4.
  - **Test:** at a fixed budget (for example, keys for 20% of passages), compare prioritised vs random vs recency-only selection. Metrics: evidence seen on held-out questions and zero-search evidence on proactive tasks.
  - **Cost:** budget-neutral by design.
- **H5. Prediction-error episode cards** (Nemori's predict-then-calibrate idea applied to keys).
  - **Mechanism:** at sleep time, Haiku gets the project map and earlier cards, predicts what a new episode contains, and writes only the deviations (new decisions, reversals, surprises) as card keys.
  - **Test:** current-state-after-churn and "what changed since…" questions; card tokens per episode.
  - **Cost:** like ordinary cards.
- **H6. Tool-state event segmentation**, an Event Segmentation Theory analogue for coding chats.
  - **Mechanism:** boundaries where the working set of files and commands shifts, combined with MiniLM similarity drops; nested by timescale, following Baldassano's hierarchy.
  - **Test:** boundary F1 against hand labels; evidence co-location; evidence seen with episode-keyed windows (Q2 design).
- **H7. Path-scoped constraint delivery.**
  - **Mechanism:** compile still-valid rejections and conventions into rule files that load when the agent reads or edits the named files (Q5).
  - **Test:** proactive tasks: re-proposal rate and tokens; placebo rules as the control.
- **H8. Predictable-question precompute** (sleep-time compute for SessionStart).
  - **Mechanism:**
    - From open items and the last session's ending, Haiku predicts 3 likely next questions.
    - The job pre-runs search for each and stores compact packs: pointer, raw line excerpt, date.
    - SessionStart injects the top one within about 300 tokens.
  - **Test:** zero-search evidence seen at the first prompt of the next session (proactive and next-session tasks), and how often an injected pack is opened or used.

**Overall ranking against the bar** (my judgement from the evidence above):
1. Anticipatory keys and context prefixes (Q1, H2): regimes 1–2; the best published support.
2. Bridge keys plus neighbour completion (Q6): implicit evidence.
3. Episode cards with tool-state boundaries (Q2, H6): long chats and "what happened when".
4. Query-log keys (H1): cheapest, and they compound with use.
5. Compaction keys (H3): free.
6. Constraint compiler and path-scoped rules (Q5, H7): proactive regime.
7. Sleep-time precompute and the scheduler (Q4, H4, H8): the no-search regime.
8. Hierarchical summaries (Q3): holistic questions only.
9. Graph traversal: no.

None is expected to beat an iterating grep agent once it reads 15–80k characters. The realistic win is the same evidence at 4–8k characters, and evidence present before any search.

### Gaps
- Novelty was checked only against the sources read in this session. No dedicated literature search was run for "agent query-log expansion" or "compaction-summary indexing".
- Effect sizes above are hypotheses.
- The LLM-written eval sets may flatter LLM-written keys (H2), so real user prompts are needed for confirmation.
- The proactive set (27 tasks, ±14-point interval) is underpowered for H7 and H8.
