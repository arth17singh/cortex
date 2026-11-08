# CORTEX research record

A living record of the CORTEX memory research: what we tested, how, what we found, and what is still open. The goal is
work that can be re-run on standard datasets and written up as peer-reviewed papers on memory for coding agents.

| File | What it holds |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | How every experiment is run and scored: arms, blind question writing, judges, controls, statistics, pre-registration |
| [DATASETS.md](DATASETS.md) | Corpora and question sets used so far (private ones described generically), and the public benchmarks to adopt |
| [EXPERIMENTS.md](EXPERIMENTS.md) | One entry per experiment: hypothesis, setup, result, verdict, caveats; newest last |
| [FINDINGS.md](FINDINGS.md) | The claims that survived, each with its evidence and its limits; negative results included |
| [OPEN-PROBLEMS.md](OPEN-PROBLEMS.md) | What we don't know yet and the hypotheses queued to test |
| [PAPER.md](PAPER.md) | Paper outline: contributions, related work, method, experiments, threats to validity |
| [LITERATURE.md](LITERATURE.md) | Every paper and serious source we read: citation, key findings with numbers, evidence level, what we learned, how it is used in our paper; positioning and the 15 most important works |
| [references.bib](references.bib) | BibTeX for every entry in LITERATURE.md |
| `results/` | Aggregate numbers per experiment (CSV/JSON; no question text, no private content) |

Rules for this folder:
- Only aggregate numbers and methods go here. Raw chats, questions, answers and grades from private projects stay in
  `tests/eval-data/` and `tests/results/` (git-ignored) on the researcher's machine.
- Every number links to the experiment that produced it, the commit it ran at, and its sample size and interval.
- Negative and null results are recorded with the same care as wins.
- Every paper or source read gets an entry in LITERATURE.md and references.bib in the same session; numbers taken only
  from abstracts or search summaries are marked "secondary-only, verify before citing".
- A result counts as a finding only if its 95% interval excludes zero, it was measured on a set not used to tune the
  system, and the judge's error rate on that set is reported.

Tools that run the experiments live in `tests/tools/` (runner `run_eval.py`, grader `grade_eval.py`, arm builder
`build_arms_v2.py`, judge-free retrieval `eval_retrieval.py` and `grep_baseline.py`, compaction set `compaction_set.py`,
tool budget hook `tool_budget_hook.py`, question checks `question_overlap.py`).
