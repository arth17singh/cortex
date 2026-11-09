# Memory strategy review (2026-11-09, workflow wf_dab8712a-1b6)

Five read-only agents from one fact sheet: program verdict, critique of the owner's pruning-subagent idea and other ideas (Fable), published evidence (Sonnet), red team (Fable). Advice, not results. Corrections found when checking against the ledger: duplicate folding does not cut characters (C3 replay 6,659 -> 6,835 per call; the 30-40% in the fact sheet was plan.md's forecast); the G+C lead over grep replicates at 24k in G+C run 2 (+0.050 [+0.004, +0.097], same single G run) and holds under v2 in free search (+0.067 [+0.021, +0.115]); Finding 1's no-memory .154 is D-hack only; Finding 2 is grep over notes + archive.

## verdict

# Program verdict: CORTEX vs plain grep vs no memory

## Recommendation (one line)

**Stop developing CORTEX as a "better-than-grep retriever." Keep chat memory, keep plain grep over the raw archive as the baseline, and redirect the remaining effort to the one problem never measured: context accumulation across a long session.** Option (1) in its current form is a sunk-cost trap; option (3) is contradicted by your strongest result.

## What the evidence actually supports

- **Memory itself is not in doubt.** No memory .154 vs .73-.78 with any memory (Finding 1, +58 to +63 points). Drop option (3). Caveat: the dev sets are built to need past-chat recall, so they measure value *when needed*, not how often it is needed in real work. That frequency is unmeasured.
- **The raw archive is the right store.** Grep over the archive beat curated notes by +7.5 [+1.7, +13.3]; every extraction system lost details (Finding 2). This is what code, git and CLAUDE.md cannot give you: rationale, rejected alternatives, verbatim wording of decisions. Code and git give you state; the archive gives you *why*.
- **CORTEX vs grep is at the noise floor.** #49: +0.055 with lower bounds of +0.002 and +0.010, one run per arm, not holding under the v2 judge at 24k. #58: run-noise SD 0.017-0.021, so noise alone spans about +/-0.04, and your own rule now requires 2 runs per arm; #49 has one. One unchanged rerun shifted -0.09 on an 81-question set. Finding 5 says why: under agentic search the agent compensates, and 68% of grep's remaining wins (#59) are reading, not retrieval. The retrieval vein is mined out: ~15 nulls in the ledger confirm it.
- **Your stated goal failed on the half that matters to you.** Tool output 19,146 vs 19,071 characters (equal); peak context +1.2k *for CORTEX* (schema cost ~1.6k tokens). The pre-registered "same accuracy, less context" reading failed. What CORTEX actually won: -33% tokens processed, -35% wall time, fewer turns, better abstention (71% vs 50%), at +8% dollars. Those are round-trip wins. You said round trips are not the cost.

## The context-accumulation gap

Every test is one question per fresh session. Both tools add ~19k characters (~5k tokens) per lookup, so a session with N lookups carries roughly 5k x N tokens of archive text before compaction (estimate). CORTEX as shipped does nothing for this. The pieces that would (compact pack -11% context, memory_grep dedup 30-40% on flooded calls, lean descriptions -8.8k tokens processed) are untested in answers because #55 was void. Compaction pins (.444 vs .189 random) are the one accumulation mechanism with dev evidence, accuracy pending (Finding 7).

**First step before any new mechanism:** one measurement, not an experiment: a single long session with ~10 lookups, grep vs CORTEX, recording peak context and compaction count. Cheap. It decides whether the pruning idea is worth anything.

## The pruning-subagent idea

Honest verdict: right problem, wrong shape as stated.

- **It is an extraction step.** Finding 2 and the "step function of whether the evidence was seen" observation both say extraction drops exactly the details that decide answers. The 7 paraphrase losses are cases where the *main* agent did not recognize relevance after seeing the text; a pruner with less context will do worse, not better.
- **It breaks the compensation loop** (Finding 5). The main agent cannot read around hits if it only sees residue.
- **The sharper form: delegate the whole lookup, not just the filter.** A custom subagent (own context window, Sonnet, tools allowlisted to grep/memory tools) searches, iterates, reads ranges, and returns a short brief with exact pointers. The parent gets only the brief; its context stays flat; the iteration happens off-context. This is a standard Claude Code pattern and needs no API key. It preserves what makes grep win (the agent reads around hits) while fixing what you actually care about.
- **Costs to state plainly:** tokens processed go *up* (the subagent reads the same ~19k plus the question); only main-context stays flat. Latency of an in-session subagent is unmeasured; claude -p is 22-36 s, so do not put an LLM hop inside an MCP tool or hook. The "fork" variant re-reads the whole parent context per lookup and scales badly late in a session; use a fresh-context subagent.
- **Compare it against the zero-LLM alternative first.** The compact pack and dedup are already built. Test them in answers before adding an LLM hop.

