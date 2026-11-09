"""Interpretive text for the 2026-11-09 morning reports (build_night2_reports.py). Numbers quoted here are copied from the
ledger (research/EXPERIMENTS.md), where each was written from its result file; every chart and table on the pages is
computed from the result files at build time. Sections still None render as "narrative not written yet"."""

FAILURES = """
<div class="grid g2">
<div class="card"><h3>Two treatments never reached their arms</h3><p>Found at 06:30-06:41 on 2026-11-09 by checking the
recorded streams, before the remaining grades were read. <b>#54 (b), the search-first gate:</b> 0 gate messages in 455
answers of the gate arm, although some agents grepped the archive first. The answer harness starts agents with
<code>claude -p --no-session-persistence</code>; a probe with exactly those flags showed that hooks receive a transcript
path that does not exist, and the gate treats an unreadable transcript as "already searched" so that it never blocks a real
user by mistake. The earlier check and the unit test used hand-made transcript files. <b>#50, the free-components
bundle:</b> its arms ran from skill snapshots taken before the code for duplicate folding, bounded opens and the lean tool
surface was committed; the streams show all six CORTEX tools offered, exactly as in C. Only the lean rules file (721
instead of 5,196 characters) reached the arms. Both experiments are void as tests of their treatment and their
pre-registered readings are not applied; the gate arm is reported as a second run of G+C-cand and the #50 arms as
"candidate + lean rules". <b>Fix (applied):</b> the arm builder now stops when a flag it is given is not implemented in the
arm's snapshot (tested on the stale snapshot); every answer run gets a delivery check on its streams before its reading.</p></div>
<div class="card"><h3>Smaller incidents of the night</h3><ul>
<li>One D-hack question (TF04) was refused by the API's safety filter in every arm and condition (12 of 12 folders). It
scores 0 everywhere, so it adds nothing to any paired difference but lowers each D-hack arm's mean by 1/81.</li>
<li>Four gate-arm builds started in parallel raced to create the shared skill snapshot; one failed (D-shop, free search).
It was rerun, then stopped at 21 answers when the gate failure was found. The builder now tolerates the race.</li>
</ul></div>
<div class="card"><h3>Integrity: the round-3 grep arm was handicapped</h3><p>The plain-grep arm of round 3 allowed only
<code>grep|rg|head|tail|sed -n|cat|wc|ls|find|cd</code>, and the call budget counted a call before the permission check, so
a denied pipe through <code>cut</code>/<code>sort</code>/<code>uniq</code> cost one of the 3 calls. Real allowlist denials
hit 11 and 12 of 90 D-shop questions (runs 1/2) and 8 and 9 of 81 D-hack questions. Every earlier 3-call lead of CORTEX
over grep (+0.117 / +0.133 in round 3, #37, #38) was measured against that grep; the size of the bias is unknown and was not
corrected after the fact. A design-workflow critic first claimed 51 denials; most were the budget hook stopping a 4th call
(the protocol working as designed) and the ledger records the corrected counts. <b>Fix:</b> protocol #47's fair grep arm
(every read-only text tool, a path guard, and a search note written with the same care as CORTEX's instructions).</p></div>
<div class="card"><h3>The host moved large outputs to files</h3><p>The #47 smoke run found that Claude Code moves a Bash
result above ~30,000 characters to a file with a 2k preview, after the context-cap hook's rewrite, so a 30,000 per-call
ceiling plus the marker tipped outputs over and an agent would have seen only a preview. <b>Fix:</b> per-call ceiling 29,500
(re-probed: 29,571 characters delivered inline); MCP results stay inline below 50,000. The same check found that the
<code>ceil_out</code> marker could push memory_open past 50,000; it now reserves room for the marker (unit-tested).</p></div>
<div class="card"><h3>Harness bugs caught before scoring</h3><ul>
<li>Arms built inside the repo were refused by the builder's guard ("arms must live outside the repo"); arms moved out.</li>
<li>grep + CORTEX arms on LongMemEval: the adapter's <code>memory/chats/.gitignore</code> hid the archive from grep; the
build assertion caught it and the builder now removes that file for grep arms too.</li>
<li>The grader crashed when an answers folder was missing; it now skips absent folders.</li>
<li>A commit step that staged a git-ignored path failed and stopped a chained launch of #49; relaunched after committing only
tracked files.</li>
<li>The first diagnosis workflow passed a placeholder instead of the item list ("pipeline() expects an array"); fixed by
passing the real list.</li></ul></div>
<div class="card"><h3>Session exit and record errors</h3><ul>
<li>2026-11-08 ~16:20: the session exited and took every background job with it (#31 at 75/75/74 of 91 answers). All jobs
were relaunched detached; run_eval resumes finished answers, so #31 kept its pre-registered protocol.</li>
<li>Ledger times: the #32/#33/E9 entries (2026-11-08) and the #38 entries (2026-11-09, written 02:29, first stamped 02:40)
carried wrong times; both were corrected with a dated note and no content change.</li>
<li>Query-time Haiku is parked, not failed: the only transport without an API key is the CLI at 22-36 s per call, far above an
interactive search budget.</li></ul></div>
</div>"""

