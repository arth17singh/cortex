# Cue-triggered recall and the cost of interruptions: design input for a memory that speaks only when it matters

Research notes, 2026-11-10. Scope: human prospective memory, rational analysis of memory (ACT-R), interruption and
notification research, clinical alert fatigue, and industrial/aviation alarm management, each translated into a
testable gating heuristic for CORTEX's always-on injection. Measured CORTEX baseline this is written against (from the
task brief and `tests/RESUME.md`, item #64/#62): the always-on stage fired on 12 of 12 messages where history was
irrelevant (about 400 tokens each), reached the needed record on roughly half of the tasks where history mattered
(pointer check 12 vs 11 of 22 against a forced grep), and in long sessions added about 700 tokens per question with no
accuracy gain over on-demand search.

Source quality key used below: **[MA]** meta-analysis or systematic review; **[RCT]** randomized trial; **[Cohort]**
large observational data; **[Exp]** single experiment or small field study (flagged); **[Std]** industry standard as
reported by secondary sources (standard text not read); **[Sec]** secondary source only, figure not verified against
the primary paper.

## Key question 1: Prospective memory — how people remember to act at the right moment

### Takeaway
Intentions are retrieved reliably when the cue is *focal* (part of what the person is already processing) and
*specific* (an "if situation X, then do Y" link formed in advance); non-focal or vague cues require costly monitoring and
fail more often. Implementation intentions improve prospective-memory performance by a medium effect (d about 0.45 in
young adults, 0.68 in older adults; 36 comparisons) at a small cost to the ongoing task.