One other grounded idea: 5 of 17 persistent grep wins are as-of/latest-state questions where relevance ranking surfaces an older version. memory_grep already does newest-first windows; expose a timestamp-sort option in memory_search. Small, no new mechanism class.

## Smallest configuration that keeps most of the value

Archiver hook (verbatim, line-tagged chats) + grep + a short search note. That keeps essentially all measured accuracy. Lost: -35% wall, -33% tokens processed, abstention quality. Gained: -1.6k schema tokens every session, no index, no Ollama, zero maintenance. Leaving v7 installed is a separate call: nothing shows it hurts.

## What would change this

- A sealed look at ~+0.05, single run, does **not**: same noise, same single-run problem. Apply the pre-registered #47 readings as written and record the totals; do not treat them as a program decision.
- What would reopen option (1): two runs per arm (per #58) with a lead that holds under both judges, **or** a measured context win in long sessions from the compact pack or delegated lookup.

## Stop doing

- New retrieval mechanisms (fusion, re-ranking, keys, graphs, boosts).
- Single-run decisive comparisons.
- Writing "beats grep."
- Any LLM hop inside MCP tools or hooks (20-40 s each).
- Measuring one question per fresh session as if it answered the accumulation question.

## critique

**Critique: a pruning subagent between retrieval and the main agent**

**What it is.** This is the plan's C2 "drop-only Haiku selector" (`research_notes/Grep superset design/plan.md`) moved from the MCP server into an in-session subagent. That removes the API-key blocker (the Agent tool runs on the subscription) but not the latency: C2 was parked because `claude -p` costs 22-36 s per call, and an in-session subagent is a full model session, so expect the same order (estimate: 20-60 s per lookup). C2 was never pre-registered in the ledger, so a new pre-registration is clean.

**What it solves and what it does not.** It attacks main-context growth, the one problem never measured: each lookup adds ~19k characters (~5k tokens) with either tool. It does not attack accuracy, and the dossier's cost table says the cost that matters is round trips, not characters: CORTEX's win over grep is turns 4.03 vs 2.69 and tokens processed -30k, while tool output is equal (19,146 vs 19,071) and the plan cites turn count R² .844 vs observation size .040 for cost. A pruner that runs *after* the main agent's own fetch adds a turn to save characters: it spends the expensive currency to save the cheap one (most re-read tokens are cache reads, dollars 0.073 vs 0.079). The only version that can win is one where the subagent does the whole search-read-prune cycle and the parent makes one call and receives one bounded message.

**Variant A (fork, inherits main context).** Task-aware, so relevance judgements are good, and it never needs a brief. But every fork re-processes the entire parent conversation; in a long session that is exactly the cost the owner worries about, relocated into the fork and paid once per lookup on top of the main window. Cache reads soften dollars, not wall time or subscription usage. Not worth building: the parent can write a two-line brief (question, what is already known, as-of date) and get most of the task awareness for free.

**Variant B (fresh subagent, short brief).** Cheap per lookup (its context starts near zero), bounded return, the parent's window grows by the output budget only. Risks are the real ones:

- *Dropped details.* Answer score behaves like a step function of evidence seen; one dropped needed line is a lost question, not partial credit. Zero-shot filters recall poorly (plan notes: hwang2024exit 54% of relevant sentences found; LazyMem .41; defermem 52.2), and SWE-Pruner reports re-fetch rounds +29-41% when agents go back for what was pruned.
- *Early surrender.* The 17 persistent grep wins are mostly "not recorded after 2-4 calls" versus grep agents that cycle the project's own vocabulary and read 20-70-line ranges. A fresh subagent with a 3-line brief and no sense of the project is more prone to this, and CORTEX's correct-abstention edge (71% vs 50%) can flip into false "not recorded" answers at the parent, which cannot check.
- *Relevance misjudged without task context.* "Latest/as-of" questions (5 of the 17) need the subagent to know the question is about current state; the brief must carry that.
- *Paraphrase distortion.* Abstractive summaries are how extraction systems lost to the raw archive (Finding 2).
- *Latency.* +20-60 s per lookup (estimate) on top of the current 49 s per question; the dossier's -35% wall-time win disappears.
- *Total usage rises.* The subagent's own turns are processed tokens the subscription pays for; the main window shrinks but the sum likely grows (estimate; measure it).

**Design choices that matter (prescriptive).** Extractive only: verbatim archive lines with `chat8:L<n>` pointers and dates, never summaries. Fixed output budget (~4,000 characters; estimate from C2's `CORTEX_SELECT_BUDGET=4000`). Carry C2's floors: newest-dated hit always kept, every line holding a question identifier or number, top lexical/strip lines up to a share of the budget. A footer "not shown: N lines; memory_open <ptr>" listing the top dropped pointers so the parent can follow up with one exact open instead of re-searching. Subagent tools: memory_search, memory_grep, memory_open only, no Bash (keeps the arm honest and bounded). Model: Sonnet if it searches, because search strategy is where grep agents earn their wins; Haiku only for a pure drop-only pass over a pool someone else fetched, and that pass is the add-a-turn design you should not build. Reuse across questions: cache by (brief, pool hash) for harness reruns; in real sessions questions do not repeat, so this buys little. Give the subagent a hard minimum (e.g. 3 calls with at least one synonym cycle before "not recorded"), the exact failure the dossier documents.

**How to build it in Claude Code, no key.** `.claude/agents/cortex-recall.md` with frontmatter `model: sonnet`, `tools:` allowlist of the three MCP memory tools, body = the brief template, floors, budget and the no-early-surrender rule; the parent calls it through the Agent tool (currently disallowed in the test arms; allow it in the new arm only). An MCP server cannot do this (no in-session spawn; `claude -p` is 22-36 s). A PostToolUse hook can rewrite tool output but only deterministically at acceptable latency, which is just the already built, un-answer-tested bundle (duplicate folding, bounded memory_open, lean descriptions: -3.3k characters and -8.8k tokens processed per question at equal accuracy, descriptive).

**One cheap decisive test.** Free pieces first: the baseline the subagent must beat is C-cand plus the free bundle, not the current default. Arms: G, C-cand+bundle, C-sub (variant B, parent limited to Agent + memory_open), 24k and free, 2 runs each (#58 rule), 262 questions. Metrics: accuracy (3 Haiku judges, v2 check), peak and final main-context tokens, tokens processed *including the subagent*, wall time, parent calls, false "not recorded" rate on answerable questions. Then the long-session benchmark that has never existed: 10 questions from one project in one session per arm (D-shop, D-hack), recording main-context tokens at every question boundary, accuracy by position, and whether auto-compaction fires. Pre-registered rule: keep C-sub if pooled accuracy LB >= -0.02 vs C-cand+bundle, main-context tokens UB < 0, parent calls per question do not rise >= 0.3, and false "not recorded" does not rise >= 3 points; refuted if accuracy UB < 0 on any set or long-session accuracy at positions 8-10 falls more than the baseline's. Report the subagent's tokens and wall as a hidden-compute column, never netted out.

**Verdict.** Variant A: do not build. Variant B: not "worth building" yet; worth one bounded pre-registered test, as a retrieval subagent that searches, reads and returns verbatim pointed lines under a fixed budget with floors and a minimum-effort rule, because it is the only idea on the table that touches the unmeasured long-session problem. Run the free bundle's answer test first; if the bundle alone holds main-context growth to an acceptable level, the subagent's 20-60 s per lookup is not worth paying.

## ideas

**Shared long-session test (used below).** Same project, 8–10 dev questions asked sequentially in one session, auto-compaction on, both arms (G and C), logging peak context per question, cumulative tool characters, and accuracy by position. Nothing today measures this; the dossier's per-lookup estimate is ~19k chars (~5k tokens) per lookup for either tool. Build it once (S) before trusting any idea below.

Two baselines for "different": the owner's pruning subagent, and plan.md C1–C10 (Haiku selectors C2/C5 are pruning; I do not re-propose them). The discriminating fact: a query-time LLM step costs 20–40 s and is lossy (hwang2024exit 54% sentence recall; Finding 2: extraction loses details). Ideas differ in kind if they move the LLM to write time, shrink what *enters* the window structurally, or move the search loop itself into another window.

**1. Off-context researcher subagent (S; main ctx ↓↓, accuracy ~0 to +, wall ↑, dollars ↑ estimate).**
Mechanism: `.claude/agents/memory-researcher.md` (Sonnet, tools = CORTEX MCP or Bash/Grep) runs the whole search loop in a fresh window and returns only verbatim archive lines with `chat8:L<n>` pointers plus a one-line "not found after N calls with terms X" note; the main agent never sees tool output. Not retrieve-then-filter: no double pass, and the iterate-synonyms behaviour that wins grep's paraphrase questions runs where it costs nothing. Why: method differences shrink under free iteration, so a sub-window that iterates freely should match free-condition accuracy (~.75–.80) while the parent takes ~2k chars instead of ~19k per lookup (estimate). Risk: paraphrase in the return loses details (rule: verbatim lines only, no summaries); a *fork* subagent inherits parent context, so it only keeps tool output out and does not cut parent growth; new window means no cache sharing, so cost per answer rises. Test: allow the Agent tool in both arms, G-sub vs C-sub vs G vs C under #47 free and 24k, two runs; then the long-session test.

**2. Write-time Haiku enrichment as additive grep-able text (M; main ctx ~0, accuracy + on paraphrase/as-of, wall 0 at query time).**
Mechanism: a Stop/SessionEnd hook runs `claude -p --model haiku` offline (36 s is irrelevant there) over each new chat and appends dated plain-text cards into the archive tree: the chat's vocabulary and aliases, decisions with the user's exact wording quoted, and a state ledger (`slot, value, set|changed|reverted, chat8:L<n>, date`). FTS, embeddings and plain grep index them like any other file; raw text is never replaced. Why: Haiku keys had signal (+0.058 vs placebo) but fusion wasted it; consolidation that *replaces* raw text cost −30 points; automatic PRF cost −0.087 with noise terms. Additive, agent-chosen, pointer-carrying text avoids all three failures and targets the 7 paraphrase give-ups and 5 as-of losses directly. Speculation: the ledger also answers "latest state" by sorting on date. Risk: card errors anchor the agent (every card line carries its source pointer, and the rule is "open the pointer before citing"); same-vendor judge caveat as C2. Test: generate cards for the dev projects offline, rerun the referee (evidence seen) with and without the card files, then one #47 arm; report fire rate of card hits.

**3. Ship the pointer-first bundle and test it (S; main ctx ↓, accuracy ~0).**
Mechanism: C1 lines view, C3 dedupe, C4 bounded open, C8 lean surface as one arm: one clipped line per hit, duplicates folded, opens capped at 12k, ~1.6k fewer schema tokens per turn. Why: tool output is equal between G and C today (19,146 vs 19,071), so CORTEX's "less context" claim has no mechanism until these land; dedupe alone replayed 30–40% fewer characters on flooded D-hack calls, lean gave −8.8k tokens processed at equal accuracy. Not novel; a precondition for reading any of the ideas above. Risk: single lines lose the neighbouring turn (SB10 class). Test: #47 C-bundle vs C, 24k and free, two runs each (#58 noise rule).

**4. Cross-call seen-ledger in PostToolUse, tool-agnostic (M; long-session ctx ↓↓ estimate, accuracy ~0).**
Mechanism: one PostToolUse hook keyed by session id keeps the set of `(chat, L-range)` already shown in full by any tool, and rewrites Bash *and* MCP output to stub repeats ("L120–160 shown earlier, 1.2k chars"). Extends C3's stub sub-mode to the grep arm and to Read. Why: in a working session the same chats are hit again and again; the stub never removes unseen text, only repeats. Risk: after compaction the earlier text is gone but the stub still fires (reset the ledger on PreCompact or SessionStart compact). Test: long-session test, cumulative characters and accuracy by position, hook on vs off.

**5. Deterministic newest-state mode in memory_search (S; ctx ~0, accuracy + on 5/17 persistent wins).**
Mechanism: when the query carries a current-state cue (`now`, `latest`, `current`, `as of`, `still`), the pack's full-passage slots are ordered newest-first among passages above a score floor, and the footer states the newest dated hit. C1 does this for memory_grep; memory_search still ranks by relevance, which surfaces the older version. Sibling of C10 without Haiku. Risk: cue misfires on questions about an old decision (floor plus "relevance order available" footer). Test: referee on the as-of cue subset of dev questions, strict co-metric; #32+ keep rule.

**6. Compaction-friendly retrieval (M; long-session ctx bounded by design, accuracy ? estimate).**
Mechanism: stop fighting context growth and let auto-compaction run; every tool output carries a compact pointer manifest header, PreCompact pins (already recover .444 of needed-and-lost details vs .189 random) re-pin pointers not text, and the agent re-opens on demand after compaction. Why: context is the cost and compaction is the only mechanism that actually removes tokens from the window; pointers are cheap to keep and exact to re-fetch. Risk: the agent re-opens too much and the saving reverses; pins compete with the user's own pins for budget. Test: long-session test with forced compaction at a fixed turn, accuracy before and after the boundary.

**7. Give-up gate in a Stop hook (S; ctx ↑ slightly, accuracy + on 7 paraphrase losses but − on abstention).**
Mechanism: Stop hook reads the transcript; if the final answer says "not recorded" with fewer than K memory calls and no retry using terms from the corpus vocabulary card (idea 2) or the FTS term table, it blocks once with "try: <terms>". Why: CORTEX gives up after 2–4 calls where grep agents cycle synonyms. Risk: attacks CORTEX's correct-abstention lead (71% vs 50%); the search-first gate (#55 class) was null, so expect a small effect at best. Test: #47 with the unanswerable subset reported separately; refute if abstention accuracy drops more than the paraphrase gain.

**8. Relative-date arithmetic footer (S; 1 persistent loss).**
Mechanism: the pack footer resolves relative dates in the query ("the Tuesday after the deploy") against the newest dated hit using the existing block dates. Fold into 5; not worth its own run.

**Ranking by expected value:** 3 (precondition, built), 1, 2, 4, 5, 6, 7, 8. Ideas 1 and 2 are the only ones that change the game rather than trimming it: 1 bounds main-context growth per lookup regardless of retriever, 2 attacks the two failure classes grep still wins with an LLM step whose latency nobody pays at query time. Ideas 4 and 6 are the only ones that act on the unmeasured long-session accumulation, and both need the shared test first. Every effort and effect above without a dossier number is an estimate.

## evidence

**Verdict from the sources: a pruning subagent is plausible but unproven for your setup, and no source shows it winning on accuracy. Every source below is vendor-run, a different task type, or sells something. The only real test is yours.**

All sources were opened this session via WebFetch. Abstract-level reads are marked. Where I could not check a number, I say so.

## 1. Subagent context isolation

**Anthropic, "How we built our multi-agent research system"** (engineering blog, 2025). Already in LITERATURE.md as `anthropic2025multiagent`. https://www.anthropic.com/engineering/multi-agent-research-system
- Opus 4 lead with Sonnet 4 subagents beat single-agent Opus 4 by 90.2% on an internal research eval.
- Token usage alone explains 80% of BrowseComp variance (95% for three factors combined).
- Agents use about 4x the tokens of chat, and multi-agent systems about 15x.
- Subagents "condense their most important findings" for the lead. Anthropic calls this compression.
- Stated limits: it is a poor fit for tasks with shared context or many dependencies, "such as most coding work". Vague delegation caused duplicated searches and gaps. Small lead changes shift subagent behavior unpredictably.
- Bearing on your idea:
  - It supports isolation as a way to keep the main context clean.
  - It also shows the cost: this is the multi-agent token multiplier. In your setup the retrieval tokens would be spent inside the subagent, not saved.
  - The vague-delegation failure is the exact risk for a pruner. It must be told precisely what the main agent needs.
  - The 90.2% gain comes from parallel breadth, not from pruning.

**Claude Code subagent docs** (code.claude.com/docs/en/sub-agents; read the first ~100k of 116k characters).
- Each subagent has its own context window. Only its final summary returns to the parent.
- A non-fork subagent "doesn't see your conversation history"; it works from the parent's delegation message.
- A fork inherits the parent conversation and tool pool. Fork mode is on by default in interactive sessions.
- `model` accepts `sonnet`, `opus`, `haiku`, `fable`, `inherit`, or a full ID.
- `tools` is an allowlist. Subagents inherit MCP tools unless filtered.
- Nesting depth defaults to 3 layers. Concurrency defaults to 20.
- The docs warn that many subagents returning detailed results can consume significant context, and that each subagent's tokens count toward the same usage limits.
- Bearing on your idea:
  - A custom pruner is a native mechanism: a Haiku agent with `tools: Grep, Read` and a `memory_*` allowlist.
  - A fork pruner sees the whole chat, but it also pays for that whole context on every call. A fresh pruner is cheap but only knows what the delegation message says.
  - There are no latency or accuracy numbers.

Not found: any published measurement of a retrieval-pruning subagent's accuracy.

## 2. Compression and pruning of retrieved context

None of the following has numbers on agentic archive search over chat transcripts.

- **RECOMP** (Xu et al., arXiv 2310.04408, 2023; already in LITERATURE.md as `xu2023recomp`). Read the abstract only.
  - Compression rate as low as 6% with "minimal loss".
  - It can return an empty string when the retrieved documents are irrelevant, and both compressors beat off-the-shelf summarizers.
  - No figures are given in the abstract.
  - Bearing: the empty-string option matches your abstention strength. The compressors are trained on Wikipedia-style QA, not on project history.
- **Jha et al., "Characterizing Prompt Compression Methods for Long Context Inference"** (arXiv 2407.08892, Es-FoMo @ ICML 2024; recorded in LITERATURE.md as `jha2024compression`, where the title was missing). Abstract only.
  - Extractive compression usually performs best, up to 10x with minimal accuracy loss.
  - Token pruning often trails extractive compression despite recent claims, and summarization gives only marginal gains.
  - Bearing: if you prune, select verbatim lines. Do not summarize. This is the strongest source for that choice.
  - I did not verify the "30x, +10 points" figure from the earlier search summary, so I would not cite it.
- **LLMLingua-2** (Pan et al., 13 authors, arXiv 2403.12968, 2024; recorded as `pan2024llmlingua2` without a URL). Abstract only.
  - 3x-6x faster than prior compressors, 1.6x-2.9x lower end-to-end latency, compression ratios of 2x-5x.
  - Evaluated on MeetingBank, LongBench, ZeroScrolls, GSM8K and BBH.
  - Bearing: it needs a local encoder (XLM-RoBERTa). It is token-level, so it risks mangling exact identifiers and dates, which is a hypothesis from the repo notes, not something I verified.
- **EXIT** (Hwang et al., arXiv 2412.12559, Findings of ACL 2025). Abstract only. Not in LITERATURE.md under that name; I did not grep for it.
  - Context-aware sentence classification, run in parallel.
  - It claims better QA accuracy than other compressors and than uncompressed baselines on single-hop and multi-hop QA, with less inference time and fewer tokens.
  - The abstract has no numbers.
  - Bearing: it is the "pruning can help accuracy" case, but unverified at abstract level.
- **Provence** (Chirkova et al., arXiv 2501.16214, 2025; already recorded as `chirkova2025provence`). Abstract only.
  - "Negligible to no drop" in performance, with the pruning amount set per context.
  - No ratios are given.
- **LLMLingua and LongLLMLingua** are recorded in the repo and I did not re-open them.

Failure modes: none of these abstracts documents failures on exact-detail evidence. The repo's `jiang2023llmlingua` notes already flag the 20x claim as unsuited to path, number and identifier evidence. Your dossier shows that answers behave like a step function of whether the evidence was seen. A pruner that drops one needed line therefore costs a whole answer. I could not find a source that quantifies this.

## 3. Anthropic platform: context editing and memory

- **"Managing context on the Claude Developer Platform"** (Anthropic blog, 29 Sep 2025; recorded as `anthropic2025contextmanagement`). https://claude.com/blog/context-management
  - Context editing plus the memory tool: +39% over baseline. Context editing alone: +29%.
  - A 100-turn web-search eval: 84% fewer tokens, and workflows that would have run out of context completed.
  - The figures come from an internal agentic-search eval with no task count, metric or model given.
  - It is a public beta, tied to Sonnet 4.5.
- **Context editing docs** (platform.claude.com/docs/en/build-with-claude/context-editing; read the first ~100k of 107k characters).
  - `clear_tool_uses_20250919` clears the oldest tool results first and leaves placeholder text.
  - Defaults: trigger at 100,000 input tokens, keep the last 3 tool uses. `clear_at_least` and `exclude_tools` are optional.
  - Clearing invalidates the cached prompt prefix.
  - The docs recommend server-side compaction as the primary strategy for most long conversations.
  - Bearing:
    - This is a Messages-API feature. I did not verify that it is reachable in Claude Code with a subscription and no key.
    - It addresses your unmeasured worry, accumulation across a long session, not per-question retrieval quality.
    - Placeholders mean the agent re-queries a cleared result. Your tools are idempotent and have pointers, which suits that.

## 4. Degradation with context length

- **Chroma, "Context Rot"** (technical report, 2025; recorded as `chroma2025contextrot`). Vendor-adjacent: Chroma sells a vector database.
  - 18 models, 194,480 calls. Performance degrades with length in every experiment.
  - A single distractor lowers performance, and four lower it more.
  - On LongMemEval, focused prompts of about 300 tokens beat full prompts of about 113k tokens.
  - Claude models abstain more under distractors, which lowers their scores on full prompts.
  - Bearing:
    - This is the best support for filtering, with the caveat that its "focused" condition is gold evidence, not a pruner's output.
    - It also fits your finding that CORTEX abstains more.
    - A pruner may help by removing distractors, not only by saving tokens.
- **NoLiMa** (Modarressi et al., arXiv 2502.05167, 2025; recorded as `modarressi2025nolima`). Abstract only.
  - 13 LLMs claiming at least 128K context. 11 fall below 50% of their short-context baselines at 32K. GPT-4o drops from 99.3% to 69.7%.
  - Bearing: it supports your low-overlap finding. A pruner that matches by overlap would hurt the same questions where CORTEX leads.
- **Laban et al., "LLMs Get Lost in Multi-Turn Conversation"** (arXiv 2505.06120, 2025; recorded as `laban2025lostconversation`). Abstract only.
  - 39% average drop from single-turn to multi-turn across six generation tasks. Most of it is unreliability, not aptitude.
  - Models make early assumptions and then over-rely on them.
  - Bearing: it supports the long-session worry, but it is chat, not tool-output accumulation.
- **Lindenbauer et al., "The Complexity Trap"** (JetBrains Research, arXiv 2508.21433, 2025 NeurIPS DL4Code workshop; recorded as `lindenbauer2025complexitytrap`). Abstract read.
  - Simple observation masking roughly halves cost versus the raw agent.
  - It matches LLM summarization on solve rate, tested with SWE-agent on SWE-bench Verified across five model configurations.
  - A hybrid cuts a further 7% versus masking and 11% versus summarization.
  - I did not verify the per-model numbers in the repo notes. The repo notes say they came from a search snippet.
  - Bearing: this is the strongest argument against an LLM pruner. A rule-based approach was as good and cheaper. The analogue for you is mechanical: clear old tool results, or use the duplicate folding you already built.
- **Lost in the Middle** (Liu et al., arXiv 2307.03172, 2023; recorded as `liu2023lostmiddle`). I did not re-open it. Not used for any claim here.

## What the evidence implies

- No source tests a pruner in an agentic loop where the agent can re-query. Your own finding that method differences shrink under free agentic search suggests a pruner would also help less than in single-shot RAG. That is an inference, not a measurement.
- The cost side is the part with the least evidence. Your dossier puts an LLM call at 20-40 s, and the multi-agent source reports about 15x tokens. A pruner adds a call and, for a fork, a copy of the whole context.
- If you test it, the evidence favors extractive pruning with verbatim lines and pointers (Jha et al.), an option to return nothing (RECOMP), a cheap model, and a fresh context with a precise delegation message (the Anthropic post).
- Judge it on evidence seen first, since your answers track that. Then judge it in a long session, which is the unmeasured gap. The only sources that touch long sessions are Anthropic's internal 84% figure and Laban's 39%.

## review

# Red team: CORTEX vs grep, and the pruning idea

## 1. Contradictions (ledger wins in every case)

- **"Dedup cuts 30–40% of characters" (dossier, Other-ideas #3) vs the C3 replay.** The ledger (2026-11-09 00:16) shows characters per call 6,659 -> 6,835 (up), evidence units per call 2.40 -> 2.67, density .361 -> .391. The 30–40% is plan.md's hypothesis; dedup buys density, not fewer characters. This weakens the critique's fallback ("if the free bundle holds context growth, skip the subagent"): only the lean-rules arm cut text (C2−C free: −3,318 chars, −8,807 tokens), and at 24k it ran −0.032 [−0.071, +0.004]. "Equal accuracy" is a free-condition claim only.
- **Other-ideas #4 (session seen-ledger) vs #52.** That is C11, pre-registered and not built: within-question repetition is 0.8–2.5% against a 10% threshold. The cross-question version is unmeasured speculation dressed as a mechanism.
- **Other-ideas #7 (give-up gate) vs #61.** #61 found false "not recorded" is not CORTEX-specific (G 7.3%, C 10.2%, G+C 6.8%; CORTEX's score 0.66 because they are hedged answers with facts) and ruled "not now". Refuted.
- **Verdict's "noise floor" vs the replicate.** G+C-cand run 2 vs G at 24k is +0.050 [+0.004, +0.097], reproducing run 1; free G+C +0.076 [+0.032, +0.120] holds under v2 (+0.067 [+0.021, +0.115]); #58 states the bootstrap intervals already include independent run noise. The verdict is right about **C-alone at 24k** (fails the sensitivity check and v2) and wrong to generalise to "the lead". It also cites Finding 5 (E6: CORTEX below grep by 3–7) and #49 (above grep) as if consistent; #49 under protocol #47 supersedes E6.
- **Which cost matters.** Verdict: round trips are not the owner's cost. Critique: they are (TurnCost R² .844, which research.json marks associational, open-weight). Neither settles it. The deciding fact is what the subscription meter counts; RESUME.md gates all work on the 7-day allowance. If that tracks tokens processed, CORTEX's −30,127 tokens per question is a win on the actual binding budget and the verdict's dismissal is wrong. Not verifiable from here: check whether `usage7d.py`'s rate-limit event exposes token fields.
- Minor: Finding 1 (.154 vs .73–.78) is D-hack only; Finding 2 is grep over notes **plus** archive.

## 2. Weak recommendations

- **Other-ideas #2 (write-time Haiku cards).** Not refuted, but the fit is poor: `claude -p` at 36 s per chat spends subscription usage across every project; plan.md lists the C10 shape as its largest effort; the failure mode is #9 PRF in costume (−0.087, noise terms becoming grep hits). Keep as the one idea that targets grep's actual wins (7 paraphrase + 5 as-of), not as week-one work.
- **Critique's "one cheap decisive test".** 3 arms x 2 conditions x 2 runs x 262 = 3,144 answers plus judges, plus a long-session harness that does not exist. That is weeks, not one test (estimate).
- **Published evidence.** Context editing is a Messages-API beta; unverified in Claude Code without a key. Context Rot's "focused" condition is gold evidence, not pruner output. No source tests a pruner where the agent can re-query. Correctly caveated; carries no weight for a decision.
- **Verdict's "smallest configuration".** It drops −33% tokens processed as a "round-trip win". If the meter counts tokens, that is the one cost the owner can feel.

## 3. Missing

- **Measurement cost is the central fact.** With 2 runs the 24k paired SD is 0.0147 (about ±0.03); resolving 0.03 needs roughly 4 runs per arm (estimate). Retrieval effects above 0.05 are mined out (~15 nulls); effects below 0.05 are unaffordable. That, not any single result, is the argument for stopping retrieval work.
- **The real workflow has never been measured.** v7 runs daily with UserPromptSubmit injection on; every test runs injection off, one question per fresh session. Cheap, read-only: count memory tool calls and tool-output characters per real session from the owner's own local transcripts.
- **In-flight pre-registrations** (sealed look 1; #60, 2 runs, promotion rule) already answer the "promote or not" question. Do not run parallel tests that duplicate them.
- **The researcher subagent works with plain grep and no CORTEX.** All three documents converge on it, and it is the only idea on the table not already touched by a ledger null.

## 4. Final ranking (next week)

1. **Finish what is pre-registered.** Apply look 1 as written (totals only, single run: a check, not a program decision); run #60 exactly as registered. Stop rule: no promotion -> freeze the feature set; v9 ships as archive + grep + search note + compaction pins + whatever #60 promotes.
2. **Long-session measurement, judge-free.** Ten dev questions per project asked sequentially in one session; arms G, C, and G-in-a-fresh-context-subagent (cheap to add); log main-context tokens at each question boundary, cumulative tool characters, compaction fires. Stop rule (estimate): if compaction never fires and per-lookup growth stays under ~5k tokens in both base arms, the accumulation worry is not real at this lookup rate and every pruning idea is dead.
3. **Fresh-context researcher subagent** (`.claude/agents/`, Sonnet, allowlisted memory or grep tools; returns verbatim lines with `chat8:L<n>` pointers only; minimum 3 calls with a synonym cycle before "not found"). Test first inside (2)'s harness, then D-hack + LME-dev, 2 runs, 24k and free. Stop rule: pooled accuracy LB < −0.03 vs the parent arm, or wall per question > 2x, or main-context saving under half the per-lookup growth measured in (2). Report subagent tokens as a separate column, never netted out.

**Stop doing:** new ranking mechanisms (fusion, keys, graphs, boosts, re-rankers); single-run decisive comparisons; LLM hops inside MCP tools or hooks; re-proposing C11 (#52) or a not-found gate (#61); per-question failure taxonomies on single runs (#59: 41% persist); writing "beats grep"; discussing cost without knowing what the meter counts.

**Continue?** Keep CORTEX as a product (not worse than grep, 35% faster, a third fewer processed tokens, better abstention) and stop the "beat grep" research program; the only open question worth a week is long-session context, which no test has ever measured.