REPRO = """
<div class="card"><p>Branch <code>v8</code> of the private repository; every result below is reproducible from the commit
named in its ledger entry. Dev sets only: D-shop (90), D-hack (81), D-bb (+ literal, relational), LongMemEval-S dev (91-100
questions). The protected sets (LongMemEval test400, compaction 199, proactive 27) were not opened.</p>
<ul>
<li><b>Referee</b>: <code>python3 tests/tools/ablate.py --base &lt;cfg&gt; --configs tests/results/ablation/configs-&lt;run&gt;.json --out tests/results/ablation/&lt;run&gt;</code>
(8,000 characters, paired bootstrap 4,000 resamples, seed 0; <code>ABLATE_NO_LME=1</code> for #51).</li>
<li><b>3-call answer runs</b> (#37/#38/#38b): <code>tests/eval-data/round2/r4.sh</code>, <code>r5.sh</code>, <code>r5b.sh</code>;
effects: <code>python3 tests/tools/answer_effects.py</code>.</li>
<li><b>Protocol #47 runs</b> (#49/#50): <code>tests/eval-data/round2/p47.sh</code> and <code>p47b.sh</code> (D-shop, D-hack),
<code>python3 tests/tools/sealed_eval.py --set lme-dev --p47 --name &lt;run&gt; --variants ... --budget 0|24000</code> (LongMemEval dev);
report: <code>python3 tests/tools/p47_report.py --pairs gc-cand:grep,cand:grep,...</code>; readings:
<code>python3 tests/tools/build_night2_reports.py --readings</code>.</li>
<li><b>Context-cap hook</b>: <code>tests/tools/context_cap_hook.py</code> (env <code>CORTEX_CTX_CAP</code>, <code>CORTEX_CALL_CHARS=29500</code>,
<code>CORTEX_CALL_CEIL=12</code>), registered by <code>tests/tools/build_arms_v2.py --ctx-cap ... --fair-grep --no-inject</code>.</li>
<li><b>Profiles</b>: <code>CORTEX_PROFILE=best-referee</code> or <code>candidate</code> (<code>skills/cortex/scripts/cortex_lib.py</code>);
every flag and its evidence: <code>skills/cortex/reference/flags.md</code>.</li>
<li><b>Unit tests</b>: <code>python3 tests/test_v9_flags.py</code>. <b>Usage</b>: <code>python3 tests/tools/usage7d.py</code>.</li>
<li><b>These pages</b>: <code>python3 tests/tools/build_night2_reports.py</code> (about two minutes; bootstrap in pure Python).</li>
</ul></div>"""

