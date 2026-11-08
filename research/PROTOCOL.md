# Evaluation protocol

## Arms (systems under test)
Every arm is a folder outside the repo with the same model (Claude Sonnet), effort (`medium`), tool allowlist and
timeout; only the path to project history differs. Built by `tests/tools/build_arms_v2.py` from one project copy.

| Arm | History it gets |
|---|---|
| `none` | the code and the project's own instructions only |
| `grep` | + curated notes (if any) and the raw chat archive, with "grep it and read around the hits" in CLAUDE.md |
| `cortex-kw` | + CORTEX: typed records, the archive, the FTS5 index, memory tools (MCP), per-prompt injection; keyword search |
| `cortex-emb` | same, dense retrieval only (local all-MiniLM-L6-v2 through Ollama) |
| `cortex-hybrid` | same, keyword + dense fused by RRF with an adaptive weight (frozen before the held-out sets) |
| `v5` | the earlier curated-notes CORTEX (one corpus) |
| `*-iso-bN` | round 3: memory only (no code), one path to history (CORTEX arms: memory tools only; grep arm: shell only), hard budget of N tool calls (PreToolUse hook) |

Isolation rules learned the hard way (each one changed results when violated):
- every arm keeps the project's own `.claude/` (primers that CLAUDE.md imports) — a builder bug once gave them only to CORTEX arms;
- file dates are stamped to the chats' end (copying makes every file look "changed", which fakes staleness flags);
- staleness flags are off for corpora without their code; subagents are disabled (their reading would not be counted);
- background self-tests and similar hooks are disabled (one replaced real answers with its own notice);
- compaction summaries have their "read the full transcript at …" line removed (that file contains the future);
- MCP tools load upfront (`alwaysLoad`), else ~40% of runs spend a turn on tool search.

## Questions
- Written by a separate agent that sees only the source chats (never the memory, the arms or the answers), then reviewed
  by another agent (refs support the answer, answer unambiguous and not from general knowledge, no secrets).
- Semantic sets: each non-abstention question shares at most one rare word (idf ≥ 3) with its evidence
  (`question_overlap.py`), so keyword matching alone cannot answer it.
- Categories cover current state after churn, rationale and its evolution, holistic overview, indirect detail, vague
  temporal reference, task scenario, impact reasoning, correction, abstention (never recorded).
- Compaction sets: questions about what a real compaction summary dropped, verified absent from the summary; plus
  in-summary controls and abstentions.
- Proactive sets: a task whose natural default was rejected earlier in the project, without mentioning it.
- The system builder never reads expected answers or grade reasons of a test set before its final run; after a
  failure analysis on a set, that set is relabelled a development set.

## Scoring
- Per-fact LLM judge (Haiku), majority of 3: lists ≤ 6 key facts from the expected answer, marks each present;
  verdict is derived by code (≥ 75% → correct, ≥ 34% → partial, contradiction → wrong). Score = mean of correct 1,
  partial 0.5, wrong 0.
- Judge v2 (opt-in, `CORTEX_JUDGE_V2=1`): key facts only from the expected text; a contradiction counts only if the
  judge quotes a sentence that really occurs in the answer. Introduced after an audit found ~22% wrong verdicts;
  **not adopted**: on 13 hand-labelled pairs v1 re-graded agreed 7/13, v2 5/13, and v1 disagreed with its own earlier
  grades on 5/13 — judge randomness dominates. Final comparisons therefore add a stronger judge (Sonnet ×1) on every
  answer, report agreement, and estimate each judge's accuracy on a random hand-labelled sample after the final runs.
- Negative controls: "no-information" and "confident-wrong" answers graded with the same judge → false-pass rate.
- Judge-free metrics: retrieval recall of the cited evidence lines (±3 strict, ±12 loose), any-hit rate, characters
  shown; these need no judge.
- Cost metrics per answer: characters of tool output read, context tokens (start, peak, re-added), turns, wall time,
  API cost estimate.
- Compaction metrics: fixed overhead (context at the first turn), re-added tokens (peak − start), share of the
  compacted-away text pulled back, compression kept (1 − peak / pre-compaction context), recovery per 1k re-added
  tokens, blow-up rate (> 25% of the pre-compaction context re-added).

## Statistics
- Two runs per arm (agent stochasticity); scores pooled per question; paired bootstrap 95% intervals (4,000 resamples).
- Power: n ≈ 7.85 · p_d / δ² paired questions, with p_d the share of discordant questions. With p_d ≈ 0.4, a 10-point
  gap needs ~300 question-runs and a 5-point gap ~1,250.
- Pre-registration: hypotheses, metrics, arms and the tuning/test split are written to the log before a test set is run;
  any rule chosen on tuning sets is frozen before the test sets.
