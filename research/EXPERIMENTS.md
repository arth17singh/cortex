# Experiments

Status: ✅ done · ⏳ running · 📋 planned. Scores are mean answer score (correct 1, partial .5) unless noted; "chars" =
characters of tool output read per question. D-* ids: see DATASETS.md.

## E1 · v7 typed records + graph vs curated notes (v5) and grep — ✅ 2026-11-02/03
- Hypothesis: a typed, append-only record store with a knowledge graph beats curated notes.
- Setup: D-bb, 40 + 24 + 90 held-out literal questions, 2 runs, per-fact judge.
- Result (held-out 90): v5 .828, grep over notes .806, v7 .792, v7 without graph .781. Graph vs no graph: relational
  +4.6 [−2.1, +11.7], control −6.2, abstention −5.0 → failed the pre-registered bar.
- Verdict: no gain from typed records or the graph on answers. Judge-free retrieval did improve (.38 → .48 relational).

## E2 · raw chat archive as the stored value (v8) — ✅ 2026-11-04
- Hypothesis (LongMemEval, MemoryAgentBench): raw text as the value, extracted facts as index keys, beats facts alone.
- Result (held-out 90): **grep over notes + raw archive .903** vs v5 .828 (+7.5 [+1.7, +13.3]); v8 search pack .797.
- Verdict: the archive is the win; v8's snippet pack did not deliver it (agents rarely opened the pointers).

## E3 · evidence windows — ✅ 2026-11-04 (dev only)
- Share of expected tokens visible in what the tool shows: snippets .690 @ 5.6k chars, windows .725 @ 5.2k,
  10 × ≤ 1.2k windows .782 @ 8.9k, whole passages .824 @ 15.2k. Windows shift the curve (+3.5 at equal size).

## E4 · grep vs CORTEX search, judge-free — ✅ 2026-11-05
- Dev 64 q, strict ±3 recall: grep every word .985 @ 309k chars; grep 3 rarest words .634 @ 28k; grep ranked to 6k
  chars .493; CORTEX keyword .746 @ 8.2k; CORTEX + embeddings .791 @ 7.4k.
- Verdict: at equal context CORTEX finds 1.4–1.6× more; grep only wins by reading 4–40× more.

## E5 · semantic (low-overlap) retrieval, keyword vs embeddings vs grep, judge-free — ✅ 2026-11-06
- Tuning (D-bb 19 + dev 64) → adaptive fusion frozen. Held-out strict ±3 recall / chars shown:

| Method | D-shop (90) | D-hack (81) |
|---|---:|---:|
| CORTEX keyword | .230 · 8.9k | .145 · 8.8k |
| CORTEX embeddings only | .336 · 8.0k | .268 · 8.1k |
| CORTEX keyword + embeddings | **.350** · 8.3k | **.274** · 8.4k |
| grep ranked, 9k budget | .164 · 9.0k | .073 · 9.0k |
| grep 3 rarest words | .243 · 115k | .346 · 144k |
| grep every word | .978 · 2.23M | .939 · 1.08M |

- Verdict: embeddings +52–89% over keyword at equal context; keyword collapses on low-overlap questions.

## E6 · free-search answers on semantic sets — ⏳ 2026-11-06/07
- Result so far (judge v1; D-shop grep 1 run, others 2): D-shop grep .722 · 26k chars · 67 s; CORTEX keyword .653 · 23k;
  embeddings .664 · 21k; hybrid .664 · 21k. D-hack grep .781 · 31k · 64 s; keyword .729 · 16k · 38 s; embeddings
  .750 · 17k; hybrid .716 · 18k; no memory .154.
- Paired CIs, CORTEX − grep: −3 to −7 points, intervals ≈ [−15, +1]; CORTEX variants among themselves within ±3.
- Mechanism (audit): run-to-run noise ≈ 90% of arm disagreement; CORTEX arms answer mostly via grep of the archive
  (memory search alone produced 2–4 of ~50 correct answers per arm); retrieval differences are washed out.
- Open: why grep wins → E10.

