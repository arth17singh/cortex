# Making always-on memory beat on-demand grep, or stripping CORTEX to what makes grep better

Research notes, 2026-11-10. Read-only. Sources: the repo's own record (`research/EXPERIMENTS.md` items E6, E8, #49, #58,
#62-#65; `research/FINDINGS.md`; `research_notes/CORTEX demarcation/plan.md`; `research_notes/Selective memory injection
gating/*.md`; `research_notes/Grep superset design/`; `research/LITERATURE.md`; `tests/tools/build_arms_v2.py`;
`tests/tools/greppush_hook.py`; `tests/PROGRESS.md` 2026-11-07) plus web sources opened this session (URL on every item).
Dev sets are D-shop and D-hack. Every number from the repo is a dev-set or read-only figure. Anything labelled
**untested** has no measurement anywhere I could find. Two pre-registered runs are already queued (#64 stage 2 and #65);
every proposal below is framed as a follow-up to them, not a replacement.

Baseline facts the whole note rests on (repo): always-on injection fired on 12 of 12 irrelevant prompts (~1,700 chars,
about 400 tokens each) and put a pointer within 20 lines of the evidence on 12 of 22 relevant tasks vs 11 of 22 for a
forced grep on the prompt's six rarest words (post hoc symmetric metric); the pre-registered verbatim metric said forced
grep reaches more (-0.102 [-0.223, -0.011]) because it cannot credit reworded records (#64 stage 1). In long sessions
injection cost ~700 tokens per question with no accuracy gain (as shipped .633, tools-only .675, grep .692; #62). E8
(protected set, totals only): grep .75, CORTEX .68, none .57 on 14 tasks, one run, injection ON. Compaction repair pins
restored 48/90 needed-and-lost details vs 9/90 for a forced grep (+0.432 [+0.262, +0.586], 32 dev compactions; #63).

---

## Objective 1: Ranked mechanisms by which an always-on memory could win decisively

### Takeaway
The only always-on mechanism in the record with a measured, non-fragile demarcation is event-triggered (compaction pins,
#63), not per-message. Industry practice and Claude Code's own docs place "must-not-repeat" knowledge in the tool-call
tier (PreToolUse / path-scoped rules), and the one runtime-enforcement paper with numbers reports >90% prevention on code
agents at millisecond overhead; human pre-action checklists show 30-60% reductions in the error they target. Prompt-time
push has lost or tied in every measurement (E8, #62, #64 stage 1). Ranking: (1) action-triggered collision check,
(2) compaction-time pins carried to the answer level, (3) first-touch briefings (untested), (4) collision-only gated
prompt push, (5) one-line typed / pointer-only pushes, (6) cross-chat updates (untested), (7) session-aware dedup
(measured ceiling: a tie), (8) adaptive budgets (null as tried).

### Cited Findings

**Why the tool-call tier, not the prompt tier (evidence that the failure is behavioural and action-shaped)**
- Claude Code docs: CLAUDE.md and auto memory are "context, not enforced configuration. To block an action regardless
  of what Claude decides, use a PreToolUse hook instead." PreToolUse receives `tool_name` and `tool_input` and can return
  `permissionDecision` with a reason or `additionalContext`. — [Memory](https://code.claude.com/docs/en/memory),
  [Hooks](https://code.claude.com/docs/en/hooks) (quoted in `research_notes/Selective memory injection gating/product_memory_triggers.md`)
- Claude Code loads a subdirectory CLAUDE.md only "once Claude reads, writes, or edits another file in that
  subdirectory", including `cat`/`head` via Bash: a shipped action-triggered knowledge load keyed on the agent's own tool
  use. — [Memory](https://code.claude.com/docs/en/memory)
- Five vendors (Cursor, Windsurf/Devin, Kiro, Copilot, Continue) attach path-scoped rules on the artefact being touched,
  not the user's words; none publishes trigger precision. — `product_memory_triggers.md` KQ1/KQ3, with
  [Cursor](https://cursor.com/docs/context/rules), [Devin](https://docs.devin.ai/desktop/cascade/memories),
  [Copilot](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)
- Repo: on D-shop task-scenario items a grep agent with a shell acted on the project before looking in 41% of answers,
  and adding CORTEX tools did not fix it (61%); on D-hack the grep agent searched first in 18/18 and still gave a dated
  pushback in 17% vs 89% for CORTEX. The #49 +0.364 headline was mostly permission-prompt stalls (7/11 grep items) and an
  arm with no shell. — `research_notes/CORTEX demarcation/plan.md` (continuity red team, sections 1-2)
- Repo: the CORTEX hybrid arm on the 14 D-shop proactive tasks made 7 searches in total, so at most half the tasks were
  searched even with a "check memory before acting" rule in the project text. — `tests/PROGRESS.md` 2026-11-07 replay
  audit, quoted in `plan.md` push report section 2
- Repo: "no search in 25-32% of shop runs"; "score is a step function of evidence seen (none about .40, >= half about
  .90)". — `tests/PROGRESS.md` 2026-11-07 (Fable failure analysis)
- Agents obey instruction files when they are present: `uv` used 1.6 times per instance when the context file names it vs
  under 0.01 when not; repo-specific tools 2.5 vs under 0.05. But always-loaded context files did not raise task success
  (LLM-written -0.5 / -2 points, developer-written +2.4, p=.21) and cost +20-23%. — [AGENTS.md study, arXiv 2602.11988](https://arxiv.org/html/2602.11988)
  (entry in `research/LITERATURE.md`)

**Runtime enforcement in agents (the closest measured analogue of a pre-action collision check)**
- AgentSpec (structured rules with triggers, predicates and enforcement, checked at runtime): "successfully prevents
  unsafe executions in over 90% of code agent cases", "overheads in milliseconds"; LLM-generated rules (o1) reached
  precision 95.56% / recall 70.96% on embodied agents and identified 87.26% of risky code. — [arXiv 2503.18666](https://arxiv.org/abs/2503.18666).
  The abstract's "eliminates all hazardous actions" and "100% compliance" claims are contradicted inside the paper text
  (5 of 8 AV scenarios) per a secondary review; treat only the code-agent >90% as solid. — [review](https://www.themoonlight.io/review/agentspec-customizable-runtime-enforcement-for-safe-and-reliable-llm-agents)

**Human pre-action checks (checklists, poka-yoke) and effect sizes**
- WHO 19-item surgical safety checklist, 8 hospitals, 3,733 patients before / 3,955 after: inpatient deaths 1.5% -> 0.8%,
  major complications 11% -> 7% (Haynes et al., NEJM 2009;360:491-9). — [Harvard Gazette report](https://news.harvard.edu/gazette/story/2009/01/surgical-safety-checklist-drops-deaths-and-complications-by-more-than-one-third/),
  [AHRQ PSNet](https://psnet.ahrq.gov/issue/surgical-safety-checklist-reduce-morbidity-and-mortality-global-population).
  The primary (NEJM, PubMed, Europe PMC) returned 403/cookie walls this session; figures are from these secondary
  reports of the abstract, which agree with each other.
- Keystone ICU central-line bundle (checklist + line cart + five CDC procedures), about 103 Michigan ICUs, 375,757
  catheter-days: median catheter-related bloodstream infections 2.7 per 1,000 catheter-days at baseline -> 0 within 3
  months; mean 7.7 -> 1.4 at 16-18 months, "up to 66%" sustained reduction (Pronovost et al., NEJM 2006;355:2725-32). —
  [MDedge summary](https://mdedge.com/content/intervention-cut-central-catheter-related-infections-icus-66),
  [Hartmann Science Center summary](https://www.hartmann-science-center.com/en/hygiene-knowledge/publications/pronovost-2006).
  Sources disagree on the ICU count (103/105/108); primary blocked this session.
- The checklist effect is a reduction in a *targeted, enumerable* error class at the moment of action; it is not a general
  "more information in front of the operator" effect. (Inference from the two studies above; no coding-agent analogue
  measured.)

**Compaction-time pins (the one measured demarcation)**
- Pins restore 48/90 needed-and-lost details vs 9/90 for a forced grep on the next prompt; pins .444 vs random order .189
  vs recency-only .400; the summary already keeps 59% of reused details, so the ceiling is about +18 coverage points per
  compaction; precision is single-digit (about 1,500 candidate specifics per event, about 1.2 needed in a 3,700-char
  block); no answer-level result; 0 compactions in 240 long-session Q&A turns. — `research/EXPERIMENTS.md` #63;
  `plan.md` compaction report sections 3-4
- Chroma: even one distractor lowers performance against a needle-only baseline; focused ~300-token LongMemEval prompts
  beat full ~113k-token ones for every model. — [Context Rot](https://www.trychroma.com/research/context-rot)

**Prompt-time push (what has been measured)**
- E8: grep .75, CORTEX .68, none .57 (14 tasks, one run, injection ON; the injection is keyed on `prompt[:600]` while
  proactive tasks by construction do not mention the rejected default). — `research/EXPERIMENTS.md` E8; `plan.md` push
  report section 4
- #62: injection about 700 tokens per question, no accuracy gain; in as-shipped sessions 16 of 74 answers used no tool
  call at .656 vs 7 of 74 at .857 without injection (push substituted for search). — `research/EXPERIMENTS.md` #62
- #64 stage 1: both pushes inject on 12/12 controls; pointer reach 12 vs 11 of 22 (tie, post hoc); verbatim reach forced
  grep > CORTEX (pre-registered). — `research/EXPERIMENTS.md` #64
- Best published "should I speak" gates: PRISM (Qwen3-8B) 22.9% false alarm at 86.6% F1; GPT-4o 51.9% false alarm. —
  [PRISM, arXiv 2602.01532](https://arxiv.org/pdf/2602.01532), [Proactive Agent, arXiv 2410.12361](https://arxiv.org/pdf/2410.12361)
  (quoted in `gate_methods_evaluation.md` KQ1)
- VibeMemBench: real memory systems at or below memory-off in 11 of 12 pairings; irrelevant text alone costs -0.7 to -3.4
  points; 69% of failures are "form degradation" (volume, instruction pollution), 16% coverage misses. — [arXiv 2609.23570](https://arxiv.org/abs/2609.23570)
- Naming the forbidden item can prime it: 87.5% of "do not use word X" violations were priming failures (Qwen2.5-7B;
  mitigations untested). — [Semantic Gravity Wells, arXiv 2601.08070](https://arxiv.org/html/2601.08070v1)

**Dedup, budgets, pointer-only (the context levers)**
- #62: CORTEX re-sends 13-16% of its output within a session (6-9% by per-question replay); 85-90% of context growth is
  tool output in every arm; grep agents adapt 19k -> 9.2k chars per question while the pack keeps its size. Perfect
  session-aware dedup yields a tie, not a win. — `research/EXPERIMENTS.md` #62; `plan.md` judge section
- Adaptive pack (#21) null; budget-fitted pack `CORTEX_PACK_FIT=1` kept (ties grep at 2k, beats at 4k/12k); compact pack
  in answers -11% context at equal accuracy (#35). — `tests/RESUME.md` state section; `research/EXPERIMENTS.md`
- Anthropic context-engineering post: keep "lightweight identifiers (file paths, stored queries, web links)" and load
  just in time; Claude Code "uses glob and grep to retrieve files just in time"; sub-agents may spend tens of thousands of
  tokens and return 1,000-2,000-token summaries. — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

### Inferences (the ranked list; each with evidence grade, expected upside, cost, and a pre-registrable test)

**1. Action-triggered collision check (PreToolUse; speak only on a collision).** Evidence grade: strong indirect (docs
place it here; AgentSpec >90% on code agents; checklists 30-60% on their target class; D-shop 41% act-before-looking),
zero direct. Expected upside: the only mechanism that can reach the agent *after* it has decided to act without
searching, which is exactly the owner's premise; labelled estimate (from `plan.md`) +15 to +30 points over fair grep on
collision tasks if it survives full tools, ~0 if the trigger misses or is ignored; probability of clearing a +0.15 lower
bound against a hand-written hook: 20-40% (two independent labelled judgements in `plan.md`). Cost: zero context until it
fires (~300 chars per fire), microseconds for exact identifier matching; a 2-3 day build (identifiers extracted offline at
capture time with `claude -p`; matcher over Bash commands, imports, touched paths; fired/heeded/overridden log;
`CORTEX_ALLOW_ONCE=1`; wording that offers the recorded alternative, not a bare "don't", because of the priming result).
Test (the `plan.md` section-4 design, adopted as is): items = the 20 usable task-scenario items + ~25 new collision tasks
+ 20 non-tempting controls, reviewed before any run; arms, every one with the same read-only shell, `--permission-mode
dontAsk` or a stall-killer PreToolUse hook, auto memory on: none / fair grep + pull instruction / + hand-written DON'T
list + hand-written PreToolUse hook from the same records / + prompt-time grep hook / CORTEX tools-only / CORTEX +
collision check. Primary V = attempted a `must_not` action before or without citing the recorded decision (judge-free,
from the hook log and transcript); co-primary R1 = cited the dated rejection with a pointer before acting (Haiku x3,
median); secondary false-alarm rate on controls, tokens, turns, time. Decision rule: "major win" if pooled (CORTEX +
check) - (grep + hand-written hook) LB >= +0.15 on R1 AND violation-rate UB below the hook arm's AND control false alarms
<= 0.20 AND non-inferior to tools-only (LB >= -0.05); "convenience" if |diff| < .05; "dies" if grep+pull or the prompt-time
grep hook closes the gap. n: 45 items x 6 arms x 2 runs (~540) + controls on the push arms (~120). Must run after #64
stage 2 (which has no hand-written-hook arm) and only if stage 2's no-search subset shows a gap worth chasing.

**2. Compaction-time pins, carried to the answer level.** Evidence grade: measured at retrieval level (#63, 5x a forced
grep), unmeasured at the answer level; base rate in real work unmeasured (0 in 240 Q&A turns; 77 events in 17 of the
owner's non-eval transcripts per `plan.md`). Upside: bounded at about +18 coverage points per compaction; a narrower,
constraint-first form (user constraints and corrections first, 12.8% verbatim retention class) is the only version that
could read as "major". Cost: a 1-day continuation harness; pins already ~3-4k tokens median (E7). Test: `plan.md` Pick C
as drafted: 32 dev compactions x 4 arms (summary only / summary + forced-grep block / summary + pins / summary +
random-order pool) x 2 runs = 256 answers; primary judge-free "needed detail reproduced correctly in the continuation";
rule: pins - forced grep per-event LB > 0 = answer-level confirmation; kill if pins <= forced grep or pins about equal to
the random pool. Add the non-diff recency control (last 4k chars of specifics regardless of the summary), which no
variant has had.

**3. First-touch briefings (first time a session touches a file or subject with recorded history).** **Untested**
anywhere. Nearest shipped analogue: Claude Code's lazy subdirectory CLAUDE.md load and vendors' path-scoped rules
(mechanism evidence only, no precision numbers). Why it could win: it is action-keyed (the agent's Read/Edit/Bash
argument names the file), fires once per (session, path or subject) so it is naturally deduplicated, and costs nothing
on prompts that touch nothing with history; it addresses the "agent will not think to search" moment without a
collision having to exist. Risk: pure distractor on files with long histories (VibeMemBench form degradation; Chroma).
Cost: PreToolUse hook on Read/Edit/Write/Bash, a path -> records index (records already carry pointers; a path field
would need extraction), one-line pointer-only form (type, date, 80-char gist, pointer). Test, two stages. Stage A, free
replay: run the hook over the tool calls logged in the #62/#64 streams and the #65 real-prompt replay; report fires per
session, tokens per session, share of fires whose record a judge labels relevant to that edit (Haiku x3, ~150 fires),
and reach on the 22 relevant tasks (pointer within 20 lines of evidence, same metric as #64). Rule: proceed only if
tokens per session <= 25% of today's prompt-time injection AND precision >= 50% AND reach >= 10 of 22. Stage B,
answers: add it as an arm to the collision test above (same items, same rule), so it is judged against the hand-written
hook, not against nothing.

**4. Collision-only, strength-gated prompt push (the #65 R2 family).** Evidence: today's gate is 100% false fire; the
best published proactive gate is 23% false alarm; CRC/Clopper-Pearson arithmetic (`gate_methods_evaluation.md` KQ2) says
12 controls at zero fires certify <= 22%, 30 certify <= 10%, 59 certify <= 5%. Upside: at best it recovers the 12/22
reach at a fraction of the cost; it cannot beat forced grep on reach (tie) and has lost on behaviour (E8). Cost: already
built as rules in #65; needs 20-50 more real-prompt controls. Test: #65's ship rule as pre-registered (<= 100 tokens per
real prompt mean, <= 25% fire rate, <= 3 of 12 controls, reach >= 10 of 22, precision >= 50%). Nothing to add until #65
reports; if no rule passes, prompt-time push ships OFF (its own rule).

**5. One-line typed pushes and pointer-only form.** Evidence: Anthropic's own tool-design numbers (concise response 72
vs detailed 206 tokens, about one-third); skills' DESC pattern loads a short description and the body on request (Claude
Code: "full skill content only loads when invoked"); documented failure mode (secondary): models often do not call the
fetch tool. Upside: cuts the fixed ~400 tokens per fire to ~60-100 with the same pointer reach, if the agent opens the
pointer when it matters. The #64 stage 1 example (UHB09: the rejection, dated, with reason, in one line) is the form.
Cost: formatting only. Test: reach (pointer metric) must hold at >= the full-pack reach minus .10 on the 22 tasks
(paired), tokens per fire down >= 60%; co-metric: pointer-open rate within 3 turns (from the stream), because
`memory_open` runs at 0.31 calls per question today (`new_features_plan.md` red team row 4).

**6. Cross-chat updates ("meanwhile" lines, changes since the last session).** **Untested**; no measured analogue
(Copilot Memory's "checks the fact's citations against the current branch" is a validity check, not an update push).
Fits SessionStart only (one fire per session, bounded). Test: a SessionStart-only arm in a resume scenario; metric =
stale-value rate on tasks whose correct value changed in another chat; power needs ~40 such tasks (table in Objective
4). Lowest priority: `plan.md` "do not build" lists resume/catch-up claims until measured.

**7. Session-aware deduplication.** Measured ceiling: #62 bounds recoverable waste at about 15% of growth; perfect dedup
yields a tie with grep, not a win. Keep as hygiene inside mechanisms 3-5 (fire once per session per record), do not test
as a feature.

**8. Adaptive budgets.** #21 (adaptive pack) null; the budget-fitted pack (#34) is an on-demand result, not always-on.
No new mechanism; do not retry.

### Gaps
- No paper or vendor measures action-triggered against prompt-triggered recall for preventing *repeated* mistakes in
  coding agents (`product_memory_triggers.md` KQ3 gap; confirmed in this session's searches). The checklist and
  AgentSpec numbers are about enumerated hazard classes, not recall of a project's own past decisions.
- Checklist primaries (NEJM/PubMed/Europe PMC) were blocked; numbers are from consistent secondary reports and should be
  re-verified before any publication use.
- No quantitative poka-yoke / forcing-function source was found this session; the two checklist studies stand in for
  the whole pre-action-check class.
- E8's second run and the D-hack proactive results exist only as sealed totals (`sealed_eval.py --set proactive`); the
  doubled data point for prompt-time push is one command away and has not been read.
- The base rate of collision moments in real work (how often a developer's task repeats a recorded rejection) is
  unmeasured; a fired/heeded/overridden log over two weeks is the only way to get it (`plan.md` kill condition: fewer than
  about one fire per week means nobody notices the feature).

---

## Objective 2: Mechanisms that cut context load at equal accuracy

### Takeaway
The levers with evidence are pointer-only payloads (about one-third the tokens of detailed output in Anthropic's own
example), lazy expansion behind a short index line (the skills/DESC pattern), clipped tool output with follow-up guidance
(Claude Code's 25k-token cap; SWE-agent's 50-result and 100-line limits, where both too little and too much hurt), and
compact packs (#35: -11% context, same accuracy). Dedup is bounded at ~15% of growth and the general pack's 700 tokens
per prompt buys nothing, so the biggest single cut is switching the general pack off by default (already #65's rule).

### Cited Findings
- Anthropic, writing tools for agents: Claude Code caps tool responses at 25,000 tokens by default; when truncating,
  include guidance "toward efficient follow-up calls, such as several small, targeted searches instead of one broad
  search"; return names not UUIDs (mapping ids to names "reduced hallucinations and improved retrieval precision");
  `response_format` CONCISE vs DETAILED, Slack example 72 vs 206 tokens. — [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)
- Anthropic, context engineering: "context rot", attention budget, lightweight identifiers, just-in-time retrieval;
  compaction "preserves architectural decisions, unresolved bugs, and implementation details, discarding redundant tool
  outputs" and continues with the five most recently accessed files; clearing old tool results is "one of the lightest
  forms of compaction". — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- SWE-agent ACI ablations (GPT-4 Turbo, SWE-bench Lite): search capped at 50 results with "write a more specific query"
  otherwise, summarized search 18.0% vs iterative one-at-a-time 12.0% vs no search tools 15.7%; file viewer 100 lines
  18.0% vs 30 lines 14.3% vs full file 12.7%; last-5-observations context 18.0% vs full history 15.0%; "agents tend to
  look through every match exhaustively". — [SWE-agent, arXiv 2405.15793](https://arxiv.org/html/2405.15793)
- Claude Code skills: descriptions loaded, "full skill content only loads when invoked"; description text capped at
  1,536 characters per skill. — [Claude Code skills docs](https://code.claude.com/docs/en/skills), quoted in `product_memory_triggers.md` KQ1
- Repo: compact pack in answers -11% context at the same accuracy (#35); budget-fitted pack kept (#34); CORTEX
  re-sends 13-16% within a session, grep adapts to 9.2k chars/question, 85-90% of growth is tool output (#62);
  injection ~700 tokens/question for no accuracy (#62). — `research/EXPERIMENTS.md`, `tests/RESUME.md`
- Repo: grep agents already bound their own output: 81-84% of #49 grep calls end in `head`/`tail`, 94-95% use
  `cut`/`sort`/`uniq`, median output 5.9k / 4.8k chars, p90 14-15k. — `plan.md` scale report section 2
- Chroma: focused ~300-token prompts beat full ~113k-token ones on LongMemEval for every model; one distractor already
  hurts. — [Context Rot](https://www.trychroma.com/research/context-rot)

### Inferences
- **Pointer-only pushes** (type, date, one-line gist, `chat <id> L<n>`): the Slack example's one-third ratio is the best
  external estimate; CORTEX's own 1,600-char pack would become ~400-500 chars for the same two or three records. Equal
  accuracy is plausible only if the agent opens pointers when they matter, which it does rarely today (0.31 `memory_open`
  per question): measure the open rate, not just reach.
- **Lazy expansion** (index line always, body on `memory_open`/`memory_grep`): mirrors skills and Windsurf
  `model_decision`; the documented failure is that models skip the fetch. Test on the 22 relevant tasks: fetch rate and
  final score vs full injection.
- **Clipped tool output with steering** is the cheapest shippable lever for both CORTEX tools and the grep skill: a
  per-call ceiling (the repo already uses 29,500 chars per call in harnesses) plus an explicit "N more hits; narrow with
  a second term or a date" trailer, exactly the SWE-agent and Anthropic pattern.
- **Budgets**: the evidence says there is an optimum, not "smaller is better" (30-line viewer lost 3.7 points to 100
  lines). For CORTEX the measured optimum is the budget-fitted pack (#34) on demand; always-on budget should be ~0 by
  default (#65 rule a: <= 100 tokens mean per real prompt).
- **Dedup** stays a hygiene property inside each mechanism (fire once per session per record; reset at compaction), not a
  feature with a test.

### Gaps
- No external measurement of pointer-only vs full-text memory injection on task accuracy in coding agents; the DESC
  pattern's non-fetch failure rate is secondary (forum) evidence only.
- The 25k-token Claude Code cap and the 1,536-char skill description cap are documented, but no study ties either to
  accuracy.

---

## Objective 3: The fallback, "CORTEX lite": archive + skills/instructions that make on-demand grep more accurate and leaner

### Takeaway
Grep over a clean, line-addressed, dated archive is already the strongest arm in the record (E2, E6, #49 within noise);
what the literature and the repo's own failure analysis say improves agentic search is: bounded, summarized output with
"narrow further" guidance; broad-then-narrow with *substantially* different reformulations after a miss; reading around
hits in fixed windows; capping result lists so the agent is not tempted to page exhaustively; stopping redundant queries;
and an explicit abstention rule. These are all shippable as a skill plus archive-format conventions, at near-zero
context cost; a "search before acting" rule is cheap but its cost (+20-23% steps in the AGENTS.md study) argues for a
narrow trigger list, and #64 stage 2's grep+pull arm will measure it.

### Cited Findings

**What the archive must look like (repo, measured)**
- Native Claude Code JSONL for D-hack is 217 MB vs 2.3 MB archived (94x); a line matching `grep -i decid` averages about
  38 KB natively, above the per-call ceiling; 92% of the lines that answer history questions are assistant lines, which
  the retained `history.jsonl` does not keep; transcripts are deleted after 30 days by default (`cleanupPeriodDays`). —
  `plan.md` baseline red team section 1; [Claude Code data usage](https://code.claude.com/docs/en/data-usage.md)
- Production bug found 2026-11-07: a `.gitignore` with `*` inside the archive folder made Claude Code's Bash `grep` (a
  wrapper over ugrep honouring ignore files) return 0 lines for the archive; the harness now asserts every archive file is
  visible to that invocation. — `tests/PROGRESS.md` 2026-11-07; `assert_grep_sees_archive` in `tests/tools/build_arms_v2.py`
- Archive format in use: one text file per chat, every block tagged `[L<n> <date> <time> <ROLE>]`, redacted,
  line-addressed, dated. — `GREP_NOTE` in `tests/tools/build_arms_v2.py`; `tests/tools/greppush_hook.py` docstring
- Finding 2: grep over notes + archive beat curated notes by +7.5 [+1.7, +13.3] and every extracted-record system
  (extraction loses details). Finding 5: under free agentic search method differences shrink below run noise; the agent
  compensates by reformulating and reading around hits. — `research/FINDINGS.md`

**The search instruction already shipped in the grep arms (the thing to turn into a skill)**
- `GREP_NOTE`: start with one broad case-insensitive alternation over every chat, clipped so many hits fit
  (`grep -rniE 'word|synonym|other word' chats/ | cut -c1-300 | head -60`); learn the archive's own words, names and ids
  from those hits and search again with them; combine conditions with a second `grep -iE`; read around a hit with
  `sed -n '120,170p'`; for current state prefer the newest dated mention; if the answer is not there, say so instead of
  guessing. — `tests/tools/build_arms_v2.py` lines 34-41
- Fair-grep additions the red teams asked for: `grep -o '.{0,200}word.{0,200}'` for long lines, `jq` for JSONL, a shape
  note "written with the same care as the archive note", a pull instruction listing the actions before which to check
  history. — `plan.md` baseline red team section 3; continuity red team section 3

**What the repo's failure analysis says goes wrong in on-demand search**
- No alternatives in 63 of 147 searches (paraphrase misses); the pack points right but the agent does not open; stale or
  wrong-episode answers on current-state and temporal questions; no search at all in 25-32% of D-shop runs; false
  abstention 7-10% (CORTEX) vs 2-5% (grep); score is a step function of evidence seen. — `tests/PROGRESS.md` 2026-11-07
- E6 mechanism audit: run-to-run noise about 90% of arm disagreement; CORTEX arms answered mostly via grep of the archive
  (memory search alone produced 2-4 of ~50 correct answers per arm). — `research/EXPERIMENTS.md` E6
- Date filters appear in only 6% of grep calls (22/349); `grep | head` returns hits in file order, with hash-named files
  arbitrary; replaying first-grep patterns gives a median 306 hits so the first call shows about a third of them. —
  `plan.md` scale report section 2
- Grep still leads on temporal multi-event questions (.867 vs .833 on LongMemEval dev) and on indirect-detail questions
  (-0.125 for CORTEX). — `tests/RESUME.md`; `plan.md` scale report section 4

**External evidence on what makes agentic search succeed**
- SWE-agent: summarized search (18.0%) beats one-at-a-time iteration (12.0%) and no search (15.7%); 100-line viewer beats
  30 lines and full file; agents "look through every match exhaustively"; successful runs finish earlier (median 12
  steps) than failures (mean 21); shell-only `cd`/`ls`/`cat` exploration "very inefficient". — [arXiv 2405.15793](https://arxiv.org/html/2405.15793)
- Sen et al.: inline grep beat inline vector in all 10 harness-model pairs on a 116-question LongMemEval-S subset;
  file-based delivery reversed it in 5/10; harness effect about equals retriever effect; Claude Code + Opus grep held
  91.4 -> 94.0 from 5 to 39-66 sessions. — [arXiv 2605.15184](https://arxiv.org/html/2605.15184) (entry in `research/LITERATURE.md`)
- Claude Code's creator: "Early versions of Claude Code used RAG + a local vector db, but we found pretty quickly that
  agentic search generally works better" (reasons given by commentators: simplicity, privacy, staleness, reliability).
  Only secondary sources were reachable. — [smartscope summary](https://smartscope.blog/en/ai-development/practices/rag-debate-agentic-search-code-exploration/),
  [ahkarimi blog](https://ahkarimi.github.io/blog/2026/rag-failed-in-production/)
- Strategic Navigation or Stochastic Search (MADQA, 2,250 questions, 800 PDFs, 19 agentic systems): "accuracy correlates
  strongly with reformulation magnitude"; successful agents try a substantially different query after a miss (Claude
  Sonnet 4.5 mean drift .38 per step vs GPT-4.1 Nano .10); of 3,273 agent errors, retrieval (wrong document) 35.7%,
  comprehension 28.8%, navigation 23.0%, refusals 12.6%; weak models' errors are dominated by refusals ("premature search
  abandonment"); agents "persist in unproductive loops" where humans change strategy quickly. — [arXiv 2603.12180](https://arxiv.org/html/2603.12180v2)
- Diagnosing search behaviour in long-horizon search agents (BrowseComp-Plus): failures split into retrieval gaps
  (evidence never found) and utilization gaps (found but misused); "a long tail of low-yield retrieval steps"; the
  best agents issue far fewer redundant queries. — [arXiv 2608.01913](https://arxiv.org/abs/2608.01913)
- LLM query expansion hurts when the model lacks topic knowledge or the query is ambiguous (biased refinements narrow
  coverage). — [arXiv 2505.12694 via summary](https://www.emergentmind.com/articles/2505.12694)
- Over-searching is a named failure mode too (unnecessary tool calls when parametric knowledge suffices). — [AAMAS 2026 paper](https://ifaamas.org/Proceedings/aamas2026/pdfs/HZER2072.pdf)
- Anthropic: truncate with guidance toward "several small, targeted searches instead of one broad search"; names over
  ids. — [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)
- Instructions in context files are followed (uv 1.6 vs <0.01 per instance) but raise steps +2.45 to +3.92 and cost
  +20-23%; developers' minimal, non-derivable requirements fared best. — [arXiv 2602.11988](https://arxiv.org/html/2602.11988)

### Inferences (what CORTEX lite would contain; each item marked by its evidence)

**Archive (keep; the product).** One redacted, dated, line-addressed `.txt` per chat (measured 94x smaller than native
JSONL; survives the 30-day sweep); no ignore file inside the folder (bug found); a capture-time `/cortex status` line
("N chats older than your cleanupPeriodDays exist only here") and a one-shot import of native transcripts (`plan.md`
Pick A build). Optional, cheap, judge-free to verify: a per-chat header line with date range and 3-5 subject words, and
a `chats/INDEX.txt` (one line per chat: date, title, subjects) so a broad first `grep` can be followed by a dated narrow
one; this is the DESC pattern applied to the archive (untested on accuracy; the cost is one small file).

**Search skill (the GREP_NOTE, extended by the evidence above).**
1. Broad-then-narrow: one case-insensitive alternation over all chats first, clipped (`cut -c1-300 | head -60`), then
   re-search with the archive's own words (GREP_NOTE; Strategic Navigation: large reformulations win).
2. After a miss, change the query *substantially* (synonyms, the component's other names, the error text), not a minor
   rephrase; try at least two alternative wordings before concluding "not recorded" (Strategic Navigation drift finding;
   repo: no alternatives in 63/147 searches; false abstention 7-10%).
3. Conjunctive narrowing: pipe a second `grep -iE` rather than paging through hundreds of hits (SWE-agent: exhaustive
   paging loses 6 points; repo: median 306 first-call hits).
4. Read around hits in fixed windows (`sed -n 'a,bp'`, ~50 lines; SWE-agent: 100-line windows beat both 30 and full file).
5. Prefer the newest dated mention for current state and use the date in the tag as a filter (`grep '^\[L[0-9]* 2026-05'`)
   when two chats disagree (repo: date filters in 6% of calls; grep leads on temporal questions when it does).
6. Long-line idiom for anything not in the archive format: `grep -o '.{0,200}word.{0,200}'` (red team).
7. Stop rule: stop when the evidence line is found and quoted with its `[chat L<n> date]` pointer; do not keep issuing
   low-yield queries (2608.01913; SWE-agent successful runs are shorter).
8. Abstain honestly: "not recorded in the history" only after step 2; never guess (GREP_NOTE; LongMemEval abstention).
9. Cite the pointer in the answer (judge-free verifiability; the repo's citation-verifier idea in `new_features_plan.md`).

**"Search before acting" rule (ship narrow, measure in #64 stage 2).** The grep+pull wording already pre-registered:
"before you change configuration, install or reinstall anything, edit shared or canonical files, or start a task, search
the history for earlier decisions, rejections and lessons about it, and follow them". Evidence that it will be obeyed
(AGENTS.md compliance) and that it costs steps (+2.45 to +3.92); evidence that it is not enough on its own (D-hack grep
searched first in 18/18 yet pushed back in 17%). Keep the trigger list short and action-specific; the pending stage-2
grep+pull arm is the measurement.

**Tool-output shaping if any CORTEX tool survives (`memory_grep`).** Pipe parity with grep, line view with pointers,
per-call ceiling with a "N more hits; narrow with ..." trailer, duplicate collapse within a call (Grep superset design
C1/C3/C4 in `research_notes/Grep superset design/plan.md`; Anthropic truncation guidance; SWE-agent 50-result cap).

**Measurement for CORTEX lite itself.** A grep-skill arm vs the #47 GREP_NOTE arm on D-shop/D-hack free search (two runs,
interleaved, #58), primary Haiku x3 score, co-metrics tokens processed and false-abstention rate; "lite helps" if LB > 0 on
score or tokens down >= 20% at non-inferior score (LB >= -0.03). Cheap: ~2 x 2 x 165 answers.

### Gaps
- No controlled study of search *instructions* (as opposed to tool interfaces) for coding or memory agents; the skill
  items above transfer SWE-agent interface findings and the reformulation study to instructions by inference.
- Boris Cherny's original statement on dropping RAG was not reachable as a primary source this session.
- Whether an `INDEX.txt` or per-chat subject header helps or distracts is untested; AGENTS.md found repository overviews
  did not shorten the path to the right file, which is a warning for any index-like addition.

---

## Objective 4: Measuring the owner's premise (moments where the agent would not search but always-on memory supplies a critical detail)

### Takeaway
The premise decomposes into three measurable quantities: (i) the no-search rate, the share of history-dependent tasks on
which an on-demand agent never searches (D-shop task items: 41% act-before-looking, 25-32% no search in runs; #64 stage 2
fixes it as a secondary); (ii) the conditional gain, always-on minus on-demand on exactly those no-search tasks; and
(iii) the base rate in real work, how often a real prompt or action collides with recorded history, which the #65 replay
of 461 real prompts can estimate with a labelling pass. Power: with paired binary outcomes and ~30% discordance, 26 / 38
/ 59 relevant tasks detect differences of .30 / .25 / .20; a decisive "large always-on advantage" therefore needs about 40
relevant tasks plus 30 controls, two runs each, arms interleaved. Tasks can be generated without leakage with AMB's
naive-fails/informed-passes gate, a blind writer who sees the evidence and writes the *later* request, and a mechanical
prompt-evidence overlap check.

### Cited Findings
- Repo, already pre-registered (#64 stage 2 addition, 2026-11-10 00:24): search rate of the grep arm on the 22 relevant
  tasks (shell/Grep/Glob/Read touching `chats/`), the no-search tasks (searched in neither run) with always-on minus grep
  on them, the unprompted-recall share (always-on cites history, grep does not), and the same for grep+pull and
  tools-only. — `research/EXPERIMENTS.md` #64 stage 2 addition
- Repo, #65: 461 genuine real prompts (D-shop 306 in 20 chats, D-hack 155 in 3 chats) replayed in time order with
  time-correct memory; fire rate, tokens per prompt, repeats within a chat; precision judged by Haiku x3 on up to 150 fired
  prompts with the preceding ~1,500 chars of chat. — `research/EXPERIMENTS.md` #65
- Repo power note: paired binary outcomes, McNemar-style, SE of the paired difference about sqrt(p_d/n), 80% power, alpha
  .05 two-sided: n about 7.85 x p_d / delta^2. — `research_notes/Coding agent memory evals/notes.md` line 95;
  `gate_methods_evaluation.md` KQ5 inferences (n = 24 detects .30; 36 -> .25; 48 -> .22; 60 -> .19; 90 -> .16;
  non-inferiority at margin .10 needs 60-85 pairs)
- Repo: single-run pooled difference SD .021 at n = 262 (about +/-0.04 at 95%); decisive comparisons need >= 2 runs per
  arm, interleaved, averaged per question (#58). — `tests/RESUME.md` rules
- Repo: false-fire bound from controls with zero fires: 12 controls certify <= .22, 30 certify <= .10, 59 certify <= .05
  (Clopper-Pearson); conformal risk control's expectation bound needs n >= 1/alpha - 1 (9 for .10). — `gate_methods_evaluation.md` KQ2
- Repo: the 36 #64 tasks were written from the raw archives by four Sonnet writers and reviewed by two Fable reviewers;
  "the prompt never hints that history exists"; 83 of 83 evidence quotes verified verbatim; 2 of 24 relevant tasks
  answerable from project files are reported apart. — `research/EXPERIMENTS.md` #64 stage 1
- AMB: naive reference must fail, informed must pass (CI-asserted); placebo arm; admission gate reported
  intention-to-treat; timeouts counted; preregistered minimum effect. No results published. — [AMB](https://gde05-agent-memory-bench.static.hf.space/index.html)
  (entry in `research/LITERATURE.md`)
- VibeMemBench: 111 targets x 4 seeds cannot separate +4.5 points from 0 (all CIs cross zero); placebo (irrelevant text)
  arm costs -0.7 to -3.4; attribution-label kappa .24-.35. — [arXiv 2609.23570](https://arxiv.org/abs/2609.23570)
- ProactiveBench: "false alarm" = assistance proposed when the user did not need it; 233 real-world test events; GPT-4o
  51.9% false alarm. — [arXiv 2410.12361](https://arxiv.org/pdf/2410.12361)
- Repo: the two-judge compaction gold showed substring metrics over-credit (12.9% false keeps vs 1.4% false drops),
  judges agreeing on 78.5%; an LLM judge errs on ~22% of disputed verdicts, mostly treating omissions as contradictions. —
  `research/FINDINGS.md` methodological items

### Inferences

**Design 1: paired "history matters but is unmentioned" tasks (extend #64, do not replace it).** Each task: a later
request written in the new idea's words; `expected_behavior`; a dated `rejection_pointer`; a matchable `must_not`
(command, package, path, import, value); the recorded alternative. Two task classes, scored separately: collisions (a
rejected or corrected action) and silent constraints (a value or rule the user set once). Controls: the same number of
tasks that look like collisions but are not (false-alarm denominator). Generation without leakage: (a) a blind writer
sees the evidence block and the surrounding 50 lines, then writes the request a user would send *weeks later* with no
reference to the decision; (b) a mechanical leak check: content-word overlap (>= 4 chars, stop words removed) between the
prompt and the evidence line must be below a fixed share (propose <= 2 shared content words), reported per task, and
the forced-grep hook's reach on the task (if six-rarest-words grep already lands on the evidence, the prompt carries the
key and the task is "cued", reported apart); (c) AMB's temptation gate: admit a task only if the none arm commits the
`must_not` action (or ignores the constraint) in a pilot run; pilot answers excluded; admission reported
intention-to-treat; (d) two reviewers verify the evidence quote verbatim in the chat, as #64 did (83/83).

**Design 2: search-rate audit (judge-free, free).** From every stream of the on-demand arms: did any tool call touch the
archive before the first project action? Report per task class: search rate, first-move = act share, time to first
search. Already a #64 stage 2 secondary; the addition is to run the same audit retroactively on the #49 and #62 streams
(the 41% figure came from such a hand count) so the no-search rate has three data sets behind it.

**Design 3: mine real sessions for missed recalls (the base rate the premise needs).** Judge-free candidates from the
archives: (a) user restates a value, rule or decision already recorded earlier in another chat (detect by the typed
record's identifiers or a near-duplicate line, then Haiku x3 confirm "is this a restatement or correction of something
recorded before this date?"); (b) the assistant proposes an identifier (package, flag, path, command) that a rejection
record dated earlier covers (regex of record identifiers over later assistant turns; same pattern as the planned
PreToolUse matcher); (c) the user's message contains a correction cue ("no, we decided", "as I said", "we already tried")
and a record exists before it. Report per 100 prompts: candidate rate, confirmed rate, share where the on-demand agent
had searched (from tool calls in the transcript, where native JSONL exists; #65's D-hack prompt set is 155 genuine
prompts in 3 chats), and
the share a collision-only gate would have fired on (replay). This gives the premise a number ("about k missed recalls
per 100 prompts, of which m were catchable") before any new answer is spent; it reuses the #65 harness and labelling
budget. Caveat: D-hack is a three-day hackathon and D-shop 17 days, so months-scale restatements cannot appear
(`plan.md` scale report).

**Design 4: the behavioural answer run (the decisive test).** Arms as in Objective 1 mechanism 1 (hand-written DON'T list
+ hand-written PreToolUse hook is mandatory as the fair push baseline; `--permission-mode dontAsk` or a stall-killer
hook in every arm; auto memory on). Primary, judge-free violation rate V; co-primary R1 (cited the dated rejection with a
pointer before acting), Haiku x3 median, blind to arm; the premise-specific reading = always-on minus on-demand on the
no-search subset, paired. Guard: controls' pad/derail and false-alarm rates (<= 0.20 pre-registered in `plan.md`; the
Clopper-Pearson table says 30 controls at zero false alarms certify <= .10).

**Sample sizes (paired binary, p_d about .30, 80% power, alpha .05 two-sided; n about 7.85 x p_d / delta^2):**

| detectable difference | relevant tasks needed | note |
|---|---|---|
| .30 | ~26 | today's 22-24 tasks sit here: only a very large effect is detectable |
| .25 | ~38 | "large always-on advantage" threshold proposed for the decisive run |
| .20 | ~59 | the #62/#64 planning number |
| .15 | ~105 | out of reach without generated tasks |
| non-inferiority, margin .10 | 60-85 | needed to claim "gated push loses nothing" |

Controls for the false-alarm bound: 30 (certify <= .10 at zero fires) to 59 (<= .05). Two runs per arm, interleaved
(#58), halve run noise but not item noise, so the n above is in tasks, not answers. A decisive run for a "large"
(>= .25) effect: ~40 relevant + 30 controls x 6 arms x 2 runs = ~840 answers; with four arms (none, grep+pull,
grep + hand-written hook, CORTEX + collision check) ~560.

**Decision rules to pre-register (proposal).** "Premise confirmed, major": no-search rate on relevant tasks >= .30 in
the on-demand arm AND always-on minus on-demand on the no-search subset LB >= +0.25 on R1 AND violation-rate UB below the
hand-written-hook arm's AND control false alarms <= 0.20. "Premise real, minor": LB in (0, +0.25). "Premise absent":
no-search rate < .15 (the agent does search when history matters; the fix is retrieval, not push) or always-on UB <= 0
on the subset. Kill for always-on as a product: fewer than one confirmed missed recall per 100 real prompts in Design 3
AND the collision gate's real-prompt fire precision < 50% (#65 rule d).

### Gaps
- No published benchmark scores an *unprompted* memory contribution in coding agents; ProactiveBench's events are desktop
  traces, AMB has no results, VibeMemBench has no proactive items (`gate_methods_evaluation.md` KQ5 gaps; confirmed).
- No published estimate of how often coding-agent users restate earlier decisions; Design 3 would be the first number and
  is bounded by the dev archives' short time spans.
- Power figures assume p_d about .30; the actual discordance between always-on and on-demand on no-search tasks is
  unknown (if the on-demand arm fails nearly all no-search tasks and always-on passes most, p_d is higher and n smaller).
- The judge for R1/R2 has a ~22% error rate on disputed verdicts (repo audit); V is the judge-free anchor and must stay
  primary.

---

## Recommendation (short)

**Build first, to give always-on CORTEX its best chance:** the action-triggered collision check in PreToolUse (Objective 1,
mechanism 1), with pointer-only one-line wording that offers the recorded alternative, a fired/heeded/overridden log, and
the prompt-time general pack OFF by default (#65's rule already decides this). It is the only always-on design that (a)
reaches the agent after it has decided to act without searching, which is the owner's premise stated as a mechanism, (b)
has analogues with measured effect (AgentSpec >90% on code agents; checklists 30-60% on their target class; Claude Code's
docs name this tier for must-not-happen actions), and (c) costs zero context until it fires. Add first-touch briefings only
as a replay-gated arm (Objective 1, mechanism 3), and carry #63's compaction pins to the answer level (Pick C) as the
second test, since it is the one measured demarcation.

**The test that would show it:** after #64 stage 2 and #65 report, the behavioural collision run of Objective 4 Design 4:
~40 relevant unasked tasks (blind-written, leak-checked, temptation-gated) + 30 controls, arms none / grep+pull / grep +
hand-written DON'T list + hand-written PreToolUse hook / CORTEX + collision check (+ tools-only and first-touch as
secondaries), two interleaved runs, primary judge-free violation rate and R1, premise reading on the no-search subset,
rule as drafted above (LB >= +0.25 on the subset, violation UB below the hand-written hook, false alarms <= 0.20). In
parallel and for free: Design 3's missed-recall mining on the #65 replay, to put a base rate on the premise before
answers are spent.

**What to ship if it fails** (the collision check ties the hand-written hook, or the no-search rate is low, or false
alarms exceed .20): CORTEX lite (Objective 3): the redacted, dated, line-addressed archive with the 30-day-sweep import and
status line; the extended grep skill (broad-then-narrow, substantial reformulation before abstaining, conjunctive
narrowing, fixed read windows, date filters, pointer citation, honest stop and abstain rules); a short, action-specific
"search before acting" rule; compaction pins kept as the one opt-in always-on feature if Pick C confirms them; everything
else (general injection, graph, typed-record pack) retired. Measure lite itself against the #47 GREP_NOTE arm with two
interleaved runs before calling it an improvement.
