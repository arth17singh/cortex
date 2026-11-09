# CORTEX build plan: beating grep (research lead, 2026-11-08)

Inputs: 52 loss diagnoses, the synthesis, 3-lens verdicts on M1–M6, fault reproductions F1–F10. Nothing in this plan has been run as a pre-registered experiment; every number below is dev-set, read-only or exploratory, and is quoted to size the work, not to claim a result. Judge-noise items (af8d2e46, f685340e, TB40, TH01, SB38, TA06, TA02, best halves of SB04/SB10) count for nothing.

## 1. Diagnosis: where and why CORTEX loses to grep today

1. **The pack is not the main loser; the tool policy is.** Of 52 diagnoses, 13 are agent-search-policy, 10 missing-from-pack, 7 dense-displaced-exact, 7 present-but-unused, 8 judge-noise, 5 other. The best arm made 113 `memory_grep count:true` calls in 105 of 262 questions (D-shop 45/90, D-hack 41/81, LME-dev 19/91); replayed, every one carries 0 cited evidence units. The kw arm that beats grep (+0.117 D-shop, +0.133 D-hack) had no `memory_grep` at all, and best-arm questions that never called `memory_grep` scored .796/.804 (D-shop/D-hack) against kw .676/.783 and grep .546/.674. The grep tool's presence, not its output shape, correlates with best < kw.
2. **Two tools can return nothing at all.** `memory_open` has no cap: 11 of 270 D-shop question-runs got an oversize error (0 on D-hack, 0 on LME-dev); `memory_timeline` has no cap: 17 of 43 executed calls (40%) returned an error. The agent has no file access, so each is a lost call out of 3. Upper bound of fixing both: about +0.01 to +0.02 on D-shop; essentially nothing on the best-vs-kw gap (best had 4 such errors).
3. **Hybrid fusion is structurally lossy but the loss is roughly balanced.** The dense hi weight fired on 155/157 D-shop+D-hack questions; the lexical rank-1 doc fell below fused rank 8 on 103/157. Yet a rank floor recovers only +0.017 pooled [-0.011, +0.047] (36 up, 40 down), because dense carries refs on other questions. The bigger, confirmed design gap is F2: dense embeds the question alone while alternatives go only to FTS5; embedding them too gives D-shop +0.051 [+0.009, +0.104] (n=53), D-hack +0.023 [-0.052, +0.094].
4. **LME-dev is at ceiling and the referee is blind there.** grep .907 vs best .874 (CI spans 0), grep reads 7.8k vs 12.4k chars. The identifiable losses are 2–3 knowledge-update items whose answer token sits past the strip's 240-char head cut (a11281a2, f9e8c073, a4996e51) and are scored 2/2 "seen" by the primary metric; plus temporal multi-event where grep leads (.833 vs .867).
5. **Vocabulary gaps are the one class with no mechanism.** 12 qids (SA02, SA07, SA17, SA20, SA24, SA25, SA33, SB18, SB40, TAB03, TB26, TG03) have question words absent from the archive; grep won by re-querying on identifiers it saw in call 1. The recorded PRF pass (#9) was a null; only an identifier-restricted variant (M7) remains, untested by the lenses.

Net: on the low-overlap sets CORTEX already beats grep in keyword mode; the job is to make the hybrid "best" skill stop losing to its own tools. On LME-dev the honest expectation is a tie.

## 2. Confirmed faults to fix first

| # | Fault | Fix | Flag? | Expected effect |
|---|---|---|---|---|
| F7 | Chunk identity in `evidence_first`/`_chat_docs`: `next:` repeats the shown chunk (pos found by line, not did); `ORDER BY la, did` string-sorts chunk ids (:10 before :8) so the 93-char tail of a block becomes the "full" passage | `cortex_search.py:242` match on did/text; `:213` sort by numeric suffix | No (correctness bug; byte-identical where no split block is shown) | Hybrid pooled +0.003 [-0.001, +0.007], D-hack +0.006 [+0.001, +0.012]; no-embed pooled +0.009; SB38 .175→.375. Hygiene, not a lever |
| F4 | `open_pointer` has no size cap; 56k+ errors | Safety cap ~40,000 chars at `:788` with "[... N more chars in L<x>–L<y>; open narrower]"; mirror in `cortex_mcp.py:159` | No for the 40k ceiling (an error is strictly worse than a cut; largest success 46k, smallest failure 56k, so nothing that works today changes). Opt-in `CORTEX_OPEN_CHARS=12000` for the tighter per-L-group split | 11/270 D-shop errors → 0; upper bound +0.01–0.02 D-shop (only SB10 kw is a clean loss); nothing on LME |
| F5 | `timeline` unbounded (72k–183k) | Same 40k ceiling always-on; opt-in `CORTEX_TIMELINE_CHARS=8000` digest (decision/rejection/status first, keep both ends of history, "N omitted" footer) | 40k: no; digest: yes | 17/43 wasted calls → 0; no measured accuracy effect (overflowed questions averaged .636, grep no better); SB04/SA04 need early history, hence both ends |
| F6 | `count:true` returns tallies only and the schema calls it cheap; windows newest-first cut by the 9k budget; 0-hit → no fallback | Minimal: count returns tally **plus** windows within the normal budget, and every plain result ends with "Other files with matches (open with chat=<id>): …"; reword `cortex_mcp.py:69`. Do **not** ship interleaving (D-shop plain .101→.086, SB03 worse) or the 0-hit word fallback (1/15 improved, +6.7k chars, abstention hazard) | Yes, `CORTEX_GREP=v2`, because the answer run must compare against the recorded best arm | 113 count calls: 0 → .189 mean evidence per call (55 up, 0 down), but +7.4k chars per call; answer-level unmeasured |
| F3 | Strip spends ~27 of 240 chars on the `[L7 date ROLE]` tag and head-cuts; answer tokens late in long user turns vanish | Step 1 (`CORTEX_STRIP_TAG=compact`): tag outside the 240 budget as a short "date ROLE" prefix. Step 2 (`CORTEX_STRIP_TAIL=1`): append ≤120 chars around the first number/number-word past the cut when a question word is within 80 chars of it; never move the head | Yes, both | Step 1: strict +0.014 [+0.009, +0.020], 23 up / 0 down, primary 0 (passes the keep rule). Step 2: ~2–3 LME questions; invisible to primary/strict, visible on expected-fact (28/30→30/30 in the centre probe) |
| F9 | Referee credits any 30-char slice; refs mis-scoped (TB40, TC04 stubs, SA21 L132/L171, TA02) | Add a "target-token seen" co-metric (expected-fact string present in the pack); add an agent-query replay co-metric (first memory_search from r3/r4 transcripts); audit refs before test400 | n/a | Lets F3/F6-class changes be seen at all; several faults only reproduce with the agents' own queries |
| F8 | Backfill pairs a rejection only when MARK regex hits; "is rejected" never matches; one rejection can overturn 3 records but `supersedes` holds one id | `cortex_backfill.py:244`: every rejection eligible for pairing; `contradicts: [ids]`; render "overturned by r-xxxx (date)" and never end a `changed:` chain on a contradicted record | Yes (`CORTEX_BACKFILL_REJECT=1`), needs a re-backfill into a copy of each dev project (model calls) | ≤ +0.006 D-shop (SB33), possibly TC04; 100 of 192 D-shop rejections have the silent-overturn shape, unjudged. Do last |
| F1 | RRF depth evicts lexical #1 (see §1.3) | Not fixed as a fault; carried as mechanism #43 (floor1, passages only) after F2 | — | floor5 pooled +0.017, CI includes 0 |

Build order for faults: F7 → F4/F5 (40k ceilings) → F9 referee co-metrics → F3 step 1 → F6 → F3 step 2 → F8. Everything always-on above must leave `tests/test_v9_flags.py` green and be verified byte-identical on packs without split blocks or oversize outputs.

## 3. Surviving mechanisms, in build order, with DRAFT pre-registrations

Common referee stage (every item unless stated): `ablate.py`, 8,000 chars, hybrid (`CORTEX_EMBED=all-minilm:l6-v2`), base = best + `CORTEX_STRIP_CHARS=3000`, all 6 dev sets, primary + strict + expected-fact, paired bootstrap. Keep rule: pooled LB ≥ 0, strict pooled LB ≥ 0, per-set veto (no set UB < 0), target estimate ≥ +0.010 and ≥ 3 questions changed favourably. Common answer stage: round-3 protocol on D-shop (90) and D-hack (81), 3-call budget, Haiku x3, plus LME-dev 91; adopt only if best-with-flag − best-without ≥ 0 on each corpus and no category of ≥ 8 questions has UB < 0. Mechanisms that only touch tool output skip the referee and must state a replay gate instead.

### #39 Dense channel over question + alternatives (F2)
- **Hypothesis:** On paraphrased questions the alternatives are the only query text in the archive's vocabulary; fusing one dense list per query recovers the passages the lexical side already finds. Expect D-shop ≥ +0.03, D-hack ≥ 0, LME-dev ≥ 0.
- **Flag, fixed parameters:** `CORTEX_EMBED_ALTS=1`: at `cortex_search.py:488`, `dls = [dense(q, k=400) for q in queries]; dl = rrf(dls)` (equal weights, RRF_K=60, ≤4 embeddings, cached document matrix). Dense weight logic, coverage test and strip unchanged. Variant B (`=concat`): one embedding of question + alts joined.
- **Referee:** as above; report D-shop and D-hack separately as targets, D-bb/D-bb-lit/D-bb-graph and LME as guards. Exploratory preview: D-shop +0.051 [+0.009, +0.104], D-hack +0.023, pooled +0.037 (n=103, questions with logged alternatives).
- **Answer stage:** if KEPT, best+ALTS vs best (r4) on D-shop/D-hack; LME-dev follow-up. Secondary: calls per question, chars per answer.
- **Why first:** the only mechanism with a referee CI excluding 0 on a target set, 15 lines, no index change, not near any recorded null (#24/#24c tuned weights, not the query).

### #40 memory_grep count-with-windows and other-files footer (F6, narrowed M1)
- **Hypothesis:** A count call that also returns the top windows removes the textless dead call in ~40% of best-arm questions; the footer removes the newest-first "wrong chat" drill-in. Expect fewer calls per question and a non-negative accuracy change.
- **Flag, fixed parameters:** `CORTEX_GREP=v2`: count mode = tally + windows within the existing 9,000-char budget, newest-first unchanged; every plain result ends with a one-line list of matching chats without a shown window; schema text for `count` becomes "tally plus top windows". No relaxation, no re-ordering, no new parameters.
- **Replay gate (pre-registered, replaces the referee):** over the 34 recorded best-arm count calls, the share whose v2 output contains ≥ 25% of the question's cited units or ≥ 3 units must be ≥ 12/34 (current preview: ~5/34 at ≥ 3 units; this gate can fail and if it does the mechanism is dropped before any answer run). Report mean extra chars per call.
- **Answer stage:** three arms on D-shop/D-hack: best (r4, recorded), best+v2, and best with `memory_grep` removed (`CORTEX_TOOLS=nogrep`) as the confound control. Adoption needs best+v2 ≥ best **and** ≥ best-nogrep; plus an abstention guard (21 abstention questions, no drop) and an LME knowledge-update guard in the LME follow-up. Secondary: count calls per question, blocked-4th-call rate, chars per answer.
- **Honest expectation:** if best-nogrep wins, the finding is "drop or demote the tool", which is cheaper than any output change.

### #41 Never-error caps for open/timeline (F4, F5; narrowed M2)
- **Hypothesis:** Removing oversize errors recovers lost calls without changing any output that works today.
- **Flags:** 40k ceilings always on (bug fix). Opt-in `CORTEX_OPEN_CHARS=12000` (budget split per L-number group, requested range first, first and last block of a sidechain group kept) and `CORTEX_TIMELINE_CHARS=8000` (digest).
- **Replay gate:** oversize share 22/257 → 0; every recorded successful open ≤ 46k byte-identical; for the opt-in caps, evidence-unit survival over the 218 recorded opens must exceed the realized baseline .405 and no previously working call may lose > 0.1 (the 6k spec scored .356 and is dead).
- **Answer stage:** carried inside the #40 run (same arms), reported descriptively; the kw-arm questions SB10/SB34/SB40 are the only ones expected to move.

### #42 Strip tag compaction and number tail (F3; narrowed M6)
- **Hypothesis:** Spending the strip budget on text rather than tags, and exposing a late numeric clause, raises strict and expected-fact on LME knowledge-update without touching primary.
- **Flags:** `CORTEX_STRIP_TAG=compact` (step 1), `CORTEX_STRIP_TAIL=1` (step 2, ≤120 chars, only on how-many/how-much/increase/difference questions or when the agent query contains such a cue), tested separately.
- **Referee:** step 1 under the standard keep rule (preview strict +0.014 [+0.009, +0.020]). Step 2 judged on expected-fact with primary and strict as UB < 0 vetoes; minimum-effect clause waived in advance because it can fire on only a handful of LME questions (new rule, timestamped before the run).
- **Answer stage:** LME-dev 91 only, bundled with #39's LME run; D-shop/D-hack packs have no strip room, so no run there.

### #43 Single protected lexical passage (F1; narrowed M3)
- **Hypothesis:** Protecting only the lexical rank-1 *passage* when it is absent from the dense top-400, and placing it in a FULL_TOP whole-passage slot, recovers the RRF-depth eviction without the zero-sum slot trade that sank floor3.
- **Flag:** `CORTEX_FUSE_FLOOR=1` with passages only; rare-token test on question tokens only (idf ≥ 2, not in COMMON); run on top of #39.
- **Referee:** standard rule, D-bb and D-bb-graph as guards. Preview without #39: floor1 pooled +0.006 [-0.001, +0.014], D-bb-graph +0.035 [+0.005, +0.074]; floor3 and floor3P fail. Expect "neutral, not kept" unless #39 changes the picture.
- **Answer stage:** only if KEPT; indirect-detail and current-state tables.

### #44 Rejection pairing at write time (F8)
- **Flag:** `CORTEX_BACKFILL_REJECT=1`; re-backfill the three dev projects into copies; render "overturned by".
- **Referee:** cannot see it (records never count as evidence); pre-register as an answer-only change on D-shop, all 90 questions, expected ≤ +0.006. Last in order, and only if usage allows.

### #45 Identifier bridge on weak match (M7, untested by the lenses)
- **Hypothesis:** On weak/partial match with a missing content word, one extra FTS pass over identifier-shaped tokens shared by ≥ 2 of the top-5 lexical hits (lead-xxx, INC\d+, ADR/PDR-nnn, paths, flags, CamelCase/snake_case, UPPER errors) fused at weight 0.5, plus a "candidate subjects" line, reaches the 12 vocabulary-gap qids.
- **Flag:** `CORTEX_BRIDGE=ids` in the dormant `second_pass` path (CORTEX_PASS2).
- **Referee:** standard rule plus kill criterion D-hack LB > −0.02 (#9 lost D-hack −0.087); compare directly to #9's numbers. Firing rate on the dev sets reported before results.
- **Answer stage:** D-hack first, only after a referee KEEP. Expectation: low; the hand-written identifier queries recovered SA20/SA25/TB26 but an automatic bridge is the closest thing here to a recorded null.

## 4. Refuted mechanisms

- **M1 as a bundle (`CORTEX_GREP=v2` with relaxation, relevance order, role filter):** relevance order +0.007 and breaks 2 of 5 working calls; relaxation returns 108–13,936 lines on abstention questions that currently score 1.0; role=user cannot match 38146c39 (zero USER lines contain "cookie"); only count-with-lines survives (→ #40).
- **M2 (6,000-char open/timeline cap with per-block clip):** replay evidence .356 (6k) and .282 (spec clip) vs realized baseline .405; 112 of 212 working opens exceed 6k; only the 40k ceiling helps (→ #41).
- **M3 (floor3):** pooled +0.0008 to +0.005, CI includes 0, D-hack sign negative, records take protected slots, TD03 not rescued; only floor1 passages-only kept as a long shot (→ #43).
- **M4 (forward id-thread + preceding USER turn):** 0 of 11 targets improved even with unbounded budget; 7 of 11 have no same-chat pointer within 40 lines; D-shop sweep −0.011; adds 660–3,000 chars to packs already at 9.7–10.5k.
- **M5 (later-on-subject line + multi-date cue):** records never count as evidence; subject clusters of 400–580 records make "latest" arbitrary (2 of 25 fired lines on a cited chat); cue fires on 41/100 LME and 90/90 D-shop questions; ba61f0b9 already shows the newer line; f9e8c073 is F3.
- **M6 (match-centred strip clip):** LME primary .783→.777 and strict .725→.718 (6 down, 1 up) because shifted windows lose aligned slices and the date/role tag; number tail kept instead (→ #42).
- **F10 (regex handling):** not a fault; the agent's pattern had no space before the version.

## 5. What would let CORTEX clearly beat grep, and what will stay a tie

**Low-overlap sets (D-shop, D-hack): a clear win is plausible and is mostly about not losing to our own tools.** kw already leads grep by +0.117 [+0.039, +0.192] and +0.133 [+0.062, +0.207] at the 3-call budget. The combination that should get the hybrid skill to or above kw is F7 + the 40k ceilings + #39 (dense alternatives, the one referee-positive change) + whichever of {#40 v2, nogrep} wins the three-arm answer run. Plausible outcome: best ≈ kw + 0.02–0.05 on D-shop (indirect-detail and current-state are where best trails kw by .27 and .18), i.e. +0.13 to +0.17 over grep with CIs excluding 0 on both sets after 2 runs per arm. That is "clearly beats grep" on sets built so grep is weak, and the write-up must keep saying so.

**LME-dev: expect a tie, and say so.** grep .907 vs best .874 is inside noise at n=91; the fixable items (#42 tail, F6 dead calls, 19 count calls) are worth 2–4 questions at most, and temporal multi-event stays grep's (.833 vs .867). A positive margin is only credible on cost: fewer calls and fewer chars read than grep (7.8k). #40 as specified adds ~7.4k chars per count call, so the context gap closes only if the agent drops its drill-in call; the three-arm run measures that directly. Do not forecast beating grep on LongMemEval test400 under the strict metric; the best honest claim after this plan is "ties grep on accuracy, with the cost comparison reported both ways".

**What stays open:** the 12 vocabulary-gap questions (only #45, low expectation), temporal multi-event (#33 inconclusive, no new mechanism here), and current-state staleness (F8 is tiny; the as-of family is a null). If #39 and the #40/nogrep run both come back null, the remaining lever is tool policy (fewer, better-described tools), not retrieval, and the kw skill plus F7/F4/F5/F3-step-1 becomes the candidate to freeze.

**Order of work and gates:** F7, 40k ceilings, F9 co-metrics (no results needed) → pre-register #39 and run the referee (~3 min per config) → pre-register #42 step 1 and run → pre-register #40/#41 replay gates → one three-arm answer run on D-shop/D-hack (2 runs per new arm) with #39 included only if it was KEPT → LME-dev follow-up with #39 + #42 → #43, #44, #45 only with remaining usage. Every item: ledger entry before results, dev sets only, protected sets untouched, losses recorded.