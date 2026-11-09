# Why CORTEX: research inputs (2026-11-09, workflow wf_dc14cbc4-ac2, research phase)

Six read-only agents from one fact sheet. Quotes and sources are as reported by the agents (they were told to cite only pages they opened); check a quote at its URL before reusing it publicly.

## 1. Skeptic sources (Sonnet, web)

**Matt Pocock and agent memory: primary-source findings and the five strongest arguments against it**
(Report date 2026-11-09. Only pages I opened are cited. Search-result summaries I did not open are marked unverified.)

## 1. What Matt Pocock actually said

**I found no statement from Pocock matching "agent memory is useless and fills up context."** Across what I could open, he does not argue against memory systems. He says agents have no memory, and that the codebase and process must be built around that. The owner may have heard a spoken remark in a video or talk I could not reach. Treat the "useless" claim as unverified until you have the exact video and timestamp.

What I opened:

- **AI Hero, "5 Agent Skills I Use Every Day"** (https://www.aihero.dev/5-agent-skills-i-use-every-day). The page has no byline. Its only date is a front-matter `updatedAt` of 2026-03-16, which is a last-updated stamp, not a publication date. Quotes:
  - "But these engineers have a critical flaw: they have no memory. They don't remember things they've done before."
  - "Humans with weird constraints, sure - humans with no memory who are cloned and go right to work."
  - The page does not mention CLAUDE.md or memory files.
- **Pragmatic Engineer, "AI Skills with Matt Pocock"** (https://newsletter.pragmaticengineer.com/p/ai-skills-with-matt-pocock), dated Sep 17, 2026. It is an interview write-up, and the fetch tool returned these as Pocock's remarks from "Takeaway 8 (Memento-driven development)":
  - "Imagine you have a human who wakes up every morning and cannot remember who they are, like the guy from Memento."
  - "A human can work around a bad codebase and they develop a memory about it, but an agent can't do that; it starts afresh every single session. So, you need to optimize your codebase for that agent."
  - The page has no direct Pocock statements on CLAUDE.md, AGENTS.md, handoff or the context window.

**Unverified, from search summaries only (I did not open the originals):**
- Pocock uses the "smart zone / dumb zone" framing, which one source credits to Dex Horthy.
- He prefers clearing the context to compacting it.
- A LinkedIn post says his 1M-token sessions felt worse at about 120k.
- He has a handoff skill.
- One of his AI Hero workshop listings mentions "automatic memory".

I tried https://www.aihero.dev/dictionary/clearing and got a 404, so none of this is confirmed.

**His reasoning, as far as I can verify:**
1. Agents start from zero each session.
2. So the codebase and its docs must be easy for a cold-start reader.
3. Context quality matters, and a full window makes the agent worse.

The first and second points support a durable record. The third is the real tension for CORTEX: it is an argument against injecting too much, not against having memory. He is a skeptic of context bloat, not a verified opponent of memory.

## 2. Other critiques, with sources

All of these I opened.

- **Context files can hurt.** Gloaguen, Mündler-Sasahara, Müller, Raychev and Vechev, "Evaluating AGENTS.md" (arXiv 2602.11988, submitted 12 Feb 2026, revised through v3 on 29 Sep 2026; https://arxiv.org/abs/2602.11988). Context files "does not generally improve task success rates" and raise inference cost by over 20% on average. Agents follow the instructions, but repository overviews do not help. The authors conclude these files are useful for non-standard practices and that any performance claim should be rigorously evaluated first. Caveat: this studies static, hand- or LLM-written context files, not retrieval over past chats. A search summary (not opened in full) also said the differences were not statistically significant on one benchmark; check the paper before citing that.
- **Long context degrades, and distractors hurt.** Hong, Troynikov and Huber (Chroma), "Context Rot", 14 Jul 2025 (https://www.trychroma.com/research/context-rot). "LLMs do not maintain consistent performance across input lengths." "Even a single distractor reduces performance relative to the baseline (needle only)." They also write that "what matters more is how that information is presented." This is the best published grounding for "memory fills up context."
- **A plain filesystem is enough.** Letta, "Benchmarking AI Agent Memory: Is a Filesystem All You Need?", 12 Aug 2025 (https://www.letta.com/blog/benchmarking-ai-agent-memory). Letta agents on gpt-4o-mini reach "74.0% accuracy on LoCoMo by simply storing conversation histories in files," against Mem0's reported 68.5%. Its conclusion: "even simple filesystem tools are sufficient to perform well on retrieval benchmarks." This is vendor-reported with no independent replication that I found. Note that Letta sells a memory product, so this is a vendor arguing that the retrieval tool matters less than the agent.

**Not found.** I found no credible, opened source on stale or wrong memories in persistent memory stores, on privacy, or a quotable "CLAUDE.md plus git is enough" statement. One search on stale memories and context pollution returned only the AGENTS.md papers. Those three arguments below are therefore my own reasoning, labeled as such.

## 3. The five strongest arguments against agent memory, in best form

1. **More context makes the agent worse, so memory is a net cost.** Even one topically related, non-answering passage lowers accuracy (Chroma). Static context files raised cost over 20% with no general success gain (Gloaguen et al.). Every memory pack is a bundle of plausible distractors. Pocock-style practice (clear often, stay in the smart zone) points the same way. The best form: show that injection raises answer quality per token, over a long session, not just per question. *Weak spot for CORTEX:* you have never measured context growth across a long session, and tool output per question matched grep's at about 19,000 characters.

2. **Plain grep over the raw history is enough.** The agent can iterate its own queries (Letta), and there is nothing to maintain. *Weak spot:* your own results on LongMemEval show grep tying or leading on some question types, and your CORTEX-over-grep lead on accuracy is fragile at the 24,000-character cap (a second judge did not confirm it). Your stronger points are speed, turns and abstention, which are less decisive than accuracy.

3. **Stale or wrong memories are worse than none (my reasoning, no source opened).** A confident old decision that has since been reversed misleads the agent more than silence would. Raw logs at least carry dates, and curated records need correct supersession. *Weak spot:* the "latest/as-of state" failures in your own grep-win list are the same class of error.

4. **Maintenance and trust burden (my reasoning).** Record-writing by the agent adds steps, can write wrong facts, and needs audits. If users must babysit it, they will drop it. A hook that rewrites prompts or tool output is invisible and hard to debug.

5. **CLAUDE.md plus git plus clean docs already cover what matters (partly supported).** Pocock's own advice, as reported, is to optimize the codebase for a cold reader. The AGENTS.md study found that context files help mainly for non-standard practices. The durable knowledge (why a decision was made, what was rejected) can live in commit messages and ADRs. *Weak spot:* that knowledge is exactly what is not in git, and your Finding 1 (no memory .154 vs .73-.78 with any memory) addresses it. But that was measured on questions about project history, not on ordinary coding tasks.

**Privacy** (local-only storage is a counterpoint, but chat archives can contain secrets and pasted credentials) is a real objection I could not source.

## Implication for the plan

- Treat the "memory is useless" claim as unverified and ask the owner for the video link before using Pocock's name in any public rebuttal.
- Argument 1 is the one to answer with data. The decisive missing evidence is a long-session context-growth measurement.

## 2. Steelman of the skeptic (Fable)

# Steelman: "Agent memory is useless and fills up context"

Note on sourcing: numbers below come from the dossier, `research/FINDINGS.md`, the Memory strategy review panel, and the Theory algorithms report in this repo. I did not open any statement by Matt Pocock, so his position is paraphrased from the owner's report, not quoted. Anything marked (estimate) is mine.

## Part 1. The skeptic's case, made properly

**1. Context is the scarce resource and memory spends it on speculation.** Every injected pack is a bet that the past is relevant to this prompt. When it is not, you pay twice: tokens, and attention dilution. CORTEX's own program has no measurement of context growth over a long working session; the panel calls it "the one problem never measured." Per lookup, CORTEX and grep each add about 19,000 characters of tool output (dossier). So the honest status today: the memory system consumes as much context per lookup as plain grep, and nobody has shown that UserPromptSubmit injection pays off in daily use.

**2. The benchmark is rigged in memory's favour.** Finding 1 (no memory .154 vs .73-.78) is on D-hack only, and the dev sets are built from questions that *require* past-chat recall. The panel states this plainly: they measure value when needed, not how often it is needed. In real coding, most prompts are about the code in front of you. Code plus git plus a short CLAUDE.md already encode the durable facts: what exists, what changed, who changed it, the team's standing rules. The frequency with which a developer needs "what did we decide three weeks ago in chat" is unmeasured and may be low.

**3. Confident wrong recall is worse than no recall.** Finding 2 shows that extraction loses details; typed records are summaries, and a summary can be stale or subtly wrong while reading as authoritative. An agent that reads a stale "decision" record and acts on it is more dangerous than one that admits ignorance and asks. CORTEX's judge audit found LLM judges err on about 22% of disputed verdicts, which is a reminder that even the measuring instrument for "right recall" is noisy.

**4. Stale facts and supersession.** Chat archives record what was true at the time of writing. A decision reversed in a later session, or reversed silently in code, still sits in the archive at full weight. Grep over raw text has this problem too, but grep does not *pretend* to rank by truth; it shows matches and lets the agent judge. A ranked pack implies "this is the relevant answer."

**5. Maintenance, lock-in, privacy.** A memory system is another process with hooks on every prompt and every tool call, a SQLite index, an optional embedding server, a guard that rewrites tool behaviour, and a 20-command CLI. It can break silently (the ledger lists harness artefacts that changed results several times: primer leak, staleness flags from copied file dates, deferred schemas). Raw text files plus grep cannot break. Lock-in: records written in CORTEX's schema are useful only through CORTEX. Privacy: an archive of every verbatim chat is a liability if it leaks, and it grows forever.

**6. Grep matches memory wherever the agent is free to search.** Finding 5: under free agentic search, method differences shrink below run-to-run noise; the agent compensates by reformulating and reading around hits. The theory review's bottom line: retrieval theory cannot make CORTEX much better than grep at this archive scale. If the retriever is not the bottleneck, why run a retriever at all?

**7. The strongest version.** "Keep your chats as text files. Add `grep` to the allowlist. Put the five rules that matter in CLAUDE.md. You get Finding 2's best store, zero injection cost, zero maintenance, no schema, and accuracy within noise of the fancy system."

## Part 2. The answer, point by point

**1. Context.** Principle: *zero context until relevant, bounded context when relevant.* Evidence that defeats the criticism: a measured long-session run showing main-context growth per lookup, with injection off versus on, and a fresh-context retrieval subagent that returns only verbatim pointed lines (the panel's idea 1; estimate 2k instead of 19k characters per lookup). Already in hand: CORTEX needs fewer turns (2.7 vs 4.0), 33% fewer tokens processed, 35% faster. Turns, not characters, are the cost that matters (panel: turn count explains cost far better than observation size). Grep's "cheapness" is an illusion when it takes four round trips.

**2. Rigged benchmark.** Concede the point and measure it: log how often real sessions issue a memory lookup and how often the answer changes the next action. If the base rate is low, the right product is one that costs nothing when idle, which is exactly the "off by default, on when asked" design. The claim is not "always useful"; it is "+58 to +63 points when the question is about the past, at near-zero cost otherwise."

**3. Confident wrong recall.** Principle: *provenance on every claim.* CORTEX pointers carry session, line and date; `memory_open` fetches the exact lines. The raw archive, not the records, is the store of record (Finding 2), so a doubtful summary is one click from its verbatim source. Evidence already in hand: CORTEX abstains correctly on unanswerable questions more often than grep (71% vs 50%). The convincing addition is a false-recall rate: how often the agent asserts a past fact that the archive contradicts, measured for grep and for CORTEX.

**4. Staleness.** Principle: *supersession is first-class.* Records already supersede older ones; `memory_timeline` shows a subject over time; dates sit on every pointer. What would defeat the criticism: a measured as-of accuracy on "what is the current state of X" questions, where grep's newest-first windows currently lead (#59: latest/as-of state is one of grep's persistent win classes). This is where a memory system can do what grep cannot: tell you a fact was reversed, not just that it was once said.

**5. Maintenance, lock-in, privacy.** Principle: *the archive is plain text; the system is optional.* Everything is `memory/chats/*.txt` with line tags; grep works on it with CORTEX uninstalled, so there is no lock-in to the store. Off, pause, exclude, forget and a PreToolUse guard already exist; everything stays local. Evidence: a selftest that proves the hooks are inert when off, and an audit command whose output a skeptic can read.

**6. Grep matches memory under free search.** True at the retriever level, and the program has accepted it. The current lead (#49, protocol #47, replicated at 24k: +0.050 [+0.004, +0.097]) is in *efficiency and behaviour*, not in finding different text: fewer turns, more evidence per character (1.2-1.4x), correct abstention. Adding grep to CORTEX changed nothing and cost 27% time. Compaction pins recover .444 of needed-and-lost details versus .189 random, which grep has no mechanism for at all.

**7. The strongest version.** Grep gives you text. It does not give you dates on every line, supersession, a timeline, a loss-aware compaction repair, provenance in a form the guard can enforce, or a match-strength line that tells the agent when to stop searching.

## What would actually convince a skeptic

1. A long-session test: ten sequential questions per project, arms grep / CORTEX / CORTEX via fresh-context subagent, logging main-context tokens at each boundary and compaction fires. If per-lookup growth is under about 5k tokens either way, say so and stop worrying (panel stop rule).
2. A base-rate number from real sessions: lookups per hour and the fraction that changed the next action.
3. A false-recall rate, both arms, with the archive as ground truth.
4. As-of accuracy on "current state" questions, where memory must beat newest-first grep or admit it does not.
5. Two runs per arm, the sealed test set, strict metric, before any "beats grep" sentence.
6. A one-line demo: ask about a decision made six weeks ago; grep returns 30 windows, CORTEX returns the decision, its reversal, the date of each, and the line to open.

Until 1-5 are measured, the fair public claim is: "memory is decisive when the question is about the past; CORTEX answers those faster and with fewer turns than grep, abstains more honestly, and repairs compaction loss; its idle cost is being measured."

## 3. Market scan (Sonnet, web)

# Market scan: agent memory features (2026-11-09)

Only pages I opened are cited as sources. Items I saw only in search snippets are marked "snippet only". I did not find the Matt Pocock "memory is useless" claim (see the last section).

## Products

**Claude Code (first-party)** — [docs](https://code.claude.com/docs/en/memory), opened 2026-11-09
- CLAUDE.md or AGENTS.md files that the user writes, plus `.claude/rules/`.
- "Auto memory", where Claude writes its own notes.
- Both load at the start of every session. Auto memory loads only the first 200 lines or 25KB.
- The docs say Claude "treats them as context, not enforced configuration" and point to PreToolUse hooks for hard rules.
- Complaints: I found no first-party measured evidence. Context bloat reports exist but are about Claude Code generally, not memory (snippet only, [claudeissues.com](https://claudeissues.com/issue/29971-bug-claude-code-context-bloat-bug-report-community-issue-tracker)).

**Cursor** — forum, opened [thread](https://forum.cursor.com/t/saved-memories-in-cursor-and-their-viability/128968) (2025-08-13)
- Auto-saved "memories" plus Rules.
- Complaints, in the poster's words: memories "aren't attached to your account or shared across machines", can't be exported or added by hand, capture seems arbitrary, and "I feel like this is kind of a half-baked feature." One user said the agents were "hallucinating that they could add memories."
- Later threads, snippet only: "Memories not showing" (2025-11-25), "Are my memories gone?" (2025-12-01).
- A search snippet says staff removed the memories UI in 2.1.x and recommended exporting memories to Rules. Staff replies conflict on whether the feature still exists. Unverified.
- Evidence of value: none found.

**Windsurf / Devin desktop** — [docs](https://docs.devin.ai/desktop/cascade/memories), opened
- The Memories page now redirects to Devin docs, which only describe rules (`AGENTS.md`, `.devin/rules/*.md` with trigger modes).
- The docs state "Rules are in the context of every session, so they cost tokens on every message."
- I could not verify any auto-memory details.

**GitHub Copilot Memory** — [docs](https://docs.github.com/en/enterprise-cloud@latest/copilot/concepts/agents/copilot-memory), opened
- Copilot creates memories as it works, at repository level (shared with collaborators) and user level (preferences).
- It checks each memory's citations against the current branch and upvotes or downvotes it. Downvoted memories stop being used and are later deleted.
- Expiry defaults to 90 days, and an upvote resets the clock. Owners can set 7 to 180 days. The January changelog and secondary sources say 28 days, so the docs appear to have changed or the sources are stale.
- The docs state limits: memories aren't guaranteed to be followed, they "count toward token usage and AI credits", and facts from unmerged PRs may not be flagged as outdated.
- The user-preference part is on by default for Pro and Pro+ (changelog 2026-03-04, snippet only).
- Evidence of value: none measured in what I opened.

**Cline Memory Bank** — [docs](https://docs.cline.bot/features/memory-bank), opened
- Six markdown files (`projectbrief`, `activeContext`, `progress` and others) driven by custom instructions.
- Updates are manual ("update memory bank").
- It doesn't prevent the context window from filling. It lets you start a fresh chat and reload.
- The weakness (my inference): accuracy depends on someone keeping the files current.

**Letta / MemGPT** — [Letta blog](https://www.letta.com/blog/benchmarking-ai-agent-memory), opened (2025-08-12)
- This is the best measured evidence against heavy memory systems.
- Letta put the LoCoMo conversation in a file and gave an agent `grep`, `search_files`, `open` and `close`. With GPT-4o mini it scored 74.0%, against 68.5% that Mem0 reported for its best graph variant.
- Letta's stated reasons: agents "can generate their own queries", simple tools are better represented in training data, and memory is "more about how agents manage context than the exact retrieval mechanism."
- It is Letta's own run. It tests retrieval over a fixed conversation, not updating knowledge.

**Mem0 / OpenMemory** — [repo](https://github.com/mem0ai/mem0), opened
- A memory layer (Apache 2.0). Fact extraction on a library, a self-hosted server or a cloud service, with skills for Claude Code, Cursor, Windsurf and others.
- Its own claimed numbers for the April 2026 algorithm: LoCoMo 71.4 to 92.5, LongMemEval 67.8 to 94.4. The page says these come from the managed platform with "proprietary optimizations not available in the open-source SDK."
- The [paper abstract](https://arxiv.org/abs/2504.19413), opened, claims 26% relative gain over OpenAI's memory, 91% lower p95 latency and over 90% token savings versus full context.
- It is not a coding-memory product. Self-reported, and Letta disputes the earlier numbers (via the Letta blog).
- I did not open OpenMemory.

**Zep / Graphiti** — [paper abstract](https://arxiv.org/abs/2501.13956), opened (Jan 2025)
- A temporal knowledge graph. DMR 94.8% vs MemGPT 93.4%. LongMemEval gains "up to 18.5%" and 90% lower latency, against unnamed baselines.
- The strength is facts that change over time. The cost is graph infrastructure.

**Supermemory** — [repo](https://github.com/supermemoryai/supermemory), opened
- A memory API with user profiles, contradiction handling and forgetting.
- It has an open-source Claude Code plugin, a hosted MCP server and a self-hostable local version (MIT).
- It claims "#1" on LongMemEval, LoCoMo and ConvoMem, and 95% Recall@15 with about 720 tokens of context. These are its own claims and I did not verify them.

**Basic Memory** — [repo](https://github.com/basicmachines-co/basic-memory), opened
- Markdown notes with observations and wikilink relations, a SQLite index, MCP tools, and editing in Obsidian.
- It is local and free (AGPL), with a $15/month cloud tier.
- It has no performance measurements in the README. Users must set up their own sync.
- Praise is anecdotal testimonials.

**claude-mem** — [repo](https://github.com/thedotmack/claude-mem), opened
- Hooks pass every tool call to a worker. A second agent compresses them into observations, stored in SQLite with Chroma.
- A new session gets a compact index. Three MCP tools (`search`, `timeline`, `get_observations`) fetch details progressively.
- It claims "~10x token savings" from filtering before fetching (a stated claim).
- Stated caveats: injection begins on the second session, and the observer runs on a 30-day trial that needs a payment method and then falls back to your Anthropic plan.
- Telemetry is on by default, and the page promotes a crypto token the creator endorsed.
- Snippet only: a "claude-mem-lite" rewrite claims the original costs 1,000-5,000 tokens per call. That is the rewrite's own comparison.
- I found no claude-mem issue or HN thread on context bloat. I only have indirect pointers, so I make no claim.

## Independent evidence on grep vs memory

- A PwC paper ("Is Grep All You Need?", Sen et al.), as summarised in a [newsletter dated 2026-05-18](https://ai-roundup.rinti.se/issues/2026-05-18-grep-wins-retrieval-lossless-tree-memory-and-pocock-pitches-flag-first-agents.html), opened. Across three agent harnesses, grep generally beat semantic search.
- Jerry Liu disputes the corpus, saying the paper "tests retrieval over conversational memory." Another commenter says grep "on chat history is tidy" but fails on long documents.
- I did not open the paper itself. The HN thread page returned a 500 error.
- The caveat is that these results are about retrieval, not about whether memory should exist.

## What drives adoption and what gets turned off

My inference from the sources above, not measured:

- **Adopted:** hand-written instruction files (CLAUDE.md, rules, AGENTS.md). They are explicit, editable, and can be checked into the repo. Every vendor ships them.
- **Adopted when invisible and checkable:** Copilot's approach of citation checks, voting and expiry directly answers staleness. That is the one product design aimed at wrong memories.
- **Disliked or turned off:** opaque auto-memory with no export, edit or scope (the Cursor complaints). Per-message token cost with no visible benefit (Windsurf docs, Copilot credits). Manual upkeep (Cline). Cloud dependence, trials and telemetry (claude-mem, Basic Memory).
- **Marketing outruns measurement:** almost every benchmark number is vendor-reported on LoCoMo or LongMemEval, and the one apples-to-apples challenge (Letta's grep result) favoured simple tools.

## Gaps no product fills

All of these are my reading of the scan, and each is a hypothesis to test:

1. **Proof against plain grep on real coding history.** The vendors benchmark on chat datasets. None I found publishes "agent with our memory vs agent with grep on the raw archive" for a developer's own project. CORTEX has that comparison (+0.055 accuracy, 35% faster, 33% fewer tokens), though one run and fragile at the cap.
2. **Verbatim archive plus typed records with provenance.** Most products keep only extracted summaries, so the original wording is lost. A few keep raw text but have no decisions or rejections as first-class items. CORTEX stores both and links each record to a session and line.
3. **Honest abstention and staleness handling.** Copilot validates against code, but no product I found reports a match-strength signal or shows when an answer is not recorded. CORTEX abstains correctly more often (71% vs 50%).
4. **Compaction loss repair.** I found no product that repairs details a compaction summary drops. CORTEX's pins recover .444 of lost-and-needed details vs .189 random.
5. **Visible context cost.** Windsurf and Copilot tell users memory costs tokens, and none shows the net effect over a long session. Nobody has measured context growth across many lookups. That is also an unmeasured gap in CORTEX, and the strongest answer to "memory fills context" would be that measurement.
6. **Portable, inspectable, local.** Cursor's lost memories and machine-bound memories point to a want for files the user owns. Basic Memory serves this but without retrieval evidence.

## Sources I could not verify

- Any Matt Pocock statement that agent memory is useless. One search found nothing, and the only Pocock item I opened is about feature flags (same newsletter, 2026-05-18). His AI Hero glossary (snippet only) defines "contextual knowledge" and does not dismiss memory. Do not attribute the claim to him without a source the owner has seen.
- Cursor staff replies on removal, Hacker News comments on memory, and the PwC paper's own numbers.
- Zep and Mem0 numbers beyond their abstracts and Mem0's README.

## 4. Indispensable features (Fable)

# Indispensable CORTEX features (2026-11-09)

Framing. The "no memory" case is already answered on dev data: .154 vs .73-.78 on D-hack (Finding 1). The real competitor is plain grep over raw chats, which ties CORTEX on accuracy and matches it on tool output (~19k chars/question). Grep's weak spots are structural: it is reactive (the agent must decide to look), it has no notion of time, supersession, "seen already", or "what other sessions did", and raw transcripts are per-machine, retention-limited and unscrubbed. The features below exploit those. Context cost is "zero until relevant" unless stated. Measurement for all: 2 runs per arm, Haiku judges, dev sets only; new long-session test (8-10 questions in one session, peak context, accuracy by position) built once.

**1. Error déjà vu (new).** Sees: a Bash command fails; a 3-5 line note appears: "Same error 2026-10-14, fixed by X [chat ab12 L340]". How: PostToolUse on Bash with non-zero exit; FTS5 query of the error signature (error class, path, code) over the archive, newest-first, 600-char cap. Grep: nothing fires unless the agent thinks to search; it does not know the error happened before. Cost: 0 on success; ≤600 chars on failure with a hit ≥ strength floor. Risks: stale fix, false alarm on generic errors (require ≥2 distinctive tokens). Demo: re-introduce a bug fixed last month; watch the fix pointer arrive before the agent starts debugging. Measure: time-to-fix and turns on 20 replayed failures from D-hack vs grep arm.

**2. Edit-time memory check (new; `verify` exists).** Sees: on editing a file named by a current decision, lesson or rejection, one line: "Memory on this file: 'keep sync writes, async broke retries' (2026-09-02) [ptr]". How: PreToolUse on Edit/Write/MultiEdit; SQLite lookup of records whose subject or source mentions the path; `verify` logic marks records whose file changed since. Grep: no file→chat link; the agent never asks. Cost: 0 unless a record names the file; ≤400 chars. Risks: superseded record shown (filter to current only), noise on hot files (cap once per file per session). Demo: edit the one file with a recorded "do not" and see it surface. Measure: constraint-violation rate on the 27 proactive items (dev replica) vs grep.

**3. Rejected-option guard (exists in UserPromptSubmit; action trigger new).** Sees: when the agent is about to propose or implement something previously rejected, the rejection and its reason appear first. How: `cortex_inject.py` already puts REJECTED records first (≤1,600 chars, strength ≥.30); new: PreToolUse match of rejected statements' identifiers against Edit/Bash input. Grep: rejections are buried in prose and look like proposals ("rejected work leaking in as fact"). Cost: bounded per prompt; 0 on action trigger unless matched. Risk: over-triggering on common words; require subject+identifier match. Demo: ask for the rejected library by name; the agent declines with the dated reason. Measure: re-proposal rate on seeded rejected items.

**4. Loss-aware compaction (exists; pointer-pins new).** Sees: after auto-compaction, "Details the summary dropped" with exact lines. How: PreCompact steer + SessionStart repair pins (`cortex_compact.py`, deterministic, 0.1 s). New: pin pointers plus one-line stubs instead of text, and re-open on demand. Grep: a summary loses specifics; nothing computes the diff. Cost: ≤4,000 chars once per compaction (pointer mode ~1,500). Risk: pins repeat noise (identifier regexes). Demo: force a compaction mid-task; show the exact path and version that the summary lost coming back. Measure: already .444 vs .189 random on 48 dev compactions; add post-compaction task accuracy.

**5. Cross-call seen-ledger (new).** Sees: repeated tool output is replaced by "L120-160 shown earlier (1.2k chars)". How: PostToolUse on MCP and Bash output, per-session set of (chat, range) shown in full; rewrites repeats to stubs; never removes unseen text. Grep: every grep -C re-emits the same lines; this is the main long-session context leak. Cost: negative. Risks: after compaction the agent no longer has the stubbed text (reset the ledger at SessionStart compact). Demo: ask three related questions; show cumulative context with and without. Measure: cumulative tool chars and peak context over the long-session test; accuracy non-inferior.

**6. Off-context recall subagent (new).** Sees: one `cortex-recall` call returns ≤4,000 chars of verbatim pointed lines plus "not found after N calls with terms X"; the main window never sees the search loop. How: `.claude/agents/cortex-recall.md` (Sonnet, tools = memory_search/grep/open only, minimum 3 calls with a synonym cycle, floors for newest and numeric lines). Grep: possible too, but without floors, pointers and a give-up rule it loses the details. Cost: main window grows by the budget only; wall +20-60 s per lookup (estimate). Risk: lossy selection; latency. Demo: ten lookups in one session; main context stays flat. Measure: peak main-context tokens, accuracy, false "not recorded" (must not rise ≥3 points).

**7. Meanwhile: parallel-session sync (exists).** Sees: at SessionStart and after idle, "Since you last looked, chat cd34 decided X, rejected Y". How: `meanwhile()` over records newer than this chat's last look. Grep: no concept of "since this chat looked"; other sessions' transcripts are only found if the agent knows to search. Cost: ≤3 lines, only when something changed. Risk: capture misses a decision (capture is Haiku-extracted; show pointers so it can be checked). Demo: two terminals; decide in one, ask in the other. Measure: cross-session consistency on seeded conflicting instructions.

**8. Durable, portable, scrubbed archive (exists).** Sees: nothing, until the raw transcripts are gone. How: hooks copy every chat into `memory/chats/` with secrets, emails and phones masked, excluded chats and skipped ranges removed; `commit=yes` lets a team share it. Grep: Claude Code deletes transcripts after `cleanupPeriodDays`; they live on one machine; they contain keys and `.env` output. Cost: 0. Risk: a committed archive is a privacy surface (default commit=no; `forget` purges). Demo: `ls ~/.claude/projects/*/` vs `memory/chats/` on a project older than the retention window. Measure: coverage (lines archived / lines produced) and a secret-scan over the archive.

**9. Decision log, timeline and newest-state (exists; newest-state mode new).** Sees: `/cortex decisions` writes `memory/DECISIONS.md` (replaced ones struck through) for PRs; `timeline <subject>` shows old→new with reasons; new: queries with "now/latest/current" rank newest dated passages first and the footer names the newest hit. Grep: returns every version with no ordering by validity; grep still beats CORTEX on 5/17 persistent as-of losses. Cost: on request only. Risk: cue misfires (apply only above a score floor). Demo: "what port do we use now?" after three changes. Measure: as-of question subset accuracy; teammate review of DECISIONS.md.

**10. Write-time enrichment cards (new).** Sees: paraphrased questions find the right chat even when wording differs. How: Stop/SessionEnd hook runs `claude -p --model haiku` offline (22-36 s is free at write time) and appends dated plain-text cards per chat: vocabulary and aliases, decisions with the user's wording quoted, a state ledger (slot, value, set/changed, pointer). FTS, embeddings and grep all index them. Grep: paraphrase is grep's largest persistent win class (7/17); cards close it without a query-time LLM. Cost: 0 at query time. Risk: Haiku errors become grep-able text (mark cards `[card]`, always carry the pointer). Demo: ask in different words than the chat used. Measure: paraphrase subset, D-shop, 2 runs.

**11. Honest "not recorded" (exists; give-up floor new).** Sees: a match-strength line and an explicit "not recorded" instead of a confident guess. How: pack footer strength; new: a Stop hook blocks once if "not recorded" is given after <3 calls with no synonym retry. Grep: 50% correct abstention vs 71%. Cost: ~1 line. Risk: the floor erodes abstention; test both directions. Demo: ask an unanswerable question. Measure: correct abstention and false "not recorded" (G 7.3%, C 10.2% today).

**12. Open-items nudge (command exists; trigger new).** Sees: when the turn touches a subject with an unresolved open item, one line: "Open since 10-02: choose retry policy [ptr]"; `/cortex open-items` settles them. How: Stop hook subject match against open records, once per subject per session. Grep: questions left open look like any other sentence. Cost: ≤1 line. Risk: nagging (cap). Demo: start work on the module with a known open question. Measure: open items resolved per week in real use (owner log).

**13. Session catch-up brief (exists).** Sees: at SessionStart, what changed since last time (decisions, status, open items, newest first, pointers) only when something changed; `/cortex brief since DATE`. Grep: requires reading whole recent transcripts. Cost: bounded block, 0 when nothing changed. Risk: stale pointers after `forget`. Demo: return after a week. Measure: time to first correct action on a resumed task vs grep.

**14. Cross-project preferences (new).** Sees: "you prefer pytest fixtures over unittest" applied in a new project. How: preference records flagged `scope=user` mirrored into `~/.cortex/preferences.jsonl`; injected only when the subject (test framework, formatting, commit style) appears in the prompt. Grep: another project's chats are out of reach. Cost: ≤3 lines when triggered. Risk: privacy leak across projects (preferences only, never facts; user-visible list, `forget` applies). Demo: new empty project, first prompt mentions tests. Measure: preference-adherence on seeded prompts.

**15. Context meter and fitted pack (candidate exists: `CORTEX_PACK_FIT`, `CORTEX_OPEN_CHARS`, lean tools).** Sees: `/cortex status` shows memory chars added this session; every tool output fits a stated budget with a resume pointer. Grep: unbounded `-C` windows, no accounting. Cost: negative (-11% context at equal accuracy, #35; tool schemas 4,876→2,169 chars). Risk: cuts at block boundaries lose a needed line (resume pointer). Demo: side-by-side chars per lookup. Measure: tool chars per question and peak context on the long-session test.

Priority for the plan: 5 and 15 first (they make "less context" true, which is the Pocock objection), then 1, 2, 4-pointer, 10, 6; 7, 8, 9, 11, 13 are shipped and need the two-run confirmations; 3, 12, 14 after the long-session test exists.

## 5. Jobs to be done (Fable)

# Jobs a coding agent needs memory for (first principles, 2026-11-09)

Two separate claims to answer. "No benefit": on D-hack, no memory scored .154 vs .73-.78 with any memory (Finding 1, one set; the dev sets measure value when recall is needed, not how often real work needs it; that frequency is unmeasured). "Fills context": per lookup CORTEX and grep add the same ~19k characters today; nothing has measured growth over a long session. So the honest selling point is not "CORTEX retrieves better"; it is that several jobs below are ones grep cannot do at all because grep must be asked, and the agent does not know it should ask.

Legend: P = proactive, D = on demand. "Exists" names shipped CORTEX pieces. Frequencies are judgments, not measurements.

## 1. Auto-compaction mid-task (P). Every long session; high cost (silent loss of a detail the work needs)
- Memory must: notice the loss and re-inject the dropped details, as pointers plus the few lines that matter, without being asked.
- Grep fails: the agent does not know what the summary dropped, so it never greps for it; raw re-grep refills the window it just emptied.
- Smallest cost: pins budget ~4k chars (`CORTEX_PIN_BUDGET`), pointers first, text only for details with no pointer.
- Measure: share of needed-and-lost details recovered (dev gold: pins .444 vs random .189, 48 compactions; accuracy pending). Add: accuracy before/after a forced compaction in one long session.
- Exists: PreCompact steer + SessionStart pins. Missing: pointers-not-text default; stub for text already re-shown.

## 2. Starting or resuming a session after days away (P). Every session; medium cost (redoing settled work, asking the user again)
- Memory must: a dated catch-up of what changed since last time: decisions, status changes, open items, with pointers; nothing if nothing changed.
- Grep fails: no query exists yet; "what happened since Tuesday" is a date-range question over many chats, not a pattern; output is raw turns.
- Smallest cost: 300-800 chars, only when something changed; zero otherwise.
- Measure: judge-free: did the agent re-ask a question whose answer is in the archive; time to first useful action; user corrections per session.
- Exists: `brief`, SessionStart catch-up. Missing: measurement in real sessions (read-only count from the owner's transcripts).

## 3. About to repeat a rejected approach or a past mistake (P). Rare per session, highest cost (hours lost, user trust)
- Memory must: match the agent's current plan or prompt against rejections and lessons and warn with the reason and pointer before the work starts.
- Grep fails: the agent believes the approach is new, so it asks nothing; the rejection is phrased in different words than the plan; grep cannot say the rejection still stands.
- Smallest cost: one line per hit ("rejected 2026-10-02: X, because Y, chat8:L"), capped at 2-3 hits, only above a strong match.
- Measure: planted-rejection test: dev questions whose correct answer is "we rejected that"; precision of warnings fired in real sessions (false alarms cost attention).
- Exists: rejection records, UserPromptSubmit injection (tested off). Missing: matching against the agent's proposed plan, not only the user's prompt; precision gate.

## 4. Revisiting why something was decided (D). Several times a week; medium cost (wrong rationale, relitigating)
- Memory must: the decision, its reason, what it replaced, in the user's exact words, dated, with the superseding record if any.
- Grep fails: competitive here. It needs the project's own words (7 of 17 persistent grep-vs-CORTEX losses are paraphrase, though grep agents win those by cycling synonyms); it returns raw turns; it cannot show that a later turn reversed the decision.
- Smallest cost: one record (~300 chars) plus the one verbatim passage behind it; the agent opens more only on request.
- Measure: #47 protocol accuracy and turns (CORTEX: +0.055 single run, fragile at 24k; 2.7 vs 4.0 turns; 35% faster; 33% fewer tokens processed).
- Exists: `timeline`, `decisions`, supersedes links. Caution: as-of/latest-state questions are currently a grep win (5 of 17) because relevance ranking surfaces older versions; newest-first ordering on current-state cues is the fix (panel idea 5).

## 5. A regression whose cause was discussed before (D). Monthly; high cost (long debugging of a known problem)
- Memory must: from an error string or file name, return the earlier discussion of that symptom and its fix, dated.
- Grep fails: works when the error text is identical; fails when the symptom is described differently or the earlier chat named the file, not the error. Exact-match regex is still the best first probe, which is why memory_grep exists inside CORTEX.
- Smallest cost: 1-2 windows (~2k chars) around the earlier fix.
- Measure: dev questions of the form "we saw this failure before, what fixed it"; evidence-seen referee at 8k budget; strict co-metric.
- Exists: memory_grep, lesson records. Missing: a `verify`-style link from changed files to lessons that name them.

## 6. Handing work between sessions or agents (P/D). Daily for multi-session tasks; medium cost
- Memory must: a status record and open items written at the end of a session (Stop hook or `save`), readable by the next session or a subagent as a 500-char brief with pointers.
- Grep fails: the last session's state is spread over its final turns; a fresh agent has no handle to grep for; a subagent gets no past context at all.
- Smallest cost: one status record plus open items, under 1k chars.
- Measure: whether the next session's first action continues the work vs rediscovers it; count of re-read characters in the first 5 turns.
- Exists: status records, `open-items`, `save`. Missing: an off-context recall subagent that returns verbatim pointed lines so the parent window stays flat (panel ranking item 3; unmeasured).

## 7. Knowing what is stale or superseded (P, cross-cutting). Weekly; medium-high cost (acting on an old decision)
- Memory must: mark a record superseded when a later one replaces it; flag records naming files that changed since.
- Grep fails: it returns all versions equally and cannot tell which is current without the agent reading everything in date order.
- Smallest cost: one "superseded by" line per hit, zero extra reads.
- Measure: as-of question subset (today's grep win); `verify` hit rate on dev projects.
- Exists: supersedes, `verify`, dates on pointers. Honesty: typed records lose details (Finding 2), so staleness marks must sit on dated verbatim lines, not replace them.

## 8. Writing a PR, changelog or ADR (D). Per PR; low-medium cost (missing rationale, reviewer questions)
- Memory must: list decisions and rejections in the PR's date range with reasons and pointers, as a file a reviewer can read.
- Grep fails: no pattern describes "everything decided this week"; output is raw turns a human will not read.
- Smallest cost: nothing in the agent window; `decisions --write` renders a file.
- Measure: reviewer questions answered by the file; judge-free.
- Exists: `decisions`, `brief`. Missing: date-range and branch filters.

## 9. Onboarding a teammate (D). Rare; low cost per event but compounding
- Memory must: a readable decision log and timeline per subject, shareable without the chat archive.
- Grep fails: raw private chats are not shareable or readable by a newcomer.
- Smallest cost: files, not context.
- Exists: `decisions`, `timeline`. Missing: a redaction pass for sharing.

## Ranking (frequency x cost of getting it wrong; judgment)
1. Compaction recovery (every session, silent loss; only job with a measured mechanism: .444 vs .189).
2. Session start/resume brief (every session).
3. Rejected-approach warning (rare, highest cost; grep structurally absent).
4. Staleness/supersession (cross-cutting; today grep wins as-of questions, so the gap is real and fixable).
5. Why-decided lookup (frequent, but grep is a real competitor; sell turns, speed, abstention 71% vs 50%, not accuracy).
6. Handoff between sessions/agents (needs the long-session measurement first).
7. Regression recall. 8. PR/changelog. 9. Onboarding.

What this says about the pitch: jobs 1-3 and 7 are where "just grep the raw chats" has no answer, because nobody asks. Jobs 4-5 are where grep is competitive and the differentiators are fewer turns, dates and supersession. The two things never measured, and needed before any context claim, are lookup frequency in real sessions and context growth over one long session with ~10 lookups, grep vs CORTEX.

## 6. Evidence audit (Fable)

The advisor is unavailable this turn, so I'll proceed on the evidence read directly from the ledger and findings.

# CORTEX evidence audit (2026-11-09; dev sets only unless stated)

Sources opened: `research/FINDINGS.md`, `research/EXPERIMENTS.md` (E1-E10, items #13-#61), `research_notes/Theory algorithms review/report.md`, `research_notes/Memory strategy review/panel.md`, `skills/cortex/SKILL.md`. I did not open any source for the practitioner claim the owner relayed (Matt Pocock), so it is treated as "a claim the owner heard", not a quote.

## 1. Selling points: proven, suggestive, untested

| Selling point | Status | Evidence (item) | Limits |
|---|---|---|---|
| Memory beats no memory | **Proven on dev, one corpus** | E6: D-hack no memory .154 vs .716-.781 with any memory (grep .781, CORTEX kw .729, hybrid .716). E8 proactive, 14 tasks: none .57 vs grep .75 / CORTEX .68 | D-hack only; questions were built to need past-chat recall, so this measures value *when recall is needed*. How often real work needs it: never measured. Answers "memory is useless", not "memory fills context". |
| Raw archive beats curated notes / extracted records | **Proven on held-out D-bb** | E2: grep over notes + archive .903 vs v5 notes .828, +7.5 [+1.7, +13.3]; every extraction system below the archive. E1: typed records + graph .792, below notes | This is a property of *archiving verbatim*, shared by "grep over raw text". CORTEX's differentiator here is only the archiver hook (durable, line-tagged, redacted); no arm has tested grep over Claude Code's own `.jsonl` transcripts as the baseline. |
| More accurate answers than plain grep | **Suggestive, at the noise floor** | #49 C-cand − G: 24k +0.055 [+0.002, +0.109], free +0.055 [+0.010, +0.103]; G+C − G 24k +0.052 [+0.004, +0.097], replicate run 2 +0.050 [+0.004, +0.097]. E9 (3-call budget, memory-only, 2 runs): D-shop +0.117 [+0.039, +0.192], D-hack +0.133 [+0.062, +0.207] | One G run; v2 judge does not confirm 24k (+0.031 [-0.025, +0.088]); #58 run-noise SD .021 at 24k, so the margin equals noise; the rule now requires 2 runs per arm. E9's grep arm was handicapped by its allowlist (integrity finding). E6 free search: CORTEX 3-7 points *below* grep (n.s.); #31 LongMemEval: grep .907 vs best .874 (-0.033 [-0.099, +0.033]). Low-overlap sets favour CORTEX by construction; lexical sets tie. |
| Fewer turns, faster, fewer tokens processed | **Proven on dev (CI-backed), one run** | #49 C − G, free: calls -0.5 [-0.7, -0.2]; tokens processed -30,127 [-37,813, -22,683] pooled, 24k -19,213 [-23,383, -15,250]. E9 wall 18 s vs 47 s, 43 s vs 66 s | Tool output *equal* (free -75 [-1,985, +1,828] chars; LME-dev +7,134 [+5,953, +8,242] worse). "Same accuracy with less context" failed its pre-registered reading. Panel: +8% dollars, +1.2k peak context from tool schemas. Round-trip wins, not context wins. |
| Evidence per character | Suggestive, descriptive | #53 D-shop: C 5.35/6.33 vs G 3.81/4.79 new units per 10k chars (1.2-1.4x) | One set, no CI; memory_grep itself is the weakest output (71-84% of calls add nothing). |
| Abstains correctly on unanswerable questions | Suggestive, descriptive | #61: 42 abstention questions per arm: G 50%, C-cand 71%, G+C 62% | No CI, one run. Guard: C-cand has more "not recorded" on answerable questions (10.2% vs 7.3%), though hedged with facts (mean score .66 vs .31). |
| Compaction survival (repair pins) | Suggestive on a proxy metric | #13 on two-judge gold: pins recover .444 of needed-and-lost details vs random .189 (32 events, 90 details); E7: both memory arms re-add ~3-4k tokens median, CORTEX p90 5.7k vs grep 10.1k | No CI (per-event rows not saved); answer-level accuracy after compaction "pending" since E7; CORTEX adds +4k tokens fixed overhead at session start. |
| Grep alongside CORTEX adds nothing (CORTEX is a superset in use) | Suggestive | #49 G+C − C: free +0.021 [-0.019, +0.059], 24k -0.004 [-0.046, +0.040], +27% wall | Shows no loss from dropping shell grep; does not show CORTEX covers every grep use (as-of/latest-state and paraphrase wins persist, #59 addendum: 5 and 7 of 17). |
| Proactive warnings (UserPromptSubmit injection) | **Hypothesis** | E8 only: 14 tasks, CORTEX .68 below grep .75 | Injection is off in every test; value in real use unmeasured. |
| Records of decisions and rejected options, timeline, brief, open-items, verify | **Hypothesis; evidence leans against records as a *store*** | E1: typed records/graph did not beat notes on answers; graph queries rarely fired; retrieval improved only judge-free (.38 to .48 relational) | As *views* (decision log, "what changed since", stale-memory check) these are untested, not refuted. No test has asked "which questions can only the chat archive answer, not code + git + CLAUDE.md?" |
| Provenance pointers with dates | Hypothesis | #12 dates: kept as a capability at Δ 0.000; E2 notes agents rarely opened pointers; memory_open 0.31 calls/question | Trust and verifiability for the *human* never measured. |
| Context growth over a long session | **Untested (the gap)** | Every run is one question in a fresh session. Panel estimate: ~19k chars (~5k tokens) per lookup for either tool, so N lookups ≈ 5k x N tokens before compaction (estimate) | This is precisely the "fills up context" objection; today CORTEX has no measured answer to it. |

Honest summary against the relayed objection: "no benefit" is contradicted on dev when recall is needed (E6, +58 to +63 points); "fills up context" is unanswered, and CORTEX currently reads as much tool output as grep. The one differentiator with a confidence interval is efficiency (turns, tokens processed, latency), not accuracy or context.

## 2. Cheapest credible evaluations (each vs no memory and vs plain grep)

All on dev sets, pre-registered in the ledger before running, 2 runs per arm (#58 rule), both judges, paired bootstrap, interleaved arms. The "none" arm is cheap (no tools), so include it everywhere.

**A. Accuracy replication (closes #49's single-run gap).** Protocol #47, arms G / C-cand / none, D-shop + D-hack + LME-dev (262 q), free + 24k, 2 runs each (~3,100 answers, about the size of what #49 already ran). Rule: "beats grep" only if pooled LB > 0 at 24k under *both* judges and non-inferior free. Note the amended #60 compares C-cand with C-default only, so it does not supply this.

**B. Efficiency (free from A).** Pre-register tokens processed, wall time and calls as named secondaries with CIs, and tool characters as the honesty guard. Report the context verdict separately from the accuracy verdict.

**C. Abstention (free from A).** 42 abstention questions: correct-abstention share with a bootstrap CI, paired with false-not-found on answerable questions as the guard.

**D. Long-session test (the untested gap).** Scripted session: 10-12 lookup questions on one project (drawn from dev sets, no overlap with A's decision rule), asked in sequence in a single session, arms none / G / C-cand, 2 runs each (~72 answers). Measure per step from the transcript: peak context tokens, cumulative tool characters, compactions triggered (force one after step 8 with a small context limit), and per-question score. After the forced compaction, ask 2 questions needing details from steps 1-4 (compaction survival at answer level, replacing E7's pending accuracy). Readings: "CORTEX keeps context flatter" if peak-context UB < G; accuracy guard LB >= -0.02. Add a fourth arm later, delegated-lookup subagent (fresh context, returns a brief with pointers), only if D shows growth is the problem; build the zero-LLM pieces (compact pack #35, memory_grep bounding) first.

**E. Compaction answer-level, standalone.** The 48 dev compactions, arms summary-only / summary + grep / summary + pins, the question the lost detail was needed for, 2 runs (~288 short answers). Rule: pins beat summary-only with LB > 0; grep arm says whether pins beat "just grep it back".

**F. Proactive and "how often is recall needed" (observational, no API).** Two weeks of the owner's real sessions with injection on: log whether the injected pack is cited or contradicted in the next answer, and how many prompts touched past-chat facts. Reports frequency of need, the number both the panel and the dossier flag as unknown. Cheap, local, labels only; it is a measurement, not a comparison.

**G. "Only the archive knows why" (vs no memory, properly).** Classify the dev questions into answerable-from-code/git/CLAUDE.md vs only-from-chats, and re-read the none arm by class. If the none arm's .154 is concentrated in the only-from-chats class, that is the clean selling point against "no memory": rationale, rejected options and verbatim decisions. Zero new runs if A's none arm is kept.

**Do not run yet:** a decision-log or timeline *feature* comparison (E1 already shows records do not lift answers; test them as views in F first), and any sealed look to settle a selling point (the look applies #47 readings only).
