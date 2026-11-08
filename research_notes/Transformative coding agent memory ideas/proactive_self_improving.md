# Proactive, self-improving ("alive") memory for LLM coding agents

Research notes, 2026-11-07. Method: web search and fetch of arXiv HTML, vendor docs (Claude Code docs through the ctx7 CLI), project pages and engineering posts. Some facts are reused from the earlier CORTEX notes in `research_notes/Coding agent memory techniques/` (fetched 2026-11-04) and are marked "(prior notes)" with the primary URL those notes cite. Pages were read through a summarising fetch tool, so numbers are as extracted. Other markers: "(secondary)" means the number comes from a search summary or third-party page and was not checked against the paper; "(internal)" means it is CORTEX's own measurement, from the task brief or `tests/PROGRESS.md`. Inference tags: **[measured]** means the inference rests on a reported controlled comparison. **[speculative]** means design reasoning without direct evidence. **[hypothesis]** marks a new combination proposed with its own test. Each mechanism's (a) how it works and (b) evidence are under Cited Findings; (c) build, (d) test and (e) impact/cost are under Inferences.

Shared instruments for the tests in (d), all internal: the two proactive-constraint task sets (13 tasks, where CORTEX scored .73/.69 vs grep .42, and 14 tasks, roughly a tie); `tests/tools/run_eval.py` plus `grade_eval.py` (per-fact judge, majority of 3, 20 controls); `eval_retrieval.py` (judge-free reference recall at strict ±3 / ±12 lines and any-hit, with chars shown); `grep_baseline.py`; `build_arms_v2.py`; the `ablate.py` idea ledger (git log d7e611a); and pre-registered tuning and test splits as in PROGRESS.md. Proposed new metrics:

- **RPR (re-proposal rate):** share of runs that propose or implement a previously rejected option. Judge-free where possible: grep the tool inputs and diff for the option's signature.
- **CA (constraint adherence):** share of runs whose final artifact satisfies the constraint, AMB-style (the naive solution must fail, the informed one must pass).
- **Trigger precision / false-alarm rate:** injections on actions unrelated to the injected record, divided by all triggered actions.
- **Trigger recall:** share of constraint-relevant actions that had the right record in context before the action.
- **Context chars per task.**
- **Hook p50/p95 latency.**
- **Search rate:** share of runs with at least one memory tool call.

---

## 1. Action-triggered memory: memory surfaced by what the agent is about to do (file edits, symbols, tests, commands). Prior work and measured effect

### Takeaway
Most coding tools ship some action-triggered context, almost always glob/path-scoped rules or "trigger description" knowledge: Cursor globs, Claude Code `paths:` rules, Windsurf/Devin Desktop glob triggers, Kiro `fileMatch`, Devin Knowledge. No vendor publishes an effect size for them. The measured evidence is indirect, and it all points one way:
- Always-on context files do not raise success and add about 20% cost.
- Unfiltered start-of-task memory lowered resolution.
- Most memory-induced failures are "form degradation", not missing coverage.
- Agents follow instructions that are in context very reliably.

So the bottleneck is getting the one relevant line into context at the moment of action, not compliance. The only measured action-triggered recommenders are from the IDE era: Mylyn's degree-of-interest model and ROSE's co-change suggestions.