# Filled after the last runs are read (none of these may be written before the results they interpret).
WORK_SUMMARY = None
P47_LEAD = None
NEXT = None
BOTTOM = None
VSGREP_LEAD = None
VSGREP = None
WORKED = None
INTERACTIONS = """
<p class="lead">#38 split the best configuration of 2026-11-08 into its parts at the answer level (3-call budget, one run per
new arm, D-shop 90 + D-hack 81). The parts do not add up, and the two low-overlap projects disagree.</p>
<div class="grid g2">
<div class="card"><h3>The leftover strip interacts with ranking</h3><p>Added to the keyword arm it is harmful on D-hack
(−0.093 [−0.167, −0.025], primary judge; v2 −0.062, bound at 0). Added to the hybrid arm it is not resolved on D-hack
(+0.012 [−0.043, +0.074]) and harmful on D-shop under the v2 judge only (−0.078 [−0.150, −0.006]). The interaction term
is +0.105 [+0.012, +0.210] on D-hack (primary) and −0.117 [−0.222, −0.011] on D-shop (v2 only): with dense ranking in
front, the grep-ranked lines stop hurting on one project and start hurting on the other.</p></div>
<div class="card"><h3>Dense fusion trades categories</h3><p>On D-shop (primary judge) dense fusion helps current-state
(+0.321 [0.000, +0.607], n=14) and vague-temporal questions (+0.350 [+0.100, +0.650], n=10) and hurts indirect-detail
(−0.250 [−0.500, −0.042], n=12); on D-hack its overall effect has the opposite sign (−0.049 [−0.130, +0.031]). A
configuration tuned on pooled numbers hides these trades; the per-category tables are kept for that reason.</p></div>
</div>"""
REFANS = """
<div class="grid g2">
<div class="card"><h3>The referee and the answers disagree on the strip</h3><p>The judge-free referee kept the leftover
strip decisively (#15d: evidence seen +0.056 [+0.037, +0.078] pooled, LongMemEval dev .605 → .799, every pre-registered
criterion met). At the answer level the same strip is the only part of the best configuration with a measured harm
(#38). The referee measures what one search call puts in front of the agent at 8,000 characters; an agent iterates, so a
better first pack is worth less than its evidence gain suggests, and lines that look like evidence can end a search
early.</p></div>
<div class="card"><h3>Retrieval gains stop at a ceiling</h3><p>On LongMemEval dev the retrieval gain did not reach the
answers (#31: grep .907, bundle .879, best .874 at a 3-call budget): grep agents find lexical evidence anyway, and an
answer's score is a step function of the evidence text it has seen. Since #38 a referee KEEP is a <i>candidate</i>
until an answer run confirms it, and new features stay opt-in until then.</p></div>
</div>"""
ARCH = """
<div class="grid g2">
<div class="card"><h3>Context, not calls, is the budget</h3><p>A call cap rewards tools that return the most text per
call and punishes cheap precise probes: the "count-mode trap" seen under 3 calls is an artefact of that cap. Protocol #47
budgets characters of tool output instead (free search and a 24,000-character cap, the same hook and marker in every
arm). Measured on the recorded D-shop answers, CORTEX's outputs carry 1.2-1.4× the new cited evidence per character
of plain grep's (#53).</p></div>
<div class="card"><h3>Where the context goes</h3><p>Agents rarely re-read: 1-2.5% of tool characters repeat a line
already received in the same question (#52), so session de-duplication is not the lever. The lever is the precision of
each result: memory_search adds new evidence in 75-83% of its calls, memory_grep in only 16-29% (#53). CORTEX also pays a
fixed price every turn: tool definitions and rules raise the first-turn context from 18.7k tokens (grep) to 20.3k
(CORTEX) and 22.8k (grep + CORTEX); the lean reading surface (C8) cuts the tool definitions from 4,876 to 2,169
characters.</p></div>
<div class="card"><h3>A superset must also route</h3><p>Giving the agent grep and CORTEX together does not give it the
better of the two. On D-shop the grep + CORTEX agent that greps the archive first scores .17-.46 on those questions
where CORTEX alone scores .58-.78, and matches or beats CORTEX alone when it searches first (#54, exploratory; the gate
that enforces one search before archive reads is pre-registered with its primary reading on other sets).</p></div>
<div class="card"><h3>Evidence size bounds any cap</h3><p>The cited evidence of a D-shop question is 6,059 characters at
the median and 25,583 at the 90th percentile; only 59% of questions fit their evidence in 8,000 characters. An 8,000 cap
tests one truncated call, so development uses 24,000 and free search, and 8,000 is kept for the final claim.</p></div>
</div>"""
LIMITS = """
<div class="card"><ul>
<li><b>One run per arm.</b> The 95% intervals are paired bootstraps over questions; they do not include run-to-run
variation of the agent, which earlier rounds showed is not small.</li>
<li><b>LLM judges.</b> A Haiku ×3 per-fact judge with majority vote is the primary metric, the v2 judge a check; judges
disagree on disputed verdicts, and CORTEX's recall line reached the judge in 86-100% of CORTEX answers of #49 (one
confirmed wrong verdict). The pre-registered grading stands; future runs strip that line.</li>
<li><b>Development sets reused.</b> D-shop, D-hack and LongMemEval dev have been used for every decision; adaptive reuse
inflates apparent gains. Claims wait for the sealed test300 looks (at most five) and the final100 split.</li>
<li><b>Set mix.</b> D-shop and D-hack questions were written to share few words with their evidence (grep is weak there
by design); LongMemEval questions are lexical and synthetic (grep is strong). Pooled results depend on the mix, so
every reading also checks each set.</li>
<li><b>Earlier grep baselines were handicapped.</b> The round-3 grep arm lost a call to its narrow allowlist in 8-12
questions per run; #37/#38 comparisons against it are descriptive only. Protocol #47's fair grep arm fixes this.</li>
<li><b>Exploratory findings.</b> The first-tool pattern behind #54 was found post hoc on D-shop; its primary test uses
only D-hack and LongMemEval dev.</li>
<li><b>What a cap counts.</b> The context cap counts tool output only; instructions and tool definitions (about 2k tokens
more for CORTEX) are reported as first-turn tokens, not capped.</li>
</ul></div>"""
RECS = None
REF_STATUS = {'cand+nomic': 'notkept', 'cand+cc': 'notkept', 'cand+nomic+cc': 'notkept'}   # #51, ledger 04:22
