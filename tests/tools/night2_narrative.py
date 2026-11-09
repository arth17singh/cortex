"""Interpretive text for the 2026-11-09 morning reports (build_night2_reports.py). Numbers quoted here are copied from the
ledger (research/EXPERIMENTS.md), where each was written from its result file; every chart and table on the pages is
computed from the result files at build time. Sections still None render as "narrative not written yet"."""

FAILURES = """
<div class="grid g2">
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
INTERACTIONS = None
REFANS = None
ARCH = None
LIMITS = None
RECS = None
REF_STATUS = {}
