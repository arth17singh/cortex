# CORTEX flags: status and evidence

One place to see every `CORTEX_*` switch, what it does and where it stands, so no tested feature is lost behind a
flag or in a branch. Evidence numbers refer to `research/EXPERIMENTS.md` (idea ledger). All results are on
development sets unless marked. "Referee" = the judge-free evidence-seen test (`tests/tools/ablate.py`); "answers" =
graded agent answer runs.

**Profiles** (`CORTEX_PROFILE=<name>`, defined in `scripts/cortex_lib.py`): fill in a whole combination at once;
anything set explicitly still wins.
- `best-referee`: the referee's best combination of 2026-11-08 (hybrid + leftover strip + dedupe/refill + dense
  weight 2 + 3,000-char strip). In answers (#37, 3-call budget) it led grep on D-hack (+0.086 [+0.012, +0.167]) but not
  clearly on D-shop (+0.094 [-0.003, +0.194]), and scored below the default keyword setup on both (not significant).
- `candidate`: `best-referee` + the referee candidates of 2026-11-08 (#39 concat, #42a none; #46 is default on since v9.2). This is
  what the next answer runs (protocol #47) test against the default. Whatever those runs confirm becomes the default.

## Default on (confirmed)
| Flag (default) | What it does | Evidence |
|---|---|---|
| `CORTEX_PACK=v9` | Evidence-first pack: source passages of the top records, top passages shown whole with the next turn | #2: +0.077 [+0.059, +0.098] evidence seen vs v8, every set positive |
| `CORTEX_DATES=1` | Date on every evidence pointer | #12: capability, ~30 chars, no loss |
| `CORTEX_DEDUPE=1` | Drop repeated passages in the pack | v8 behaviour |
| `CORTEX_CHUNK_FIX=1` (`=0` turns it off) | Long chat blocks split into chunks are shown in the right order, with the right "next:" row | #46: a correctness fix, non-inferior (+0.003); adds no text. Default on since v9.2 (owner's decision) |
| `memory_grep` tool (always present) | Exact regex search of the whole archive with windows | #1; its cost under a 3-call cap is being measured (#38, #38b) |
| `CORTEX_PIN_BUDGET=4000` | Compaction repair: after a compaction, SessionStart puts back what the summary dropped, with line pointers. **On** | pins recover .444 of needed-and-lost details (random .189); 48/90 vs 9/90 for a forced grep (#63) |
| `CORTEX_STEER=1` (`CORTEX_STEER_BUDGET=3500`, needs a `PreCompact` hook) | Compaction steer: asks the summary to keep rejections, corrections and specifics word for word. **Off (opt-in) since v9.0** | never measured; the repair pins do not need it (ledger, 2026-11-10) |
| `CORTEX_PUSH=1` | Per-message memory pack (UserPromptSubmit), with never-resend within a session. **Off (opt-in) since v9.0**; cross-chat news and pending items still arrive | fired on 89% of 463 real prompts, ~350 tokens, 29% repeated; no gate separated relevant from irrelevant prompts (#65, #67); +~700 tokens/question, no accuracy gain in long sessions (#62); never-resend -32% tokens at equal reach (#67) |
| `CORTEX_OUT_CEIL=50000` | memory_open / memory_timeline output cut below 50,000 chars with a marker (Claude Code moves larger text results to a file) | #41a: changes no output that worked (largest success 46k); the marker fits under the ceiling |

## Candidates (referee win, answer confirmation pending)
| Flag | What it does | Evidence |
|---|---|---|
| `CORTEX_EMBED=all-minilm:l6-v2` | Hybrid ranking: FTS5 + local dense embeddings, RRF | retrieval gains on dev; answers mixed (#37) |
| `CORTEX_STRIP=fill` (+ `CORTEX_STRIP_DEDUPE=1`, `CORTEX_STRIP_REFILL=1`, `CORTEX_STRIP_CHARS=3000`) | Leftover pack budget filled with grep-ranked archive lines | #15d decisive referee keep: pooled +0.056 [+0.037, +0.078], LongMemEval dev .605 -> .799 |
| `CORTEX_EMBED_W_HI=2` | Dense weight when the keyword hits miss rare question words | exploratory +0.012 |
| `CORTEX_EMBED_ALTS=concat` | Dense query = question + the agent's alternatives joined | #39: pooled +0.018 [+0.006, +0.031], D-shop +0.040 [+0.013, +0.074] (secondary variant; `=1` per-query not kept) |
| `CORTEX_STRIP_TAG=none` | Strip lines without the "[L.. date ROLE]" tag, so 240 chars of text fit | #42a: LongMemEval strict +0.014 [+0.009, +0.019] (secondary variant; `compact` not kept); strip lines lose their date |
| `CORTEX_PACK_FIT=1` + `CORTEX_PACK_BUDGET=<chars>` | Pack fitted to a smaller budget | #34 keep at 2k/4k; #35 answers: -11% context at the same accuracy |
| `CORTEX_GREP=v2` | memory_grep count mode also returns windows; other matching chats listed | #40 replay: 37% of recorded count calls carry evidence, +6.8k chars per call |
| `CORTEX_GREP=v3` | v2 + `and` / `not` filters, a lines view (one clipped line per hit, round-robin over chats) and `width` | C1: built 2026-11-09; to be tested as its own #47 arm |
| `CORTEX_GREP_DEDUPE=1` | Repeated lines folded into the copy shown, with pointers to the others | C3 replay: evidence units per call 2.40 -> 2.67 (6 up, 0 down) at about the same size; in the #50 bundle |
| `CORTEX_OPEN_CHARS=<chars>` | memory_open keeps the requested blocks first and cuts at a block boundary with an exact resume pointer | C4: in the #50 bundle (12,000) |
| `CORTEX_TOOLS=lean` (+ arm `--lean-rules`) | Reading surface: three tools with short descriptions and instructions; reading-profile rules | C8: tool definitions 4,876 -> 2,169 chars; in the #50 bundle; a reading profile (no writing tools) |

## Off: null, negative or inconclusive (do not retry without a new mechanism)
| Flag | Idea | Result |
|---|---|---|
| `CORTEX_LINES=1` | Line-level view fused into ranking | #3 drop: D-bb literal -0.112 |
| `CORTEX_PASS2=1` | Gated second search pass | #9 drop: D-hack -0.087 |
| `CORTEX_PPR=1` | Graph (personalised PageRank) ranking | no held-out gain, 2x latency |
| `CORTEX_DIVERSE=<n>` | Per-chat cap | #16 null |
| `CORTEX_DECOMP=1` | Event decomposition fused into ranking | #17 null |
| `CORTEX_KEYS=...`, `CORTEX_KEYS_MODE`, `CORTEX_KEYS_W` | Query/Haiku-written keys fused or boosted | #19/#19b/#22 no net gain |
| `CORTEX_ASOF=1` | As-of re-rank for current-state questions | #20 null |
| `CORTEX_ADAPT=1` | Adaptive (smaller) pack when the match is strong | #21 null |
| `CORTEX_STRIP_STRONG`, strip mode `switch` | Regime switch keyword/hybrid | #23 null |
| `CORTEX_STRIP_LINE_TOP=<chars>` | Longer cut for the best-ranked strip lines | #27 ties grep, inconclusive |
| `CORTEX_STRIP_EVENTS=cover` | Each named event's best line first | #30 null |
| `CORTEX_STRIP_ME=<chars>` | Larger strip when the decomposer fires | #33 inconclusive (half the temporal gap, literal losses) |
| `CORTEX_FOOTER=lean` | No memory_grep nudge in the footer | #36 null |
| `CORTEX_PIN_MATCH=v2` | Whole-token pin matcher | #14 failed its rule |
| `CORTEX_EMBED_ONLY=1` | Dense ranking alone | below hybrid and keyword |
| `CORTEX_EMBED=nomic-embed-text` | Longer-window local embedder (C7) | #51 not kept: pooled -0.018 [-0.041, +0.003], D-shop -0.033 [-0.066, -0.001]; truncation affects 9% of cited lines |
| `CORTEX_FUSE=cc` (`CORTEX_FUSE_ALPHA`) | Min-max convex score fusion instead of RRF (C9) | #51 not kept: pooled +0.009 [-0.009, +0.028], target sets ~0; D-bb relational +0.070 [+0.027, +0.120] |

## Tuning and infrastructure knobs
`CORTEX_BM25_LIMIT` (400), `CORTEX_EMBED_COV` (1.0), `CORTEX_EMBED_W` (fixed dense weight), `CORTEX_EMBED_URL`,
`CORTEX_EMBED_TIMEOUT`, `CORTEX_FULL_TOP` (2), `CORTEX_NEXT_CHARS` (600), `CORTEX_LOWER_CHARS` (600),
`CORTEX_WINDOW_CHARS` (900), `CORTEX_MAX_EVIDENCE`, `CORTEX_STRIP_LINE` (240), `CORTEX_PPR_EPS`, `CORTEX_PPR_PUSH`,
`CORTEX_NO_GRAPH`, `CORTEX_NO_RENDER`, `CORTEX_NO_STALENESS`, `CORTEX_QUIET`, `CORTEX_CAPTURE_MODEL` (haiku),
`CORTEX_CAPTURE_DRYRUN`, `CORTEX_NESTED` (internal: marks CORTEX's own nested `claude -p` calls), `CORTEX_RANK_TRACE` (diagnostic: logs where the
lexical rank-1 lands after fusion).
