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

