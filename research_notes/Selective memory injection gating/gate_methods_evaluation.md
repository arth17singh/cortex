# Research methods for a fire/no-fire memory-injection gate (CORTEX always-on hook)

Scope: how to decide, per user prompt or per pending tool call, whether to inject retrieved memory under a token
budget; how to bound the false-fire rate with a few dozen labelled examples; cost- and redundancy-aware rules;
learning from implicit feedback; and an evaluation design that can show "silent when it should be, present when it
should be". Written 2026-11-10 from web sources (every cited figure has a URL; items from memory are flagged) plus
the repo's own numbers (plan.md, RESUME.md). Baseline to beat: today's gate fired on 12/12 irrelevant prompts (false-fire
1.00) and reached the needed evidence on 12/22 relevant tasks (.545).

## Key question 1: Gate models that answer in about a second locally

### Takeaway
A three-level cascade is the only configuration whose measured costs fit a 1-3 s laptop budget: (1) a calibrated
threshold on the existing fused retrieval score (free), (2) a MiniLM-class cross-encoder on the top 10-20 candidates
(about 1 ms per pair on CPU, tens of ms total), (3) a small local LLM judge only on the rare pass-through (about 2 s for a
500-token prompt on an M1-class chip, so it cannot run on every prompt). No reliable CPU figure exists for
bge-reranker-v2-m3; one test implies ~0.7 s per pair, far too slow for per-prompt use.