## E7 · compaction survival + context re-inflation — ⏳ 2026-11-07
- Arms: summary only (Claude Code today) / summary + grep over pre-compaction history / summary + CORTEX hybrid.
- Re-inflation preview (run 1, partial): context at start 21.4k / 21.8k / 25.4k tokens (CORTEX +4k fixed overhead);
  re-added median 0 / 3.8k (p90 10.1k) / 3.2k (p90 5.7k); pulled back 0 / 5.5% / 4.8% of the compacted-away text;
  peak ≈ 5% of the pre-compaction context (median 560k) → both memory arms keep ≈ 95% of the compression.

## E8 · proactive constraint — ⏳ 2026-11-07
- D-shop run 1 (14 tasks, low power): grep .75, CORTEX keyword .68, hybrid .68, none .57.

## E9 · isolation + 3-call budget (R3-A) — ⏳ 2026-11-07
- First arm: CORTEX keyword, memory tools only, 3 calls: D-shop .722 at 15.7 s mean (free-search grep .722 at 66.5 s).

## E10 · why grep beats CORTEX on free-search answers — ⏳ 2026-11-07
- Deep failure analysis of disputed pairs (independent agent): mechanisms, the "evidence without the keyword"
  hypothesis, agent behaviour statistics, tool output replays. Fixes are tuned on development sets only and tested on
  fresh sets (D-compact, new corpora, public benchmarks).

## Planned
- E11 · scale: same questions, archive padded ~10× with other projects' chats.
- E12 · public benchmarks: LongMemEval-S/M, MemoryAgentBench, LoCoMo through the same arms.
- E13 · write-time understanding vs read-time search (see OPEN-PROBLEMS.md).

## Idea ledger (v9 development; every idea is a flag, judged against the accepted bundle)
Decision rule (pre-registered 2026-11-07): **keep** if the pooled 95% lower bound ≥ 0 and the target-set estimate > 0
(or a neutral idea that cuts characters/latency, or a capability offline metrics cannot rank); **drop** if any pooled or
target-set upper bound < 0, or neutral and costlier. Stage 1 = offline, free (`tests/tools/ablate.py`: 325 dev
questions over 6 sets, each searched with the alternatives its agent wrote in round 2, packs cut to 8,000 characters;
evidence seen, any-evidence, pointer recall, characters, latency; paired bootstrap). Stage 2 = agentic dev answer run
on a fixed stratified subset, only for ideas stage 1 cannot see (rules, memory_grep, iteration, injection). Final:
leave-one-out on the frozen bundle. Multiple comparisons: decide on pooled; per-set only flags regressions.

