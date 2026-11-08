# CORTEX v9 — evidence-first memory (plan, 2026-11-07)

## Why
On free-search answer tests grep beat CORTEX v8.1 by 3–7 points. A failure analysis (tests/results/2026-11-07/why-grep-wins.md,
private) traced it to delivery, not ranking: answer score is a step function of how much cited evidence TEXT reaches the
agent (none ≈ .40, half+ ≈ .90), and CORTEX agents saw none 21–36% of the time vs grep 9–24%. Causes, largest first:
1. the archive was invisible to Claude Code's grep (memory/chats/.gitignore + ugrep honouring ignore files) while the
   rules sent the agent there; empty results were read as "not recorded";
2. the pack pointed at the right lines but showed one-sentence records instead of the passage (`taken` suppression), and
   agents opened pointers 14–39% of the time;
3. paraphrase misses when the agent gave no alternatives (63/147 searches);
4. current-state / vague-temporal: the wrong dated episode or a stale state;
5. no search at all in 25–32% of runs (primer looked sufficient);
6. false abstention 7–10% (vs grep 2–5%).

## Principle: dominance
A CORTEX agent must be able to do everything a grep agent can (working grep, wide reading) and get more on top: ranked
semantic recall, state/time awareness, proactive constraints. Memory adds; it never removes a path.

## Changes
| # | Change | Fixes | Measured by |
|---|---|---|---|
| 1 | Archive exclusion moves to `.git/info/exclude` (git repos) and `memory/chats/.gitignore` is removed; migration on upgrade/Stop | 1 | scratch test: ugrep, rg and explicit paths all find the archive |
| 2 | `memory_grep` MCP tool: regex/literal search over the archive (+ notes) with ±N-line windows, grouped by chat, newest first, capped output; immune to ignore files and harness | 1, 4 | tool test; evidence-seen |
| 3 | Rules: grep with explicit paths (`memory/chats/*.txt`) or memory_grep; open the top 1–2 pointers before answering a specific; abstain only after memory_search with 2 rewordings AND memory_grep with 2 terms found nothing; latest dated evidence beats a record | 1, 2, 5, 6 | dev answer run |
| 4 | Evidence-first pack: for each top hit, the raw passage window is the value and the record statement its header (K = fact, V = text); no suppression of passages under a shown record; records-only items compressed to one line | 2 | evidence-seen offline at a fixed budget |
| 5 | Neighbour / parent windows: return the hit block plus the adjacent turn(s) (reasons and outcomes sit next to the matched turn) | 2, implicit evidence | evidence-seen offline |
| 6 | Server-side query expansion: pseudo-relevance feedback (RM3-style terms from the top lexical + dense hits) as an extra RRF query, always on; agent alternatives still fused | 3 | evidence-seen offline, recall |
| 7 | State / time view: when the question asks for current state or uses a time reference, add the top subjects' dated hits newest-first with superseded marks; records get `valid_to` when superseded | 4 | per-category evidence-seen, dev answers |
| 8 | Inject block carries the top raw evidence window (bounded), not only records | 5 | dev answers |

Not in v9 (v10): write-time topic dossiers / episode segmentation, associative graph expansion, LLM reranking; tested
against a new "implicit evidence" question class.

## Revision after review (Fable, 2026-11-07) — this supersedes the table's order
- **#1 re-specified**: no ignore-file placement satisfies both grep engines (ugrep reads every .gitignore but not
  .git/info/exclude; ripgrep / the Grep tool reads .git/info/exclude inside git). `.git/info/exclude` keeps Bash grep
  working; dominance comes from #2 + explicit paths in the rules, not from #1.
- **#2 extended**: `chat=` filter (drill into one chat), count mode (matches per chat, no text), default context ±8
  lines (grep agents read 25–95-line windows; callers can widen to ±40).
- **#3 extended**: a reading width ("open with context ≥ 3 blocks / memory_grep ±N"); and the tool's own abstention
  strings in `render()` ("Say it is not in memory…") are replaced by "try memory_grep with other words first".
- **#4 + #5 merged**: whole passage (or the neighbour span) for the top 2 hits, windows below; keep the `changed:`
  chains; report pointer recall AND evidence-seen (pointer recall will fall by design).
- **#6 demoted**: PRF only as a gated experiment (low-coverage signal), measured for harm on dev first.
- **#7 scoped**: current-state / vague-temporal; group hits by dated episode (not newest-first for "the first time…");
  superseded marks derived at read time from `supersedes` chains (no script sets `valid_to` today).
- **#8 deferred** until the injected text is logged per arm (it is invisible in -p stream-json).
- **New #9 iteration**: a tool-side second pass (component/subject names from the top dense hits re-queried) or "try:
  <terms>" hints, and a rule to search again on a weak/partial match. Grep agents make 2.7–3.7 passes; CORTEX 0.7–1.1.
- **New #10 long chats**: a per-chat diversity cap / coarse-to-fine (chat first, then within-chat search) for cited
  lines deep in 19k-line chats.
- **Harness assertion**: every arm build checks that a known term greps non-empty through the real Bash wrapper.
- **Order**: (1) #2 + #3 + render strings + assertion, run alone on dev (isolates the dead-grep effect);
  (2) #4/#5; (3) #9 + #7 + #10. Each step: offline evidence-seen, then a dev answer run (ablation table for the paper).
- **Records ablation**: v9 with vs without extracted records on dev; if records add nothing, fresh corpora run
  records-free (archive + index + embeddings) without a backfill.
- First positive evidence (dev, R3, 3-call budget, memory tools only): CORTEX keyword − grep = +8.9 [+0.6, +17.5]
  on D-shop at ~15 s vs 38 s per answer.

## Protocol
- Tune only on development sets (D-shop, D-hack, D-bb semantic sets; old dev sets) with evidence_seen.py offline at a
  fixed character budget (≈ v8.1's ~8k chars shown); report per category.
- One dev answer run: v9-hybrid vs grep vs v8.1-hybrid (2 runs), judge v2 (validated first).
- Freeze v9 at a commit; then fresh sets only, with v8.1 and grep as baselines:
  - headline: **LongMemEval-S** (public; judge-free first, then answers) and a **new blind free-search set** written
    before the freeze on corpora never used for tuning (same recipe: blind writer, overlap rule, reviewer);
  - supporting: compaction (199; near ceiling for grep ≈ .97, so it measures memory vs summary-only and context cost),
    proactive (27; ±14-point interval, reported as low power).
- Acceptance (pre-registered): on the headline sets, v9-hybrid − grep ≥ 0 with the 95% interval's lower bound > −3
  points, using answer-mode evidence-seen and tool-output characters for both arms (not an offline pack number against
  grep's agentic total); a win claim needs the lower bound > 0. Grader: Haiku ×3 plus Sonnet ×1 on every answer, with
  agreement and a post-hoc hand-labelled sample.
