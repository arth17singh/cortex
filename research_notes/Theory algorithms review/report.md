# Theory-driven algorithms for CORTEX (2026-11-09, workflow wf_3d0493f8-bb9)

Six Fable researchers (information theory; combinatorial optimization; stringology; probability and sequential decisions; graphs and linear algebra; online algorithms, caching and temporal databases), a Fable editor, one Fable skeptic per top proposal (ledger, transcripts and web prior-art checks), a Fable synthesis. Read-only; advice, not results. Spot-checked against the ledger: #53 memory_grep 71-84% of calls add no new unit; the match-strength line (strong/partial/weak) already ships in cortex_search.py. Citations named here are the panel's and must be opened before entering research/LITERATURE.md.

# Can theory make CORTEX much better than plain grep? Final analysis (2026-11-09)

Forward-looking numbers are estimates; ledger numbers carry their item number.

## 1. Bottom line

No, not by much, and not through retrieval theory at this archive scale. Eight proposals faced a skeptic with read-only access to the ledger and recorded transcripts: six are refuted on measured headroom, two survive with changes. Answers are a step function of whether the evidence text was seen; CORTEX already saw as much evidence as grep on 68% of grep's wins (#59, reading losses); the remaining retrieval failures are small classes (paraphrase 7, as-of 5, dates 1 of 262). Flipping every paraphrase loss is worth at most ~+0.027 accuracy, below the +/-0.04 run noise of protocol #47 at 2 runs per arm; R1 targets it at referee +0.005 to +0.015 pooled, answer-level undetectable. On context, the real unsolved gap, C and G are tied (19,071 vs 19,146 characters per question); the surviving lever (R3) is worth an estimated -2 to -5%, not "far fewer". Neither survivor licenses "beats grep", reserved for test400 strict. The bigger levers are not algorithms: presentation for reading losses, and measurement power (replicated runs, a 3x larger compaction gold).

## 2. Surviving algorithms, ranked

### R1. Archive-learned vocabulary bridge with concept-level credit (paraphrase gap)

