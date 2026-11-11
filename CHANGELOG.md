# Changelog

## v9.2 (2026-11-10)

- **`/cortex all` switches the memory push on for the project** (owner's decision): a project whose past chats are
  backfilled has the most history for the push to use. It never overrides a project switch you already set, and
  `/cortex push off --project` turns it off. The evidence behind the trade-off is under v9.0 below (together with the
  candidate profile it saved about a third of the context on tasks where history mattered, and padded answers that
  did not need history).
- **Chunk-order fix on by default** (`CORTEX_CHUNK_FIX`, owner's decision; was only in the candidate profile): when a long
  chat block is split into chunks, search shows them in the right order with the right "next:" row. A correctness
  fix (#46: non-inferior, +0.003) that adds no text; `CORTEX_CHUNK_FIX=0` turns it off.
- `/cortex off` (and `pause --read`) silences the push together with everything else; `/cortex on` brings back
  whatever the push switch says (now covered by a test).
- Docs: the selling points with their numbers and conditions in the README and in `.lavish/cortex-selling-points.html`,
  each with a short "what CORTEX does, and how" (what it keeps, what its hooks do, its six tools);
  the user guide covers v9.2 (memory push card and `/cortex push` command, six memory tools).

## v9.1 (2026-11-10)

- **`/cortex push on|off|status|clear [--project]`**: switch the per-message memory push on demand, for this chat
  (default) or the whole project (`memory/.push`). The first switch that is set decides: this chat, then the project,
  then the `CORTEX_PUSH` setting, then the default (off). Takes effect from the next message; cross-chat news and
  pending items are unaffected.

## v9.0 (2026-11-10, frozen)

v9.0 is the evidence-pruned release. Everything kept on by default either has a measured benefit or costs nothing
until it is needed; everything the tests could not show to help is off and one switch away. Numbers below come from
`research/EXPERIMENTS.md` (the dated ledger: every pre-registration, result, correction and null) and
`research/FINDINGS.md`. "Held-out" means a question set that was never used for tuning; "dev" means one that was.

### On by default

| Feature | What it does | Evidence |
|---|---|---|
| Chat archive | The redacted, dated, line-addressed text of every recorded chat in `memory/chats/`, searchable down to the transcript line. Survives Claude Code's 30-day transcript cleanup; about 94x smaller than the raw transcripts (D-hack: 2.3 MB vs 217 MB). | Any memory .73-.78 vs no memory .15 on history questions; grep over notes + archive beat curated notes by +7.5 [+1.7, +13.3] (held-out). |
| Memory tools | `memory_search` (evidence-first pack, dates on every pointer), `memory_open`, `memory_timeline`, `memory_brief`, `memory_record`, `memory_grep`. | Accepted on dev (ledger, 2026-11-07/08). |
| Compaction repair | After Claude Code compacts a long chat, CORTEX puts back what the summary dropped, with line pointers (at most 4,000 characters, only when something was lost). | Pins restore 48 of 90 needed-and-lost details vs 9 of 90 for a forced grep on the next prompt (#63, retrieval level). |
| Session start | Catch-up brief and archive catch-up. | As in v8. |
| Cross-chat news | When another chat recorded a decision, rejection or status change since this chat last looked, it arrives with your next message (at most 3 lines). Also: automatically captured items that need your call. | Event-driven, as in v8; not part of the tests below. |
| Capture and guards | Background record capture, stale-file flags, protection of script-owned files. | As in v8. |

### Off by default (opt-in), with the evidence

| Switch | What it does | Why it is off |
|---|---|---|
| `CORTEX_PUSH=1` | The per-message memory pack: on each message, the top memory items (rejections first) are added before Claude answers. v9.0 adds never-resend: a line already given in this session is not repeated. | Replayed on 463 real prompts it fired on 89% of them at ~350 tokens each, 29% repeated (#65); no rule built from its own scores was quiet on prompts where history did not matter (12 of 12 controls) and still reached the needed record (#65, #67); in long sessions it added ~700 tokens per question with no accuracy gain (#62). Never-resend cuts its tokens by 32% at equal reach (#67). On 21 tasks where history mattered but nobody asked, turning it on (with the candidate profile) matched an on-demand grep agent's accuracy (+0.119 [0.000, +0.238], not a win by the pre-registered rule); over all 35 tasks, controls included, it used 35% fewer input tokens and 60% less tool output, and it padded irrelevant tasks more (#64 stage 2). Turn it on if you prefer less searching to quieter answers. |
| `CORTEX_STEER=1` (plus a `PreCompact` hook) | Asks Claude Code's compaction summary to keep rejections, corrections and specifics word for word. | Never measured; the measured compaction win (repair pins) does not need it; it likely lengthens a summary that stays in context. |
| `CORTEX_EMBED=all-minilm:l6-v2` | Hybrid ranking: keyword + local embeddings (needs Ollama running; falls back to keyword if it is not). | Retrieval: +52-89% of the needed evidence on low-overlap questions at equal context (held-out, E5). Answers: no gain (free search: within 3 points of keyword CORTEX, E6; 3-call budget: below keyword, n.s., #37). |
| `CORTEX_PROFILE=candidate` / `best-referee` | Hybrid + a "strip" that fills each search's leftover budget with up to 3,000 characters of archive lines, + tuning flags. | Held-out LongMemEval (300 questions, sealed): ties plain grep (free -0.005 [-0.043, +0.035], 24k cap -0.015 [-0.052, +0.022]) while reading 51-82% more tool output per question. |
| `CORTEX_PPR=1` | Subject-graph re-ranking (Personalized PageRank). | No gain on held-out questions, twice the latency (E1). |

Every other experimental switch and its result is listed in `skills/cortex/reference/flags.md`.

### Fixed

- Projects on the current (v8-format) CORTEX block were told "memory/RULES.md differs; mention /cortex upgrade" at
  every session start: only a v7 block counted as current.

### Measured: plus points

1. **Your project history survives.** Claude Code deletes transcripts after 30 days by default; CORTEX keeps a compact,
   redacted, dated archive of every recorded chat.
2. **Having that history matters a lot when a question needs it:** .73-.78 with any memory vs .15 with none (E6).
3. **Compaction recovery:** five times more of the details a summary dropped come back than with a forced grep (#63,
   retrieval level).
4. **Accuracy parity with the strongest grep agent** over the same archive on held-out data (sealed look 1).
5. **Decisions with their reasons and dates** ("rejected on <date>, because ...") on demand through the tools.
6. **The situation it targets is common:** in two real projects, 29% of typed prompts restated, corrected or enforced
   something established earlier (#66 stage A; how much of that memory already held is not yet measured).
7. **Always-on memory saves context on unasked tasks:** with the pack and the candidate profile switched on, the agent matched
   on-demand grep's accuracy with about a third less context (#64 stage 2, dev; opt-in).

### Measured: negative points and limits

1. **Not more accurate than a good grep agent** over the same archive: a tie on held-out LongMemEval; development
   "wins" (#49) did not replicate (sealed look 1).
2. **More context per answer than grep** with the candidate profile (+51-82% tool output, held-out). The default
   (keyword, no strip) was not tested held-out; on dev it read less than grep (16-23k vs 26-31k characters, E6).
3. **No proactive recall during normal messages by default** (the memory pack is opt-in). Switched on, it did not beat an on-demand grep agent on 21 unasked tasks
   (no difference by the rule), an agent told to check the history first did as well, and it padded irrelevant tasks.
4. **Compaction recovery is measured at the retrieval level only**; whether it changes the answers after a compaction
   was not tested.
5. Embeddings (opt-in) need a local Ollama and fall back to keyword search when it is not running.
6. Earlier answer tests carry a caveat found on 2026-11-10: 3.0% of answers reached outside their test folder (89 of
   2,928), 37 of them into a sibling test folder; the v9.0 tests used a guard that prevents it.

### Upgrading

`git pull && ./install.sh --hooks`, then `/cortex upgrade` once in each v5 or v7 project. Behaviour change from v8:
the per-message memory pack no longer arrives unless `CORTEX_PUSH=1` is set (in the environment or the `env` block of
`.claude/settings.json`); cross-chat news still does.
