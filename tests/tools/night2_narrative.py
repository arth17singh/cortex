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
<li><b>First-tool split</b> (#54 a): <code>python3 tests/tools/first_tool.py --sets D-shop,D-hack</code>.</li>
<li><b>Delivery checks</b>: the arm builder exits when a <code>CORTEX_*</code> flag is not implemented in the arm's skill
snapshot; gate denials are counted in the streams (the "What the gate did" table); the tools offered are in each stream's
init event.</li>
<li><b>Unit tests</b>: <code>python3 tests/test_v9_flags.py</code>. <b>Usage</b>: <code>python3 tests/tools/usage7d.py</code>.</li>
<li><b>These pages</b>: <code>python3 tests/tools/build_night2_reports.py</code> (about two minutes; bootstrap in pure Python).</li>
</ul></div>"""

# Filled after the last runs are read (none of these may be written before the results they interpret).
WORK_SUMMARY = """
<div class="card"><p>The night after the 2026-11-08 reports ran in four strands. <b>Fair answer runs</b> (protocol #47,
#49): a grep agent with every read-only text tool against CORTEX alone and grep + CORTEX, free and at a 24,000-character
cap, on D-shop, D-hack and LongMemEval dev; both CORTEX arms meet the pre-registered "beats grep on dev" reading.
<b>Explanations</b>: the parts of the old best configuration at a 3-call budget (#38, #38b), cross-call repetition (#52),
evidence per character by tool (#53) and the first-tool split behind the routing loss (#54 a). <b>Referee</b>: a
longer-window embedder and convex score fusion (#51, none kept). <b>Integrity</b>: a delivery audit found two treatments
that never reached their arms (#50, #54 b); both are void, the gate is fixed and re-running (#55), and the arm builder now
refuses flags missing from an arm's code. Sealed look 1 (grep vs CORTEX alone, chosen by the pre-registered rule) runs
after these reports.</p></div>"""
P47_LEAD = ("Arms: G = plain grep with every read-only text tool and a careful search note; C = CORTEX alone (candidate profile); "
            "G+C = the same grep plus CORTEX; C2 / G+C2 = the #50 arms, which received only the lean rules file (void as a bundle "
            "test, descriptive); G+C run 2 = the #54 gate arm with the gate inert (a replicate of G+C). Conditions: free search "
            "and a 24,000-character cap on tool output (same hook, same marker in every arm). Readings are the pre-registered "
            "#47 rules, applied by the builder.")
NEXT = """
<div class="card"><ol>
<li><b>#55, running since 07:09:</b> the fixed search-first gate, with a delivery check before any score is read, then the
pre-registered reading against the mean of the two G+C-cand runs.</li>
<li><b>Sealed look 1 on test300:</b> grep against CORTEX alone, free and 24k in one invocation, recall line stripped in
both arms, totals only.</li>
<li><b>Replicates:</b> a second run of G and C on the development sets, to see whether the margins at the cap survive
run-to-run variation.</li>
<li><b>Grep's remaining wins:</b> indirectly stated details and multi-session counting; memory_grep precision (71-84% of its
calls add no new evidence, #53).</li>
<li><b>The #50 bundle on a fresh arms root</b>, if still worth it: the lean rules alone cut tokens processed by 8,807 per
question in free search (C2 − C) at a score change that is not resolved.</li>
<li>Write-time Haiku keys for questions that share no words with their evidence (parked behind the answer runs).</li>
</ol></div>"""
BOTTOM = """
<div class="callout"><p><b>On the development sets, under a fair protocol, CORTEX meets the pre-registered "beats grep on
dev" reading in both forms tested: alone and alongside grep.</b> Against a grep agent with every read-only text tool and a
careful search note, over 262 questions in three sets: CORTEX alone +0.055 [+0.002, +0.109] at a 24,000-character cap and
+0.055 [+0.010, +0.103] in free search; grep + CORTEX +0.052 [+0.004, +0.097] and +0.076 [+0.032, +0.120]. These are
development results, one run per arm on sets used for every decision, with thin margins at the cap. The sealed test300
look (grep against CORTEX alone, the arm the pre-registered rule selected) is the first held-out check.</p></div>
<div class="grid g2">
<div class="card"><h3>Where the gain is</h3><p>Low-overlap projects carry it: CORTEX alone +0.130 on D-hack at the cap and
+0.100 on D-shop in free search. On LongMemEval dev, whose questions share words with their evidence, CORTEX ties grep
(−0.022 at the cap, +0.033 free) and reads more. By question type, task scenarios (+0.364 on D-shop), vague-temporal
questions (+0.300) and knowledge updates (+0.200 on LongMemEval) favour CORTEX; indirectly stated details (−0.125
[−0.292, 0.000] on D-shop) and multi-session counting (−0.077, not resolved) lean towards grep.</p></div>
<div class="card"><h3>What it costs</h3><p>Tool characters equal grep's (free search −75 [−1,985, +1,828] per question),
but a CORTEX agent takes fewer turns, so the model processes about 30,000 fewer tokens per question in free search
(−30,127 [−37,813, −22,683]) and 19,213 fewer at the cap. CORTEX pays about 1,556 more first-turn tokens for its tool
definitions and rules.</p></div>
<div class="card"><h3>How firm it is</h3><p>Firm in free search, fragile at the cap. Under the second judge neither arm
is more accurate at the cap (CORTEX alone +0.031 [−0.025, +0.088]; grep + CORTEX +0.046 [0.000, +0.092], lower bound
exactly zero), while both stay better in free search (+0.055 [+0.008, +0.105]; +0.067 [+0.021, +0.115]). Leaving out the
questions with run errors puts CORTEX alone's cap lower bound at −0.002; grep + CORTEX holds (+0.052 [+0.008, +0.100]).
The one run-to-run replicate moved by −0.006 [−0.041, +0.029] in free search and −0.002 [−0.040, +0.038] at the cap: small,
but the same size as the margins at the cap.</p></div>
<div class="card"><h3>What failed</h3><p>Two treatments never reached their arms (the #50 bundle, the #54 gate run): both
are void, the gate is fixed and re-running as #55, and the builder now refuses missing flags. Adding grep to CORTEX
changes nothing on average (−0.004 at the cap, +0.021 free): agents that grep first lose questions CORTEX alone answers
(−0.333 on those D-shop questions), and agents that search first are on par with CORTEX alone. Of the night's referee
work, the candidate profile was kept (#48, +0.022 [+0.009, +0.036] over the previous best) and is the CORTEX measured in
#49; the longer-window embedder and convex fusion were not (#51).</p></div>
</div>"""
VSGREP_LEAD = ("Protocol #47 gives grep its best chance: every read-only text tool, a search note written with the same care as "
               "CORTEX's instructions, the same context hook and per-call ceiling, and two budgets (free search and a 24,000-character "
               "cap on tool output). Three development sets, 262 questions per condition; Haiku ×3 per-fact judge (primary) with "
               "the v2 judge as a check; paired bootstrap over questions.")
VSGREP = """
<div class="grid g2">
<div class="card"><h3>The readings</h3><ul>
<li><b>CORTEX alone (C − G):</b> more accurate at the cap (+0.055 [+0.002, +0.109]), not worse in free search (+0.055
[+0.010, +0.103]), no set clearly worse: <b>beats grep on dev</b>. Same accuracy with less context: no (tool characters
are equal).</li>
<li><b>Grep + CORTEX (G+C − G):</b> +0.052 [+0.004, +0.097] at the cap, +0.076 [+0.032, +0.120] free: <b>beats grep on
dev</b>.</li>
<li><b>C2 and G+C2</b> (candidate + lean rules; the bundle never reached them): not more accurate at the cap (+0.023,
+0.042). C2 is not worse than grep in free search (+0.053 [+0.004, +0.103]) and reads 3,394 fewer tool characters per
question.</li>
<li><b>Sealed look 1</b> runs grep against CORTEX alone, the rule's choice (pooled score at the cap .7996 vs .7958 for grep
+ CORTEX).</li></ul></div>
<div class="card"><h3>How to read them</h3><p>Pre-registered and applied mechanically, and still a development signal:
one run per arm, development sets reused for every decision, margins at the cap the size of the one measured run-to-run
shift, and 24k results that the second judge does not confirm for either arm (CORTEX alone +0.031 [−0.025, +0.088], grep +
CORTEX +0.046 [0.000, +0.092]); in free search both hold under both judges. "Beats grep" as a claim waits for the
sealed sets: test300 looks for milestones, final100 for the final claim.</p></div>
</div>"""
WORKED = """
<div class="grid g2">
<div class="card"><h3>Worked: CORTEX alone against a fair grep</h3><p>With the candidate profile (dense query built from
the agent's alternatives, untagged leftover strip, chunk fix), CORTEX alone answers better than an agent with every
read-only text tool and a careful search note: +0.055 at the 24,000 cap and +0.055 in free search over 262 development
questions (#49, primary judge). It needs fewer turns, so the model processes about 30,000 fewer tokens per question in
free search. The gains sit where the question's words differ from the evidence or the latest state matters: task
scenarios (+0.364 on D-shop, +0.175 on D-hack), vague-temporal questions (+0.300, D-shop), holistic overviews (+0.222,
D-hack) and knowledge updates (+0.200, LongMemEval dev).</p></div>
<div class="card"><h3>Where grep still wins</h3><p>Exact details stated indirectly (D-shop indirect-detail: grep .96, CORTEX
.83, −0.125 [−0.292, 0.000]), how a decision's rationale evolved (D-hack, −0.114 [−0.250, +0.023]) and multi-session
counting on LongMemEval (−0.077 [−0.212, +0.058]). On LongMemEval dev the two tie overall (24k −0.022, free +0.033) and
CORTEX reads more: +7,134 tool characters per question in free search. Grep's strength is wide, exhaustive reading of
lexical matches; CORTEX's is finding evidence that shares few words with the question.</p></div>
<div class="card"><h3>Failed or not kept</h3><ul>
<li>A longer-window embedder (nomic-embed-text) lowered evidence seen and was harmful on D-shop (−0.033 [−0.066,
−0.001]); convex score fusion kept the exact lexical winner near the top but did not move evidence seen (+0.009
[−0.009, +0.028]) (#51).</li>
<li>Removing memory_grep from the best configuration (#38b) was not resolved under either judge.</li>
<li>The leftover-strip feature, decisive at the referee, is the one part of the old best configuration with a measured
harm in answers (keyword arm on D-hack, −0.093 [−0.167, −0.025]; #38).</li>
<li>Giving the agent grep and CORTEX together did not add up to the better of the two (routing, see the gate section).</li>
</ul></div>
<div class="card"><h3>Why</h3><p>An agent iterates: a better first result is worth less than its evidence gain suggests,
and a grep agent recovers lexical evidence by reformulating. CORTEX wins when the evidence cannot be reached by the
question's words at all, and when fewer, denser results save turns. It loses where exhaustive lexical reading is the
task. The two failed treatments (#50, #54 b) are a separate lesson: a feature is not tested until the run's own
transcripts show it acting.</p></div>
</div>"""
GATE_LEAD = ("When grep and CORTEX are both available, the agent's first move decides the outcome (#54 a). The search-first "
             "gate makes that move for it: no archive read until memory_search has run once, then grep is fully available. "
             "Its first answer run tested nothing, because the gate never fired in the harness.")
GATE = """
<div class="grid g2">
<div class="card"><h3>What the void run measured instead</h3><p>Every answer of the gate arm ran with the gate inert, so
the arm repeats #49's G+C-cand under identical settings. That makes it the first run-to-run replicate in this project:
in free search the second run differs from the first by −0.006 [−0.041, +0.029] (D-hack + LongMemEval dev pooled); the
charts above show both conditions. Differences of that size are noise for one arm and one judge.</p></div>
<div class="card"><h3>The fix and the re-run</h3><p>The guard now writes a per-session marker when memory_search is
called and checks it before the transcript, so it works without a saved session. Through the same harness and flags, an
archive grep before any search was denied with the gate's message and the same grep after memory_search was allowed.
#55 re-runs the arm on that code with the #54 (b) design, compares it with the mean of the two G+C-cand runs, and is void
unless its own streams show the gate acting (at most 2% of questions with an unblocked archive read before the first
search).</p></div>
</div>"""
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
of plain grep's (#53). Because a CORTEX agent needs fewer turns, the model processes about 30,000 fewer tokens per
question in free search (−30,127 [−37,813, −22,683], #49) while the tool characters are the same (−75 [−1,985, +1,828]):
every extra grep turn re-sends the whole conversation.</p></div>
<div class="card"><h3>Where the context goes</h3><p>Agents rarely re-read: 1-2.5% of tool characters repeat a line
already received in the same question (#52), so session de-duplication is not the lever. The lever is the precision of
each result: memory_search adds new evidence in 75-83% of its calls, memory_grep in only 16-29% (#53). CORTEX also pays a
fixed price every turn: tool definitions and rules raise the first-turn context from 18.7k tokens (grep) to 20.3k
(CORTEX) and 22.8k (grep + CORTEX); the lean reading surface (C8) would cut the tool definitions from 4,876 to 2,169
characters (measured on the code; it never reached the #50 arms).</p></div>
<div class="card"><h3>A superset must also route</h3><p>Giving the agent grep and CORTEX together does not give it the
better of the two. When the grep + CORTEX agent's first call reads the archive with grep, it scores far below CORTEX
alone on the same questions (D-shop, four arm-conditions pooled: .322 vs .656, −0.333 [−0.467, −0.200]); when it
searches first it matches CORTEX alone (+0.013 [−0.027, +0.052]). On D-hack the split replicates at the pre-registered
threshold (−0.150 [−0.350, 0.000]) but on only 10 question-cells (#54 a). The loss sits in task-scenario questions:
on D-shop CORTEX alone scores +0.364 [+0.205, +0.545] above grep there, grep + CORTEX −0.023 [−0.159, +0.114]. A gate
that enforces one search before archive reads was built; its first answer run never applied it (void) and the fixed
gate runs as #55.</p></div>
<div class="card"><h3>Evidence size bounds any cap</h3><p>The cited evidence of a D-shop question is 6,059 characters at
the median and 25,583 at the 90th percentile; only 59% of questions fit their evidence in 8,000 characters. An 8,000 cap
tests one truncated call, so development uses 24,000 and free search, and 8,000 is kept for the final claim.</p></div>
</div>"""
LIMITS = """
<div class="card"><ul>
<li><b>One run per arm.</b> The 95% intervals are paired bootstraps over questions; they do not include run-to-run
variation of the agent. One replicate exists by accident (the void #54 arm repeats G+C-cand): in free search it differs
from the first run by −0.006 [−0.041, +0.029] (D-hack + LongMemEval dev). A shift of that size leaves the free reading of
C − G intact but could move its 24k lower bound (+0.002) across zero.</li>
<li><b>LLM judges.</b> A Haiku ×3 per-fact judge with majority vote is the primary metric, the v2 judge a check; judges
disagree on disputed verdicts. The v2 judge does not confirm the 24k part of either reading (C − G +0.031 [−0.025,
+0.088]; G+C − G +0.046 [0.000, +0.092]).
CORTEX's recall line reached the judge in 86-100% of CORTEX answers of #49 (one confirmed wrong verdict); the
pre-registered grading stands and the sealed look strips that line in both arms.</li>
<li><b>Treatments not delivered.</b> #50 (bundle) and #54 (b) (gate) ran without their treatment; their arms are
reported as what they were ("candidate + lean rules", a second G+C-cand run). Earlier experiments were not audited
the same way; from now on every build refuses missing flags and every run gets a delivery check.</li>
<li><b>One refused question.</b> D-hack TF04 was refused by the API's safety filter in every arm; it scores 0 everywhere
and lowers each D-hack mean by 1/81.</li>
<li><b>Development sets reused.</b> D-shop, D-hack and LongMemEval dev have been used for every decision; adaptive reuse
inflates apparent gains. Claims wait for the sealed test300 looks (at most five) and the final100 split.</li>
<li><b>Set mix.</b> D-shop and D-hack questions were written to share few words with their evidence (grep is weak there
by design); LongMemEval questions are lexical and synthetic (grep is strong). Pooled results depend on the mix, so
every reading also checks each set.</li>
<li><b>Earlier grep baselines were handicapped.</b> The round-3 grep arm lost a call to its narrow allowlist in 8-12
questions per run; #37/#38 comparisons against it are descriptive only. Protocol #47's fair grep arm fixes this.</li>
<li><b>Exploratory findings.</b> The first-tool pattern behind #54 was found post hoc on D-shop; on D-hack it
replicates only at the threshold and on 10 question-cells, and the answer test of the gate (#55) is still running.</li>
<li><b>What a cap counts.</b> The context cap counts tool output only; instructions and tool definitions (about 2k tokens
more for CORTEX) are reported as first-turn tokens, not capped.</li>
</ul></div>"""
RECS = """
<div class="card"><ol>
<li><b>Make CORTEX the first move.</b> Both CORTEX arms meet the pre-registered "beats grep on dev" reading against a fair
grep, and CORTEX alone gets there with fewer turns. Keep grep available after a search rather than as a parallel first move; the gate that enforces
that order is being tested (#55) and stays opt-in until an answer run confirms it.</li>
<li><b>Make the candidate profile the default after the sealed look.</b> The opt-in rule makes a feature the default once
an answer run confirms it; #49 confirmed the candidate against grep (the goal), not against the previous default
configuration, which was not in the run. The look is the held-out check of exactly the goal comparison, so it is the
natural gate for the default; a claim of "beats grep" waits for test300 and, finally, final100.</li>
<li><b>Measure run-to-run variation in every decisive comparison.</b> The one replicate shows shifts as large as the margins
at the cap; two runs per arm would settle readings that one run leaves on the edge.</li>
<li><b>Treat delivery as part of the experiment.</b> A build that refuses missing flags and a stream check before every
reading are now in place; two of the night's experiments were lost without them.</li>
<li><b>Work on what grep still does better:</b> exhaustive reading for counting and indirectly stated details, and the
precision of memory_grep, which adds no new evidence in 71-84% of its calls.</li>
<li><b>Re-test the cheap context savers properly.</b> The lean rules alone saved about 8,800 processed tokens per question in
free search with a score change that is not resolved; the full bundle (lean tools, duplicate folding, bounded opens) has
never been run.</li>
<li><b>Future research:</b> routing learned from the first-tool signal; write-time keys (doc2query-style) for evidence that
shares no words with its question; LongMemEval multi-session counting, where grep's exhaustive reading still leads.</li>
</ol></div>"""
REF_STATUS = {'cand+nomic': 'notkept', 'cand+cc': 'notkept', 'cand+nomic+cc': 'notkept'}   # #51, ledger 04:22