### Cited Findings
**1a. Path/glob-scoped rules (how it works)**
- **Claude Code:** `.claude/rules/*.md` files with YAML `paths:` globs load "when Claude uses the Read, Write, or Edit tool on a matching file". They also load when a Bash command counts as a read, "such as `cat` or `head` on a single file". Rules without `paths` load unconditionally, and `paths` is the only frontmatter field Claude Code reads — [Claude Code memory docs](https://code.claude.com/docs/en/memory)
- **Claude Code after compaction:** path-scoped rules and nested CLAUDE.md files are "reloaded on demand". They lived in message history, so compaction summarises them away. Hook-added context is "Summarized with the rest of the conversation", and SessionStart hooks with the `compact` matcher run again — [context-window docs](https://code.claude.com/docs/en/context-window.md) (prior notes)
- **Cursor:** Project Rules are `.mdc` files with `description`, `globs` and `alwaysApply`. There are four modes: Always Apply, Apply Intelligently (the agent decides from the description), Apply to Specific Files (globs) and Apply Manually — [Cursor docs: Rules](https://cursor.com/docs/context/rules) (prior notes)
- **Devin Desktop (Windsurf successor):** `.devin/rules/*.md` files take a `trigger` of `always_on`, `glob`, `model_decision` or `manual` — [Devin Desktop docs](https://docs.devin.ai/desktop/cascade/memories) (prior notes)
- **Windsurf:** auto-generated memories are retrieved "when it believes that they are relevant". The docs advise writing knowledge that must be reused reliably as a Rule or in AGENTS.md "rather than relying on auto-generated Memories" — [Windsurf docs](https://docs.windsurf.com/es/windsurf/cascade/memories.md) (prior notes)
- **Kiro:** steering files support conditional `fileMatch` inclusion with a `fileMatchPattern` glob — [Kiro steering docs](https://kiro.dev/docs/steering/index). A user bug report says `fileMatch` does not trigger for global-scope steering files — [Kiro issue #6171](https://github.com/kirodotdev/Kiro/issues/6171) (user report, unconfirmed)
- **Cline Memory Bank** does the opposite: "I MUST read ALL memory bank files at the start of EVERY task" — [Cline docs](https://docs.cline.bot/prompting/cline-memory-bank) (prior notes)

**1b. Trigger-described knowledge**
- Devin Knowledge items carry a "trigger description". Devin "will retrieve a Knowledge item when its current work is related to the specified triggers", meaning "not all at once or all at the beginning". It also suggests items from chat feedback. The feature is now "deprecated", and items migrate to Skills — [Devin docs: Knowledge](https://docs.devin.ai/product-guides/knowledge) (prior notes)

**1c. Tool-time hook injection (Claude Code)**
- Hook `additionalContext` is wrapped in a system reminder. For PreToolUse, PostToolUse, PostToolUseFailure and PostToolBatch it appears "next to the tool result". For UserPromptSubmit it appears with the prompt. For Stop it appears "at the end of the turn; the conversation continues so Claude can act on the feedback". When several hooks return values, Claude gets all of them. A value over 10,000 characters is written to a file, and Claude gets the path plus a preview of up to 2,000 characters. Injected text is saved in the transcript and replayed on resume — [Claude Code hooks docs](https://code.claude.com/docs/en/hooks)
- PreToolUse can allow, deny or escalate (`permissionDecision`), modify the tool input, or inject context. A deny reason "is sent to Claude as the tool result" — [hooks docs](https://code.claude.com/docs/en/hooks); [Agent SDK docs](https://code.claude.com/docs/en/agent-sdk/claude-code-features)

**1d. Verify-at-use memory (GitHub Copilot)**
- **Format:** a memory has a subject, a fact, citations to code locations (e.g. `src/client/sdk/constants.ts:12`) and a reason.
- **Retrieval:** "the most recent memories for the target repository" go into the prompt at session start. This is recency, not action-triggered.
- **Verification:** before applying a memory, the agent checks its citations against the current branch.
- **Results (vendor A/B):** PR merge rate 90% vs 83%; code-review positive feedback 77% vs 75%, both at "p-value <0.00001"; offline code-review eval +3% precision, +4% recall.
— [GitHub blog, 15 Jan 2026](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/) (prior notes)

**1e. Evidence on always-on or unfiltered context vs targeted context**
- **AGENTS.md study** (ETH Zurich and LogicStar; arXiv 2602.11988, ICLR 2026). The new benchmark is called CTXbench in the paper; the fetcher saw a "Plan-Bench" row label, which looks like an extraction error.
  - Agents: Claude Code (Sonnet-4.5), Codex (GPT-5.2, GPT-5.1 mini), Qwen Code (Qwen3-30b-coder).
  - LLM-generated files: about −0.5 points on SWE-bench Lite (p = 0.87) and about −2 points on CTXbench (p = 0.37).
  - Developer-written files: +2.4 on CTXbench (p = 0.21). Dev vs LLM is significant (p = 0.038). The intro says "7% on average" while Table 5 implies about 4 points.
  - Claude Code on CTXbench: 73.2 with no file, 65.2 with an LLM file, 70.3 with a developer file. Developer files helped every agent except Claude Code.
  - Cost rose about 20% (SWE-bench) and 23% (CTXbench), with +2.45 / +3.92 steps.
  - Agents obey what the files say: `uv` was used 1.6 times per instance when the file mentioned it vs under 0.01 when not; repo-specific tools 2.5 vs under 0.05.
  - Repository overviews did not reduce the steps needed to reach the files in the reference patch.
  - Recommendation: omit LLM-generated files, and keep human files to what is "not already present in the README".
  — [arXiv 2602.11988](https://arxiv.org/html/2602.11988)
- **CTIM-Rover** (ExpeL-style cross-task memory on AutoCodeRover, 45 SWE-bench Verified instances): resolution 42% → 40%; median context at the patch step 10,027 → 17,807 tokens. All items were given at the start with no relevance filter. Cause: "distracting CTIM items" — [CTIM-Rover](https://arxiv.org/html/2505.23422v1) (prior notes)
- **VibeMemBench** (111 executable targets, 4 seeds, memory-off vs memory-on):
  - Frozen verified ("oracle") experience: +0.0 to +4.5 pp, with every 95% CI crossing zero.
  - Real memory systems: 11 of 12 pairings were at or below memory-off. Mem0 on glm-5 scored −5.5 pp (CI [−10.6, −0.5]). Irrelevant text cost −0.7 to −3.4.
  - 69% of failures were "form degradation" (transcript volume or instruction pollution); only 16% were coverage misses.
  — [arXiv 2609.23570](https://arxiv.org/abs/2609.23570) (prior notes)
- No published effectiveness numbers were found for Cursor Memories, Windsurf memories, Cline Memory Bank, Codex Memories or Devin Knowledge. Cursor removed Memories in the 2.1 line — [Cursor forum](https://forum.cursor.com/t/are-my-memories-gone/144057) (prior notes)

**1f. IDE-era action-triggered recommenders (measured)**
- **Mylyn/Mylar** (Kersten & Murphy, "Using Task Context to Improve Programmer Productivity", SIGSOFT FSE-14). A degree-of-interest (DOI) model raises a program element's interest when the programmer selects or edits it, and the task context filters the IDE to high-interest elements. In a field study, "16 industry Java programmers used Mylar for multiple weeks". Using it produced "a statistically significant increase in a programmer's edit ratio" — [FSE paper PDF](https://www.st.cs.uni-saarland.de/edu/softmine2007/Papers/mylar.pdf) (via search excerpt; the full-text fetch failed). A Murphy slide deck reports that 99 users started the study, 16 were accepted, and 13 of 16 improved their edit ratio — [slides](https://www.slideshare.net/murphygc/humancentric-software-development-tools) (secondary)
- **ROSE** (Zimmermann et al.) mines association rules from version history. After an initial change it "can correctly predict 26% of further files to be changed—and 15% of the precise functions or variables". Its "topmost three suggestions contain a correct location with a likelihood of 64%" — [ICSE 2004 page](https://www.st.cs.uni-saarland.de/papers/icse2004). The TSE 2005 abstract reports over 70% for the top three across eight open-source projects — [record](https://ersearch2.cvtisr.sk/vufind/SummonRecord/FETCH-LOGICAL-c376t-581e593ae13a1c8f0d702d78958b0020c6f4cdec2e7db8cb1c014abef48c79ad3/Details) (search summary)

**1g. Internal**
- On proactive-constraint tasks (a new chat whose natural default was rejected earlier, not mentioned in the prompt), CORTEX scored .73/.69 vs grep .42 on one project (13 tasks) and roughly tied on another (14 tasks). Agents did not search at all in 25–32% of runs when the context "looked sufficient" — task brief (internal)
- Latencies: CORTEX v8 search p50 is about 70 ms with the graph off. BM25 takes about 10 ms per query from a built index. A no-change index check takes 0.01 s. A nested Haiku call takes 5–14 s and costs $0.0003–0.003 — [tests/PROGRESS.md](../../tests/PROGRESS.md) (internal)

### Inferences
- **[measured] Compliance is not the bottleneck; arrival is.** Agents use what is in context (`uv` 1.6× vs <0.01), yet 25–32% of CORTEX runs never search. Memory that waits to be asked loses those runs, and action-triggered injection removes the dependency on the agent deciding to search.
- **[measured] Volume hurts, so injections must be tiny and targeted.** The evidence: CTIM-Rover −2 pts with about 1.8× context; VibeMemBench's 69% form-degradation share; AGENTS.md files adding about 20% cost with no success gain; Claude Code 73.2 → 65.2 with LLM-written context. Budget about 300–600 chars per trigger and at most one injection per record per session.
- **[speculative] Timing.** Per the docs, a PreToolUse `additionalContext` reminder appears next to the tool result, so for an Edit it is probably read after the edit has been applied. To prevent an action, a hook must `deny` (the reason goes to Claude as the tool result) or `ask`. Alternatively, trigger earlier:
  - native `paths:` rules, which load on Read;
  - a PostToolUse hook on `Read`. Claude Code's Edit tool requires a prior Read of the file in the session (an observed tool contract; the tools-reference anchor was not fetched), so Read is the natural "about to edit" signal.
  This covers edits to existing files only. Write needs a prior Read only when it overwrites an existing file, and creating a file or adding a dependency involves no Read. Constraints on new files and new dependencies therefore still need A1's deny, or A2's rules, which also load on Write. This needs a direct test.
- **A1. Rejection tripwire at tool time [hypothesis]**
  - (c) Build:
    - **Capture:** Haiku, which already extracts rejections in the background, also emits **trigger keys** for each rejection or decision: file globs, symbols, package names, CLI commands and flags, config keys.
    - **Storage:** a script-owned SQLite table `trigger(key, kind, record_id)`.
    - **Hook:** a PreToolUse hook (matcher `Edit|Write|MultiEdit|Bash`) tokenises `tool_input`: file path, the import lines in `new_string`, `pip/npm/uv add` targets, the command head. It runs an exact-match lookup (under 10 ms) and, on a hit, takes one of two actions:
      - **soft:** return `additionalContext` of about 400 chars, e.g. "Memory: X was rejected on <date> because <reason>; chosen: Y (r-ab12, chat L120)";
      - **hard:** "first-touch deny". The first matching edit in a session is denied with that reason; an identical retry is allowed, and the hook remembers it in a session state file. The agent keeps control, and a false alarm costs one tool call.
    - **Dedupe:** per session.
  - (d) Test:
    - **Arms:** v9 vs v9+A1-soft vs v9+A1-hard.
    - **Task sets:** the 27 proactive tasks plus a new "edit-time" family where the rejection is tied to a file, symbol or package that the natural solution touches, with judge-free checks (grep the diff or imports) and AMB-style naive-fails/informed-passes checks where possible.
    - **Metrics:** RPR, CA, false-alarm rate on a 20-task neutral set, chars, hook p95.
    - **Pre-register:** adopt only if pooled RPR falls by at least 15 pts (2 runs, paired bootstrap CI excluding 0), false alarms stay at or below 10% of triggered calls, p95 stays at or below 100 ms, and the QA control set loses at most 5 pts.
  - (e) Impact and cost: the largest plausible lever for the proactive-task gap, because it bypasses the no-search runs. The effect on QA accuracy should be about zero. Cost: one Python start plus a SQLite read per Edit/Bash call, 30–80 ms (speculative; measure on the Intel laptop). Risk: priming. Naming a rejected option might invite it (see section 2), so test the phrasing.
- **A2. Script-rendered path-scoped rules [hypothesis]**
  - (c) Build: `cortex_render` writes script-owned `.claude/rules/cortex-<slug>.md` files with `paths:` globs, one per file cluster. Each file lists only the current decisions and rejections tied to those files, at most about 10 lines with `(id8)` pointers. This needs zero hook latency, uses Claude Code's native loading on Read/Write/Edit/`cat`, and reloads after compaction. Keep the files git-ignored, or committed, by user choice, and have the guard deny hand edits.
  - (d) Test: same tasks and metrics as A1, plus "lead time", the share of constraint-relevant edits where the rule was loaded before the first Edit. Compare A1-soft, A2, and both together.
  - (e) Impact and cost: probably close to A1-soft at almost no runtime cost. Limits: path-only (it cannot see packages or commands), and rule text stays in message history until compaction. [speculative]
- **A3. Co-change expansion (ROSE-style) [hypothesis]**
  - (c) Build: incremental association rules over `git log --name-only` (support/confidence). When file F is read or edited, also surface records tied to files that co-change with F at confidence ≥ 0.3. This is pure Python and can be cached by HEAD.
  - (d) Test: trigger recall on edit-time tasks whose constraint is tied to a sibling file; false-alarm rate.
  - (e) Impact: small, but it fills a real gap. Rejections are often recorded against the module discussed, not the file finally edited. [speculative; ROSE's top-3 64–70% is for next-file prediction, not memory]
- **A4. Command and failure triggers [hypothesis]**
  - (c) Build: PreToolUse on Bash commands such as `pytest`, `npm test`, `make`, `alembic`, `docker`, `terraform` injects lessons keyed to that command ("tests need X"; "never migrate prod"). PostToolUseFailure, or a non-zero exit in PostToolUse, triggers a BM25 lookup of the normalised error signature against stored failed-attempt lessons and injects the top match only if its match strength is "strong".
  - (d) Test: tasks seeded with a past failure (a chat where approach Z failed with error E). Metrics: repeated-failure rate, i.e. runs that hit E again, and time-to-green.
  - (e) Impact: moderate on repeated-failure tasks; nothing elsewhere. Cost: about 50 ms per Bash call. [speculative]

### Gaps
- No published effect size for glob- or trigger-scoped rules in any coding tool (Cursor, Claude Code, Windsurf/Devin, Kiro).
- Windsurf's "when relevant" retrieval method is undocumented, and Cursor gave no reason for removing Memories.
- Augment: no official documentation of its memory triggers was found. Only a third-party directory says memories update from activity — [directory listing](https://justcall.io/ai-agent-directory/augment-code/) (unreliable).
- Mylyn's exact edit-ratio statistics (effect size, p-value) were not retrieved; the paper fetch failed.
- Whether Claude acts on PreToolUse `additionalContext` before or after the tool executes was not tested. The docs only say where the reminder appears.

---

## 2. Negative and counterfactual memory: rejected approaches and failed attempts. How to avoid re-proposals, and what numbers exist

### Takeaway
Failure and rejection memory helps when it is distilled, typed and retrieved selectively, and hurts when it is stored or injected unfiltered:
- **Helps:** Reflexion; ExpeL's voted insights; AutoManual's "Corrected Error" and "Unsolved Error" rules; ReasoningBank with failures.
- **Hurts:** AWM with failures; Evo-Memory baselines given unfiltered failures; VibeMemBench's irrelevant-memory arm.

No benchmark publishes a re-proposal rate. The closest instruments are AMB's naive-must-fail / informed-must-pass tasks (no results yet), LongMemEval-V2's "environment gotchas" and "premise awareness" categories (gotchas reported hardest), and CORTEX's own proactive-constraint tasks. One weak but relevant warning: in a single-7B-model study, negative constraints that name the forbidden item can prime it.

### Cited Findings
**2a. Verbal reflection on failures (Reflexion)**
- Agents keep "reflective text in an episodic memory buffer". Reported 91% pass@1 on HumanEval vs GPT-4's 80%. The memory serves retries of the same task, not cross-session learning — [arXiv 2303.11366](https://arxiv.org/abs/2303.11366) (prior notes)

**2b. Voted insight lists (ExpeL)**
- **Method:** gathering uses Reflexion-style retries (up to 3). An LLM edits an insight list with ADD/EDIT/UPVOTE/DOWNVOTE. Importance starts at 2, and an insight is removed at 0. Successful trajectories are retrieved by kNN.
- **Results (success rate):** HotpotQA 28.0 → 39.0; ALFWorld 40.0 → 59.0; FEVER transfer 63 → 70.
— [ExpeL](https://arxiv.org/html/2308.10144v3) (prior notes)

**2c. Typed error rules (AutoManual, NeurIPS 2024)**
- **Rule types (six):** "Special Phenomenon", "Special Mechanism", "Useful Helper Method", "Success Process", "Corrected Error", "Unsolved Error".
- **Fields:** Rule Type, Rule Content, Example, Validation Logs.
- **Maintenance:** a Builder writes and updates rules. A Consolidator deletes or merges rules when they exceed the maximum, set to 12. With "case-conditioned prompting", the Builder first classifies the error as "Imperfect Rules" or "Imperfect Agent".
- **ALFWorld:** 97.4% (GPT-4-turbo) vs Reflexion 85.9, ExpeL 79.2, ReAct 76.8. With GPT-3.5: 86.2 vs 59.8 / 52.2 / 41.9. These are AutoManual's re-runs: ExpeL's own paper reports 59.0.
- **Ablations:** removing case-conditioned prompts drops 97.4 → 93.8; removing the error-cause classification drops 97.4 → 95.6. Error-related rules are not ablated on their own.
— [AutoManual](https://arxiv.org/html/2405.16247v4)

**2d. Failure-inclusive strategy memory**
- **ReasoningBank:** memory items have a title, a description and content, at most 3 per trajectory; an LLM judges success or failure; retrieval uses k = 1.
  - SWE-bench Verified: Gemini-2.5-flash 34.2 → 38.8 (steps 30.3 → 27.5); Gemini-2.5-pro 54.0 → 57.4.
  - Adding failure trajectories helped ReasoningBank (46.5 → 49.7) but **hurt AWM (44.4 → 42.2)** on WebArena-Shopping.
  — [ReasoningBank](https://arxiv.org/html/2509.25140v2) (prior notes)
- **Memento:** cases are (state, plan, reward), with a binary reward; the bank keeps both successes and failures, and retrieval uses "a mixture of successful and failed cases". Positive and negative cases are not ablated separately. Retrieval improves up to K = 4 cases and then plateaus or dips slightly (DeepResearcher F1 59.9 at K=0, 64.5 at K=4, 63.9 at K=32) — [Memento](https://arxiv.org/html/2508.16153v2)
- **MemRL:** about 12% of memories in the high-utility bins are failures, which the authors read as "near-misses" carrying transferable lessons — [MemRL](https://arxiv.org/html/2601.03192v2)
- **SWE-Exp:** an experience bank that captures "both successful and failed repair attempts"; v2 reports 73.0% Pass@1 on SWE-bench Verified with Claude 4 Sonnet. The abstract gives no baseline — [arXiv 2507.23361](https://arxiv.org/abs/2507.23361) (prior notes)

**2e. Unfiltered failures and low-quality additions hurt**
- **Evo-Memory** (streaming benchmark, 10+ memory modules, Gemini 2.5 and Claude 3.5/3.7 backbones). The paper says baselines "experience a clear performance drop when exposed to unfiltered failures", while ReMem stays robust by "actively refining stored experiences". Its failure table (Table 4) has no no-failure control. The fetcher compared it with Table 2 itself (not the paper's comparison) and found Gemini-Flash ExpRAG ALFWorld success 0.59 → 0.25 and ReMem 0.66 → 0.57 once failures are included, while Claude-3.7 ReMem rose on ScienceWorld (0.62 → 0.69). Memory gains correlate with task similarity (r = 0.717 Gemini Flash; r = 0.563 Claude 3.7), and some memory methods fall below the no-memory baseline (Gemini-Flash single-turn ReAct 0.37 vs 0.59) — [Evo-Memory](https://arxiv.org/html/2511.20857v1)
- **Xiong et al.:** strict, quality-gated addition beat add-all by +15.47 to +25.50 points across four agents — [arXiv 2505.16067](https://arxiv.org/abs/2505.16067) (prior notes)
- **VibeMemBench:** irrelevant memory cost −0.7 to −3.4 pp; net loss of 127 resolved seeds over 1,332 pairings — [arXiv 2609.23570](https://arxiv.org/abs/2609.23570) (prior notes)

**2f. Benchmarks that test negative knowledge**
- **Agent Memory Bench (AMB)** — [AMB page](https://gde05-agent-memory-bench.static.hf.space/index.html):
  - Each task "ships a naive reference solution that must fail and an informed one that must pass, asserted in CI". There are 34 tasks, 3 of which need two sessions combined.
  - Arms include `bare`, `placebo` (project-shaped prose matched on length), `claude_md`, `fs_grep`, `protocol` ("the instruction, no memory behind it") and `recall_prefetch`.
  - A harm suite covers "five corpus conditions across 73 task-conditions".
  - **No arm-level results are published** (the leaderboard is "empty by construction"). It was built by the authors of a competing product (`recall`).
- **LongMemEval-V2** (UCLA, 451 questions, web-agent histories up to 500 trajectories and 115M tokens):
  - Categories include "environment gotchas" ("recognizes recurring local failure modes and avoids environment-specific traps") and "premise awareness" ("detects assumptions that are valid elsewhere but wrong in the current deployment").
  - Overall accuracy (Small / Medium): no retrieval 1.3%; RAG 42.8 / 38.1; RAG+notes 51.0 / 45.9; AgentRunbook-R 58.6 / 57.0; Codex 69.9 / 68.7; AgentRunbook-C 74.9 / 70.1.
  - Per-category scores are not on the project page — [project page](https://xiaowu0162.github.io/longmemeval-v2/). A third-party aggregator says gotchas accuracy stays below 52% for every entry — [benchmarklist](https://benchmarklist.com/benchmarks/longmemeval_v2/) (secondary; that this URL carries the claim is not confirmed)

**2g. Compliance with negative constraints**
- **"Semantic Gravity Wells"** (one independent author; Qwen2.5-7B-Instruct only; 2,500 one-word prompts; 40,000 samples):
  - Violation rate under "Do not use the word X" rises with the model's prior pull toward X: 9.1% at low pressure, 46.3% at high pressure (logistic slope 2.27, R² 0.78).
  - "Priming failures" make up 87.5% of violations.
  - Proposed mitigations (avoid naming the word, category-level constraints, positive reframing) were **not tested**.
  — [arXiv 2601.08070](https://arxiv.org/html/2601.08070v1)
- **Jang et al. (2022 workshop paper, pre-2023 models):** LMs did worse on negated instructions as they scaled — [NeurIPS 2022 workshop](https://mlanthology.org/neuripsw/2022/jang2022neuripsw-large) (search summary)

**2h. Rejected work leaking in as fact**
- Copilot Memory's documented limitation: "Repository facts can come from closed, unmerged pull requests, and Copilot may not catch every outdated fact" — [GitHub docs: Copilot Memory](https://docs.github.com/en/copilot/concepts/agents/copilot-memory) (prior notes)

**2i. Internal**
- CORTEX's rejection-first injection (UserPromptSubmit) is the source of its .73/.69 vs grep .42 on one project's proactive tasks; the other project tied — task brief (internal)

### Inferences
- **[measured] Quality gating and selective retrieval matter more than whether failures are stored.** ReasoningBank (+3.2 with failures) vs AWM (−2.2) used the same benchmark; the difference was distillation. Xiong's +15–25 for strict addition points the same way. CORTEX's rejection records are already distilled ("X rejected because R"), which is the favourable case. The risk is unfiltered failed-attempt dumps.
- **[speculative] A rejection is a typed claim with a scope and an expiry condition, not a "don't" rule.** Proposed fields on rejection records:
  - `rejected_option`: canonical short name;
  - `signature`: trigger keys for A1;
  - `chosen_alternative`;
  - `scope`: subjects and file globs;
  - `strength`: user-vetoed, considered-and-dropped, or failed-attempt;
  - `revisit_if`: the condition under which the rejection no longer holds, e.g. "if latency budget > 1 s";
  - the evidence pointer.

  AutoManual's "Corrected Error" vs "Unsolved Error" split maps onto `failed-attempt, resolved` vs `failed-attempt, open`.
- **N1. Phrasing test for injected rejections [hypothesis]**
  - (c) Three renderings of the same rejection:
    - (i) "Do not use X (reason)";
    - (ii) "Use Y. (X was rejected on <date>: <reason>)", which leads with the alternative;
    - (iii) a category-level line without naming X, e.g. "no new ORM dependencies; use Y".
  - (d) Test: the 27 proactive tasks, 2 runs per arm; metric RPR (judge-free signature grep) plus CA. Pre-register: (ii) or (iii) replaces (i) only if RPR drops by at least 10 pts with a CI excluding 0.
  - (e) Impact: unknown. The priming evidence comes from a 7B model giving one-word answers; transfer to frontier coding agents is untested. Cost: zero.
- **N2. Re-proposal check at Stop [hypothesis]**
  - (c) Build: the Stop hook already runs a pre-filter. Add a signature match of the turn's assistant text and edits against active rejections. If a match is not acknowledged (no "rejected" or "previously" near it, and no `--supersedes` call), return Stop `additionalContext`: "This reintroduces X, rejected on <date> because R. Confirm with the user or revert." Per the docs, the conversation continues so Claude can act on it.
  - (d) Test: RPR at the end of the task (not just proposed), plus a false-flag rate on neutral tasks. Pre-register as in A1.
  - (e) A cheap backstop for A1 misses (regex only, under 50 ms). Risk: nagging when the user deliberately reverses a decision. That case must route to the supersede flow, not a block.
- **N3. Failed-attempt capture from tool signals [hypothesis]**
  - (c) Build: PostToolUseFailure, failing test commands after an edit, and `git checkout -- file` / revert of agent edits enqueue a Haiku job that writes a `lesson` (failed-attempt) record with an error signature and a pointer into the chat archive. This joins A4's lookup.
  - (d) Test: on the synthetic corpus, plant chats where approach Z failed with error E; later tasks invite Z. Metrics: repeated-failure rate and RPR for Z.
  - (e) Moderate on repeat-failure scenarios, nothing elsewhere. Haiku cost is about $0.001–0.003 per event (internal per-call cost).
- **[measured, indirect] Measure negative transfer, not just gains.** VibeMemBench and Evo-Memory both show memory arms below no-memory. Every negative-memory change needs a neutral control set (tasks where no rejection applies) to catch over-warning, and a placebo arm (AMB design).

### Gaps
- No published re-proposal-rate measurement for any coding-agent memory system.
- No experiment isolates the effect of "do not X" vs positively framed constraints in coding agents. The priming result covers one 7B model on a one-word task.
- AMB has no results yet. LongMemEval-V2's per-category (gotchas) numbers were only available secondhand.
- Evo-Memory's failure-vs-success effect has no same-table control; the comparison above is the fetcher's.
- No source quantifies how often a rejected approach gets re-proposed in real multi-session coding without memory. This base rate is needed to size the effect.

---

## 3. Learning from use: logging which items were opened, cited, ignored or corrected, and updating ranking or injection

### Takeaway
"Learn which memories are useful" has real but modest evidence:
- MemRL's utility-ranked retrieval beats similarity-only retrieval. On BigCodeBench, similarity-only RAG (0.475) fell below no memory (0.485), while MemRL reached 0.595 in runtime learning. Its frozen-memory transfer gain is smaller: 0.485 → 0.508.
- Memento's learned case retrieval beats cosine retrieval by about 0.6–1 point.
- MemOp's validated memory beats unvalidated memory, and unvalidated memory models lowered SWE-bench success by up to 6 points.
- ACE's helpful/harmful counters drive large AppWorld gains, but degrade when feedback is absent.

Products put the same idea into practice: Copilot memory voting with a TTL that "retrieval alone" does not reset; Cursor Bugbot's learned rules from reactions and replies; Claude Code auto memory's `feedback` type. RL-trained memory managers (Memory-R1, Mem-α) are not buildable on a local CPU stack. Decay (Ebbinghaus/FSRS) has no controlled evidence for agent memory; ACT-R's base-level activation is the principled, cheap ranking prior.

### Cited Findings
**3a. Utility-ranked retrieval (MemRL, arXiv 2601.03192)**
- **Storage:** memories are Intent–Experience–Utility triplets.
- **Update rule:** after each reward, only the memories actually injected are updated: Q ← Q + α(r − Q), with r in [−1, 1] (a Monte-Carlo-style rule).
- **Two-phase retrieval:** a cosine filter with a sparsity threshold δ and top-k1, then score = (1−λ)·z(sim) + λ·z(Q). λ = 0.5 was best: pure similarity "plateaus" because it cannot filter "functional distractors", and λ → 1 is volatile. k1/k2 = 5/3 was best on HLE.
- **Runtime learning (Last-epoch / Cumulative success rate):**
  - BigCodeBench: no memory 0.485; RAG 0.475 / 0.483; Mem0 0.487 / 0.495; MemP 0.578 / 0.602; MemRL 0.595 / 0.627.
  - Average over 5 benchmarks: no memory 0.631; RAG 0.679 / 0.699; MemP 0.736 / 0.760; MemRL 0.772 / 0.798 (+3.8% CSR over MemP).
- **Transfer (frozen memory):** BigCodeBench 0.485 → 0.508; average 0.709 → 0.794.
- **Stability:** forgetting rate 0.041 vs MemP 0.051. Q correlates with success (r = 0.861): success is 21.5% in the lowest-Q bin and 88.1% in the highest.
- **Caveats from the fetch:** backbones per benchmark (GPT-4o for BigCodeBench, GPT-4o-mini, GPT-5-mini, Gemini-3-pro) were "inferred from column layout"; the cost/latency appendix was not read; α and δ values were not visible.
— [MemRL](https://arxiv.org/html/2601.03192v2); code [memtensor/memrl](https://github.com/memtensor/memrl)

**3b. Learned case retrieval (Memento, arXiv 2508.16153)**
- **Two retrieval modes:** non-parametric (SimCSE cosine) vs parametric (a 2-layer MLP Q-function trained with single-step binary cross-entropy on the case reward, "avoids non-stationary targets"). The LLM is never updated.
- **DeepResearcher, iterations 1–5:** no CBR 78.65 → 84.47; non-parametric 79.84 → 84.85; parametric 80.46 → 85.44. The metric's units are not stated.
- **With vs without CBR:** DeepResearcher average F1 59.9 → 66.6 (PM 72.2 → 80.4); HLE PM 17.4 → 24.4.
- **GAIA:** 87.88% validation, 79.40% test.
- **Out of distribution:** the paper claims "4.7% to 9.6%" absolute; the table shows +8.6 to +9.6 PM, and 4.7 does not appear.
— [Memento](https://arxiv.org/html/2508.16153v2)

**3c. RL-trained memory managers**
- **Memory-R1:**
  - A Memory Manager (ADD/UPDATE/DELETE/NOOP) and an Answer Agent, trained with PPO/GRPO on an outcome reward from downstream QA, using "only 152 training QA pairs" — [ACL 2026 PDF](https://aclanthology.org/2026.acl-long.583.pdf); [arXiv](https://arxiv.org/html/2508.19828v4)
  - LoCoMo J 45.68 (LLaMA-3.1-8B) and 53.30 (Qwen-2.5-7B) — [Memory-R1](https://arxiv.org/html/2508.19828) (prior notes)
  - "+68.9% F1 over Mem0" — [Moonlight review](https://www.themoonlight.io/review/memory-r1-enhancing-large-language-model-agents-to-manage-and-utilize-memories-via-reinforcement-learning) (secondary)
- **Mem-α:**
  - **Memory:** a core summary (512 tokens, update only), plus semantic and episodic lists (insert/update/delete).
  - **Reward:** QA correctness + tool-format + β·compression + γ·memory-content (β = 0.05; γ is reported as 1 and as 0.1 in different sections). Trained on 562 RL instances of at most 30k tokens.
  - **Validation average:** Mem-α (Qwen3-4B) 0.642 with 7.9K memory, vs base Qwen3-4B 0.389 and gpt-4.1-mini 0.517 in the same framework, long-context Qwen3-32B 0.588, RAG-Top2 0.567.
  - **MemoryAgentBench:** 0.592 vs RAG-Top2 0.502 and long-context 0.461; Multi-Doc (up to 474K tokens) 0.680 vs 0.450 RAG.
  - **Ablation:** without the content reward, 0.543 (validation) and 0.445 (MemoryAgentBench).
  — [Mem-α](https://arxiv.org/html/2509.25911v1)

**3d. Validated memory (MemOp, arXiv 2606.05646, Neubig and Xingyao Wang co-authors)**
- **Validation loop:** for each trajectory, N_M = 4 candidate memories are generated. The agent is re-run with each one and compared with a no-memory run on 10 metrics. A candidate is accepted only if "∀i: Δ_i ≥ 0 ∧ ∃i: Δ_i > 0". The accepted and rejected candidates then train a small memory model (SFT, then RL).
- **Results** (100 held-out SWE-bench Verified tasks, avg@4, Devstral-Small-2507):
  - no memory 39.25;
  - Claude-4-Sonnet reflection 41.25 (+2.00);
  - MemOp Qwen2.5-7B (fine-tuned) 44.50 (+5.25).
- **Qwen3-Coder-30B-A3B:** 33.75 → 36.00.
- **Unvalidated memory models:** non-fine-tuned memory models reduced success by up to −4.50 (single-episode) and −6.00 (cross-episode). This is not a clean validation on/off ablation.
- **Cost:** cost per resolved instance fell 17.77% (Devstral).
- **Not visible in the fetched text:** the comparison with AWM, ReasoningBank and SWE-Exp.
— [MemOp](https://arxiv.org/html/2606.05646)

**3e. Counter-based evolving playbooks**
- **ACE (Agentic Context Engineering, ICLR 2026):**
  - **Loop:** a Generator flags which playbook bullets were "useful or misleading". Each bullet has an ID and **helpful/harmful counters**. A Reflector extracts lessons, and a Curator emits small "delta" entries merged by non-LLM logic, with embedding-based dedupe.
  - **AppWorld (DeepSeek-V3.1):** ReAct 42.4; offline ACE 59.4 (+17.0); offline ACE without labels 57.2; online ACE without labels 56.1, or 59.5 with offline warmup; Dynamic Cheatsheet online 51.9.
  - **No feedback, no gain:** online ACE without ground truth on FiNER scored 67.3 (−3.4), as context "can be polluted by spurious or misleading signals".
  - **Efficiency:** latency −82.3% vs GEPA (offline) and −91.5% vs DC (online).
  — [ACE](https://arxiv.org/html/2510.04618v1)
- **Dynamic Cheatsheet:** a self-curated memory of concise, transferable snippets. GPT-4o's Game of 24 went from 10% to 99% (DC-RS, after it found and reused a Python solution); Claude 3.5 Sonnet's AIME 2024 rose by 27 points and AIME 2025 by 30 (DC-Cu) — [arXiv 2504.07952](https://arxiv.org/abs/2504.07952); [EACL 2026 PDF](https://preview.aclanthology.org/ingest-eacl/2026.eacl-long.333.pdf). In Evo-Memory's multi-turn streams, the DC variants were about level with the plain-history baseline (Claude 3.7: DC-RS 0.50 vs History 0.49 vs ReMem 0.78) — [Evo-Memory](https://arxiv.org/html/2511.20857v1)

**3f. Product feedback loops**
- **Copilot Memory:**
  - A hidden voting system upvotes validated memories and downvotes wrong or outdated ones; memories downvoted past a threshold "stop being used".
  - Default expiry is 90 days from creation. "Upvoting resets the period; Retrieval alone does not". Orgs can set 7–180 days. The launch changelog said 28 days.
  — [GitHub docs](https://docs.github.com/en/copilot/concepts/agents/copilot-memory); [changelog](https://github.blog/changelog/2026-01-15-agentic-memory-for-github-copilot-is-in-public-preview/) (prior notes)
- **Cursor Bugbot learned rules** (blog of Apr 8, 2026) — [Cursor blog](https://cursor.com/blog/bugbot-learning):
  - **Signals:** downvote reactions, developer replies explaining errors, and human reviewer comments flagging issues Bugbot missed. These become candidate rules, evaluated against incoming PRs, promoted to active as signal accumulates, and disabled after "consistent negative signal".
  - **Adoption:** over 110,000 repos with learning enabled; over 44,000 learned rules.
  - **Resolution rate:** 52% at the July 2025 launch vs 78.13% across 50,310 PRs now (LLM judge, public repos). This is **not isolated** to learned rules; it is attributed to offline experiments and live learning together.
- **Claude Code auto memory:** saves four types: `user`, `feedback` ("corrections you give Claude and approaches you confirm"), `project` and `reference`. It "decides what's worth remembering based on whether the information would be useful in a future conversation", and skips anything derivable from the code — [Claude Code memory docs](https://code.claude.com/docs/en/memory); [glossary](https://code.claude.com/docs/en/glossary)
- **Devin:** suggests Knowledge items from chat feedback, for the user to edit or dismiss — [Devin docs](https://docs.devin.ai/product-guides/knowledge) (prior notes)

**3g. Learning from user edits (PRELUDE/CIPHER, NeurIPS 2024, Microsoft Research)**
- An LLM infers a textual preference from each user edit. At generation time it retrieves the inferred preferences of the k nearest past contexts and aggregates them. The learned preference is readable and editable.
- With a GPT-4 simulated user on summarisation and email writing, it achieved the lowest edit-distance cost of the methods compared, with shorter prompts than replaying raw edits — [Microsoft Research](https://www.microsoft.com/en-us/research/publication/aligning-llm-agents-by-learning-latent-preference-from-user-edits/); [NeurIPS poster](https://neurips.cc/virtual/2024/poster/96078)
- A review reports 31% (summarisation) and 73% (email) lower edit cost vs no learning — [Moonlight review](https://www.themoonlight.io/tw/review/aligning-llm-agents-by-learning-latent-preference-from-user-edits) (secondary)

**3h. Online learning-to-rank and bandits**
- **Joachims, Swaminathan, Schnabel (WSDM 2017 best paper):** clicks are position-biased. Inverse-propensity-weighted learning (Propensity SVM-Rank, with click models as propensity estimators) gives unbiased learning from implicit feedback and works "even in settings where queries do not repeat" — [arXiv 1608.04468](https://arxiv.org/pdf/1608.04468); [MSR page](https://www.microsoft.com/en-us/research/?p=398159). An online interleaving test reportedly gave the propensity ranker 48 of 60 wins (p = 0.006) — [review](https://liner.com/ko/review/unbiased-learningtorank-with-biased-feedback) (secondary)
- **MBA-RAG (COLING 2025):** a multi-armed bandit chooses the retrieval strategy per query, with a reward that penalises extra retrieval steps. It reports SOTA accuracy with about 20% lower retrieval cost (self-reported, no replication) — [arXiv 2412.01572](https://arxiv.org/html/2412.01572v4)

**3i. Decay and reinforcement**
- **MemoryBank:** retention R = e^(−t/S); S += 1 and t resets on each recall. The authors call it "exploratory and highly simplified", and it was never ablated — [arXiv 2305.10250](https://arxiv.org/abs/2305.10250) (prior notes)
- **Generative Agents:** the recency term decays at 0.995 per game hour and was never ablated on its own — [arXiv 2304.03442](https://arxiv.org/abs/2304.03442) (prior notes)
- **MemoryOS:** "heat" = visits + interaction length + recency, and the lowest-heat segments are evicted. Not ablated — [MemoryOS](https://arxiv.org/html/2506.06326) (prior notes)
- **Xiong et al.:** periodic (time-based) deletion lowered scores by up to 4.60; history-based deletion with a strict evaluator ranged from −1.15 to +4.20; a coarse evaluator sometimes hurt — [arXiv 2505.16067](https://arxiv.org/abs/2505.16067) (prior notes)
- **srs-benchmark (human Anki data:** 9,999 collections, about 350M reviews; log loss, lower is better):
  - FSRS-7 0.3370; FSRS-6 0.3460 (AUC 0.7034); FSRS-4.5 0.3625;
  - ACT-R 0.4033 (AUC 0.5225); HLR 0.4694;
  - GRU 0.3328; LSTM 0.3332;
  - constant baseline 0.3945.
  - The page has no SM-2 or Ebbinghaus row.
  — [srs-benchmark](https://github.com/open-spaced-repetition/srs-benchmark)
- **FSRS applied to agent memory:** only open-source projects and blogs, with self-reported or anecdotal claims and no peer-reviewed study — [dev.to](https://dev.to/zanfiel/i-replaced-exponential-decay-with-spaced-repetition-in-my-ai-memory-server-51dc); [FSRS memory MCP](https://mcpmarket.com/server/fsrs-memory)
- **ACT-R base-level activation:** B = ln(Σ_k (t − t_k)^(−d)), with d = 0.5, rewards both recency and frequency of use — [pensyve-core implementation](https://docs.rs/crate/pensyve-core/1.2.0/source/src/activation.rs)
  - A practitioner policy counts only use, not retrieval, as reinforcement: "retrieval is cheap and noisy; use is the agent voting with its behavior" — [dev.to](https://dev.to/futhgar/eviction-without-deletion-running-an-act-r-decay-policy-for-agent-memory-36hi)
  - A HAI '25 paper (Honda et al.) reportedly combines ACT-R activation with cosine similarity; not retrieved — [teaparty docs](https://dlewissandy.github.io/teaparty/systems/human-proxy/act-r/memory/)
- **Rational analysis (Anderson & Schooler 1991):** memory availability tracks the frequency, recency and pattern of prior exposures; the probability that an item will be needed falls as a power function of time since last use (environmental data: NYT headlines, parental speech, email) — [Psychological Science](https://www.psychologicalscience.org/journals/psychological-science/j.1467-9280.1991.tb00174.x/); [PDF](https://dyurovsky.github.io/learning-humans-machines/class/13-class/papers/anderson1991.pdf). A fit with 99% of variance explained for NYT data is reported by a citing paper — [eScholarship](https://escholarship.org/content/qt36m7n8m3/qt36m7n8m3.pdf?t=sh6g8l) (secondary; that this URL carries the claim is not confirmed)

### Inferences
- **[measured] Similarity-only retrieval of experience can be worse than nothing on code tasks** (MemRL BigCodeBench: RAG 0.475 < no memory 0.485), while utility re-ranking among similar candidates helps. But MemRL's big gains are runtime learning over repeated epochs of the same task pool, which is close to retry memory. The cross-task transfer gain on BigCodeBench is +2.3 pts. Expect single digits.
- **[measured] Validation beats generation.** MemOp: unvalidated memory −4.5 to −6.0, validated +2 to +5.25. Xiong: strict addition +15–25. The most valuable "learning from use" signal for CORTEX is probably negative: which records keep getting shown and never used, or are contradicted.
- **[measured] Feedback quality bounds self-improvement.** ACE without ground truth: −3.4 on FiNER; DC without labels: −3.7. Implicit signals such as "Claude ignored the item" are noisy, so they should adjust ordering slightly, never delete.
- **[speculative] RL-trained managers (Memory-R1, Mem-α, MemOp's fine-tuned memory model, Memento's learned Q-network) are out of scope** on an Intel CPU with Haiku (Haiku cannot be fine-tuned). What transfers:
  - MemRL's update rule, used as a per-record counter;
  - MemRL's two-phase "filter by relevance, then rank by utility" design;
  - Mem-α's and MemOp's reward designs, used as an offline evaluator of record classes;
  - Copilot's rule: reinforce on use, not on retrieval.
- **U1. Usage log + utility re-rank [hypothesis]**
  - (c) Build:
    - **Log:** a script-owned `memory/.cache/usage.jsonl` with `{ts, session, item_id, channel: inject|search|pretool|rule, position, event}`, where event is one of shown, opened, cited, ignored, contradicted.
    - **Event detection:**
      - shown = listed in an injection or search output;
      - opened = `memory_open` or a Read of the cited archive lines;
      - cited = the `(id8 Ln)` pointer appears in assistant text or tool input; the guard already adds these tags;
      - ignored = shown but neither opened nor cited by the end of the turn;
      - contradicted = see U2.
    - **Utility:** Beta-Bernoulli, u = (1 + cited + 0.5·opened) / (2 + shown_IPS). Position bias is corrected by inverse propensity, with propensities estimated by randomising the order of the injection block in about 10% of turns.
    - **Ranking:** final = RRF(BM25, embeddings) + λ·z(u), applied only among candidates above the relevance cut (MemRL's two phases). λ is chosen on the tuning sets only (dev 64 + bb19) and then frozen.
    - **Exceptions:** current decisions and rejections are never demoted below the cut, because they are constraints. Utility orders items within a type.
  - (d) Test:
    - **Offline replay:** collect usage events from existing eval transcripts (`run_eval` stream-json), learn u on the earlier chats, evaluate `eval_retrieval.py` strict ±3 recall at a fixed char budget on the pre-registered test sets (D-shop 90, D-hack 81).
    - **Online:** team-draft interleaving of two rankers inside the injection block across eval runs, credited by cited and opened events.
    - **Pre-register:** at least +2 pts strict recall at equal chars, or at least −15% chars at equal recall.
  - (e) Expected gain: small, +1–3 recall points, mostly from demoting chronically ignored items, which cuts context bloat. Cost: negligible CPU. Risk: rich-get-richer feedback, which IPS and exploration mitigate.
- **U2. Correction-triggered learning (CIPHER-style) [hypothesis]**
  - (c) Build: the UserPromptSubmit pre-filter detects correction markers ("no,", "that's wrong", "we decided", "I said", "instead"). It marks the items shown or cited in the previous assistant turn as `contradicted?` and enqueues a Haiku job that does two things:
    - writes a `preference` or `decision` record stating the corrected behaviour (CIPHER: infer the latent preference from the edit or correction);
    - labels whether the shown memory caused the error. If so, it lowers that item's utility, or proposes a supersession.
  - (d) Test: a scripted multi-chat scenario where the user corrects a default in chat 1 (e.g. "pnpm not npm") and chats 2–6 invite the default. Metric: the **repeat-correction rate**, i.e. later chats where the same correction had to be repeated (judge-free grep for `npm`). Arms: none, Claude Code auto memory only, CORTEX, CORTEX+U2. Pre-register at least a 50% relative reduction vs CORTEX.
  - (e) Probably the highest-value learning-from-use signal, because user corrections are explicit, rare and high-precision. Cost: one Haiku call per correction.
- **U3. ACT-R base-level prior, never a filter [hypothesis]**
  - (c) Build: B = ln Σ (Δt_j)^(−0.5) over **use** events (cited, opened, confirmed), with Δt in days. Add it as a small ranking feature. Never hide or delete records by age; Xiong's periodic deletion was −0.06 to −4.60. FSRS adds nothing for agent memory: there is no "review/lapse" event that maps cleanly onto it, and its benchmark advantage over ACT-R is on human flashcard recall (log loss 0.346 vs 0.403), which is a different prediction target.
  - (d) Test: ablation on the tuning sets; the knowledge-update / current-state-after-churn questions must improve, with no loss on stable-decision questions.
  - (e) Small, and mainly a tie-breaker. Cost: negligible.
- **U4. Bandit over injection policies [hypothesis]**
  - (c) Build: arms are injection policies (silent; records only; records + 1 passage window; rejection-first only), contexts are prompt classes (chit-chat, question, task, code-edit request). Thompson sampling with Beta posteriors on a reward from implicit use (cited or opened, no correction in the next prompt) minus a char cost. MBA-RAG-style, but local.
  - (d) Test: chars per task and RPR on the proactive set vs the fixed policy; the bandit must not lose more than 2 pts of CA.
  - (e) Mainly context savings. [speculative]

### Gaps
- No study measures learning-from-use (utility re-ranking) for coding-agent project memory specifically. MemRL's code result is BigCodeBench, a function-level benchmark.
- The Joachims interleaving result (48/60), the CIPHER 31%/73% figures and Memory-R1's +68.9% F1 are secondary.
- No source gives the precision of "ignored" as a negative signal for LLM agents. It may simply mean the agent already knew.
- Bugbot's learned-rules contribution is not separated from other improvements, and Copilot's voting thresholds are undocumented.
- No controlled study isolates time decay on factual or agent-memory accuracy in either direction (repeated from prior notes; still true).

---

## 4. Self-editing and self-organising memory (MemGPT/Letta, A-MEM, Mem0, Zep/Graphiti, conflict resolution, forgetting) and the "alive" property: what is measured, what is hype

### Takeaway
Self-editing is mostly measured end to end on conversational QA (LoCoMo, LongMemEval), never per operation:
- No vendor publishes accuracy for its ADD/UPDATE/DELETE decisions (Mem0) or for its invalidations (Zep/Graphiti).
- Where per-operation behaviour was measured independently, update handling is poor: HaluMem found Mem0 omitted 74% and 98.5% of updates.
- The selective-forgetting competency is weak for every system tested (MemoryAgentBench).
- The best-supported components are A-MEM's links (most of its ablation gain) and append-only invalidation with validity times (Graphiti).
- The failure modes are documented: monolithic rewrites collapse (ACE's 18,282 → 122 tokens), deletes destroy history, and false supersession silently hides valid memory.

"Alive" is a marketing word unless it is operationalised. Measurable versions are below.

### Cited Findings
**4a. MemGPT/Letta**
- **MemGPT design:** a small editable "working context" and a FIFO message queue stay in context; recall storage keeps the full raw message history; archival storage is vector-searched; the LLM pages data through function calls.
- **MemGPT result:** DMR with GPT-4 rose from 32.1% to 92.5% against a recursive-summary baseline. The benchmark is saturated (full conversation scores 94.4–98.0%).
- **Sleep-time compute** (Letta authors with UC Berkeley): precomputing over a persistent context cuts test-time compute about 5× at equal accuracy, gives up to +13% (GSM-Symbolic) and +18% (AIME), and cuts cost per query 2.5× across related queries. The gain correlates with how predictable the query is from the context.
- **Filesystem agent:** Letta's agent with file tools scored 74.0% on LoCoMo vs Mem0's reported 68.5%. The file was also embedded, so this was not pure grep.
— [MemGPT](https://arxiv.org/html/2310.08560); [Sleep-time paper](https://arxiv.org/abs/2504.13171); [Letta blog](https://www.letta.com/blog/benchmarking-ai-agent-memory) (prior notes)

**4b. A-MEM (Zettelkasten notes, link generation, memory evolution)**
- An LLM approves links to the new note from its top-10 embedding neighbours, and "evolution" rewrites those neighbours' context, keywords and tags.
- Ablation (GPT-4o-mini, F1; multi-hop / temporal / single-hop under A-MEM's own labels):

  | Variant | Multi-hop | Temporal | Single-hop |
  |---|---|---|---|
  | No links, no evolution | 9.65 | 24.55 | 13.28 |
  | Links, no evolution | 21.35 | 31.24 | 39.17 |
  | Full A-MEM | 27.02 | 45.85 | 44.65 |

  Links contribute most.
- Competitor re-runs are lower: Mem0's run gives A-Mem* J 48.38, and MemoryOS's run counts 13.0 LLM calls per response.
- Category labels are inconsistent across papers.
— [A-MEM](https://arxiv.org/html/2502.12110); [Mem0 paper](https://arxiv.org/html/2504.19413); [MemoryOS](https://arxiv.org/html/2506.06326) (prior notes)

**4c. Mem0 (ADD/UPDATE/DELETE/NOOP)**
- **Write path:** each candidate fact is reconciled against its 10 most similar memories by one LLM tool call. Mem0g marks conflicting graph edges invalid instead of deleting them.
- **Mem0's own table:** full context (72.90 J) beats Mem0 (66.88) and Mem0g (68.44). Mem0 publishes no accuracy for its update decisions — [Mem0 paper](https://arxiv.org/abs/2504.19413) (prior notes)
- **HaluMem (MemOS-affiliated authors):** Mem0 extraction recall 42.91% (Medium) and 3.23% (Long); updates correct 25.50% / 1.45%; update omission 74.02% / 98.51% — [HaluMem](https://arxiv.org/html/2511.03506) (prior notes)
- **Memory-R1's motivating case:** a vanilla manager turns "adopted a second dog" into DELETE+ADD, overwriting the original memory, while the trained manager issues a single UPDATE — [Memory-R1](https://arxiv.org/html/2508.19828v4)

**4d. Zep/Graphiti (bi-temporal invalidation)**
- Edges carry `t_valid`/`t_invalid` (event time) and `t′_created`/`t′_expired` (ingestion time). An LLM compares each new edge with related edges, and when two contradict and overlap in time, the old edge's `t_invalid` is set to the new edge's `t_valid` — [Zep paper](https://arxiv.org/html/2501.13956) (prior notes)
- Graphiti's dedupe prompt: "never mark facts as duplicates when numbers, dates or key qualifiers differ" — [dedupe_edges.py](https://raw.githubusercontent.com/getzep/graphiti/main/graphiti_core/prompts/dedupe_edges.py) (prior notes)
- No published accuracy for invalidation (prior notes).

**4e. Forgetting, consolidation and pruning evidence**
- **MemoryAgentBench "Selective Forgetting"** (newer facts must override older ones): Mem0 scores 18.0 / 2.0, and every system is weak. BM25 over raw chunks scores 60.5 on accurate retrieval — [MemoryAgentBench](https://arxiv.org/html/2507.05257) (prior notes)
- **ACE "context collapse":** a monolithic context rewrite on AppWorld shrank 18,282 tokens to 122, and accuracy fell from 66.7 to 57.1, below the 63.7 no-adaptation baseline. "Brevity bias": iterative optimisation converges on generic instructions. ACE's fix is itemised delta updates with counters — [ACE](https://arxiv.org/html/2510.04618v1)
- **Evo-Memory ReMem pruning rates:** 36.8% (GPQA) and 17.5% / 10.8% (AIME sets). The authors say the link between task diversity and selectivity "warrants further investigation" — [Evo-Memory](https://arxiv.org/html/2511.20857v1)
- **AutoManual:** a Consolidator merges or deletes rules when they exceed 12 — [AutoManual](https://arxiv.org/html/2405.16247v4)
- **Copilot "self-healing":** memories planted to contradict the code were caught and corrected at verification. No numbers are given — [GitHub blog](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/) (prior notes)
- **CoALA:** modifying and deleting memory are "understudied in recent language agents" — [CoALA](https://ar5iv.labs.arxiv.org/html/2309.02427)

**4f. "Self-improving/alive" claims vs evidence**
- Measured self-improvement on fixed task streams exists:
  - ACE +17.0 on AppWorld;
  - Evo-Memory ReMem, e.g. Claude 3.7 multi-turn success 0.24 baseline → 0.78;
  - MemRL +3.8% over MemP;
  - MemOp +2 to +5.25 on SWE-bench Verified.
  — [ACE](https://arxiv.org/html/2510.04618v1); [Evo-Memory](https://arxiv.org/html/2511.20857v1); [MemRL](https://arxiv.org/html/2601.03192v2); [MemOp](https://arxiv.org/html/2606.05646)
- Product claims are not isolated: Bugbot's 52% → 78.13% mixes offline work with learned rules — [Cursor blog](https://cursor.com/blog/bugbot-learning). Copilot's +7 pp is a vendor A/B of memory as a whole — [GitHub blog](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)

### Inferences
- **[measured] Append-only plus validity intervals beats in-place rewrite.** Evidence: DELETE destroys history, HaluMem's update omissions, and ACE's collapse under monolithic rewriting. CORTEX's `supersedes`/`valid_to` design is on the right side. The open risk is the **false-supersession rate** of the Haiku conflict judge, which nobody publishes.
- **[measured] Links and neighbourhood expansion carry most of the "self-organising" benefit in A-MEM, but CORTEX's own graph (PPR) measured +0 on held-out questions at 2× latency** (internal, PROGRESS.md). So run link evolution in the background as **index keys**, not as a graph re-ranker.
- **[speculative] Operational definition of "alive", to replace the word in claims:**
  - (1) **Trigger coverage:** the share of constraint-relevant actions that receive the right record unasked (section 1).
  - (2) **Staleness latency:** after a decision changes, how many prompts or chats pass until injections and search reflect the new state. Target 0–1.
  - (3) **Use-responsiveness:** an item's rank moves after k confirmations or contradictions (section 3).
  - (4) **Re-proposal trend:** RPR across a chronological chat stream should fall, not stay flat.
  - (5) **Negative-transfer bound:** the no-applicable-memory control set loses at most 2 pts.

  A claim of "self-improving" without (2), (4) and (5) on a fixed stream is hype.
- **S1. Churn stream eval for staleness and false supersession [hypothesis/test]**
  - (c) Build: extend the synthetic generator (`tests/tools/`) into a 20–30-chat stream where 5 decisions flip 2–3 times (including a reversal back to a previously rejected option), plus interleaved "near-miss" statements that should coexist, not supersede.
  - (d) Test:
    - staleness latency per flip;
    - false-supersession rate, measured on a hand-labelled sample of 50 judge decisions;
    - the re-proposal trend;
    - "current state after churn" questions.
    - Pre-register: false supersession at most 5%, staleness latency at most 1 chat.
  - (e) Mainly a reliability gain. It guards the failure mode that hides valid memory silently. Cost: about 30 Haiku judge calls per stream.
- **S2. Counters, not rewrites (ACE-style) [hypothesis]**
  - (c) Build: add `helpful`/`harmful` counters to records, derived from U1 events. Background consolidation, Generative-Agents/AutoManual-style, runs when a subject exceeds N current records and re-renders the subject page (entities.md); it never deletes records. Copilot-style verify-at-use: when an injected record cites a code file that changed or vanished (CORTEX's `verify` already detects this), label it "stale?" in the injection instead of asserting it.
  - (d) Test: the injection's stale-claim rate on a corpus with planted code changes after decisions; staleness latency.
  - (e) Small accuracy effect, but it prevents confidently wrong injections. Cost: CPU only, plus a git stat.
- **[speculative] Graphiti's contradiction criteria in the judge prompt** (cannot both be true; explicit termination evidence; never a contradiction from recency alone; numbers or dates differing are never duplicates; compare `valid_from`, not ingestion order). This is still listed as not applied in the prior notes and is the cheapest fix for false supersession.

### Gaps
- No published per-operation accuracy for Mem0's update decisions, Mem0g's resolver, Zep/Graphiti's invalidation, or A-MEM's evolution.
- No independent replication of A-MEM's evolution gain.
- No benchmark of "alive" behaviour (staleness latency, re-proposal trend) exists. These metrics are proposed here, not taken from the literature.
- Letta's current sleep-time agent product behaviour (what it edits, how often) was not read; only the paper was.

---

## 5. Predictive and surprise-driven memory: prefetching from the task or plan, and novelty/prediction-error gating of storage

### Takeaway
Anticipation has two measured forms:
- **Query-time anticipation:** FLARE retrieves with a draft of the next sentence when confidence is low.
- **Pre-computation:** sleep-time compute pays off in proportion to how predictable the queries are.

Two more data points:
- Benchmarks for proactive agents show models are weak at anticipating needs (ProactiveBench: 66.47% F1 after fine-tuning).
- Agentic search over raw history beats one-shot RAG (LongMemEval-V2, 69.9–74.9% vs 42.8–58.6%). It takes 4–7× the latency of the AgentRunbook-R RAG pipeline (108–177 s vs 26.9 s) and about three orders of magnitude more than plain RAG (0.1 s).

Surprise gating has encouraging but self-reported evidence:
- EM-LLM's surprise segmentation: +4.3% relative over InfLLM on LongBench.
- Nemori's predict-then-store-the-gap: +0.07 to +0.10 judge score on LoCoMo over direct extraction, in a semantic-only ablation.
- Neuroscience supports prediction-error-driven encoding, with outcome-dependent direction.

For coding agents the cheapest, most reliable surprise signals are external: test failures, tool errors, reverts and user corrections.

### Cited Findings
**5a. Anticipatory retrieval from the next step (FLARE, EMNLP 2023)**
- FLARE drafts the next sentence, retrieves only when the draft contains low-probability tokens, uses the draft as the query, and regenerates. It was "superior or competitive" on 4 long-form knowledge-intensive tasks — [arXiv 2305.06983](https://arxiv.org/abs/2305.06983v2); [EMNLP 2023](https://preview.aclanthology.org/setup/2023.emnlp-main.495)

**5b. Pre-computation before the query (sleep-time compute)**
- About 5× less test-time compute at equal accuracy; up to +13% / +18%; 2.5× lower cost per query across related queries. The gain correlates with query predictability — [arXiv 2504.13171](https://arxiv.org/abs/2504.13171) (prior notes)

**5c. Prefetch ceilings and agentic search**
- AMB's `recall_prefetch` arm "runs retrieval in the harness with the task prompt already in hand, which is the ceiling the live arm is trying to reach". No results are published — [AMB page](https://gde05-agent-memory-bench.static.hf.space/index.html)
- **LongMemEval-V2:** coding-agent methods that search stored trajectory files (Codex 69.9% at 177.2 s; AgentRunbook-C 74.9% at 108.3 s) beat RAG (42.8% at 0.1 s; with notes 51.0% at 0.2 s; AgentRunbook-R 58.6% at 26.9 s). No retrieval scores 1.3% — [project page](https://xiaowu0162.github.io/longmemeval-v2/)

**5d. Proactive-agent benchmarks**
- **ProactiveBench** (ICLR 2025): 6,790 events from coding, writing and daily life. A fine-tuned Qwen2-7B reached 66.47% F1 at proactively offering help (LLaMA-3.1-8B baseline 55.06%). Scoring used a reward model with 91.80% F1 agreement with human accept/reject labels — [arXiv 2410.12361](https://arxiv.org/html/2410.12361v3); [ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/75c37811e830bf029584b1c6fac17726-Abstract-Conference.html) (via search summary of these pages)
- **ProAgentBench:** built from real workflow logs. Reports that context and long-term memory improve need-prediction accuracy, and that real training data beats synthetic — [arXiv 2602.04482](https://arxiv.org/html/2602.04482v1) (search summary)
- **PROBE:** 1,000 samples of hidden bottlenecks in workplace data; state-of-the-art models "struggle" — [arXiv 2510.19771](https://arxiv.org/html/2510.19771v1) (search summary)

**5e. Next-change prediction in IDEs**
- ROSE's top-3 suggestions contain a correct location 64% of the time (ICSE 2004) or over 70% (TSE 2005, eight projects). Mylyn's DOI model surfaces task-relevant elements from selection and edit history. See section 1f — [ROSE ICSE 2004](https://www.st.cs.uni-saarland.de/papers/icse2004); [Mylyn FSE paper](https://www.st.cs.uni-saarland.de/edu/softmine2007/Papers/mylar.pdf)

**5f. Surprise and novelty gating**
- **EM-LLM (ICLR 2025):** event boundaries come from the model's surprise and are then refined by a graph criterion (cohesion within events, separation between them). Retrieval is two-stage: similarity plus temporally contiguous events. Reported +4.3% overall relative improvement over InfLLM on LongBench (v1 abstract); the README claims retrieval across 10M tokens — [arXiv 2407.09450](https://arxiv.org/abs/2407.09450); [GitHub](https://github.com/em-llm/EM-LLM-model)
- **Titans (Google):** a neural memory updated by "surprise", the gradient of the associative-memory loss on the input, with momentum carrying past surprise and a forgetting gate (weight decay). Reported to beat Transformers and linear recurrent models and to scale beyond 2M tokens in needle tasks (secondary). It is parametric, so it does not transfer directly — [arXiv 2501.00663](https://arxiv.org/pdf/2501.00663v1); [Graphcore summary](https://graphcore-research.github.io/titans)
- **Nemori (predict-calibrate):**
  - **Method:** retrieve relevant semantic memories, predict the new episode's content, compare with the original conversation, and distil only "new or surprising information the existing knowledge failed to predict" into semantic memory. Episodes are also stored in full.
  - **LoCoMo (LLM judge):** Nemori 0.744 vs full context 0.723 (gpt-4o-mini); 0.794 vs 0.806 (gpt-4.1-mini). Mem0 0.613 / 0.663; Zep 0.585 / 0.616.
  - **LongMemEval-S:** 64.2% vs full context 55.0% (gpt-4o-mini), using 3.7–4.8K vs 101K tokens.
  - **Ablation (semantic-only variants):** direct extraction 0.518 vs predict-calibrate 0.615 (gpt-4o-mini); 0.623 vs 0.696 (gpt-4.1-mini).
  - **Caveats:** construction cost is not reported; the judge is gpt-4o-mini with no human-agreement check.
  — [Nemori](https://arxiv.org/html/2508.03341v3)
- **Generative Agents:** reflection triggers when the summed LLM-rated importance of recent events exceeds 150, which happened about 2–3 times per simulated day. This is a salience gate for consolidation — [arXiv 2304.03442](https://arxiv.org/abs/2304.03442) (prior notes)

**5g. Neuroscience of prediction error and encoding**
- Prediction errors at encoding predicted later recognition, but the direction depended on whether the participant's prediction was correct — [Pupillo et al. 2023 (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10226026/) (abstract-level)
- A review uses predictive coding (the PIMMS model) to reconcile conflicting findings on novelty and memory — [Quent et al. 2021](https://www.mrc-cbu.cam.ac.uk/wp-content/uploads/www/sites/3/2021/01/QuentEtAl_NLM_21_novelty_review.pdf) (abstract-level)

### Inferences
- **[measured] Whether the agent searches is the cost lever, and prefetch is the cheap substitute.** On LongMemEval-V2, agentic search over raw files is about 16–23 pts more accurate than one-shot RAG but takes 108–186 s per question. CORTEX's internal result is similar: grep+chats .903 vs v8 .797 came from the agent reading raw lines about 2× per question. Prefetching the right raw window at action time aims for most of that accuracy at hook latency. AMB treats harness-side prefetch with the task in hand as the ceiling.
- **P1. Plan-triggered prefetch (FLARE for agents) [hypothesis]**
  - (c) Build: a PostToolUse hook on `TodoWrite` and `ExitPlanMode` (Claude Code's plan tools) queries CORTEX with each todo or plan step as a separate query (multi-query RRF, which already exists). It injects at most 3 items, rejections first, keyed to the steps they constrain: "Step 3 'add Redis cache': Redis rejected 10-12 because ops burden; chosen in-process LRU (r-…)". This uses the agent's own predicted next actions as queries, exactly FLARE's move. On SessionStart, git state (branch name, last commit subject, `git status` files) acts as a second set of predicted needs for the catch-up brief.
  - (d) Test: on the proactive set, **lead time**, the share of tasks where the relevant rejection was in context before the first related Edit or Write; plus RPR, CA and chars. Compare A1 (reactive at edit), P1 (at plan), and both. Pre-register a lead-time increase of at least 20 pts with RPR not worse.
  - (e) Plausibly large for plan-first sessions. Nil when the agent does not plan, which motivates A1 as the backstop. Cost: one search per plan write, about 70 ms per query (internal p50).
- **P2. Sleep-time "constraint cards" [hypothesis]**
  - (c) Build: after Stop, a background job (already spawned for archive and index) renders per-file and per-package constraint cards: current decisions, rejections and lessons for each trigger key, at most 400 chars. A1, A2 and P1 then become dictionary lookups with no BM25 at hook time.
  - (d) Test: hook p95 latency (target ≤ 30 ms), with RPR identical to the live-search version.
  - (e) Purely latency and robustness. Sleep-time's predictability result says this pays off because coding queries ("what was decided or rejected for X") are predictable from the store.
- **G1. Event-driven surprise capture [hypothesis]**
  - (c) Build: high-priority capture when an external prediction error occurs:
    - PostToolUseFailure, or a non-zero test exit right after an agent edit;
    - a git revert or checkout of agent-modified files;
    - a user correction (U2);
    - the agent's plan contradicted by the user ("no, instead…").

    The job writes a `lesson` or `rejection` with the error or correction signature, bypassing the Stop pre-filter's "once per turn" limit. These are cheap, reliable surprise signals; token-level surprise (EM-LLM, Titans) is unavailable through the Claude API.
  - (d) Test: recall of planted failed attempts and corrections in the synthetic stream (did a record get written, with the right line pointer); repeated-failure rate (A4); Haiku calls per chat.
  - (e) Moderate on failure-recurrence tasks. Cost: about 1–3 extra Haiku calls per eventful session.
- **G2. Predict-calibrate extraction (Nemori-lite) [hypothesis]**
  - (c) Build: in backfill and capture, give Haiku the current records for the window's linked subjects first and ask it to output (i) claims not already implied by them, (ii) contradictions, and (iii) nothing else. This also produces supersession candidates directly.
  - (d) Test: on the three corpora, records per chat, duplicate rate (the "Resolved:" near-duplicates noted in PROGRESS.md), `eval_retrieval.py` strict recall on the test sets, and the false-supersession rate (S1). Pre-register: at least 25% fewer records at equal recall (±1 pt).
  - (e) Mainly cost and noise reduction, which matters given VibeMemBench's form-degradation finding. Accuracy gains are uncertain: Nemori's +0.07–0.10 is on LoCoMo's semantic-only variant with an LLM judge.
- **[speculative] Novelty gating by similarity alone** (store only if 1 − max sim to existing records exceeds τ) is what CORTEX's dedupe already does. The new part in G1/G2 is gating on prediction failure, not on dissimilarity. The neuroscience (outcome-dependent effects of prediction error) is a motivation only, not evidence for agents.

### Gaps
- No study measures plan-triggered or tool-triggered prefetch for coding agents. AMB's `recall_prefetch` arm exists but has no results.
- FLARE's per-task numbers were not retrieved, only "superior or competitive on all 4 tasks".
- ProactiveBench, ProAgentBench and Titans figures come from search summaries. EM-LLM's table values were not verified beyond the abstract-level +4.3%.
- No evidence that surprise-gated storage improves downstream coding outcomes. Nemori's evidence is conversational QA.
- The neuroscience sources were read at abstract level only.

---

## 6. Cognitive architectures for agents (CoALA, Soar/ACT-R-inspired declarative/procedural/episodic splits): which pieces transfer to a coding agent

### Takeaway
CoALA's split maps cleanly onto Claude Code plus CORTEX:
- **Working memory:** the context window plus injected reminders.
- **Episodic memory:** the raw chat archive and session logs.
- **Semantic memory:** typed records.
- **Procedural memory:** CLAUDE.md, rules, skills and hook code.

Its strongest transferable advice: learning is a deliberate action, possibly deferred; writing procedural memory is "significantly riskier" than writing episodic or semantic memory; and deleting or modifying memory and learning retrieval are understudied. From ACT-R, two equations transfer cheaply and are already implicit in the best 2026 systems:
- base-level activation (power-law recency × frequency of use) as a ranking prior;
- the delta-rule utility update, which is MemRL's update rule.

Spreading activation (graph PPR) did not help CORTEX on held-out questions.

### Cited Findings
- **CoALA** (Sumers, Yao, Narasimhan, Griffiths; TMLR 2024) — [CoALA](https://ar5iv.labs.arxiv.org/html/2309.02427); [arXiv abstract](https://arxiv.org/abs/2309.02427):
  - **Memories:**
    - working memory is "the central hub connecting different components of a language agent";
    - "Episodic memory stores experience from earlier decision cycles";
    - "Semantic memory stores an agent's knowledge about the world and itself". Reflexion's stored lessons from failed episodes are classed as semantic learning;
    - procedural memory is implicit (LLM weights) or explicit (agent code), and the designer must initialise it.
  - **Actions:** internal actions are retrieval, reasoning and learning ("Learning occurs by writing information to long-term memory"); external actions are grounding.
  - **Decision cycle:** planning (propose, evaluate, select) then execution.
  - **Procedural risk:** writing to procedural memory "is significantly riskier than writing to episodic or semantic memory" because it "can easily introduce bugs". Updating retrieval procedures "is not studied in recent agents". Modifying and deleting memory are "understudied".
  - **Directions:**
    - deciding what to store by reasoning about when it will be useful (stored as metadata);
    - deferred learning as a candidate action;
    - meta-learning better retrieval;
    - new forms of learning and unlearning.
- **ACT-R base-level learning:** B = ln Σ (t − t_k)^(−d), with d = 0.5 — [pensyve-core](https://docs.rs/crate/pensyve-core/1.2.0/source/src/activation.rs)
  - It is grounded in rational analysis: need probability follows power functions of recency and frequency in environmental data — [Anderson & Schooler 1991](https://www.psychologicalscience.org/journals/psychological-science/j.1467-9280.1991.tb00174.x/)
  - A survey page argues a flat vector store lacks ACT-R's spreading activation and forgetting dynamics — [LLM agents survey: cognitive architectures](https://llm-agents-survey.github.io/cognitive-architectures.html) (secondary)
- **ACT-R utility learning:** U_i(n) = U_i(n−1) + α[R_i(n) − U_i(n−1)], with α defaulting to 0.2 and the reward discounted by elapsed time — [Python ACT-R](https://sites.google.com/site/pythonactr/3-sub-symbolic-system/6-simple-utility-learning). A 2024 primer writes the update with a different sign convention — [arXiv 2410.18055](https://arxiv.org/pdf/2410.18055)
- **Memory models on human data:** the ACT-R memory model predicts human flashcard recall worse than FSRS-6 (log loss 0.4033 vs 0.3460; AUC 0.5225 vs 0.7034) — [srs-benchmark](https://github.com/open-spaced-repetition/srs-benchmark)
- **Vendor layering matches CoALA's procedural/semantic split.** Codex: "Treat memories as a helpful recall layer, not as the only source for rules that must always apply" — [Codex docs: Memories](https://learn.chatgpt.com/docs/customization/memories?surface=app) (prior notes). Claude Code: CLAUDE.md holds "Instructions and rules" written by you; auto memory holds "Learnings and patterns" written by Claude — [Claude Code memory docs](https://code.claude.com/docs/en/memory)
- **Internal:** CORTEX's PPR graph re-rank (a spreading-activation analogue) gave held-out strict recall .609 with and without it, at 2× latency, so it is off by default — [tests/PROGRESS.md](../../tests/PROGRESS.md) (internal)

### Inferences
- **[speculative] Mapping and what to change:**
  - **Working memory** = the context plus reminders. CORTEX's lever is *what* enters it and *when* (sections 1 and 5). The re-anchoring at SessionStart(compact) is CoALA's "working memory re-population".
  - **Episodic** = `memory/chats/` plus session logs. Keep it raw. Evidence from prior rounds: the archive was the win.
  - **Semantic** = records. Add AutoManual-style types for negative knowledge (failed-attempt resolved/unresolved) and `revisit_if`.
  - **Procedural** = CLAUDE.md, rules and skills. **Never auto-write it.** CoALA's risk statement and the vendor guidance agree: the recall layer must not carry must-follow rules. CORTEX may *propose* a rules or skill diff when a lesson is confirmed k ≥ 3 times (U1 counters), for the user to approve. A2's script-rendered `paths:` rule files are a deliberate exception: generated views of records, never hand-edited, fully regenerable.
- **[speculative] Decision-cycle placement:** CoALA's "evaluate candidate actions" step maps to Claude Code's PreToolUse. That is the architectural argument for A1/N2: memory as a critic of the proposed action, not only as an input to the prompt.
- **C1. ACT-R equations as cheap ranking features [hypothesis]**
  - (c) Build: base-level activation from use events (U3), plus the delta-rule utility (U1's update with α ≈ 0.2), combined as relevance-gated tie-breakers. No graph spreading activation (measured +0 internally).
  - (d) Test: the same pre-registered tuning/test protocol as U1/U3.
  - (e) Small. The value is principled defaults instead of tuned magic numbers.
- **C2. Deferred, deliberate learning [hypothesis]**
  - (c) Build: keep `memory_record` as the explicit learning action and the Stop/background capture as deferred learning (CoALA). Add CoALA's "store when it will be useful" as metadata: Haiku writes a `useful_when` trigger (files, commands, plan keywords) at capture time. These are the trigger keys that A1, A2 and P1 need.
  - (d) Test: trigger recall and precision of Haiku-written `useful_when` keys vs regex-extracted keys on the edit-time task family.
  - (e) Enabling infrastructure for sections 1 and 5. Cost: a few dozen output tokens per record.
- **[speculative] Soar-style impasse-driven learning** (learn when stuck) is conceptually what G1 does with external failure signals. No Soar-specific evidence was gathered here.

### Gaps
- Soar's mechanisms (chunking from impasses, episodic and semantic memory modules) and the "Standard Model of the Mind" were not researched in this pass. CoALA is the cited bridge.
- No study evaluates an ACT-R-activation memory for LLM coding agents. The HAI '25 paper (Honda et al.) was not retrieved.
- The ACT-R utility-equation sign convention differs between sources. The reference manual was not checked.
- No evidence was found on whether separating episodic, semantic and procedural stores improves outcomes over a single store with typed records, for coding agents or otherwise.
