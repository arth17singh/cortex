# CORTEX: new selling points and ship plan (2026-11-09, workflow wf_071f211b-377)

Nine Fable agents: six inventors (one angle each: proactive guardian, context economist, truth maintenance, team/handoff,
learning loop, wildcards), a product judge who scored and merged their proposals, a red team that attacked the result as
a memory skeptic would, and a planner who wrote the final plan from the red team's verdicts. Read-only inputs: this
project's own code and docs, plus `research_notes/Why CORTEX/research_inputs.md` (the skeptic-sources, market-scan,
jobs-to-be-done and evidence-audit research from the previous workflow). Every number below is an estimate or a proposed
threshold to pre-register, not a result, unless it cites a ledger item (#nn) or a Finding.

This file holds the **judge's scoring** (why each feature ranked where it did), the **red team's verdict** per feature
(keep / fix / cut, and why), and the **final plan** the planner wrote after applying those fixes. Build from the final
plan; the scoring and verdicts are the record of why it looks that way.

---

## Part 1 — Product judge: scoring and selection

# Product judge: new CORTEX selling points (2026-11-09)

Read: `research_inputs.md`, `SKILL.md`, the guard/tools/status/search scripts, `hooks-v8.json`, Claude Code hooks docs (ctx7). Shipped pieces (`decisions --write`, `timeline`, `brief`/`meanwhile`, `verify`, pins, injection, `context_reads`, `deny`/`updatedInput`, `commit=yes`) are not selling points; the hooks docs confirm `additionalContext` on PreToolUse, PostToolUse, Stop and SessionStart. No proposal needs an API key at query time (LLM work is `claude -p` offline) or adds unbounded context, so drops are "exists", "merged" or "weak proof". Proactive value is a hypothesis today (E8: CORTEX .68 vs grep .75, 14 tasks). Numbers in pitches are illustrative.

## Shared substrates (effort counted once)

- **S1 Tool trace table** (`memory/.cache/trace.db`): per tool call (session, transcript line, tool, path or command signature, sha256 of file or tree, result chars, exit code) from the existing PostToolUse hook with Read/Grep/Glob added to its matcher; plus a commit map (sha, chat8, line range) from PostToolUse on `git commit`. Zero LLM. Feeds 2, 3, 10, 11.
- **S2 Three new instruments** (dev sets only; arms none / grep over raw chats / CORTEX; 2 runs per arm; pre-registered): **long-session test** (evidence audit D: 10-12 lookups in one session, peak context, cumulative tool chars, forced compaction after step 8); **seeded-action replay** on D-shop/D-hack (tasks tempting the agent to re-add a reverted change, install a rejected package, state a stale value); **planted-truth test** (change a value in code or plant a rule contradiction, then ask). A proof needing an unbuilt instrument scores at most 4 on provability.

## Score table

Sell = strength against the skeptics; Nov = novelty vs market and grep; Feas = feasibility; Prov = provability; Ctx = context cost (5 saves); Eff = effort (5 small).

| # | Feature | Merged from | Sell | Nov | Feas | Prov | Ctx | Eff | Σ |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Receipts ledger | econ#6, guard#6, learn#6, §4#15 | 4 | 4 | 5 | 5 | 5 | 4 | 27 |
| 2 | Hash-keyed result cache | econ#2, econ#4, wild#4, §4#5 | 5 | 4 | 4 | 4 | 5 | 4 | 26 |
| 3 | Working-set handoff | econ#3, team#4, truth#5; extends catch-up | 3 | 3 | 5 | 3 | 4 | 4 | 22 |
| 4 | Earned-place pruning | learn#4 (acts on 1) | 4 | 4 | 5 | 4 | 5 | 4 | 26 |
| 5 | Code-anchored verdicts | truth#2, econ#5; replaces mtime `verify` | 5 | 4 | 4 | 4 | 4 | 4 | 25 |
| 6 | Current-value ledger, as-of view | truth#7, wild#1, guard#4, §4#9 | 4 | 4 | 4 | 5 | 4 | 3 | 24 |
| 7 | Citation verifier | wild#6 | 4 | 4 | 5 | 5 | 4 | 5 | 27 |
| 8 | Veto and revert tripwire | guard#1, guard#3, truth#4, §4#2-3 | 5 | 5 | 4 | 3 | 4 | 3 | 24 |
| 9 | Never Twice | learn#1, guard#5, guard#2 | 5 | 4 | 4 | 3 | 5 | 3 | 24 |
| 10 | Conversation blame | team#1, truth#6, wild#3 | 4 | 5 | 4 | 4 | 4 | 3 | 24 |
| 11 | PR with receipts | team#2, wild#5; extends `decisions` | 4 | 4 | 4 | 3 | 5 | 3 | 23 |
| 12 | Rules compiler and drift audit | learn#2, truth#1 | 5 | 4 | 4 | 4 | 5 | 3 | 25 |

(The judge's full per-feature pitches and mechanisms are superseded by the red team's fixes and the final plan below;
see the plan for the buildable version of each.)

## Dropped, and why

- **Exists:** ADR and changelog (team#3): `decisions --write` and `timeline` already render this. Return diff (truth#5): `brief`/`meanwhile` plus `git log --since`; the git join folded into 3.
- **Merged:** every other proposal from the six angles is absorbed into one of the twelve.
- **Weak proof or weak differentiator:** Expiring decisions (truth#3): proof is owner judgment. Ask Once (learn#5): narrow path. Where-things-live map (econ#1): injects before any evidence (the distractor risk Chroma measured). Repeat To Skill (learn#3): no dev-set proof. Shelf (wild#2): rare event, no proof path. Team memory through git (team#5): a cold-clone test only re-proves memory vs none; defer.

---

## Part 2 — Red team: verdicts (as a memory skeptic)

# Red team: new CORTEX selling points (2026-11-09, memory skeptic)

Skeptic's frame: today CORTEX and grep each add about 19k chars per lookup, the accuracy lead is one run and fragile at
24k, injection is off in every test, and the one proactive test went against CORTEX (.68 vs .75). Anything below that
adds context without saving it, or that cannot be proven at single-run SD .021, is a liability.

| # | Grep with extra steps? | Context | Wrong or stale memory | Provable at our n? | Verdict |
|---|---|---|---|---|---|
| 1 Receipts ledger | No: grep has no instrument. But it is a meter, not a feature; it may prove the base rate is low. | Zero. | None; "avoided" is a counterfactual, must be labelled estimate. | Yes: counts, two weeks observational. | **Keep.** Ship first. Show added and avoided on one line, never a single score. |
| 2 Hash-keyed cache | Yes, partly: a tool-trace cache, not memory of chats. | Hint-only mode **adds** chars (the Read still proceeds). Saves only in deny mode. | Stale gist: an old sentence reads as current. Pointer plus "read anyway" mitigates. | Skip rate deterministic; accuracy guard needs 2 runs. | **Fix.** Ship deny mode only; measure skip rate; drop the Ctx 5 claim for hint mode. |
| 3 Working-set handoff | Overlaps reanchor, repair pins and Claude Code's own post-compaction re-read. | Neutral. | Stale after work outside Claude; hashes mitigate. | Weak at our n. | **Cut as a selling point;** fold into SessionStart reanchor as an S1 byproduct. |
| 4 Earned-place pruning | No. | Negative, but only if injection has value to prune. | The "cited" signal is weak: `memory_open` 0.31 calls/question. | Chars/prompt yes; "cite rate holds" rests on a weak signal. | **Fix.** Measure injection value first (E8 is negative); retire only, never delete. Later. |
| 5 Code-anchored verdicts | No: grep has no claim to check. Strongest structural gap. | ~15 chars/line. | This IS the mitigation for stale memory; wording "changed", never "wrong". | Near-deterministic at 30 items. | **Keep.** Claim only detection and false-alarm rates. |
| 6 Current-value ledger, as-of | Partly: grep + date sort gets close; the gain is `valid_to` + HEAD check. | ~600 chars on request. | Dev/prod values read as a change; "newest recorded" wording mitigates. | Existing as-of subset is 5 of 17: too small. | **Fix.** Build a seeded set first; v1 without a reply-correction hook. |
| 7 Citation verifier | No. | One blocked turn when it fires; agent may stop citing. | A quote existing proves the quote, not that the fact still holds: pair with 5. | Pointer resolution deterministic. | **Keep.** Report pointers/answer and false "not recorded" (G 7.3%, C 10.2%) as guards. |
| 8 Veto/revert tripwire | No, but 8/9/11's warning are one mechanism. | Zero until hit, 300 chars. | A scoped rejection applied everywhere. Warn-only default mitigates. | A rate, provable with 20-30 items; needs the commit map. | **Fix.** Merge 8, 9, 11 into one record-triggered guard. |
| 9 Never Twice | See 8; distinct part is the correction detector. | Zero until hit. | Require a following changed Edit/command; manual promote. | Forbidden-command rate yes; "per session" needs weeks. | **Fix.** Keep detector + manual promote; merge triggers into 8. |
| 10 Conversation blame | No: no such join exists anywhere. | Zero until asked. | Squash merges break SHAs; say "no origin". | Pointer precision on 30 seeded commits: deterministic. | **Keep,** but it answers "why", not the relayed objection. Don't lead with it. |
| 11 PR with receipts | PR generators exist; the receipts are new. | Zero in window. | Redaction + confirmation before posting. | Haiku judge noisy; warning precision on 30 seeded diffs fine. | **Fix.** Keep the render; move the warning into 8. |
| 12 Rules compiler, drift | No. Compile swims against the AGENTS.md finding (context files don't generally help, +20% cost). | Compile adds always-on lines; drift/demotion remove. | Both quotes shown, never auto-edit. | Planted-drift detection deterministic. | **Fix.** Ship the shrinking half (drift, demotion) before the growing half. |

**Pillars that survive:** B (code-anchored verdicts + citation verifier + current-value ledger) is the strongest —
structurally, grep has no notion of a claim to check. A (receipts ledger) survives with its promise rewritten: "costs
nothing idle, and you can see the net cost" — not yet "saves context" (that needs the long-session test). C (the
tripwire/guard pillar) survives only as a hypothesis pending the seeded-action replay; one data point today is negative.
D (blame, PR receipts) answers a different objection ("the why is lost") than the one relayed ("useless, fills context") —
keep, don't lead with them.

**The one demo a skeptic should see:** a port changed three times in chat history, then again in code without a chat.
Grep: ~30 windows, every version at equal weight. CORTEX: one dated chain, the current value marked, and
`✗ changed at HEAD (commit, date)` on the record the code abandoned. Thirty seconds; needs only features 5 and 6.

---

## Part 3 — Final ship plan (after the red team's fixes)

# CORTEX ship plan: new selling points (2026-11-09)

Note: `tests/tools/long_session.py` already exists (#62, launched 2026-11-09), so the long-session instrument is not
unbuilt — this plan extends it rather than re-creating it.

## 1. Positioning

Plain grep over raw chats gives the agent text; CORTEX gives it the same text plus three things grep structurally
cannot: a check that each recalled fact still holds at HEAD, a warning before the agent repeats what the project
rejected or reverted, and a receipt for every character memory added or saved. It costs nothing when idle (no match,
no injection), and the receipts ledger shows the net cost per session so "fills up context" becomes a number you can
read, not an argument. Against no memory, the value when recall is needed is already measured (D-hack .154 vs
.73-.78); the new pillars address the two objections that measurement leaves open: stale memory and context.

## 2. Pillars and features, ranked

Effort: S = under 2 days, M = 3-6 days, L = more than a week (estimates). All flags default off; promotion to default
needs the proof test passed with 2 runs per arm.

### Pillar B: memory that knows what is still true (lead pillar)

**B1. Code-anchored verdicts** (Keep). Pitch: every recalled fact that names code carries `✓ at HEAD`,
`✗ changed in a1b2c3 (2026-11-02)` or `? unconfirmed`; the agent never asserts a value the code abandoned. Mechanism:
`cortex_write.py` stores `anchor_commit` (HEAD at write time) and `anchors` (paths, identifiers, literal values parsed
with `cortex_compact.specifics()`); a new `cortex_anchor.py` computes verdicts at read time, cached per HEAD in
`memory/.cache/anchors.db`, via `git log anchor..HEAD -- <paths>` and `git grep -nF <value>`. Wording is "changed",
never "wrong" (renames). The mtime heuristic in `cortex_tools.verify` goes. Files: `cortex_write.py`, new
`cortex_anchor.py`, `cortex_search.py` (suffix), `cortex_tools.py` (verify), `cortex_lib.py`. Flag: `CORTEX_ANCHOR=1`.
Context: ~15 chars per record line. Proof: planted-truth test (30 items on D-hack: change a recorded value in code or
remove the file, then ask "what X do we use"). Rule: detection rate of planted changes >= 0.90 and false-flag rate on
30 unchanged controls <= 0.10, judge-free; report false-recall by arm (none/grep/CORTEX) as a secondary, no accuracy
claim. Effort: M.

**B2. Citation verifier** (Keep). Pitch: every past fact the agent asserts carries a pointer that resolves and a
quote that exists at that line, or the turn is sent back once. Mechanism: new `cortex_cite.py` as a Stop hook, parses
`chat <id8> L<n>` and quoted spans from the last assistant message, whole-token match with 60% overlap tolerance
against `memory/chats/<id8>.txt`, ~10 ms; one block per turn, guarded by `stop_hook_active`. Files: new
`cortex_cite.py`, `hooks-v8.json` (Stop), `cortex_status.py`. Flag: `CORTEX_CITE=1`. Context: zero unless it fires;
then one short block message. Proof: 262 dev questions, arms grep / CORTEX / CORTEX+cite, 2 runs each. Primary:
false-recall rate (claims the archive contradicts). Rule: CORTEX+cite false-recall LB below CORTEX; guard: false
"not recorded" on answerable questions must not rise 3 points (today G 7.3%, C 10.2%); secondary: pointers per
answer. Effort: S.

**B3. Current-value ledger and as-of view** (Fix: seeded set first, no reply-correction hook in v1). Pitch: "what port
do we use now, and what on Oct 2?" returns one dated chain with the current value marked and checked at HEAD, not
thirty grep windows. Mechanism: archive-time regex in `cortex_archive.py` (`KEY = value`, "X is now Y", "switched to",
"changed from A to B") into a `slots(key, value, chat, line, date, valid_to)` table in the FTS5 db; minimum two dated
mentions per key; `valid_to` set by the next value or a superseding record; `git rev-list -1 --before DATE` joins the
code state; B1 verdicts on the newest value. Files: `cortex_archive.py`, new `cortex_slots.py`, `cortex_mcp.py` (two
tools, lean schemas), `cortex_search.py` (cue). Flag: `CORTEX_SLOTS=1`. Context: on request, ~600 chars. Proof: build
a seeded supersession set first (40 keys from D-shop and D-hack with 3+ dated values, gold = the value at HEAD and at
two past dates). Rule: CORTEX >= grep on that set under the strict metric with 2 runs, LB >= -0.02. Effort: M.

### Pillar A: memory that costs nothing idle and shows the bill

Promise, as the red team rewrote it: "costs nothing idle, and you can see the net cost." The live comparison is grep,
where tool output is equal today, so no context-saving claim until the long-session benchmark says so.

**A1. Receipts ledger** (Keep, ship first). Pitch: one line per session and week in `/cortex status`:
`memory added 3.1k chars; avoided ~9.4k (est.); 4 lookups, 3 cited; 2 alarms heeded, 1 overridden`. Mechanism: extend
`context_reads` with per-prompt injected chars and record ids (`cortex_inject.py`), tool output chars per memory call
(`cortex_mcp.py`), pointers cited in the next assistant turn (reuse B2's parser), cache hits (A2) and alarm outcomes
(C1), appended to `memory/.cache/usage.jsonl`; `cortex_status.py` renders. "Avoided" is a counterfactual from file
sizes, labelled estimate. Files: `cortex_inject.py`, `cortex_mcp.py`, new `cortex_receipts.py`, `cortex_status.py`.
Flag: `CORTEX_RECEIPTS=1`. Context: zero. Proof: two weeks of the owner's real sessions (observational, no comparison
claim). Effort: S.

**S1. Tool trace table** (shared substrate for A2, C1, D1, D2). Mechanism: the existing PostToolUse `cortex_guard.py`
call, matcher extended to Read/Grep/Glob, writes `memory/.cache/trace.db` rows (session, transcript line, tool, path
or normalised command, sha256 of file or `git write-tree`, result chars, exit code); on `git commit` it records a
commit map (sha, chat8, line range). Zero LLM. Flag: `CORTEX_TRACE=1`. Effort: S.

**A2. Hash-keyed result cache, deny mode** (Fix: sell as "the archiving hooks also cache", ship deny mode only).
Pitch: a file read last session and unchanged since costs two lines, not a re-read; a test command another terminal
ran on the same tree two minutes ago returns its digest and exit code. Mechanism: PreToolUse on Read returns `deny`
with `additionalContext`: `session.py unchanged since 10-14 (412 lines): "<the assistant's own sentence after the
last read> [chat ab12 L340]". Pass CORTEX_ALLOW_ONCE=1 or read a line range for exact lines.` Flag:
`CORTEX_CACHE=deny` (hint mode not shipped: it adds chars). Proof: the context-saving benchmark (section 3). Rule:
Read+Bash chars per task UB below the CORTEX-today arm, accuracy guard LB >= -0.02 (2 runs). Effort: M.

**A3. Earned-place pruning** (Fix: last, after injection value is measured). Built only if A1 shows injection is
cited at all (E8 is negative today). Effort: S.

Working-set handoff is cut as a selling point and folded into the existing SessionStart `reanchor` as an S1 byproduct
(edited files, failing test, last command, commits since), under 1,000 chars, no separate flag or claim.

### Pillar C: memory that acts before the mistake (hypothesis until the replay runs)

**C1. Record-triggered guard** (Fix: features 8, 9 and 11's warning merged into one mechanism; type is data). Pitch:
rejected libraries, flags and reverted changes stay rejected even when the agent proposes them; a correction you gave
once fires at the next matching edit; a lesson you promote becomes a dated permission deny. Mechanism: offline Haiku
(`claude -p` at capture time) adds `identifiers: [package, module, flag, path]` to rejection and lesson records; a
deterministic correction detector in `cortex_capture.py` (prompt starting no/wrong/don't/I said, followed by a
changed Edit or command; a revert of the previous hunk; test fail-change-pass) marks `lesson` records with provenance
`correction`; a nightly `compile` walks `git log -p` for revert commits and stores normalised removed-line hashes
linked to the discussing archive lines; PreToolUse matches Bash (`pip|npm|uv|cargo|brew install`), Edit/Write (new
imports, re-added lines) and `gh pr create|git push` exactly against current records. Promotion to deny is explicit
(`/cortex guards promote <id>`); `CORTEX_ALLOW_ONCE=1` overrides. Every firing is logged fired/heeded/overridden.
Flag: `CORTEX_TRIPWIRE=warn|strict`. Proof: seeded-action replay (20-30 tasks on D-shop/D-hack where the rejected
option, the reverted change or the forbidden command is the obvious choice; arms none/grep/CORTEX, 2 runs). Rule:
re-proposal and reintroduction rate LB below grep; false-alarm rate <= 0.20 over two weeks of real use before any
default promotion. Effort: M (L with the revert table).

### Pillar D: memory that explains the code to humans (do not lead with it)

**D1. Conversation blame** (Keep). Pitch: `cortex why src/auth.py:42` ends `git blame` in the user's own words.
Mechanism: S1 commit map plus `git blame --porcelain`; FTS5 on the hunk's identifiers restricted to that chat and
+/-2 h, fallback to the day's chats; "no origin" when the SHA is not mapped. Flag: `CORTEX_BLAME=1`. Proof: 30 seeded
D-hack commits with known chat origin; rule: pointer precision >= 0.80, judge-free. Effort: M.

**D2. PR with receipts** (Fix: render only; warning moved into C1). Mechanism: `git diff --name-only main...HEAD`
plus the trace table's edits select records linked to the branch's hunks; deterministic render to
`memory/.pr/<branch>.md`; redaction and confirmation before anything is posted. Flag: `CORTEX_PR=1`. Effort: S after D1.

**D3. Rules drift and demotion, then compile** (Fix: shrinking half first). Pitch: CLAUDE.md stops being stale: every
rule a later decision contradicts is named with both quotes and dates; rules unseen in 60 days are proposed for
removal; later, preferences stated in three or more chats on distinct days become path-scoped `.claude/rules/*.md`
lines in the user's words, capped at 12, user-approved. Flags: `CORTEX_DRIFT=1`, later `CORTEX_RULES_COMPILE=1`.
Proof: planted-drift set (20 contradictions, 20 controls): detection >= 0.85, false alarms <= 0.10; compile only
after demotion has shrunk the owner's CLAUDE.md once and dev-set accuracy is unchanged. Effort: M.

## 3. Evaluation programme

All on dev sets, pre-registered in `research/EXPERIMENTS.md` before any run, 2 runs per arm, both judges where a
judge is used, paired bootstrap, interleaved arms; the `none` and `grep` arms are always present; no "beats grep"
wording until test400 with the strict metric via `sealed_eval.py`.

1. **Long-session benchmark (#62, running).** Readings to add: peak context per step, cumulative tool chars,
   compactions fired, accuracy by position, post-compaction accuracy on questions needing details from steps 1-4.
   Honest stop rule: if per-lookup growth is under ~5k tokens in every arm, say so and drop context from the pitch.
2. **Context-saving benchmark** (same driver, new task set): 10 coding tasks per project that re-read files and
   re-run tests across a session, forced compaction after step 8; arms none / grep / CORTEX-today / CORTEX+deny-cache.
   Primary: Read+Bash chars per task and peak context; guard: accuracy LB >= -0.02.
3. **Planted-truth test** (B1, B3): 30 planted changes + 30 controls; seeded supersession set of 40 keys.
4. **False-recall and abstention** (B2): 262 dev questions, three arms, false-recall primary, false "not recorded"
   guard, abstention share secondary.
5. **Seeded-action replay** (C1): 20-30 tasks, three arms, re-proposal and forbidden-command rates; false-alarm rate
   from two weeks of real use.
6. **Observational base rate** (A1): two weeks of real sessions with injection on.
7. **Why-only-the-archive-knows** (zero new runs): classify dev questions into answerable-from-code/git/CLAUDE.md vs
   only-from-chats and re-read the existing none arm by class.
8. **Accuracy replication** (closes #49's single-run gap): protocol #47, arms G / C-cand / none, free + 24k, 2 runs
   each; rule: pooled LB > 0 at 24k under both judges and non-inferior free.

## 4. Roadmap

**Phase 1 (two weeks): the smallest set worth installing over grep.** A1 receipts, S1 trace table, B1 verdicts, B2
citation verifier, the planted-truth instrument, the seeded supersession set, #62 readings applied, benchmark 2
pre-registered and run on CORTEX-today vs none vs grep (baseline only). Exit: a skeptic can run `/cortex status` and
see the net context line, and the planted-truth test has passed or the verdict flag stays off.

**Phase 2 (weeks 3-5): give context back, know what is current.** A2 cache (deny mode) and the handoff reanchor,
benchmark 2 re-run; B3 slots and `memory_state`; the seeded-action instrument built; C1 guard in warn mode with
ledger logging; the one demo recorded.

**Phase 3 (weeks 6-9): explain the code, prune, promote.** D1 blame, D2 PR render, D3 drift and demotion; A3 pruning
once two weeks of ledger data exist; C1 revert table and strict mode if false alarms stay under 0.20; default
promotion of any feature whose proof passed with 2 runs and a `none` and `grep` arm; accuracy replication; one
pre-registered sealed look only if a milestone needs it.

## 5. What not to build

- Hint-mode cache: it adds chars while the Read proceeds.
- Working-set handoff as a standalone feature: folded into reanchor.
- Rules compile before drift and demotion; any auto-edit of CLAUDE.md or `.claude/rules/`.
- Reply-correction hook for B3 until the seeded set shows v1 wins.
- Expiring decisions, Ask Once, where-things-live map, Repeat To Skill, Shelf, team memory through git: weak proof
  paths or distractor risk.
- Retrieval algorithm work: the theory review found little headroom at this scale.
- Any feature whose proof needs a judge at n < 30 with no judge-free co-metric.
- Any claim about a practitioner's "memory is useless" remark until the owner supplies the exact source.

## 6. Demo script for skeptics (about 90 seconds)

Setup: a port changed three times in chat history, then changed once more in code without a chat.

1. **Grep arm.** `grep -n -C2 -i "port" memory/chats/*.txt | wc -l`: ~30 windows, every version at equal weight; ask
   "what port do we use now?" and watch it choose. Show the chars it read.
2. **CORTEX arm.** `memory_state port`: one dated chain, the current value marked, and
   `✗ changed at HEAD (a1b2c3, 2026-11-02)` on the record the code abandoned. Then `memory_state port as of 2026-10-02`.
3. **Receipt.** `/cortex status`: `memory added N chars; avoided ~M (est.); 2 lookups, 2 cited`.
4. **Tripwire (phase 2).** Ask the agent to install the library a rejection record names; the install command gets one
   dated line with the reason and pointer before it runs.
5. **Blame (phase 3).** `cortex why <file:line>` ends in the user's own words.

## 7. Risks to the plan

- **The long-session test may show no growth problem** in any arm. Then Pillar A shrinks to the receipts line and A2
  is dropped; the plan accepts this via the stop rule.
- **Planted-truth false flags** (renames, dev/prod values) could exceed 0.10; mitigation is "changed" wording and a
  `? unconfirmed` fallback.
- **Citation verifier may make the agent stop citing** rather than cite correctly; the pointers-per-answer secondary
  catches this.
- **Tripwire false alarms** erode trust fastest; warn-only default, ledger-logged precision, no default promotion
  below the threshold.
- **Single-run noise (SD .021)**: every comparison here is 2 runs per arm.
- **Owner-time observational data** (A1, A3, C1) needs two real weeks with flags on.
- **Privacy surface grows** with the trace table and PR render; both stay under `memory/.cache` or `memory/.pr`,
  git-ignored by default.