### Cited Findings
- Cross-encoder `ms-marco-MiniLM-L-6-v2` (ONNX, CPU, scidocs reranking): minimum per-request latency about 13.8-16.6 ms,
  p99 36-51 ms; per document p99 roughly 1.2-1.7 ms. On macOS the CoreML provider was slower (p50 213 ms/request) than
  the plain CPU provider (29 ms) — [Qdrant, "Oxidizing cross-encoders"](https://qdrant.tech/blog/oxidizing-cross-encoders/index.md)
- Same model family (Metarank): 12.3 +/- 0.6 ms per op at batch 1, 58.7 ms for batch 10, 740 ms for batch 100 — latency
  grows about linearly with the rerank window — [Metarank cross-encoders guide](https://github.com/metarank/metarank/blob/stabledoc/doc/guide/search/cross-encoders.md)
- The model card's "1,800 docs/sec" is a V100 GPU number, not CPU — [HF discussion](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2/discussions/5)
- `bge-reranker-v2-m3` on CPU: one warm-cache test took 20 s for 30 candidates at max_length 256 (about 0.7 s per
  pair, my arithmetic); the author's XLM-R-base model was about 3.8x faster and still missed a 500 ms target —
  [dev.to, reranker selection](https://dev.to/gabrielanhaia/reranker-selection-cross-encoder-vs-llm-as-reranker-vs-colbert-which-earns-its-latency-2h7o);
  GPU figures (H100: 100 pairs in 90 ms) are not transferable —
  [presenc.ai reranker roundup](https://presenc.ai/research/best-open-weight-reranker-models-2026). No controlled CPU
  benchmark was found; the sources disagree widely.
- A 2026 paper (MemReranker) trains a reasoning-aware reranker specifically for agent-memory retrieval; it exists as a
  design reference but reports no CPU latency in the search snippet — [arXiv 2605.06132](https://arxiv.org/pdf/2605.06132)
- Small NLI cross-encoders usable as an entailment/collision check: `DeBERTa-v3-xsmall-mnli-fever-anli-ling-binary`
  (70.8M params, 92.5% MNLI-m, binary entail/not-entail) lists about 6 texts/s on an unnamed CPU at batch 128 vs 473/s on a
  P100 — [HF model card](https://huggingface.co/MoritzLaurer/DeBERTa-v3-xsmall-mnli-fever-anli-ling-binary);
  `cross-encoder/nli-deberta-v3-xsmall` three-way, ~87.8% MNLI — [promptlayer listing](https://www.promptlayer.com/models/nli-deberta-v3-xsmall);
  EttinX-nli-s (68M, 88.0% MNLI-mm) marketed for lightweight CPU inference, no latency given —
  [EttinX-nli-s](https://cloudfare-proxy.pages.dev/dleemiller/EttinX-nli-s)
- Qwen2.5-3B-Instruct on Apple silicon (MLX backend, not Ollama): M1 8-core GPU, 16 GB, 1k context: about 303 prompt
  tok/s, 30 generation tok/s, 3.4 s time-to-first-token; M1 Max: 822 prompt tok/s, 96.5 gen tok/s; M2 10-core at 4k
  context: 346 prompt tok/s, 12.2 gen tok/s — [omlx community benchmarks](https://omlx.ai/benchmarks/vv6vvyw3),
  [omlx](https://omlx.ai/benchmarks/gmde5eti). Ollama-specific prompt-processing numbers for qwen2.5:3b were not
  found; a 3B Q4 model generates about 30 tok/s on M1 16 GB via Ollama —
  [kunalganglani LLM benchmarks](https://kunalganglani.com/llm-benchmarks)
- Adaptive retrieval literature: Adaptive-RAG routes queries with a trained complexity classifier (T5-large in the
  EMNLP 2025 follow-up); FLARE is training-free and triggers retrieval when token probabilities fall below a threshold;
  Self-RAG needs fine-tuning to emit [Retrieve]/[IsSupported] tokens; "LLM-Independent Adaptive RAG" (EMNLP 2025) decides
  when to retrieve from external features (entity popularity, question type) without LLM uncertainty —
  [RAG survey](https://arxiv.org/pdf/2312.10997), [EMNLP 2025 main.439](https://aclanthology.org/2025.emnlp-main.439.pdf).
  One search hit claims Adaptive-RAG uses internal uncertainty; that contradicts the primary descriptions and is not
  used here.
- ProactiveBench-style "should I speak" models: fine-tuned Qwen2-7B-Proactive reached 66.5% F1 with a 50.2% false-alarm
  rate, GPT-4o 64.6% F1 / 51.9% false alarm; PRISM (risk-sensitive deliberation on Qwen3-8B) 86.6% F1 / 22.9% false alarm —
  [PRISM, arXiv 2602.01532](https://arxiv.org/pdf/2602.01532), [ICLR 2026 slides](https://iclr.cc/media/iclr-2026/Slides/10007161.pdf),
  [Proactive Agent, arXiv 2410.12361](https://arxiv.org/pdf/2410.12361)

### Inferences
- Budget arithmetic for a UserPromptSubmit hook: BM25 + all-minilm embedding of the prompt (already paid today) +
  MiniLM cross-encoder on top-20 (about 60-100 ms on CPU per Metarank/Qdrant) stays well under 0.5 s. A qwen2.5-3B
  judge reading a 500-token prompt (query + 3 candidate records) costs about 1.7 s prompt processing on an M1 at MLX
  speeds plus generation; on Ollama (unmeasured here) assume slower. The LLM level is therefore affordable only when
  the cheaper levels already say "probably fire" (expected pass-through rate well under 1 in 3 prompts).
- Haiku via `claude -p` (seconds, quota) is out of the per-prompt path; it fits offline work (labelling the calibration
  set, extracting identifiers for records at capture time, as plan.md already proposes).
- Even the best published "should I speak" classifiers (PRISM) sit at 23% false alarm on their benchmark; a
  heuristic OR-gate at 100% false fire has a long way to fall before model choice matters. The first-order win is the
  decision rule, not the model.
- Untested idea: use the NLI binary model as the *collision* scorer (premise = rejection record, hypothesis = the
  pending action rendered as a sentence); 6 texts/s means 5-10 pairs per PreToolUse call is about 1-2 s on CPU — borderline,
  so run it only after an identifier/embedding pre-filter.

### Gaps
- No controlled CPU/Apple-silicon latency for bge-reranker-v2-m3, Jina rerankers, or mxbai-rerank-xsmall was found; must
  be measured locally (`CORTEX` can time it on the dev laptop in minutes).
- No published precision/recall of a reranker used as a *binary* relevance gate (rerankers are reported as nDCG/MRR, not
  as classifiers with a threshold); calibration on CORTEX's own data is unavoidable.
- Ollama prompt-processing throughput for qwen2.5:3b / qwen3.5:9b on this laptop: unmeasured; `ollama run ... --verbose`
  prints it.

## Key question 2: Guarantees with small calibration sets (selective prediction, conformal risk control, Learn then Test)

### Takeaway
With a single monotone knob (score threshold; loss = fired on an irrelevant prompt) conformal risk control gives an
expectation bound with a closed form that needs only n >= 1/alpha - 1 irrelevant calibration prompts (9 for alpha = .10),
but it is an average-over-calibration guarantee. A high-probability (95%) bound is governed by the one-sided
Clopper-Pearson limit: zero fires on n controls certifies false-fire <= 1 - 0.05^(1/n), i.e. 22% at n = 12 (today's set),
10% at n = 30, 5% at n = 59. Multi-knob or OR-shaped gates have non-monotone loss and need Learn then Test (per-knob
p-values + family-wise error control), which costs more samples.

### Cited Findings
- Conformal risk control (CRC) picks the threshold as the smallest lambda whose corrected empirical risk
  (n/(n+1)) * R_hat_n(lambda) + B/(n+1) <= alpha, for any loss bounded in [0, B] and monotone in lambda; the guarantee is on
  the expected loss of unseen data, averaged over calibration draws, not per example — formula as reported in the
  search summary of these CRC follow-ups (which one states it was not identified):
  [Conformal Risk Training, arXiv 2510.08748](https://arxiv.org/pdf/2510.08748),
  [arXiv 2401.11974](https://arxiv.org/abs/2401.11974). The original CRC paper (Angelopoulos, Bates, Fisch, Lei,
  Schuster, arXiv 2208.02814 — id from memory, not fetched this session) is the primary source to verify against.
- When the loss is non-monotone in the threshold, the standard CRC guarantee can fail (counterexample in the original
  work); a 2026 result shows validity then depends on calibration size relative to the threshold grid, with excess risk
  of order sqrt(log(m)/n) for grid size m and n calibration points (claimed minimax optimal) —
  [arXiv 2604.01502](https://arxiv.org/pdf/2604.01502)
- Cross-validation CRC reuses data instead of a held-out split and reports smaller sets when data are limited —
  [CV-CRC review](https://www.themoonlight.io/review/cross-validation-conformal-risk-control); an anytime-valid CRC
  variant holds for every calibration size n (sequential calibration) —
  [Anytime-valid CRC review](https://www.themoonlight.io/review/anytime-valid-conformal-risk-control)
- Learn then Test (LTT): each candidate parameter value is a null hypothesis "risk(lambda) > alpha"; a finite-sample valid
  p-value from a concentration inequality (e.g., Hoeffding/Bentkus on a bounded loss) is computed per value and a
  family-wise-error-rate procedure (Bonferroni or fixed-sequence testing) selects the set of parameters with controlled
  risk; works for arbitrary, non-monotone risks and multi-dimensional parameters, distribution-free —
  [LTT, arXiv 2110.01052](https://arxiv.org/pdf/2110.01052v4), [LTT notes](https://catherineycchen.github.io/data/Learn_then_Test.pdf).
  Adaptive LTT (aLTT) replaces fixed p-values with a sequential e-value procedure and needs far fewer testing rounds —
  [aLTT, arXiv 2409.15844](https://pdf.arxiv.org/pdf/2409.15844)
- Zero events in n trials: exact one-sided 95% Clopper-Pearson upper bound = 1 - 0.05^(1/n); 3/n is its large-n
  approximation (ln 0.05 ~ -3), recommended only for n >= 30-100; for small n compute the exact bound —
  [UW slides](https://faculty.washington.edu/fscholz/DATAFILES/ConfBoundsSlides.pdf),
  [BMJ Qual Saf 2013](https://qualitysafety.bmj.com/content/22/12/1042),
  [Tuyl, Gerlach, Mengersen 2009](https://econpapers.repec.org/RePEc:bla:istatr:v:77:y:2009:i:2:p:266-275)
- The bound is on the binomial parameter (the long-run false-fire rate), not a predictive bound on the next experiment's
  count — [Tuyl et al.](https://www.econbiz.de/Record/the-rule-of-three-its-variants-and-extensions/10005005468)

### Inferences (computed, scipy, this session)
- One-sided 95% Clopper-Pearson upper bound on the false-fire rate, x fires observed on n irrelevant prompts:

  | n controls | x=0 | x=1 | x=2 | x=3 |
  |---|---|---|---|---|
  | 12 (today) | .221 | .339 | .438 | .527 |
  | 20 | .139 | .216 | .283 | .344 |
  | 30 | .095 | .149 | .195 | .239 |
  | 40 | .072 | .113 | .149 | .183 |
  | 60 | .049 | .077 | .101 | .124 |
  | 100 | .030 | .047 | .062 | .076 |
  | 200 | .015 | .023 | .031 | .038 |
  | 300 | .010 | .016 | .021 | .026 |

  So the 12 existing controls can certify at best "false-fire <= 22%" even with zero fires; plan.md's proposed
  "false alarms <= 0.20 on the control set" is an observed-rate rule, not a guaranteed bound. About 30 controls certify 10%,
  about 60 certify 5% (zero fires allowed), 100 certify 5% with one fire allowed.
- CRC with zero observed loss: 1/(n+1) <= alpha gives n >= 1/alpha - 1: 4 (alpha .20), 9 (.10), 19 (.05), 49 (.02).
  This is an expectation guarantee (marginal over calibration draws) and is *not* interchangeable with the 95%
  high-probability bound above; report which one you claim.
- Hoeffding one-sided (the p-value LTT would use per threshold): n >= ln(1/delta) / (2 eps^2) to be within eps of the
  empirical rate with confidence 1 - delta: eps .10, delta .05 -> 150; eps .15, delta .05 -> 67; eps .05 -> 461-600.
  LTT over a grid of k thresholds with Bonferroni divides delta by k; fixed-sequence testing (walk the grid from the
  most conservative threshold outward, stop at the first rejection failure) avoids that division and is the right
  procedure for a monotone-ish single knob.
- Exchangeability is the binding constraint, not n. The 12 controls are hand-written tasks, not draws from the real
  prompt stream; any bound covers only prompts exchangeable with the calibration set. The few hundred real (unlabelled)
  prompts are the true distribution. Two label-free facts follow: (a) the gate's raw fire rate on those prompts is an
  upper bound on its false-fire rate on the real stream (every false fire is a fire), with n in the hundreds and
  therefore tight (300 prompts: +/- .03 at 95% if ~10% fire); (b) the always-on baseline's fire rate on the same prompts
  (close to 1.0 by the 12/12 result) is the comparison. Recommended primary silence metric: fire rate on the real
  prompt log, with the labelled controls as the secondary, interpretable check.
- Cheapest route to a real calibration set (untested): label the real prompts with Haiku (`claude -p`, offline,
  "does project history matter for this message? yes/no + why"), spot-check ~30 by hand, then run CRC/LTT on the
  Haiku-labelled negatives. Label noise biases the bound; the hand spot-check is what makes it honest.
- Monotonicity: for the single threshold on fused score, the loss "fired AND irrelevant" is non-increasing in the
  threshold, so plain CRC/fixed-sequence LTT applies. Today's gate (score OR subject link OR any rejected record) and any
  cascade with two or more knobs are non-monotone in the joint parameter; use LTT with a small 2-D grid (e.g. 5 x 5 = 25
  hypotheses) and accept the sample cost, or collapse the gate to one scalar (a reranker/judge probability) before
  calibrating.
- Selective prediction (Geifman & El-Yaniv's selective classification / "reject option" framing, from memory, not
  fetched) is the same object: coverage = fire rate, selective risk = false-fire rate among fires; the risk-coverage
  curve is the gate's operating characteristic and should be plotted from the dev data.

### Gaps
- No source gives a sample-size formula for FPR control under CRC specifically; the numbers above are derived from the
  stated CRC formula and the exact binomial bound, not quoted.
- The CRC original (arXiv 2208.02814) and selective-classification references were not fetched this session; flagged
  as from memory.

## Key question 3: Decision rules — value of information, redundancy/novelty filters, collision detection

### Takeaway
Fire only when expected benefit exceeds the token cost: a decision-theoretic rule that reduces to a probability
threshold p* = c / (c + g) where c is the cost of a wasted injection and g the gain of a useful one, so the gate's
threshold should be *derived* from the cost ratio, not hand-picked. Redundancy is handled by MMR against what is
already in context (the transcript and earlier injections); collision detection against a pending action is best done
in two stages: exact identifier match (zero false fires by construction when identifiers are specific), then embedding
or NLI only for the residue.

### Cited Findings
- MMR (Carbonell & Goldstein, SIGIR 1998): select the next item as argmax over unselected D_i of
  lambda * Sim1(D_i, Q) - (1 - lambda) * max over selected D_j of Sim2(D_i, D_j); lambda near 1 is pure relevance,
  near 0 pure diversity — [SIGIR'98 abstract](https://people.eng.unimelb.edu.au/ammoffat/sigir98/abstracts/carbonell.html),
  [paper PDF](https://blog.langchain.com/content/files/~jgc/publication/the_use_mmr_diversity_based_ltmir_1998.pdf),
  [reference implementation gist](https://gist.github.com/alexandru-dinu/d973b212cc33e69a6b9b950ebd8b8fc3)
  (formula transcribed from the implementations; the PDF text extraction was garbled, verify against the PDF).
- Cost-aware retrieval: "Fast or Better?" exposes a user-controlled accuracy-cost knob in RAG —
  [arXiv 2502.12145](https://arxiv.org/html/2502.12145v2); AB-RAG frames retrieval under an explicit budget —
  [arXiv 2606.29090](https://arxiv.org/pdf/2606.29090); L-RAG lazily loads context by entropy —
  [arXiv 2601.06551](https://arxiv.org/pdf/2601.06551); predictive prefetching decides retrieval ahead of need —
  [arXiv 2605.17989](https://arxiv.org/pdf/2605.17989). These are RAG-side (retrieve or not), the same decision shape as
  inject-or-not.
- PRISM ("Festina Lente proactivity") adds risk-sensitive, uncertainty-aware deliberation before a proactive agent acts
  and cuts ProactiveBench false alarms from about 50% to 23% at higher F1 — [arXiv 2602.01532](https://arxiv.org/pdf/2602.01532)
- Repo context (plan.md, lines 47, 324, 563): the proposed collision build already specifies (1) prompt-time hybrid
  search restricted to rejections/corrections/lessons with a dated reason and pointer, precision-tuned floor, no general
  pack; (2) a PreToolUse matcher comparing Bash install commands, new imports and touched paths against identifiers
  extracted offline onto records, warn by default, `CORTEX_ALLOW_ONCE=1`; (3) a fired/heeded/overridden log; (4) wording
  that offers the recorded alternative (priming risk, "Semantic Gravity Wells" per research_notes). Also recorded there:
  injection of ~700 tokens/question bought no accuracy in #62, and 13-16% of CORTEX output is re-sent within a session.

### Inferences
- Expected-value rule. Let p = P(memory matters | signals), g = gain when it matters and is injected (e.g. probability
  the agent would otherwise repeat a rejected option times its cost in minutes), c = cost of a wasted injection
  (~400 tokens of context plus distraction/priming). Inject iff p * g > (1 - p) * c, i.e. p > p* = c / (c + g). With
  CORTEX's own numbers: a wasted injection costs about 400 tokens; a true collision saves roughly a re-learned dead end
  (plan.md's "wasted afternoon" case), so g/c is large and p* is low *for collision-class records* (fire readily) but for
  generic "related context" g is near zero by #62, so p* is near 1 (almost never fire). Conclusion: the budget should be
  split by record class — collision-class (rejected, corrected, constraint, lesson with a must_not) gets a low
  threshold; everything else is on-demand only. This is the same conclusion plan.md reached from the experiments.
- A compact way to make p calibrated: fit a one-feature logistic (or isotonic) map from the stage-2 reranker score to
  P(relevant) on the labelled dev items, then apply CRC on the resulting scalar. 36 items is thin for a logistic; isotonic
  or a simple sigmoid with two parameters is the limit.
- Redundancy filter, concrete: keep a per-session set of injected record ids plus a hash of each record's text; before
  injecting, drop any record whose id was injected in the last k prompts or whose embedding cosine to any text already
  in the transcript window exceeds a threshold (0.9 for near-duplicates is a common default, untested here); then MMR
  over the survivors with lambda ~ .7. Expected effect: removes the 13-16% re-send measured in #62, which is a tie not a
  win (plan.md), so this is hygiene, not the demarcation.
- Collision detection ladder (cheapest first): (i) exact identifier match of record identifiers (package, flag, path,
  command) against tool arguments — near-zero false fires if identifiers are specific, recall limited by extraction;
  (ii) embedding similarity between the action rendered as text ("install inotify-tools", "edit settings.json hooks") and
  the rejection record, hybrid with BM25 to bridge vocabulary (Finding 4 in the repo: dense retrieval bridges low-overlap
  wording); (iii) NLI binary entailment (record => "this action is being repeated") only on the top 3-5 candidates. (i) runs in
  microseconds, (ii) in ~50 ms with cached record embeddings, (iii) ~0.5-1.5 s on CPU for 3-5 pairs (from the 6 texts/s
  card figure; must be measured). All three are untested in CORTEX.
- Position/priming risk: a fired warning that names the forbidden item can increase its use (Semantic Gravity Wells,
  per research_notes); phrase as the recorded alternative. This is an argument for a *higher* threshold on the warn
  path than the pure cost model implies.

### Gaps
- No paper found that applies value-of-information to proactive memory injection in coding agents; the EV rule is
  standard decision theory, not a cited result.
- No measured false-fire rate for identifier matching or for embedding-based collision on real coding sessions.
- MMR lambda and dedupe cosine thresholds are conventions; no source gives values for this setting.

## Key question 4: Learning online from implicit feedback

### Takeaway
Implicit signals (pointer opened, record cited, action consistent with the record, override flag) are sparse,
delayed, and position-biased; the literature's answer is logged-bandit off-policy evaluation (IPS, self-normalised
IPS, doubly robust) which requires a *stochastic* logging policy — a deterministic threshold gate produces logs from
which nothing counterfactual can be estimated. For CORTEX's data volume (a few hundred prompts, a handful of
collisions per week), treat online learning as a logging design now and a model later.

### Cited Findings
- OPE estimators: direct method, IPS, self-normalised IPS, clipped IPS, doubly robust; diagnostics of support/overlap via
  importance weights — [lecture notebook](https://p-shekhar.github.io/notebooks/lectures/02_causal_machine_learning/07_off_policy_evaluation.html);
  bias-variance tradeoff among DM/IPS/SNIPS/DR/shrinkage — [KDD 2022 counterfactual tutorial](https://counterfactual-ml.github.io/kdd2022-tutorial);
  DR attributed to Dudik, Erhan, Langford, Li (2014); the Open Bandit Dataset (Saito et al. 2020) as a reproducible
  logged dataset — same notebook.
- Position bias: top-ranked items are more likely to be examined and clicked; handled via inverse examination weighting
  in counterfactual learning-to-rank — [recsys notebook](https://p-shekhar.github.io/notebooks/lectures/03_industry_applications/03_recommendation_systems_and_ranking.html)
- Deterministic logging breaks ranking OPE: ranking- and position-wise IPS estimators "require the data collection policy
  to be sufficiently stochastic and suffer from severe bias when the logging policy is deterministic" —
  [ICLR 2026 poster](https://iclr.cc/virtual/2026/poster/10011924)
- Delayed/censored feedback: the learner cannot distinguish a negative outcome from a positive one that has not arrived
  yet — [Vernade et al. 2018, arXiv 1807.02089](https://arxiv.org/abs/1807.02089v1); sparse + delayed rewards make
  exploration hard — [arXiv 2109.12509](https://arxiv.org/pdf/2109.12509); a 2026 push-notification OPE paper warns that
  teams optimise a fast proxy reward because the true outcome arrives late, and that a marginal "reward flat across arms"
  test can miss effects that are conditional on context — [arXiv 2608.11560](https://arxiv.org/pdf/2608.11560)
- OPE from logged *human* feedback (preference-style signals) — [arXiv 2406.10030](https://arxiv.org/pdf/2406.10030)

### Inferences
- Feedback signals available to CORTEX and their quality: (a) agent opens the pointer (tool call to the cited chat/line
  within k turns) — observable, immediate, but biased toward whatever was injected first (position bias); (b) agent cites
  the record in its reply — observable via regex on the transcript; (c) action consistent with the record (did not run
  the must_not command) — the real outcome, observable only when the record has an identifier; (d) user override
  (`CORTEX_ALLOW_ONCE=1`) — explicit negative. Log all four with the gate's score, stage, and position; this is the
  fired/heeded/overridden log plan.md already specifies, with scores added.
- To make the log usable for OPE later, add epsilon-exploration: with probability eps (e.g. .10) near the threshold,
  flip the decision (fire a borderline no-fire, or suppress a borderline fire) and log the propensity. Without this the log
  cannot answer "what would a lower threshold have cost" except by replay with a *judge-free* outcome, and a
  deterministic gate's log is exactly the case the ICLR 2026 paper warns about. Cost: a few extra wasted injections per
  week. Untested.
- Volume check: if collisions happen a few times a week (plan.md's own kill condition is "fires fewer than about once a
  week"), a bandit over gate thresholds will not converge in months; the honest use of the log is (1) the
  false-fire *rate* as a product number, (2) threshold re-calibration by CRC on accumulated real negatives, (3) a
  replay set of real sessions for offline evaluation (key question 5). A contextual bandit is the right frame but
  the wrong tool at this n.
- Pitfall specific to coding agents: "opened the pointer" is confounded by the injection itself prompting the open
  (self-fulfilling); only (c) and the user override are outcome-grade signals.

### Gaps
- No source on implicit-feedback learning for memory injection in agents specifically; all evidence transfers from
  recommender/notification OPE.
- No small-data (n < 1,000) bandit success case found for a notification-timing decision.

## Key question 5: Evaluation design — silence when it should be, presence when it should be

### Takeaway
Measure two halves separately with different n: silence on the real unlabelled prompt stream (hundreds of prompts,
label-free fire rate, plus Clopper-Pearson on a labelled control set of 30-60) and presence on the labelled relevant
set (24 tasks today), where paired power only detects a 0.30 change in a binary outcome; 24 tasks can show
"silent and no regression", not a presence win (that needs about 60 tasks and the #58 two-runs-interleaved rule).
ProactiveBench's false-alarm rate is the direct analogue of the gate problem; LongMemEval abstention and
MemoryAgentBench conflict resolution test "should it answer", not "should it speak unprompted".

### Cited Findings
- ProactiveBench (Proactive Agent, arXiv 2410.12361): "false alarm" = share of incorrect task predictions (a task proposed
  when the user did not need it); test set 233 real-world events; closed models like GPT-4o over-predict and "fail to stay
  silent when the user does not require any assistance"; acceptance scored by a reward model trained on human labels —
  [arXiv 2410.12361](https://arxiv.org/pdf/2410.12361). Reported: GPT-4o 51.85% false alarm / 64.60% F1; Qwen2-7B-Proactive
  50.22% / 66.47%; PRISM Qwen3-8B 22.94% / 86.61%; DeepSeek-R1 27.64% false alarm —
  [PRISM](https://arxiv.org/pdf/2602.01532), [ICLR 2026 slides](https://iclr.cc/media/iclr-2026/Slides/10007161.pdf).
  ProAgentBench (arXiv 2602.04482) extends to work scenarios with screen monitoring —
  [arXiv 2602.04482](https://arxiv.org/html/2602.04482v1); ProActBench (arXiv 2602.14048, embodied) uses 40 scripted cases
  with negative-trap cases for false-alarm resistance; do not conflate the three.
- LongMemEval: 500 questions across information extraction, multi-session reasoning, temporal reasoning, knowledge
  updates, and abstention, as described by a critique paper that also argues its filler conversations and synthetic data
  leave exploitable patterns — [arXiv 2511.10523](https://arxiv.org/pdf/2511.10523v1) (secondary; the LongMemEval paper
  itself was not fetched this session).
- MemoryAgentBench: four competencies — accurate retrieval, test-time learning, long-range understanding, conflict
  resolution (revise/overwrite/remove stored information under contradictory evidence); FactConsolidation dataset;
  GPT-4o-based agents about 60% on single-hop conflicts, all methods <= 7% on multi-hop —
  [arXiv 2507.05257](https://arxiv.org/html/2507.05257v1), [dataset README](https://huggingface.co/datasets/Robin076/MemoryAgentBench/blob/main/README.md)
- A 2026 testbed on selective QA over conflicting personal memory adds calibrated abstention as a target —
  [arXiv 2605.30087](https://arxiv.org/pdf/2605.30087)
- Repo evidence (plan.md): #62 UserPromptSubmit injection ~700 tokens/question, no accuracy gain (as shipped .633 vs
  tools-only .675 vs grep .692, 60 answers); E8 proactive set with injection ON: none .57, grep .75, CORTEX .68 (14 tasks,
  one run); #58 rule: decisive comparisons need >= 2 runs per arm, interleaved (single-run pooled SD .021 at n = 262);
  power note: deterministic binary outcome, p ~ .3, delta .20 -> n ~ 59 tasks; injected text is not echoed in
  `session.stream.jsonl`, so fire rate must be logged by the hook itself.

### Inferences (sample sizes computed this session)
- Silence half. Primary: fire rate on the real prompt log (N in the hundreds; label-free upper bound on false fires).
  Secondary: labelled controls with Clopper-Pearson — 12 controls certify <= .22, 30 certify <= .10, 60 certify <= .05
  (zero fires). The existing 12 controls can *discriminate* the gate from the baseline (baseline 12/12; if the true gate
  rate is .20, P(<= 3 fires of 12) = .80) but cannot certify a bound below 20%. Write ~20-50 more controls from real
  prompts (Haiku-labelled, hand-checked) before claiming a bound.
- Presence half. McNemar/paired-binary power at alpha .05, 80%: with discordant mass .30, n = 24 detects only a .30
  difference; n = 36 -> .25; n = 48 -> .22; n = 60 -> .19; n = 90 -> .16. To show the gate reaches the needed evidence at
  least as often as always-on (non-inferiority at margin .10) needs roughly 60-85 paired items. So on today's 24 relevant
  tasks the honest claim is "no detectable regression at +/-.30", which is weak; the two-runs-interleaved rule (#58) halves
  run noise but not item sampling noise.
- Offline replay with time-correct memory: for each real session, rebuild the archive as of the prompt's timestamp
  (records dated at or before it), run the gate on the prompt (and, for PreToolUse, on each logged tool call), and score:
  fire rate; precision of injected items (judge or pointer-match); recall of needed items on the labelled subset; tokens
  per prompt; a utility-weighted score U = sum over prompts of [fired * (relevant * g - irrelevant * c)] with g, c from
  the cost model; and the full ROC/PR curve of the gate score against labels (threshold-free, so 36 labels give a curve
  rather than one point). The replay is judge-free except for precision, so it can run on hundreds of prompts.
- Three-arm comparison that answers "is always-on worth it": (a) no memory, (b) on-demand tools only (agent must
  choose to call), (c) gated injection + tools; outcome per task = judge-free violation/re-proposal rate on collision items
  plus the standard judge score, co-metric tokens per task; this is plan.md's section-6/step-1 design with the gate as
  arm (c). The interesting contrast is (c) - (b) on items where (b)'s agent did not search (behavioural failure, which
  plan.md documents at 41% act-before-looking on D-shop).
- Thresholds to pre-register (proposal, not a result): fire rate on irrelevant real prompts <= .10 (upper bound <= .15
  with >= 30 controls at zero fires); reach on relevant tasks non-inferior to always-on (lower bound of difference >= -.10);
  tokens per prompt down >= 60% from ~700; on collision items, violation rate for (c) below (b) with the paired upper
  bound < 0. Kill: reach drops with lower bound below -.10, or fire rate on real prompts > .25.

### Gaps
- No benchmark found that scores an *unprompted memory injection* decision in coding agents; ProactiveBench's events
  are desktop/activity traces, not tool calls.
- No published power analysis for proactive-agent evaluation at n < 50; the numbers above are standard paired-binary
  calculations.
- VibeMemBench's "false triggers cost more than misses" finding is cited in the repo's research_notes but was not
  re-fetched here.
- The primary LongMemEval paper was not fetched; its abstention subset size and scoring rule are quoted in the repo's
  earlier notes, not here.

## Recommended gate design for CORTEX and evaluation plan

### Design: a three-level cascade, record-class aware, two trigger points

Level 0, class split (free). Only collision-class records (rejected, corrected, constraint, lesson with a `must_not`
or identifier) are eligible for unprompted injection; everything else is on-demand through the tools. This follows
directly from the EV rule (g ~ 0 for generic context by #62) and matches plan.md build item (1).

Level 1, calibrated scalar (free). Replace the OR gate with one scalar s = fused hybrid score of the best collision-class
record (BM25 + all-minilm, already computed). Drop "any subject linked" and "any rejected record retrieved" as
sufficient conditions; they are why the gate fires 12/12. Threshold tau_1 set on the labelled negatives so that the
false-fire bound is <= .10: the 95% high-probability bound (Clopper-Pearson / fixed-sequence LTT) needs >= 30 real-prompt
negatives at zero fires (today's 12 give <= .22); CRC's expectation bound needs only 9 — claim the former.

Level 2, reranker (about 20-100 ms CPU). When s >= tau_1, score the top 10-20 collision-class records with a
MiniLM-class cross-encoder (ms-marco-MiniLM-L-6-v2 ONNX, ~1 ms/pair measured by Qdrant; bge-reranker-v2-m3 is
excluded until measured locally, one test implies ~0.7 s/pair). Fire iff the top reranker probability >= tau_2 (second
CRC knob, or collapse to one knob by calibrating only on the reranker score when s passes a loose pre-filter). Redundancy
filter before emitting: drop ids injected in the last k prompts or already present in the transcript window (cosine
>= .9), then MMR with lambda .7 over the remainder; cap at 2 records, each with date, pointer, and the recorded
alternative phrased positively.

Level 3, PreToolUse collision check (microseconds; NLI optional). Exact identifier match of record identifiers (package,
flag, path, command; extracted offline at capture time with `claude -p`) against Bash commands, imports, and touched
paths; one-line warn, `CORTEX_ALLOW_ONCE=1`. Embedding similarity of the action text to collision-class records as a
second rung; NLI binary entailment (DeBERTa-v3-xsmall binary, ~6 texts/s CPU, measure first) only on the top 3 when the
embedding rung is borderline. Zero context cost until it fires.

Logging and exploration. Every decision logs stage reached, scores, fired/suppressed, position, and outcomes (pointer
opened within k turns, cited, must_not executed, override). Epsilon-exploration (eps = .10) at the threshold margin with
logged propensity so the log supports IPS/DR later; without it a deterministic gate's log is uninformative.

Local LLM judge (qwen2.5-3B, ~2 s per call on M1 at MLX speeds, Ollama unmeasured): not in the per-prompt path. Use it,
if at all, as an offline labeller for the calibration set alongside Haiku, or as an optional Level 2b for the
rare borderline case behind a strict latency guard (abort at 1.5 s, default to silent).

### Evaluation plan

1. Build the calibration/replay set: dump the few hundred real prompts with timestamps; label with Haiku (`claude -p`,
   offline, yes/no + reason); hand-check 30; target >= 30 negatives from the real stream (plus the 12 hand-written
   controls as a separate strata) and all 24 relevant tasks. Pre-register in `research/EXPERIMENTS.md` before any score
   is computed.
2. Offline replay with time-correct archives on dev sets (D-shop, D-hack): run baseline (today's OR gate), Level 1 only,
   Level 1+2, and plan.md's prompt-time grep hook (b'') on every prompt. Report: fire rate on real prompts (primary
   silence metric), Clopper-Pearson upper bound on labelled negatives, reach on the 24 relevant tasks (pointer within the
   injected text), tokens per prompt, ROC/PR of each scalar against labels, utility U with (g, c) stated.
3. Decision thresholds (pre-registered): accept the gate if fire rate on real prompts <= .10 AND zero-fire upper bound on
   >= 30 controls <= .10 AND reach lower bound >= -.10 vs always-on AND tokens per prompt down >= 60%. Kill if reach lower
   bound < -.10 or real-prompt fire rate > .25.
4. Answer-level test only after 2-3 pass: plan.md's step-1 seeded-action replay (60 collision tasks gated by temptation,
   20 neutral) with arms none / grep-fair / grep + hand-written DON'T list / CORTEX + gate; deterministic re-proposal
   rate; 2 runs per arm interleaved (#58); n ~ 59 tasks for delta .20 at p ~ .3; rule as drafted there (guard - grep-fair
   <= -.20 with paired upper bound < 0, within .05 of the rules file, false alarms <= .10 on neutrals).
5. Online: ship the gate opt-in with the log on; after two weeks report fire/heeded/override counts and re-calibrate
   tau_1 by CRC on accumulated real negatives; if fires are fewer than ~1/week the feature is irrelevant regardless of
   accuracy (plan.md kill condition).

### Alternatives worth testing against it

1. Calibrated single threshold only (Level 1, no reranker): cheapest; tests whether the reranker earns its latency.
2. Hand-written DON'T list in CLAUDE.md plus a hand-written PreToolUse deny hook from the same records (plan.md's
   strongest fair push): the baseline the auto-extracted gate must match on recall and beat on upkeep.
3. Prompt-time grep hook (plan.md b''): grep `chats/` for the prompt's rare words plus rejected|reverted|instead, inject
   <= 1,600 chars with pointers; the "is the typed record worth it" control.
4. Small local LLM judge as the gate (qwen2.5-3B yes/no on prompt + top-3 records, 1.5 s abort): tests whether a
   generative judge beats the reranker on precision at acceptable latency; expected to lose on latency.
5. Identifier-only PreToolUse guard with no prompt-time injection at all: tests whether the action-time trigger alone
   captures the collision wins (#63-style demarcation) while costing zero context on every prompt.