**Mathematics.** Offline, build bridge(q_term, a_term, score) from two corpus-global, query-independent estimators. E4: shifted PMI between a USER-line term w and a term v in the following ASSISTANT lines, PMI = log[c(w,v) N / (c(w) c(v))], c(w,v) >= 2, df(v) in [3, 0.05N], top-3 per w (Church & Hanks 1990). E3: a ridge probe from stored all-minilm passage vectors X (n x 384) to centred TF-IDF T (n x V), W = (X^T X + lambda I)^{-1} X^T T; W^T e_q predicts the archive terms an answering passage contains for question embedding e_q; E3 is the only fallback for df = 0 question words. At query time only the strip changes: a gap term q becomes concept {q} + top-3 bridge terms; the regex alternation covers all members; a line scores sum over concepts of idf(c) x credit, credit = 1 for an exact question word, min(0.5, score) for a bridged member, bridged credit per line capped at 0.9 so no combination of bridged hits outranks one exact match. Nothing is fused into ranking (the #9/#19/#22 failure).

**Why here.** The 7 persistent paraphrase losses are role descriptions versus component names; grep agents win by cycling the project's own synonyms, which the archive encodes in question/answer turn pairs, what E4 reads.

**Objection and fix.** (a) 7 of 262 is below answer-level resolution; accepted: referee-level claim only. (b) The gate as written expanded every term x top-4 on a weak match, the PRF shape that lost -0.087 on D-hack (#9); fix: fire only when match is weak/partial AND expand only rare question terms (idf >= 2) absent from the top hits, at most 3 terms x 3 members. (c) "Never outranks an exact match" was false (3 x 0.5 > 1); fixed by the 0.9 cap. (d) The 7-question pre-test was in-sample; replaced by an out-of-sample coverage gate with a shuffled placebo. (e) E1 (global MiniLM neighbours) dropped per Diaz, Mitra & Craswell 2016; E2 (IBM Model 1 over Haiku keys) dev-only (22-36 s per CLI call); the Smith-Waterman/E-value stage deleted (E is monotone in the score); the alias automaton demoted to a memory_grep slot header; the hint footer a late variant (#36 null risk).

**Expected effect.** Coverage pre-test: E4 20-35% of gated questions, E3 10-25%, placebo 3-8%. Referee: +0.005 to +0.015 pooled on D-shop + D-hack, ~0 elsewhere; the #32+ clause is a coin flip. Context per call unchanged; 0.3-0.7 fewer follow-up calls on affected questions.

### R3. Question-aware, bounded, variable-budget windows for memory_grep

**Mathematics.** Today grep_archive returns fixed +/-8-line windows, up to 30, 9,000 characters, newest-first. Replace with: window = tail of the previous turn + hit turn + head of the next turn, each piece capped at 10 lines, 25 total (role changes in the line tags are the bounds); r(window) = distinct question words present weighted by idf (the strip's scorer), pattern hits as tie-breaker; admit by decreasing r/length while r >= tau (fixed) and the budget holds: the knapsack density greedy (Dantzig 1957; with whole windows a 1/2-approximation with the best-single-item fix, harmless at <= 30 items). Mixed view: full windows for the top hits, one 300-character line for hits in other chats (#57 counter-signal: 14 -> 45 units).

**Why here.** memory_grep is the least dense output (#53: 71-84% of calls add nothing; #56: 137 diffuse-pattern calls cost 755k characters).

**Objection and fix.** (a) memory_grep never sees the question (cortex_mcp.py passes only the pattern); fix: a UserPromptSubmit/PreToolUse hook parks the last prompt and memory_search query in the per-session marker the search-first gate already uses; without it the flag is inert. (b) Turn-bounded windows grow (a D-shop hit turn averages 28.6 lines; 43% of hit lines sit in turns longer than today's window); fix: the 10/10/25 caps. (c) A smaller fixed budget reproduces most of the saving trivially; fix: a budget-only control arm the new arm must beat by >= 20% on units per character. (d) Ceiling: memory_grep is 14-21% of CORTEX context, so -50% on its wasteful half is -5 to -6% per question.

**Expected effect.** -15 to -30% memory_grep characters on miss and verify classes at >= 95% new-unit retention; -400 to -900 of ~19,000 characters per question; accuracy +/-0. Worth its free replay, not an answer run unless it beats the control.

## 3. Refuted ideas

- **R2 dated mention slot.** The rarest question terms are the paraphrase, not the archive's word (indicative sketch: 1 of 237 cited lines contained a chosen term); one line per day collapses a day of versions (D-hack: 3 dates for 3,945 lines); count-mode coverage <= 14% vs a 50% rule.
- **R4 CELF density strip.** At 2k/4k the strip holds 5-10 lines and the median D-hack question has 1 cited candidate line (D-bb 0); density orderings placed fewer cited lines than the current sort in 15 of 18 replay cells (cited lines are longer); subtracted redundancy makes the objective non-monotone (Lin & Bilmes 2011, Thm 2).
- **R5 submodular compaction pins.** Redundancy is 7.9% of block characters (1-2 pins); reachable misses sit at rank gaps mostly > 10; 19 of 50 misses are never candidates (matcher, #14); the objective dropped recency, the one confirmed signal (#13: -0.100 without it); pins never enter C - G.
- **R6 near-duplicate folding.** Foldable mass is 1.3-1.5% (D-shop) and 6.8-7.4% (D-hack), the latter an extractor artifact (the enqueue event printed twice); the referee's substring metric cannot count a diff stub; #15g bounds the refill upside at +0.003.
- **R7 calibrated coverage line (QPP).** The line already ships (match weak/partial/strong, words not in memory, related words); the agent answered "not found" in 12/34 trajectories holding a weak label; the as-of class reads "strong" (wrong sign).
- **R8 episode segmentation + heat kernel.** CORTEX agents make 0.31 memory_open calls per question, 70/105 re-opening a shown pointer at +/-2 blocks; episode ranges are wider; e^{-tau L} on a path graph is a Gaussian blur over hits.
- **Editor's drops.** Cross-call de-duplication (renamed #52 null: 0.8-2.5% repetition); counterfactual packer learning; query-time Haiku card (22-36 s); not-found protocol (#61); as-of re-rank (#20); fused expansions (#9/#19/#22).

Cheap salvages (hygiene, not algorithms): fix the extractor twin at write time (helps grep equally); key strip dedupe on source-line identity; show the previous block for top passages and default memory_open to +/-2 blocks; group pins sharing a context sentence (~8% freed).

## 4. First three experiments (pre-registration drafts; dev sets only)

**E-A. R1 bridge coverage gate (free, judge-free; before any search-code change).** Hypothesis: archive-internal estimators recover the archive's own term for a paraphrased question word more often than chance. Flag: none; gates CORTEX_CONCEPTS=1 (E-C); columns E4, E3, E2 dev-only. Data: every D-shop, D-hack, D-bb-family dev question with cited evidence units (~232); gap terms by the revised gate. Metric: share of gated questions where a top-3 bridge term of a gap term occurs in the cited evidence lines but not in the question; controls = the table with q_term shuffled (seed 0) and an any-high-idf-term chance rate; bootstrap 4,000. Pre-declare the vocabulary-gap subset (no rare question term in the cited lines) now. Decision: an estimator survives if coverage minus placebo has LB > 0 and absolute coverage >= 15%. Kill: no estimator survives; R1 closed, the 7 #59 questions reported descriptively only.

**E-B. R3 four-arm memory_grep replay (free).** Hypothesis: question-aware bounded windows keep today's evidence at fewer characters, beyond what a smaller fixed budget gives. Flag: CORTEX_GREP_WINDOWS=turn. Data: the 541 non-count memory_grep calls of #56 with their questions. Arms: today's default (fidelity check vs recorded output), budget-only control (context 8, 6,000 chars, 20 windows), revised, revised + mixed view; tau fixed on D-hack calls only, read on D-shop and LME-dev. Metric: new units retained on "new" calls (494), shown units on "verify" calls (291), characters by class, units per character. Decision: keep if >= 95% new and >= 90% verify units retained, miss + verify characters cut >= 30%, and units per character beat the control by >= 20%. Kill otherwise. Only then protocol #47, 2 runs per arm, primary = tool-output characters with a stated MDE of ~1,000 chars, accuracy guard >= -0.02.

**E-C. R1 concept strip on the referee (only if E-A passes).** Hypothesis: concept-level credit for bridged terms raises evidence seen on vocabulary-gap questions without harming literal ones. Flag: CORTEX_CONCEPTS=1 (default off; k = 3, cap 0.9 fixed). Data: ablate.py, hybrid (CORTEX_EMBED=all-minilm:l6-v2), 8,000 chars, base = candidate profile, D-shop, D-hack, D-bb family; LongMemEval as regression veto only. Metric: evidence seen primary, strict co-metric, paired bootstrap; placebo arm = shuffled table. Decision: keep if pooled LB >= 0, strict pooled LB >= 0, D-bb-lit UB >= 0, flag minus placebo LB > 0, and the #32+ clause (>= +0.010 with >= 3 questions up) holds on the gap subset and pooled. Kill: placebo gap LB <= 0 or any literal-set UB < 0. No answer-level accuracy claim.

## 5. What not to do

- Run #47 answer comparisons for effects under ~0.03 (two runs per arm cannot read them), or spend a sealed look on a dev-sized question.
- Fit any learned gate, admission model or calibrator on the six dev sets (R4 stage 2, R7).
- Change the referee so a method passes (the R6 tell).
- Fuse expansions, keys or bridges into ranking; credit them only inside the strip, capped below an exact match.
- Replace count-mode calls (9% of grep characters, good behaviour under a budget).
- Carry theory that changes no decision (E-values, Sieve-Streaming, heat kernels, change-point detectors), or write "beats grep" before test400 strict.