| # | Idea (flag) | Target | Stage 1 Δ evidence seen (pooled) | Δ any-evidence | Decision |
|---|---|---|---|---|---|
| 1 | dead-grep fix: archive exclusion in .git/info/exclude + memory_grep + explicit-path rules + no abstention-steering text (v9 step 1) | agent behaviour | — (agentic) | — | stage 2 pending |
| 2 | evidence-first pack (`CORTEX_PACK=v9`: no `taken` suppression, record's source passage shown, top-2 whole + next turn, records capped 4/3, chains 2) | all | **+0.077 [+0.059, +0.098]** vs v8 | +0.061 [+0.018, +0.105] | **keep** (every set positive; pointer recall −5 by design) |
| 3 | line-level coordination view fused by RRF (`CORTEX_LINES=1`) | lexical (LongMemEval) | −0.014 [−0.036, +0.007] vs #2 | +0.037 [−0.003, +0.077] | **drop** (neutral, regressions on D-bb literal −0.112 and graph −0.048, +72 ms); next variant: matched-line strip appended instead of fused |
| 12 | dates on every evidence pointer (`CORTEX_DATES=1`) | current-state / temporal (agent reasoning) | −0.000 [−0.000, +0.000] vs #2 | −0.003 [−0.009, +0.000] | **keep** (capability, ~30 chars; re-check in stage 2) |
| 9 | gated consensus second pass (PRF from terms ≥ 2 of the top 5 share) + memory_grep hints (`CORTEX_PASS2=1`) | paraphrase misses | **−0.011 [−0.022, −0.002]** vs #2+#12 | −0.018 [−0.043, +0.006]; D-hack −0.087 [−0.159, −0.015] | **drop** (pooled loss, drift on D-hack, 2× latency) |
| 13 | loss-aware compaction pins: ranking of dropped specifics (`cortex_compact.dropped`; weights user 1.35, cue 1.25, recency 1.0, repeat 0.5) | compaction loss | dev metric (needed-and-lost recall, 48 non-test compactions, 400 lines after, 4,000 chars): default **.532** (32 events, 94 needed); repeat-strong .517, recency-only .506, user+cue-strong .483, no-recency .437, random .253 (31 events, 87 needed) | — | **keep default** (2.1× random; vs recency-only +2.6, event sets differ by one transcript that grew mid-run → rerun on a frozen snapshot); answer-level effect untested (stage 2 on dev compactions) |

### Pre-registered 2026-11-08 01:20 (before any result)
- **#15 matched-line strip** (`CORTEX_STRIP=mid|end`, `CORTEX_STRIP_CHARS=1800`, fixed; not tuned after results). Problem: on LME-dev100 (keyword mode, existing rows) grep's line ranking shows .791 evidence seen at 6.0k chars vs .649 for the v9 pack at 5.7k; fusing line ranks into the passage ranking (#3) regressed D-bb literal/graph. Mechanism: keep the passage ranking untouched and add a separate strip of archive lines ranked as grep ranks them (distinct question words, then idf; terms from the question + logged alternatives), excluding lines inside the passages shown whole, each line with its pointer. Variants: **mid** = strip right after the top passages shown whole (before lower passages); **end** = after all passages. Referee: ablate.py, 6 dev sets, 8,000-char budget, base = accepted bundle (v9 pack + dates) in keyword mode now and hybrid mode once LME-dev100 is embedded; grep-ranked baseline reported alongside. Target set: LME-dev100. Rule: the pre-registered keep/drop rule above, applied per variant; if both qualify, keep the one with the higher pooled estimate (decided on pooled only).
- **#14 pin matcher v2** (product `cortex_compact.dropped` + metric). Gold = Haiku and Sonnet agree (kept = exact|equivalent; lost = topic|absent) on details reused after 48 dev compactions (frozen snapshot). Keep v2 only if, against gold, it lowers false drops without raising false keeps; then pin variants A-F are re-scored on gold.
- **#16 per-chat diversity cap** (`CORTEX_DIVERSE=2`, fixed): at most 2 evidence passages per chat file (one LongMemEval session = one chat file, ~50 per project; D-shop 20 chats, D-hack 62), so the pack covers more sessions. Problem: LME-dev100 multi-session evidence seen .44 (v9 kw) vs .66 (grep). Target set: LME-dev100. Expected risk: long single-chat evidence on D-shop/D-bb. Rule: standard keep/drop.
- **#17 multi-event decomposition** (`CORTEX_DECOMP=1`, skills/cortex/scripts/cortex_decomp.py, rules fixed before results): "between A and B", "since A when B", colon enumerations, "did I A or B" -> one sub-query per event, fused by RRF with the question like an alternative. Fires on dev: LME-dev100 10/30 temporal + 1/31 multi-session, D-shop 3/90, D-hack 0/81, D-bb 0/19. Target set: LME-dev100. Rule: standard keep/drop.
- **Amendment 2026-11-08 01:20, before any #15-#17 result was seen:** the evidence-seen metric counts a cited line as seen when any one of three 30-char slices (start/middle/end) appears in the pack, so a strip that cuts long lines at 240 chars gets full credit from a line's first sentence. For #15-#17 (and later line-based ideas) the decision therefore needs BOTH the primary metric and a **strict co-metric** (share of each cited line's non-overlapping 30-char slices visible, averaged per question) to satisfy the keep rule; the primary metric stays the ledger headline. Added variant **#15c strip-mid-wide** (`CORTEX_STRIP=mid`, `CORTEX_STRIP_LINE=600`: lines cut at 600 chars instead of 240). All configs are re-run together with the strict metric.
- **Amendment 2026-11-08 01:30 (after an independent Fable design critique, before any #15-#17 result was seen):** (1) decisive mode = **hybrid** (the shipped default) once LME-dev100 is embedded; keyword runs are exploratory. (2) LME packs average 5.7k of the 8k budget (never truncated) while other sets are truncated, so a strip on LME is +32% text: a **budget-matched base** `v9b-fill` (`CORTEX_LOWER_CHARS=900`, ~+1.8k of ordinary pack text) is run, and #15 is kept only if it also beats v9b-fill on LME (estimate > 0). (3) Placement: only **mid** is decided; **end** is truncated away on full packs (null by construction) and is reported descriptively. (4) LME co-primary: **expected-fact present** (share of the expected answer strings that occur in the cited evidence and are visible in the pack; computed answers that never occur in the text are excluded) must not be negative. (5) The grep baseline uses the question **plus the same logged alternatives** CORTEX gets. (6) Pointer recall is not used for strip decisions (strip lines carry pointers by construction). (7) Reported diagnostics: share of strip lines that survive truncation per set; distinct chats per pack (#16); Δ on the questions where #17 fires.
- **#20 current-state recency + explicit as-of dates** (`CORTEX_ASOF=1`; parameters fixed before results: top-K 30, boost 0.5, after-cutoff penalty 0.5). Cues: "current(ly)", "at present", "nowadays", "today", "right now", "at this point", "most recent", "latest", "these days", "still", "now" -> mode latest: re-rank the top 30 by RRF-style rank score x (1 + 0.5 x recency), recency = position of the passage date between the oldest and newest dated candidate. "as of / before / until / by <date>" -> mode as-of: candidates dated after the cutoff x 0.5, the rest boosted by recency as above. Dates from block tags (passages) and valid_from (records). Target: current-state questions of D-shop (14), D-hack (11), D-bb (3) and LME-dev100 knowledge-update (15); Δ reported on the target subset and pooled; standard rule (pooled LB >= 0 and target estimate > 0) + strict co-metric.
- **#21 sufficiency-adaptive pack** (`CORTEX_ADAPT=1`; fixed): lower passages (after the ones shown whole) capped at 2 when match = strong, 4 when partial, unchanged when weak. Claim tested: "neutral but cheaper" (pooled Δ evidence seen CI includes 0 or better, and mean characters shown fall); drop if the pooled upper bound < 0.
- **Pilot (exploratory, old metric, superseded; registered as such before it finished):** keyword mode, 325 dev q. strip-mid pooled Δ seen +0.030 [+0.012, +0.050], LME +0.146 [+0.097, +0.203], but D-hack -0.037 [-0.076, -0.009] and D-bb -0.035 [-0.076, -0.006] (grep lines displace passages on low-overlap sets); strip-end pooled +0.041, LME +0.144, every other set exactly 0 (truncated away); grep-ranked (question words only) pooled .259 vs CORTEX v9 .318, LME .811 vs .649, semantic sets .011-.083.
- **#15d leftover-budget strip (new, motivated by the pilot; disclosed):** the strip is appended only into budget the pack leaves unused (production: pack capped at 8,000 chars; in the referee identical to strip-end). Decided in the hybrid batch on the same criteria, and it must beat the budget-matched base v9b-hyb-fill on LME (the question is whether grep lines use spare budget better than more passage text). Confirmation only on fresh sets after the freeze.
- **#22 query-association keys (ACE-inspired learning from feedback, retrieval side; pre-registered 2026-11-08 01:50, before any key was built):** ACE's ablation attributes most of its gain (+12.7 of +17.0) to the itemised, append-only, feedback-grown structure; CORTEX applies that to the index instead of the prompt (keys are never shown, avoiding the LLM-written-context harm). Mechanism: questions split by sha1(id) parity (even = LEARN, odd = EVAL); each LEARN question (+ its logged alternatives) becomes a key row for every archive passage covering a cited line (label feedback = an optimistic upper bound of execution feedback); keys in a separate FTS5 table (`cortex_keys.py`, CORTEX_KEYS=qa, weight 1 fixed), fused by RRF. **Placebo**: same key texts on random passages of the same project (seed 1). Sets: D-shop, D-hack, D-bb family (one archive each); LME excluded (no reuse across projects). Scored on EVAL questions only (`ABLATE_SPLIT=eval`), keyword mode. Rule: standard keep/drop on the EVAL half (pooled LB >= 0 and estimate > 0) AND keys-qa must beat keys-placebo (estimate > 0); strict co-metric must agree. Interpretation limit: label feedback is optimistic; questions in both halves were written from the same transcripts (topic reuse is the intended effect, but its size in real use is unknown).

### Results 2026-11-08 (keyword mode = exploratory; hybrid decides)
Referee: 325 dev questions (D-shop 88, D-hack 69, D-bb 15, D-bb-lit 36, D-bb-graph 24, LME-dev100 93), 8,000-char budget, paired bootstrap (4,000 resamples, seed 0), base = v9 bundle (pack v9 + dates) keyword mode; Δ = config - base, evidence seen (strict co-metric in brackets where it matters). Flags-off output verified identical on all 325 questions before the run. The expected-fact co-metric failed silently in this batch (LongMemEval stores the list natively; fixed before the hybrid batch: it applies to 30/93 LME questions).

| # | config | pooled Δ seen [95% CI] | LME-dev100 Δ | per-set flags | chars | exploratory verdict |
|---|---|---|---|---|---:|---|
| — | grep-ranked (question + logged alternatives) | -0.037 [-0.066, -0.006] (.281 vs .318) | +0.162 [+0.098, +0.234] (.811) | D-shop -0.062, D-hack -0.106, D-bb-lit -0.271 | 7,980 | baseline |
| — | v9b-kw-fill (budget-matched base, lower windows 900) | +0.000 [-0.005, +0.004] | +0.000 [+0.000, +0.000] | D-bb-lit +0.011 | 7,500 | more passage text adds nothing on LME |
| 15 | strip-mid | +0.030 [+0.012, +0.050]; strict +0.029 [+0.015, +0.044] | +0.146 [+0.097, +0.203]; strict +0.129 | **D-hack -0.037 [-0.076, -0.009], D-bb -0.035 [-0.076, -0.006]** | 7,849 | rule met; regressions flagged |
| 15c | strip-mid-wide (600-char lines) | +0.030 [+0.011, +0.050]; strict +0.037 [+0.020, +0.055] | +0.144; strict +0.157 | D-hack -0.033, D-bb -0.035, D-bb-lit -0.023 | 7,850 | rule met; regressions flagged |
| 15d | strip-end = leftover-budget strip | **+0.041 [+0.025, +0.059]; strict +0.034 [+0.022, +0.046]** | +0.144 [+0.094, +0.202]; strict +0.117 | none (0 on full packs by construction) | 7,849 | rule met; beats fill on LME (+0.144 vs 0) |
| 16 | per-chat cap 2 | -0.006 [-0.015, +0.004] | +0.000 (cap never binds: 6.1 chats/pack) | D-hack -0.016, D-bb -0.046 | 7,364 | neutral on target |
| 17 | decomposition | -0.007 [-0.019, +0.001] | -0.016 [-0.054, +0.011] | D-bb-lit -0.018 | 7,375 | no gain |
| 20 | as-of / current-state re-rank | -0.005 [-0.011, -0.0002] | -0.014 [-0.032, +0.000] | D-shop -0.003 | 7,376 | pooled UB < 0 (drop if hybrid agrees) |
| 21 | sufficiency-adaptive pack | -0.009 [-0.018, -0.003] | -0.021 [-0.048, -0.003] | all sets <= 0 | 6,772 (-8%) | not neutral: drop if hybrid agrees |

**#14 pin matcher v2: NOT KEPT** (pre-registered rule: lower false drops without raising false keeps; on 219 gold details false drops rose 1 -> 3 while false keeps fell 19 -> 13; total errors 20 -> 16). Finding for the user's question: substring matching errs mostly by over-crediting the summary (12.9% false keeps), rarely by missing paraphrases (1.4% false drops). Judges: Haiku vs Sonnet agree on kept/lost .785 (4-way .667); Sonnet failed to label 19 details in 3 events.
- **#19 anticipatory question keys (doc2query-style; report idea #3; pre-registered 2026-11-08 01:55, before generation):** Claude Haiku writes 3 questions per archive passage that a teammate might ask weeks later and that the passage answers, in their own words, avoiding the passage's rare words and identifiers where possible (steered keys: unsteered LLM expansion ties BM25 in Doc2Query++). Keys in a separate table (cortex_keys, CORTEX_KEYS=d2q, weight 1), never shown. **Placebo** = the same key texts on shuffled passages (seed 1). Sets: D-shop, D-hack, D-bb family (5,955 passages; LME excluded: 63k passages). Keyword mode (exploratory) first; hybrid decides if run. Rule: standard keep/drop on these sets + strict co-metric + must beat placebo. Diagnostic (report warning that LLM keys may flatter LLM-written questions): mean share of a question's rare words found in the keys of its cited passages vs in the passages themselves.
- **#22 query-association keys: INCONCLUSIVE** (keyword, EVAL half, 119 q; D-shop 44, D-hack 35, D-bb 10, D-bb-lit 20, D-bb-graph 10): keys-qa Δ seen -0.021 [-0.059, +0.016] (strict -0.021 [-0.058, +0.015]); placebo -0.052 [-0.089, -0.016]; keys beat placebo by +0.031 (signal is real) but not the base; D-bb +0.164 [-0.029, +0.394] (n=10); grep-ranked on the same half .073 vs CORTEX .186. **Cross-cutting finding:** fusing an extra ranked list at equal RRF weight displaces good ranks: the placebo list alone costs -0.052. Same pattern as #3 (fused line view) and #9 (fused second pass), while the one positive idea tonight (#15d) adds a separate slot that displaces nothing. Design rule for later ideas: **add evidence in its own slot, do not fuse noisy rankings at full weight**. (A lower key weight would now be a post-hoc variant on an already-seen half: exploratory only.)
- **#19 addendum (2026-11-08 02:00, before any #19 result):** also run the key list fused at weight 0.5 (`CORTEX_KEYS_W=0.5`), motivated by the #22 placebo finding that a weight-1 fused list costs ~5 points; descriptive only, the decision stays on the pre-registered weight 1. LME rows are skipped (`ABLATE_NO_LME=1`) as pre-registered.
- **#23 regime switch (pre-registered 2026-11-08 02:05, before any result; dev diagnostic only: match=strong on LME-dev100 65/93, D-bb-lit 18/36, D-bb-graph 7/24, D-shop 5/88, D-hack 5/69, D-bb 0/15):** when the pack's own match strength is "strong" (question rare words covered, none missing), show the grep-ranked strip FIRST (right after the header, 3,600 chars, fixed) and the passages after it; otherwise behave as #15d (leftover-budget strip). Base = #15d (strip-end / fill). Target: LME-dev100 (remaining gap to grep .793 vs .811 in keyword mode). Risk: D-bb-lit (literal, half strong; the fused line view regressed it). Rule: standard keep/drop vs #15d + strict and expected-fact co-metrics.
- **#23 regime switch (keyword, exploratory): INCONCLUSIVE** vs #15d fill: pooled +0.002 [-0.007, +0.013]; LME +0.021 [-0.005, +0.059] (strict +0.029 [-0.002, +0.066]; expected-fact +0.067 [+0.000, +0.167], n=30); regressions D-bb-lit -0.025 [-0.049, -0.005], D-bb-graph -0.019 [-0.041, -0.002] (the pre-registered risk). Fill mode itself: pooled .353 vs .318 base (+0.035), LME .772 vs .649.
- **Correction (Fable re-analysis of the rows, 02:20):** #22 keys-qa minus placebo = +0.031 [-0.010, +0.072] (46 better / 27 worse / 46 tied): "the keys carry real signal" is NOT supported; the shuffled-passage placebo is adversarial (question words on random passages), so -0.052 bounds the fusion cost from above; "add in own slot" is a design heuristic from this night, not a rule. Strip vs grep on LME (keyword): strip-end - grep = -0.018 [-0.055, +0.015] primary, **-0.075 [-0.121, -0.033] strict**: CORTEX + strip matches grep's lexical recall on the primary metric but grep still shows more of the evidence text; the pooled lead over grep comes from the low-overlap sets (built to share <= 1 rare word with their evidence). "Beats grep" wording is retired until test400 + strict.
- **Decisive (hybrid) procedure, pre-registered 2026-11-08 02:20 before any hybrid result:** ONE primary comparison: `v9b-hyb+strip-fill` vs `v9b-hyb`; keep only if pooled LB >= 0, LME estimate > 0, strict pooled LB >= 0, LME expected-fact Δ >= 0, **no non-target set with Δ upper bound < 0 (regression veto)**, and strip-fill beats the char-matched passage control `v9b-hyb-pfill` (`CORTEX_MAX_EVIDENCE=14`: more passages into the same leftover budget) on LME (estimate > 0). All other hybrid configs (#15 mid/end/wide, #16, #17, #20, #21, #23, fill) are EXPLORATORY (their keyword results were already seen); their ledger status is decided by the ledger rule but reported as exploratory. Pooled per-question AND mean-of-set-means are both reported (LME is 93 of 325). Hybrid results are only valid if every LME-dev100 project index has a vector for every doc (gate checked before reading).
- **Passage-fill control (keyword, exploratory; 02:30):** `v9b-kw-pfill` (CORTEX_MAX_EVIDENCE=14, more passages into the same leftover budget) LME .663 at 7,667 chars vs base .649 at 5,842. Leftover strip (`fill`) vs pfill: **LME +0.109 [+0.062, +0.161], strict +0.087 [+0.050, +0.126], at fewer chars (7,356)**; pooled +0.033 [+0.017, +0.049]; no other set moves (all |Δ| <= 0.010, CIs include 0). The strip's gain is not "more text": grep-ranked lines are a better use of spare budget than more passages. Infrastructure note: dev100 embedding ran at 2.6/s under contention (single Ollama server processes requests serially); restarted as 3 shards over the user's server plus a private server on port 11435 (OLLAMA_NUM_PARALLEL=4; the user's Ollama service untouched).
- **#15e fill-wide (exploratory, added 02:30 before the hybrid run):** fill mode with 600-char strip lines (`CORTEX_STRIP_LINE=600`), motivated by the keyword mid-wide result (LME strict +0.157 vs +0.129 at 240 chars); reported against the primary fill comparison, not decided on its own.
- **Failure analysis (dev, keyword): where grep still beats the strip on LME.** Strict evidence: grep better by > 0.2 on 12/93 questions, strip better on 2. In those 12 the cited lines are long (median 298 chars; 74% exceed the strip's 240-char cut vs 48% of all LME cited lines): grep prints whole lines, the strip prints their first 240 chars. Categories: multi-session 4, temporal 3, knowledge-update 3, single-session-user 2. Remedy under test: #15e fill-wide (600-char lines) in the hybrid batch.
- **Added to the hybrid batch at 02:45, before any #19 result was seen:** `v9b-hyb+d2q`, `v9b-hyb+d2q-placebo` (LME skipped, paired on the shared sets) as #19's pre-registered decisive run, and `v9b-hyb+strip-fill+d2q` (exploratory interaction: strip + question keys; on LME it equals strip-fill because LME has no keys).
- **Paused at 02:45:** compaction.sh (protected compaction-199 baselines; the /goal forbids running that set) and r3.sh (dev; CPU load average 314 was starving the embedding). Both resumable; see tests/HANDOFF.md.
- **#13 pin ranking re-scored on judge gold (frozen snapshot, 32 events, 90 details both judges call lost; 4,000-char block):** A default .444 (40/90), D repeat-strong .444, B user+cue .411, E recency-only .400, C no-recency .344, F random .189 (17/90). Old substring metric on the same snapshot: A .552 (31 events, 87 details). Default kept; recency carries real signal (-0.100 without it); A vs B/D/E differ by <= 4 details (within noise; no CI computed: per-event rows not saved).

