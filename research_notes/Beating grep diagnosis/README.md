# Beating grep: diagnosis of the dev answer losses (2026-11-08)

Workflow run 2026-11-08 21:20-22:10 CST (83 agents: 52 per-question readers and 3 grep-strategy readers on Sonnet,
synthesis and plan on Fable, 18 adversarial verifiers and 8 fault reproducers). Inputs: dev answer runs only (round 3,
#37, LongMemEval-S dev #31). Read-only: no repo edits, no protected set touched.

- `diagnoses.json`: one record per loss question (failure class, where the evidence reached each arm, root cause,
  proposed mechanism, read-only pack replays).
- `strategy.json`: how the grep agents search (tactics, failure modes) per set.
- `synthesis.json`: 6 ranked mechanisms and 8 suspected faults.
- `verified.json`: 3-lens verdicts per mechanism (all 6 refuted or narrowed as proposed).
- `faults.json`: reproduction of each fault (8 confirmed) with file:line and fix.
- `plan.md`: the build plan and draft pre-registrations (forecasts in it are not results).
Numbers in these files are exploratory read-only replays on the same dev questions; the ledger
(research/EXPERIMENTS.md) holds the pre-registered tests that follow from them.
