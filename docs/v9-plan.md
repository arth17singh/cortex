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

## Protocol
- Tune only on development sets (D-shop, D-hack, D-bb semantic sets; old dev sets) with evidence_seen.py offline at a
  fixed character budget (≈ v8.1's ~8k chars shown); report per category.
- One dev answer run: v9-hybrid vs grep vs v8.1-hybrid (2 runs), judge v2 (validated first).
- Freeze v9 at a commit; then fresh sets only: compaction (199), proactive (27), LongMemEval-S (judge-free first, then
  answers), with v8.1 and grep as baselines.
- Acceptance (pre-registered): on fresh sets, v9-hybrid − grep ≥ 0 with the 95% interval's lower bound > −3 points on
  answers, and v9 ≥ grep on evidence-seen at ≤ 50% of grep's characters. A win claim needs the lower bound > 0.