### Cited Findings
- The multiprocess framework (McDaniel & Einstein, 2000) holds that focal cues support relatively automatic
  (spontaneous) retrieval of an intention, while non-focal cues require resource-demanding strategic monitoring; the
  later Dynamic Multiprocess Framework adds that people switch monitoring on when they expect a cue and off when they do
  not, with spontaneous retrieval covering the gaps — [Scullin, McDaniel & Shelton 2013, PMC3809757](https://pmc.ncbi.nlm.nih.gov/articles/PMC3809757) **[Exp + theory]**
- Task interference (a slowdown of the ongoing task, the signature of monitoring) appeared only with non-focal cues,
  while focal-cue prospective memory stayed high with no sign of monitoring — [Scullin, McDaniel, Shelton & Lee 2010, JEP: Learning, Memory, and Cognition](https://pmc.ncbi.nlm.nih.gov/articles/PMC2864946) **[Exp]**
- Testing "delay theory" as a rival account: focal-cue participants were more accurate despite responding with shorter
  delays, which the authors read as favouring the multiprocess account — [Anderson & McDaniel 2019, QJEP](https://profiles.wustl.edu/en/publications/retrieval-in-prospective-memory-multiple-processes-or-just-delay/) **[Exp]**
- Meta-analysis of 117 effect sizes, 4,709 participants: age deficits in event-based prospective memory were larger
  with non-focal than with focal cues (consistent with non-focal cues needing resources), but deficits were reliably
  above zero for both cue types, so only a weaker form of the framework's prediction was supported — [Kliegel, Phillips & Jaeger 2008, Psychology and Aging](https://abdn.elsevierpure.com/en/publications/adult-age-differences-in-event-based-prospective-memory-a-meta-an/) **[MA]**; a separate meta-analysis also reports large age declines for both focal and non-focal cues — [PMC3033399](https://pmc.ncbi.nlm.nih.gov/articles/PMC3033399) **[MA]**
- Cue predictability: when cues are predictable people monitor (ERP markers of strategic monitoring), when they are not,
  retrieval relies on spontaneous processes — [Cona et al. 2015, Frontiers in Human Neuroscience](https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00188/pdf) **[Exp]**
- Cue salience: in a visually rich virtual environment, perceptually salient cues improved prospective memory and the
  effect did not interact with attentional load — [Trawley et al. 2014, J. Cognitive Psychology](https://researchonline.ljmu.ac.uk/id/eprint/1161/1/Trawley%20et%20al%202014%20JCP.pdf) **[Exp]**
- Implementation intentions and prospective memory, meta-analysis of 36 comparisons: healthy young adults d = 0.445
  (medium); combined verbal + imagery form d = 0.590; older adults d = 0.680; cost to the ongoing task in young adults
  (longer reaction times) d = 0.224 — [Chen et al. 2015, Psychiatry Research 226(1):14-22](https://research.polyu.edu.hk/en/publications/the-effect-of-implementation-intention-on-prospective-memory-a-sy/) (record also at [HKU](https://hub.hku.hk/handle/10722/367667)) **[MA]**
- General goal attainment: Gollwitzer & Sheeran's 2006 meta-analysis of 94 tests is widely reported at d = 0.65
  — [Gollwitzer & Sheeran 2006 (copy)](https://www.academia.edu/55735607/Implementation_intentions_Strong_effects_of_simple_plans) **[MA; d from the abstract as reproduced on secondary pages]**; the 2025 update of 642 tests exists — [Sheeran, Listrom & Gollwitzer 2025, Eur. Rev. Soc. Psych.](https://informahealthcare.com/doi/ref/10.1080/10463283.2024.2334563?scroll=top) — and a blog reports its bias-corrected estimates as d = 0.35 (trim-and-fill) and d = 0.15 (robust Bayesian, 95% CI 0.08-0.22) — [goalsandprogress.com](https://goalsandprogress.com/implementation-intentions-gollwitzer-how-to/) **[Sec, unverified]**

### Inferences
- The focal/non-focal distinction maps onto CORTEX's two signal classes. "Focal" = the cue is literally in what the
  agent is processing right now: the file path in an Edit, the command string in a Bash call, an identifier in a
  diff. "Non-focal" = topical similarity between the user's message and a stored record. Human monitoring cost does not
  transfer (a gate can scan every tool call for free), but *diagnosticity* does: a focal match is precise; a topical
  match is exactly the kind of signal that fired on 12 of 12 irrelevant messages.
- Implementation intentions are a write-time, not read-time, intervention: the effect comes from encoding the
  "when" with the "what". For CORTEX that means storing each decision/constraint/rejected option with a
  machine-checkable trigger (path glob, command pattern, symbol name, dependency name), so retrieval is a match rather
  than a similarity judgement.
- The d = 0.224 ongoing-task cost is the human analogue of the 400-token injection cost: even good cues are not
  free, so the trigger set should be small and specific.
- Spontaneous retrieval in humans is bounded by cue strength. Time-based prospective memory (act after an interval,
  with no external cue) was not researched in this session; the framework's own logic puts it in the monitoring-dependent
  class, so time-based firing (every N turns) is the weakest cue class on theory, pending evidence.

### Gaps
- No source directly linked "cue distinctiveness" (as opposed to salience or focality) to spontaneous retrieval; the
  Trawley result is a single virtual-environment study.
- The 2025 bias-corrected implementation-intention estimates were not verified against the paper; only Chen 2015 is
  prospective-memory-specific and read from a primary record.
- The framework evidence is from laboratory event-based tasks (press a key when a target word appears); transfer to
  "remember a project decision while editing code" is by analogy.
- Time-based prospective memory (event-based vs time-based cue comparison, asked for in the brief) was not searched;
  no finding on it is reported here.

## Key question 2: Rational analysis of memory and ACT-R activation — estimating "need probability"

### Takeaway
Anderson & Schooler showed that memory retrievability tracks the environmental odds that an item will be needed, which
decay as a power function of time since each use and add up across uses; ACT-R formalizes this as base-level
activation plus context-driven spreading activation, compared against a retrieval threshold. A gate can estimate need
probability the same way: recency and frequency of a record's use, plus overlap between the record's cues and the
current context, with a hard threshold below which nothing is retrieved.

### Cited Findings
- ACT-R activation: A_i = B_i + sum_j W_j S_ji, where B_i is base-level activation ("general usefulness in the past")
  and the sum is associative activation "reflecting its relevance to the current context" (W_j = attentional weight
  of goal elements, S_ji = strength of association) — [Taatgen, Lebiere & Anderson, "Modeling paradigms in ACT-R"](https://www.ai.rug.nl/~niels/publications/taatgenLebiereAnderson.pdf) **[textbook chapter by ACT-R authors]**
- Base-level learning: B_i = ln( sum_j t_j^(-d) ), t_j = time since the j-th use. "This equation is based on the
  rational analysis of Anderson and Schooler (1991) studying how the pattern of past occurrences of an item predicts
  the need to retrieve it. They found that the above equation reflects the log odds an item will reoccur as a function
  of when it has appeared in the past." Each presentation's impact "decays away as a power function" and
  presentations "add up"; d = 0.5 is the community default — same source.
- Retrieval requires activation above the retrieval threshold tau and above competing chunks; with logistic noise s,
  the probability of retrieval is a logistic function of (A_i - tau)/s; activation also sets latency — same source.
- Anderson & Schooler 1991, "Reflections of the environment in memory", Psychological Science 2:396-408 is the primary
  paper — [copy](https://dyurovsky.github.io/learning-humans-machines/class/13-class/papers/anderson1991.pdf); the copy
  is a scanned image and could not be read in this session, so the environmental analyses it reports are not
  quoted here (see Gaps).

### Inferences
- The decisive structural difference between ACT-R and today's CORTEX always-on stage is the *threshold*: ACT-R
  retrieves nothing when no chunk clears tau; a top-k injector always returns something. A gate should be
  threshold-based, not rank-based.
- A concrete need-probability estimate for record r at moment t: log-odds(r,t) = ln( sum over past uses u of
  (t - t_u)^(-0.5) ) + sum over current-context cues c of w_c * S(c, r), where "uses" are the times the record was
  written, cited by the agent, or confirmed useful, and S(c, r) is high for exact focal matches (same file, same
  command, same symbol) and low for topical overlap. Fire only if log-odds exceeds tau.
- Recency in the human data is recency of *use*, not recency of *creation*; a record that keeps being needed should
  gain activation (frequency), a record never used since it was written should fade. CORTEX's dated pointers give
  creation time; the gate needs a use log as well.
- Spreading activation is where the focal cues of question 1 enter: the current tool call's elements are the W_j
  sources.

### Gaps
- The primary Anderson & Schooler text was not readable; the specific environmental data sets and fitted exponents are
  therefore not reported here (the Taatgen chapter confirms the power-law and log-odds claims).
- No published work was found that applies ACT-R activation to gating injections into an LLM agent's context; the
  mapping above is an inference.

## Key question 3: Interruptions and notifications — costs, mixed-initiative principles, deferral

### Takeaway
Interruptions carry measurable costs (errors roughly doubled, annoyance +31% to +106% in one controlled study;
roughly 9-10 minutes away from the primary task per alert in a two-week field study), and the best-evidenced
remedies are decision-theoretic: act only when the probability of the goal exceeds a threshold p* set by the costs of
wrong action and wrong inaction, prefer a cheap "dialog"/pointer in the uncertain band, and defer to task boundaries.

### Cited Findings
- Horvitz's twelve principles of mixed-initiative interfaces: (1) significant value-added automation; (2) considering
  uncertainty about a user's goals; (3) considering the status of a user's attention in the timing of services;
  (4) inferring ideal action in light of costs, benefits and uncertainties; (5) employing dialog to resolve key
  uncertainties, "considering the costs of potentially bothering a user needlessly"; (6) efficient direct invocation
  and termination; (7) minimizing the cost of poor guesses about action and timing; (8) scoping precision of service
  to match uncertainty ("a preference for 'doing less' but doing it correctly under uncertainty"); (9) mechanisms for
  efficient agent-user collaboration to refine results; (10) socially appropriate behaviours; (11) maintaining working
  memory of recent interactions; (12) continuing to learn by observing — [Horvitz 1999, CHI](https://erichorvitz.com/chi99horvitz.pdf) (text extracted locally)
- Expected-utility gate: with four outcomes u(A,G), u(A,not G), u(not A,G), u(not A,not G), "the lines representing
  expected utility cross at a specific inferred probability of the user having a goal. At this threshold probability,
  referred to as p*, the expected value of action and inaction are equal"; act above p*, refrain below; "increasing
  the utility (decreasing the cost) of outcome u(A,not G) ... leads to a lowering of the threshold"; dialog is a third
  option with its own utilities u(D,G), u(D,not G) that wins in a middle band — same source.
- Bounded deferral: notifications are held for a bounded time while the user is busy, with the optimal deferral t*
  chosen to minimize the expected cost of disruption plus the expected loss from delayed review — [Horvitz patent US7529683](https://patents.google.com/patent/US7529683); the technical report [Achlioptas & Horvitz, "Principles of Bounded Deferral", MSR-TR-2005-87](https://www.microsoft.com/en-us/research/?p=152855) and the user-study paper [Horvitz, Apacible & Subramani 2005, "Balancing Awareness and Interruption: Investigation of Notification Deferral Policies"](https://www.erichorvitz.com/bdef_studies.htm) exist, but the PDFs could not be fetched (see Gaps)
- Controlled experiment, 50 participants: interrupting with peripheral tasks mid-task (vs at task boundaries)
  increased completion time by 3% to 27%, roughly doubled errors, raised annoyance 31% to 106% and anxiety about
  twice as much; "a delay of only a few seconds can greatly reduce disruption" — [Bailey & Konstan 2006, Computers in Human Behavior 22(4)](https://interruptions.net/literature/Bailey-CHB06_1.pdf) **[Exp, n=50]**
- Field study, 27 information workers, 2,267 hours over two weeks: the overall alert rate was 3.74/hour; after an
  email alert users took on average 4 min 59 s to switch to the mail client, 40.8% of email alerts and 71.0% of IM
  alerts were responded to within 15 s; the average time to return to any suspended application after an email alert
  was 9 min 33 s (SD 13 min 15 s), after an IM alert 8 min (SD 11 min 32 s); users cycled through other applications
  in a "chain of diversion" before returning — [Iqbal & Horvitz 2007, CHI](https://www.erichorvitz.com/CHI_2007_Iqbal_Horvitz.pdf) (text extracted locally) **[field study, one organization]**
- Deferring notifications to task breakpoints (OASIS) reduced frustration and reaction time relative to immediate
  delivery; statistical models detected breakpoints reasonably well but struggled to tell breakpoint types apart
  — [Iqbal & Bailey 2008, CHI](https://www.interruptions.net/literature/Iqbal-CHI08.pdf) **[Exp]**; summarized in [Iqbal & Bailey 2010, TOCHI](https://www.interruptions.net/literature/Iqbal-TOCHI10.pdf) as reducing resumption lag and self-reported frustration
- Interrupted participants completed tasks faster with similar quality but reported higher workload, stress,
  frustration, time pressure and effort — [Mark, Gudith & Klocke 2008, CHI](https://www.ics.uci.edu/~gmark/chi08-mark.pdf) **[Exp]**

### Inferences
- Horvitz's p* gives the gate its decision rule and explains why the current 12/12 firing is wrong: an injector with
  no threshold behaves as if u(A,not G) were zero. Charging the token cost and the dilution cost to u(A,not G) raises p*
  for low-consequence records and keeps it low for high-consequence ones (about to repeat a rejected option, break a
  recorded constraint).
- Principle 8 ("do less, correctly") and the dialog option translate directly into a two-form message: in the uncertain
  band, a one-line pointer ("1 recorded decision touches this file: memory_grep <id>", about 20 tokens) rather than
  the full record; above p*, the record itself (about 100 tokens, dated, with its pointer).
- Breakpoint detection, the hard problem in Iqbal & Bailey's work, does not exist for an agent: each PreToolUse event
  is an explicit, labelled breakpoint, and compaction/session start are natural "end of a task" boundaries. Bounded
  deferral therefore maps to: a candidate that does not clear the threshold on a focal cue is not injected on the next
  user turn; it waits for the next session-start/compaction repair, where context is being rebuilt anyway.
- The human cost of interruption is time, stress and resumption lag. For an LLM the cost is tokens plus dilution and
  position effects (question 5); the direction (interruptions off-boundary cost more than at boundaries) transfers,
  the magnitude does not.

### Gaps
- The empirical bounded-deferral numbers (how often users were busy, deferral bounds, interruptions avoided) could not
  be retrieved; two fetches of erichorvitz.com/bounded_deferral.pdf failed. Only the model is cited.
- No study was found that measured the cost of *irrelevant* notifications to a human separately from relevant ones at
  a matched rate, which is the closest human analogue to CORTEX's 12/12 false fires.

## Key question 4: Alert fatigue — clinical decision support and industrial/aviation alarm management

### Takeaway
Clinicians override 49-96% of drug-safety alerts (pooled 79.8% in a 2025 DDI meta-analysis); every repeated reminder
within the same encounter cuts acceptance by about 30%; tiering by severity and routing most alerts to a
non-interruptive channel raised acceptance (29% vs 10%; 100% vs 34% for the most severe) in small studies, while hard
stops caused treatment delays. Industrial alarm standards set an explicit budget: about 150 alarms per operator per day
"very likely acceptable", 300 "maximum manageable", no more than 10 in any 10 minutes in more than 1% of periods, and
a priority mix of roughly 80% low / 15% medium / 5% high.

### Cited Findings
Clinical decision support:
- Review of 17 papers: "Drug safety alerts are overridden by clinicians in 49% to 96% of cases. Alert overriding may
  often be justified and adverse drug events due to overridden alerts are not always preventable" — [van der Sijs et al. 2006, JAMIA 13(2):138-147](https://pmc.ncbi.nlm.nih.gov/articles/PMC1447540) **[systematic review]**; a later commentary by the same author notes high-level overdosage alerts were overridden in only 27% of cases — [AHRQ PSNet summary](https://psnet.ahrq.gov/issue/overriding-drug-safety-alerts-computerized-physician-order-entry)
- Drug-drug interaction alerts, 44 studies: overall override rate 79.8% (95% CI 73.0-86.7%), range 55.4% to 95.7%;
  inappropriately overridden alerts ranged from 3.2% to over 90%; 18 of 44 studies (41%) tested fatigue-reduction
  strategies; "consistent measures for alert fatigue were lacking" — [O'Sullivan, Starkey & Pirmohamed, JMIR preprint, Nov 2025](https://preprints.jmir.org/preprint/88578) **[MA, preprint]**
- Override rates in included studies ranged from 46.2% to 96.2% — [Poly et al. 2020, JMIR Medical Informatics](https://medinform.jmir.org/2020/7/e15653) **[systematic review]**
- Review of reviews: alert-fatigue measurement is not clearly or consistently defined; recommends measuring "a
  significant, sustained decrease in appropriate alert response rates from an established baseline" — [Ray, Wilson & Hughes 2026](https://www.metrohealth.org/globalassets/metrohealth-documents/population-health-research-institute/ray-wilson-et-al-2026-alert-fatigue-systematic-review.pdf) **[review of reviews]**
- Retrospective cohort, 112 ambulatory clinicians, 2010-2013: "Likelihood of reminder acceptance dropped by 30% for
  each additional reminder received per encounter, and by 10% for each five percentage point increase in proportion of
  repeated reminders"; acceptance was associated with work complexity and repeated alerts but not with the amount of
  work; newly deployed reminders did *not* show declining response over time (no evidence of slow desensitization);
  authors suggest reducing within-patient repeats as a target — [Ancker et al. 2017, BMC Med Inform Decis Mak](https://bmcmedinformdecismak.biomedcentral.com/track/pdf/10.1186/s12911-017-0430-8) **[Cohort]**
- Two hospitals, same knowledge base, one tiered by severity with hard stops for the most severe: compliance 29% vs
  10% (p < 0.001); the most severe alerts accepted 100% at the tiered site vs 34% at the non-tiered site — [Paterno et al. 2009, JAMIA 16(1):40](https://academic.oup.com/jamia/article/16/1/40/865495) **[Exp, two sites]**; after the tiered site moved to a commercial EHR, acceptance of the most severe alerts fell from 100% to 8.4% and of medium-severity alerts from 29.3% to 7.5% — [Wright et al. 2018, J Gen Intern Med](https://link.springer.com/10.1007/s11606-018-4415-9) **[before/after]**
- Ambulatory trial, 31 practices, six months, 18,115 alerts: 71% of triggered alerts were assigned to a
  non-interruptive display mode; of the 5,182 interruptive alerts, clinicians accepted 67% — [Shah et al. 2006, JAMIA 13(1):5-11](https://pmc.ncbi.nlm.nih.gov/articles/PMC1380196) **[prospective design study]**
- Randomized trial of a nearly-hard-stop alert (warfarin + trimethoprim-sulfamethoxazole): about 60% of intervention
  clinicians did not proceed with the combination vs 14% of controls, but the trial was stopped early after
  unintended treatment delays (4 patients in the summary consulted; counts differ across sources) — [Strom et al. 2010, Arch Intern Med 170:1578 (record)](https://bibbase.org/network/publication/strom-schinnar-aberra-bilker-hennessy-leonard-pifer-unintendedeffectsofacomputerizedphysicianorderentrynearlyhardstopalerttopreventadruginteractionarandomizedcontrolledtrial-2010); [HealthExec summary](https://healthexec.com/topics/health-it/medical-records/aim-feature-cpoe-hard-stop-alerts-have-limitations) **[RCT, stopped early; full text not read]**; the same group's later randomized trial of a customized affirmative-response alert for NSAID-warfarin co-prescribing found no reduction beyond a commercial passive alert — [Strom, Schinnar, Bilker et al. 2010, JAMIA](https://pmc.ncbi.nlm.nih.gov/articles/PMC2995662) **[RCT]**
- Systematic review on medication-safety alert fatigue: fatigue "may be mitigated by redesigning the interactive
  behavior of CDS and tailoring CDS to clinical roles", e.g. tiering alerts to convey risk and routing some alerts to
  pharmacists — [Hussain, Reynolds & Zheng 2019, JAMIA](https://pmc.ncbi.nlm.nih.gov/articles/PMC6748819) **[systematic review]**
- ICU-focused systematic review (26 articles, searched to Feb 2017) used reduction in alert quantity as a surrogate
  for fatigue and examined unintended consequences of reduction efforts — [PubMed 28682835](https://pubmed.ncbi.nlm.nih.gov/28682835) **[systematic review; abstract only]**

Industrial and aviation alarms:
- ISA-18.2 recommended alarm frequencies per operator position: about 150 alarms/day (about 6/hour, about 1 per 10
  min) "very likely to be acceptable"; about 300/day (about 12/hour, about 2 per 10 min) "maximum manageable" —
  [Yokogawa / Control Engineering, "Implementing Alarm Management per the ANSI/ISA-18.2 Standard"](https://www.yokogawa.com/tw/library/resources/media-publications/implementing-alarm-management-per-the-ansi-isa-182-standard-control-engineering) **[Std, secondary]**; beyond 300/day "may be unmanageable" — [Chemical Engineering, "Understand and cure high alarm rates"](https://www.chemengonline.com/understand-cure-high-alarm-rates/)
- Alarm flood: more than 10 new alarms in a 10-minute period; target under 1% of 10-minute periods in flood, action
  needed above 5%; priority distribution target about 5% high / 15% medium / 80% low (a 30/40/30 split flagged as a
  common problem); top-10 most frequent alarms should contribute under about 1-5% of the total; chattering and
  fleeting alarms target zero; metrics are per operator console — [Emerson/DeltaV, "Alarm management by the numbers"](https://d1-live.emerson.com/documents/automation/article-alarm-management-by-numbers-deltav-en-38292.pdf) and [Control Engineering, "Managing alarms"](https://www.controleng.com/managing-alarms/) **[Std, secondary; neither standard read in primary]**
- EEMUA 191 is commonly cited as about 1 alarm per 10 minutes (about 144/day) — same secondary sources; some vendor
  pages quote stricter "well-performing" figures (under 20/day) that could not be traced to the standard **[Sec]**
- Air traffic control conflict alerts (495 alerts): 45% were false (range 0.28-0.58 across centres); centres with more
  false alerts had more non-responses, but "the high false-alarm rate does not appear to induce cry wolf behavior" in
  en-route ATC; harder-to-visualize conflicts induced more reliance on and less compliance with the alerting system —
  [Wickens et al. 2009, Human Factors](https://api.crossref.org/works/10.1177%2F0018720809344720) **[Exp, one domain]**
- 88 participants, systems at 90% and 60% reliability: false-alarm rate affected compliance (acting on an alarm) but
  not reliance (trusting silence); miss rate affected reliance but not compliance — [Chancey, Bliss, Yamani & Handley 2017, Human Factors](https://vufind-test.katalog.k.utb.cz/SummonRecord/FETCH-LOGICAL-c474t-de5118e198aa0baf7b92700f0b61352020a55b48227c5c142e0b7c459d8659993) **[Exp]**
- With alarm validity at or below 0.5 most participants adopted strategies of not responding to many alarms (cry-wolf
  effect), but providing alarm validity information "reduced this effect dramatically" — [Manzey, Gérard & Wiczorek 2014, Ergonomics](https://informahealthcare.com/doi/abs/10.1080/00140139.2014.957732) **[Exp]**

### Inferences
- Rate budgets and priority mixes are the industrial answer to "how much": a per-session cap on unsolicited
  injections, a flood rule (if many records match one event, collapse to one line), and an audit rule (if more than
  about 5% of stored records are tagged "critical", the tagging is not doing its job). None of this is experimental
  evidence; it is codified practice.
- Ancker's -30% per within-encounter repeat is the single best-measured number in this literature and already has a
  CORTEX counterpart: #62 found CORTEX re-sends 13-16% of its output within a session (grep 4%). A session-level
  "never resend the same record" rule is the cheapest change with cohort-level support.
- Paterno/Shah show that *most alerts can be made non-interruptive* without losing the severe ones, and that the gain
  is fragile (Wright: 100% to 8.4% after an EHR change). For CORTEX: route everything that is not tier-1 to the
  on-demand channel (memory_grep), and re-measure after any change to the injection format.
- Strom: a blocking intervention that works on its target metric can still be net harmful. The gate should inform,
  never deny a tool call.
- Cry-wolf splits on transfer. Cross-session erosion of trust (Chancey) does not transfer: an LLM has no memory of
  earlier false fires once the session ends. Within a long session it is a live possibility: every earlier injection
  remains in context, so a run of irrelevant memory blocks could teach the model in-context to skip the block, which
  is a within-session cry-wolf analogue and a second reason for heuristic 5 (never resend) and the rate budget. Wickens' ATC
  result adds the discriminating variable: when an alert is cheap to verify, a 45% false-alarm rate did not cause
  non-compliance. A 20-token pointer is cheap to verify (one memory_grep call); a full record is not. So the tolerable
  false-fire rate is higher for pointer-form injections than for record-form injections.

### Gaps
- No systematic review was found that directly compares interruptive vs passive alert designs on override or outcome
  measures; the interruptive/passive evidence is from individual design studies (Shah, Paterno).
- The ISA-18.2 and EEMUA 191 texts were not read; all figures are from vendor and trade-press summaries that mostly
  agree with each other but attribute the same numbers to different standards.
- Strom's count of harmed patients differs across the sources consulted.
- No meta-analysis of the cry-wolf effect was found (the search for a Bliss/Wickens meta-analysis returned none).

## Key question 5: Which concrete rule should a memory gate adopt, and what transfers to an LLM reader

### Takeaway
Fire only on focal, machine-checkable cues attached to the action about to run; estimate need as recency/frequency of
use plus cue overlap and compare to a threshold below which nothing is said; tier the message form by confidence and the
firing threshold by consequence; never repeat a record within a session; never block; keep a per-session budget. The
human-attention literature transfers in direction (irrelevant content costs, repetition costs, boundaries matter) but
not in magnitude or mechanism (no monitoring cost, no stress, no cross-session trust).

### Cited Findings
Where the LLM reader differs from a human reader:
- Adding irrelevant information to grade-school math problems "dramatically decreased" model accuracy, including on
  problems the models solve correctly without it; an instruction to ignore irrelevant information and self-consistency
  decoding partly mitigated it — [Shi et al. 2023, ICML, "Large Language Models Can Be Easily Distracted by Irrelevant Context"](https://arxiv.org/abs/2302.00093) **[Exp, benchmark]**
- In multi-document QA, accuracy is U-shaped in the position of the answer-bearing document (best at the start or end,
  worst in the middle); in the 20- and 30-document settings GPT-3.5-Turbo fell below its closed-book score (56.1%);
  longer-context models showed nearly identical curves — [Liu et al. 2023/2024, TACL, "Lost in the Middle"](https://arxiv.org/abs/2307.03172v3) **[Exp, benchmark]**; a secondary page quotes 75.8% (answer first) vs 53.8% (answer in the middle) for the 20-document setting — [dev.to summary](https://dev.to/a3e_ecosystem/liu-et-al-2023-lost-in-the-middle-tacl-found-multi-document-qa-accuracy-drops-roughly-20-3l8f) **[Sec, unverified]**
- CORTEX's own measurements: always-on injection fired on 12/12 irrelevant messages at about 400 tokens each; reach
  12 vs 11 of 22 against a forced grep (ties); about 700 tokens per question in long sessions with no accuracy gain;
  13-16% of output re-sent within a session — `tests/RESUME.md` (#62, #64) and the task brief **[project data, dev sets]**

### Inferences
Where human lessons do and do not transfer:
- Transfers: (a) irrelevant content has a real cost (Shi; Liu) — the analogue of annoyance/error in Bailey & Konstan;
  (b) repetition within a session is pure cost (Ancker; #62); (c) content delivered at a boundary (session start,
  compaction, PreToolUse) is better placed than content spliced into the middle of a long context (Liu's position
  effect gives this a mechanism for LLMs that differs from the human one); (d) a threshold with silence as the
  default (ACT-R tau, Horvitz p*).
- Does not transfer: (a) monitoring cost — the gate can inspect every tool call at zero cost to the agent, so
  "non-focal" cues are not expensive, they are merely undiagnostic; (b) stress, time pressure, resumption lag;
  (c) cross-session trust erosion (cry-wolf) — unless past false fires stay in context, the agent does not learn to
  ignore the channel; (d) breakpoint detection — the agent's breakpoints are explicit events.

Translated heuristics, one per evidence body (each with the measurement that would test it on replayed prompts and
the labelled tasks in `tests/eval-data/unprompted/tasks.json`, 24 relevant + 12 controls):

1. Focal-cue gate (prospective memory). Fire only when a stored record's trigger (file path, command pattern, symbol,
   dependency) appears in the tool call about to run or in the diff/result just produced; never on topical similarity
   to the user's message alone. Measure first, before building: replay the 24 relevant tasks and count how many have a
   record whose recorded trigger appears literally in some tool call — that count is the recall ceiling of a focal-only
   gate; then count fires on the 12 controls (target 0 of 12 vs 12 of 12 today).
2. Write-time triggers (implementation intentions). Every decision, rejected option, constraint and lesson is stored
   with at least one machine-checkable "when". Measure: fraction of existing records that have a trigger (coverage);
   fraction of the 24 relevant tasks whose needed record has one. Low coverage means heuristic 1 cannot reach, whatever
   the threshold.
3. Threshold, not top-k (ACT-R). Score = ln(sum of (time since each use)^-0.5) + weighted cue overlap; inject nothing
   below tau. Measure: sweep tau, plot fires on the 12 controls against reach on the 24 relevant tasks, pick the tau
   at which control fires are about 0 and report reach there; compare tokens per irrelevant prompt (baseline about 400).
4. Two forms, two thresholds (Horvitz p* and principle 8; Paterno/Shah tiering). Tier-1 events (about to repeat a
   rejected option, break a recorded constraint, redo a recorded failure) get the full record at a low threshold;
   everything else gets at most a one-line pointer in the uncertain band and silence below it. Measure: tokens
   injected per prompt by tier; reach on tier-1 tasks; agent behaviour on the 24 relevant tasks (does it avoid the
   recorded mistake) as the primary metric, as pre-registered for stage 2.
5. Never resend within a session (Ancker; #62). A record injected once is suppressed for the rest of the session
   unless its tier-1 trigger fires again on a different tool call. Measure: re-send share (13-16% today), tokens per
   session, and any loss of reach on long-session tasks.
6. Boundaries, not turns (bounded deferral; Iqbal & Bailey). Candidates that do not clear tau on a focal cue are not
   injected on user turns at all; they wait for session start or compaction repair. Measure: fires per user turn
   (target near 0 on controls) and compaction-recovery reach (#63 metric, 48/90 today) to confirm nothing is lost.
7. Inform, never block (Strom). The gate adds text; it never denies a tool call. Measure: zero denied calls; count of
   tasks where the agent proceeded against a recorded constraint despite the message (the residual the gate cannot fix).
8. Rate budget and priority audit (ISA-18.2 / EEMUA 191). Cap unsolicited injections per session (start at the
   industrial ratio: a handful per hour of session, not every turn); if more than k records match one event, emit one
   collapsing line; if more than about 5% of records are tagged tier-1, re-rationalize the tags. Measure: fires per
   session on replayed real sessions, share of events that hit the cap, tier-1 share of the store.
9. Verification cost sets the tolerable false-fire rate (Wickens ATC). Pointer-form messages, verifiable with one
   memory_grep call, may run at a higher false-fire rate than record-form messages. Measure: on controls, the rate at
   which the agent follows a pointer that leads nowhere (wasted calls) vs the token cost of an irrelevant full record.

### Gaps
- No published study gates memory injection into an LLM agent using any of these frameworks; every translation above is
  an inference and needs the stated measurement.
- Exact drop sizes for Shi 2023 and Liu 2023 are either not in the abstract or only from secondary pages.
- Whether the agent's behaviour (not just reach) improves with a focal-only gate is untested; stage 2 of #64 is the
  planned test.

### The 3-5 most promising heuristics for CORTEX, ranked by strength of evidence and ease of testing
1. **Never resend a record within a session** (heuristic 5). Evidence: large retrospective cohort with an exact
   effect (-30% acceptance per within-encounter repeat, Ancker 2017), corroborated by CORTEX's own 13-16% re-send
   measurement. Test: trivial, the metric already exists in #62 tooling.
2. **Threshold-gated focal cues on tool calls** (heuristics 1 + 3). Evidence: multiprocess framework (meta-analytic
   support for the focal/non-focal distinction, Kliegel 2008; single experiments for spontaneous focal retrieval) plus
   ACT-R's threshold model grounded in Anderson & Schooler. Test: replay the 36 labelled tasks, sweep tau, report
   control fires and relevant reach; the recall-ceiling count can be done before any code is written.
3. **Consequence-tiered form: full record for tier-1, pointer or silence otherwise** (heuristic 4). Evidence:
   Horvitz's p*/dialog model (theory), Paterno 2009 and Shah 2006 (small design studies, fragile per Wright 2018).
   Test: moderate; needs the tier tags and the behavioural metric of stage 2.
4. **Write-time triggers on every record** (heuristic 2). Evidence: medium meta-analytic effect for implementation
   intentions on prospective memory (Chen 2015, d about 0.45-0.68). Test: a coverage count over the existing store,
   then the reach ceiling it imposes on heuristic 1.
5. **Per-session rate budget with a flood-collapse rule** (heuristic 8). Evidence: codified industrial practice
   (ISA-18.2/EEMUA 191 via secondary sources), not experimental. Test: trivial to implement and count, but the
   evidence is the weakest of the five.
