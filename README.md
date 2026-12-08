# 🧠 CORTEX

**Project memory for Claude Code that doesn't forget: every chat archived and searchable, decisions tracked with their reasons, and the exact source one call away.**

> ### ❓ Why use CORTEX at all, if grep exists?
> **Grep is a search command. CORTEX gives it something worth searching, and covers the moments when nobody thinks to search.**
>
> **🏆 Head to head, CORTEX wins by 31 points.** Asked about a project's history, an agent with CORTEX scored **0.815**; an agent grepping Claude Code's own transcripts scored **0.506**. That is **+31 percentage points, a 61% higher score**, with a median answer time of 29 s against 166 s. A second, stricter judge agrees (+0.315). (Pre-registered experiment #69: 81 questions about a real Claude Code project's history, 2 runs per arm, 95% interval [+0.23, +0.38]; development set. [Details](#why-not-just-grep-claude-codes-own-transcripts).)
>
> 1. **Grep needs something to grep.** Claude Code's own transcripts are a poor thing to grep: it deletes them after 30 days by default, and the conversation is under 1% of their bytes. On this project's transcripts, only about 1 in 10 lines that match a project word are conversation (3-10%); the rest are tool outputs, hook records and prompt snapshots, and each hit is a whole JSON record (up to 1 MB). CORTEX keeps a clean, permanent, line-addressed archive of the conversation, 94x smaller. Giving a grep agent that archive raised its answers from .806 to **.903** (+9.7 points, +12%, held-out).
> 2. **Grep needs a question.** After a compaction, at the start of a session, or when another chat decides something, nobody knows what to search for. After a compaction, CORTEX puts back **48 of 90** details the summary dropped (**53%**), vs **9 of 90 (10%)** for a grep on the next prompt: **5.3x as many, 433% more**.
> 3. **Grep returns lines, not the current state.** `grep postgres` returns every mention, including the decision you reversed. CORTEX's records say which decision is current, what it replaced and what was rejected and why, each with its source line.
>
> **Against grep at its best:** the win above comes from the archive CORTEX builds. On direct questions about the history, CORTEX matches the accuracy of a strong grep agent even when that agent searches the clean archive CORTEX built, which is grep at its best. In a 35-task coding test, it matched on-demand grep's accuracy with **35% less context** and **60% less tool output** (memory push and candidate profile on; 12 of the tasks were controls where history did not matter; conditions below). Grep `memory/chats/` freely: CORTEX is built to work alongside it.
>
> Details and conditions: [Why CORTEX instead of plain grep](#-why-cortex-instead-of-plain-grep-or-no-memory).

## 🧭 At a glance: what was built, and how it was tested

**The system.** A local memory layer for Claude Code: 24 Python modules (about 6,200 lines, standard library and SQLite only, no cloud service).
- **Retrieval:** BM25 over an incremental SQLite FTS5 index, reciprocal-rank fusion of query rewrites and a coverage-aware answer pack. About 70 ms, with no model call.
- **Tools and hooks:** a stdio MCP server with six memory tools, and hooks on five Claude Code lifecycle events.
- **Records:** append-only typed records with supersession chains and line-level provenance.
- **Safety:** secret and email redaction, and injection-aware quoting of retrieved text.
- **Install and upgrade:** migrations from v5 and v7, and an idempotent installer that backs up before it changes anything.
- **Checks:** 32 unit tests, an install check and a self-test.

**The evaluation.** Every claim was treated as an experiment, not a demo.
- **Ledger:** a dated experiment ledger (#1–#69). Hypotheses and decision rules are written down before each run; nulls, losses and corrections stay in.
- **Held-out data:** the held-out LongMemEval questions are touched only by a sealed evaluator ([`tests/tools/sealed_eval.py`](tests/tools/sealed_eval.py)) that reports totals, so no tuning can leak into them.
- **Statistics and metrics:** paired bootstrap intervals; judge-free retrieval metrics first; per-fact, majority-of-3 judging with its error rate measured; at least 2 runs per arm for keep or drop decisions.
- **Harness:** 70 scripts (about 10,900 lines) in `tests/tools/`.

**The research.** A literature record of 540 sources ([`research/LITERATURE.md`](research/LITERATURE.md) and BibTeX), plus design reviews, adversarial critiques and failure diagnoses in [`research_notes/`](research_notes/).

**The judgement.** What shipped followed the evidence:
- The per-message memory push was switched **off** by default after a replay on 463 real prompts showed it could not tell when history mattered.
- Claims are stated exactly as tested: the win over grep on Claude Code's transcripts with its set and size (development, 81 questions), the match with grep over CORTEX's own archive on held-out questions, and every context saving comes with the conditions under which it was measured.
- Development-set "wins" that did not replicate are published as such.

**The pace.** v5 to v9.2 in ten days (2026-11-01 to 2026-11-10), every step in the commit history.

**Research trail, in reading order:** [FINDINGS](research/FINDINGS.md) (what is confirmed) → [EXPERIMENTS](research/EXPERIMENTS.md) (every pre-registration and result) → [PROTOCOL](research/PROTOCOL.md) and [DATASETS](research/DATASETS.md) (how it is measured) → [LITERATURE](research/LITERATURE.md) → [PAPER outline](research/PAPER.md) → [research_notes/](research_notes/) → [CHANGELOG](CHANGELOG.md) (what each version changed and why).

Claude Code is stateless between chats. CORTEX gives each project folder a memory that every chat in it shares:

- a **curated core** that loads at the start of each chat (status, map, preferences);
- **records**: typed, dated decisions, rejections, facts and relations, each with the chat and transcript line it came from, and old → new chains when something changes;
- the **chat archive**: the redacted text of every recorded chat, line-addressed, so no detail is lost even after Claude Code deletes old transcripts;
- **native memory tools** (`memory_search`, `memory_open`, …) and **hooks** that capture, archive and re-anchor memory without being asked (the per-message memory push is opt-in since v9.0).

It runs locally: Python 3.9+ standard library and SQLite (FTS5), a small local MCP server for the tools, no embeddings by default (optional local ones), no cloud service. Memory is plain files you can read, `grep` and `git diff`.

> 📖 **[Open the user guide](skills/cortex/guide/cortex-user-guide.html)**: an illustrated walkthrough of the layers, the features and every command. Download it and open it in your browser.

---

## 💎 Why CORTEX instead of plain grep, or no memory

**In one line:** grep is only as good as what it searches and only runs when someone asks; CORTEX supplies the archive grep needs, puts back what a compaction dropped without being asked, and keeps decisions with their reasons and dates. Against an agent grepping Claude Code's own transcripts it scored **61% higher (0.815 vs 0.506, +31 points)**. Its search matches a strong grep agent's accuracy even when that agent greps the archive CORTEX built (grep at its best), and in a 35-task coding test it used 35% less context. Every number below was measured (sources in [`research/EXPERIMENTS.md`](research/EXPERIMENTS.md)); a visual version is in [`docs/cortex-selling-points.html`](docs/cortex-selling-points.html).

**What it does, and how, in short:** CORTEX keeps three layers of plain files in `memory/`: notes, typed records (decisions, rejections, facts and more, each with the chat line it came from) and the redacted chat archive. Hooks fill and use them without being asked: archiving and record capture when a chat stops, a catch-up brief when one starts, repair after a compaction, news from your other chats, and the memory push when it is on. Six tools let Claude search them on demand: `memory_search` (a ranked pack of decisions and passages in ~70 ms, no model call), `memory_grep` (exact words: a regex over every chat), `memory_open` (the source lines behind a pointer) and more. Plain `grep` works on the archive too. Details: [How it works](#-how-it-works).

| Selling point | Measured | When it holds |
|---|---|---|
| **Beats grep over Claude Code's transcripts** | **0.815 vs 0.506: +31 points, a 61% higher score** (+0.309 [+0.231, +0.383]); confirmed by a second, stricter judge (+0.315); median answer 29 s vs 166 s | Questions about a project's history, on real Claude Code transcripts (81 questions, 2 runs per arm, pre-registered #69, development set). It also won on a second project whose transcripts were pre-cleaned, which favours grep (+0.08 [+0.01, +0.14]) |
| **Your history survives** | Claude Code deletes transcripts after 30 days by default; the CORTEX archive keeps every recorded chat, **94x smaller** (217 MB of transcripts -> 2.3 MB) | Always (archive is automatic) |
| **Memory vs no memory** | .73-.78 with memory vs **.15 without**, on questions about the history; **+0.31** on tasks where history mattered but nobody asked | Any work that depends on earlier decisions |
| **Recovery after compaction** | Puts back **48 of 90** details a summary dropped, (53%) vs **9 of 90** (10%) for a forced grep: 5.3x, 433% more (dev, retrieval level) | Long chats that get compacted (automatic) |
| **Matches grep at its best** | Statistically equal on 300 held-out questions (-0.005 [-0.043, +0.035]) vs an agent grepping the archive CORTEX built | Questions that ask about history directly |
| **35% less context** | **-35%** input tokens per task (-29k [-43k, -16k]) and -60% tool output vs an agent grepping the CORTEX archive on demand, same accuracy | Coding tasks where an earlier decision mattered but the request did not mention it; push on together with the candidate profile (`/cortex push on`, `CORTEX_PROFILE=candidate`); each task in a fresh session. Test: 35 tasks on two real projects, 12 of them controls where history did not matter (#64) |
| **6% less total context** | **-6%** input tokens per question (-3k [-4.7k, -1.5k]), same accuracy; but each search returned 51-82% more text | Questions that ask about the history directly; candidate profile (`CORTEX_PROFILE=candidate`), push off. Test: 300 held-out LongMemEval questions, each in a fresh session (sealed look 1) |
| **Decisions, not just lines** | Rejected options with reasons, current vs replaced decisions, a subject's timeline, in one call | Any question about what was decided and why |
| **Different wording** | +0.12 and +0.13 over grep with a 3-call budget | Questions worded unlike the history (development sets) |

**Limits, measured and published:** in long sessions CORTEX used about as much context as grep (+17% per question, not significant), because grep agents learn the archive's words as a session goes on; the push adds text to answers that do not need history; development-set accuracy gains over grep did not replicate on held-out questions.

### Why not just grep Claude Code's own transcripts?

They exist in `~/.claude/projects/`, but grep works poorly on them, for four reasons:

- **They disappear.** Claude Code deletes transcripts after `cleanupPeriodDays` (30 by default). The decisions you most need to look up are the old ones, and those are the first to go.
- **Most hits are not the conversation.** We grepped the main transcripts of this repository's own project (3 chats, 27,442 JSON lines, 2026-12-06) for three words the project uses often. Only a small share of the matching lines were something you or Claude said:

  | Word | Matching transcript lines | Of which conversation | Bytes a plain grep prints |
  |---|---:|---:|---:|
  | `sealed` | 585 | 56 (9.6%) | 5.7 MB |
  | `strip` | 1,427 | 35 (2.5%) | 18.0 MB |
  | `compaction` | 1,399 | 144 (10.3%) | 14.6 MB |

  The rest are tool outputs, hook records and prompt or instruction snapshots repeated on every message.
- **Each hit is a whole JSON record.** The median line is 736 bytes, 1 in 10 is over 6 KB, and the largest is 1 MB. 5.7 MB is about 1.4 million tokens, several times a context window, so an agent sees a truncated sample of escaped JSON, mostly noise.
- **There are no stable pointers.** CORTEX tags every archive block with its transcript line, so `memory_open` returns the exact passage. Records cite it, and it is still there after the transcript is deleted.

The table is a descriptive measurement on one project. **Answer accuracy was then tested head to head in a pre-registered experiment (#69):** 81 questions about the history of a real Claude Code project (62 chats, 207 MB of transcripts), the same model in every arm, 2 runs per arm, and a 20-minute limit per answer so that the clock never decided the result.

| Agent | Answer score | Median time per answer |
|---|---:|---:|
| Greps Claude Code's own transcripts (with `grep` and `jq`, plus a written guide to the file format) | 0.506 | 166 s |
| **CORTEX installed** (its memory tools plus grep over its archive) | **0.815** (+0.309 [+0.231, +0.383]) | **29 s** |
| CORTEX's memory tools only | 0.830 (+0.324 [+0.241, +0.407]) | 16 s |

**CORTEX wins by 31 percentage points, a 61% higher score.** A second, stricter judge gives the same result (+0.315). On a second project, whose transcripts had been cleaned to plain conversation (which favours grep), CORTEX also won: +0.078 [+0.014, +0.144].

Why grep loses here: the four reasons above, plus one specific to Claude Code. A search over 207 MB often runs past Claude Code's 120-second command limit and moves to the background, and in about 30% of questions the agent never read that output. The loss is not only that: grep also scored far lower on questions where nothing was moved to the background.

**Where the gain comes from:** the archive CORTEX builds. An agent grepping that archive scored 0.840, level with CORTEX's own tools, which is why CORTEX keeps `memory/chats/` greppable. The experiment checked that the comparison was fair: no grep answer hit the time limit, the only error was one question refused by the model's safety filter in every arm, and blocked commands were as frequent as in the arm grepping the CORTEX archive. Limits: these are development sets (CORTEX was tuned on them, the grep agent was not), one model family both answers and judges, and answer times are indicative (the runs were slowed for the machine's owner partway through, equally for every arm). Full entry: [`research/EXPERIMENTS.md`](research/EXPERIMENTS.md) (#69).

### How the archive is 94x smaller

Claude Code's transcript files record everything that happened, and the conversation itself is under 1% of them (measured on one project, 62 chats, 217 MB):

| In the transcript files | Size | Share | In the CORTEX archive? |
|---|---:|---:|---|
| Hook and system records (every hook's output on every message, prompt and instruction snapshots) | 105.7 MB | 49% | no |
| Bookkeeping on every entry (ids, timestamps, token counts, versions) | 61.2 MB | 28% | no |
| Full tool outputs (file contents, search results, command output) | 41.1 MB | 19% | no (one line per tool call instead) |
| Hidden reasoning | 4.6 MB | 2% | no |
| Tool call inputs | 3.1 MB | 1.4% | one line per call |
| Your messages | 0.8 MB | 0.4% | yes |
| Claude's replies | 0.6 MB | 0.3% | yes |

CORTEX does not compress: it extracts the readable conversation, masks secrets and email addresses, and tags every block with its line in the original transcript, so any passage can be reopened exactly. The trade-off: a detail that appeared only in a tool's output, and was never mentioned in the conversation, is not in the archive.

## 🆕 What's in v9.0, and how to use each feature

v9.0 keeps every v8 feature and switches off by default what the tests could not show to help. What changed and why, with the numbers: [`CHANGELOG.md`](CHANGELOG.md).

| Feature | What it does for you | How to use it |
|---|---|---|
| 🗂️ **Total recall** | Every recorded chat is archived (secrets and emails masked) and searchable down to the transcript line. Details that records and notes left out are still there. | Automatic. Search finds archive passages too; open any with `memory_open "<chat> L<a>-<b>"`. |
| 🎯 **Pinpoint search** | One call returns the current decisions, rejected options, old → new chains and the exact passages, each with a pointer, a snippet and a match strength (strong / partial / weak). | Claude calls `memory_search` itself. You can run `/cortex recall <question>`. For specifics, grep `memory/chats/` too: on our test that answered best (see *Measured*). |
| 🧰 **Native memory tools** | Claude gets real tools (no Bash permission prompts): `memory_search`, `memory_open`, `memory_timeline`, `memory_brief`, `memory_record`, `memory_grep`. | Installed by `./install.sh` (registers the local MCP server). |
| ☕ **Catch-up brief** | A new chat starts knowing what changed since your last session in this project: new decisions, rejections, status changes, open items. | Automatic at session start. On demand: `/cortex brief [since DATE]`. |
| 📡 **Live cross-chat updates** | Running two chats on one project? When one records a decision, the other hears about it with your next message. | Automatic (inject hook). |
| ⚓ **Survives compaction** | After Claude Code compacts a long chat, CORTEX puts back what this chat decided, rejected and left open. | Automatic (SessionStart after compaction). |
| 🕰️ **Timeline** | One subject's whole history, old → new: what was decided, what replaced what and why. | `/cortex timeline <subject>` or `memory_timeline`. |
| 📌 **Open items** | Every unanswered question and pending proposal, oldest first, ready to settle. | `/cortex open-items`. |
| 📜 **Decision log** | `memory/DECISIONS.md`: every decision and rejection with its reason, date and source; replaced ones struck through. Shareable in a pull request. | `/cortex decisions`. |
| 🔍 **Stale check** | Records that name code files which changed or vanished since are flagged in search results and listed on demand. | Automatic flags; `/cortex verify` for the full list. |
| 🚫 **Rejected-option push** | With each message, the most relevant memory (rejections first) arrives before Claude answers; v9.0 never repeats a line within a session. | **Opt-in since v9.0:** `/cortex push on` (this chat, or `--project`); `/cortex all` switches it on for the project; or `CORTEX_PUSH=1`. Off by default because on 463 real prompts it fired on 89% of messages at ~350 tokens and could not tell when history mattered ([CHANGELOG](CHANGELOG.md)). `memory_search` still returns rejections first. |
| 🛡️ **Injection-aware** | Retrieved text is quoted as data; items that contain instruction-like text are flagged and never injected. | Automatic. |
| 🔒 **Privacy follows the ledger** | Excluded chats are never archived (and their archive is deleted); skipped or paused ranges are never copied and are removed if skipped later; nothing is saved while CORTEX is off. The archive is git-ignored by default. | `/cortex exclude`, `/cortex pause`, `/cortex off`, `/cortex forget`. |
| ⬆️ **One-step upgrade** | Moves a v5 or v7 project to the current format (v9.0 keeps v8's): backup, records from past chats (v5), archive, index, rules. | `/cortex upgrade` (shows a dry run first). |

Everything from earlier versions stays: start / pause / resume / off / on, exclude / include, forget, the coverage ledger, `/cortex all` backfill, status, audit, self-test.

---

## 🧬 How it works

**Storage, three layers with one source of truth each.**
1. **Curated core** (`memory/INDEX.md`, topic files, session logs, preferences): written by Claude, read whole, always loaded in part. Small by construction.
2. **Records** (`memory/records.jsonl`): append-only, one typed item per line (`decision`, `rejection`, `fact`, `status`, `open`, `lesson`, `preference`, `relation`) with `valid_from`, `supersedes` and `source {chat, line}`. Written only through `cortex_write` / `memory_record`, which refuses silent duplicates and asks whether a conflicting item replaces or coexists with the old one. A background extractor (Haiku) records each substantive turn, and a backfill builds records from past chats.
3. **Chat archive** (`memory/chats/<chat>.txt`): the readable, redacted text of every recorded chat, each block tagged with its line in the original transcript. Raw text is the stored value; records are pointers into it.

**Retrieval, one deterministic pipeline (about 70 ms, p50, keyword search, internal measurement).** An incremental SQLite FTS5 index covers records, note chunks and archive passages. Each passage is also indexed under the facts drawn from its lines ("facts as keys"). BM25 ranks the question and Claude's alternative wordings, fused by reciprocal rank; records about the subjects the question names are boosted. The answer pack is **coverage-aware**: records first, then passages that add lines the records don't already cover, without near-duplicates, each with a pointer and a query-focused snippet. A subject graph with Personalized PageRank exists as an opt-in re-ranker (`CORTEX_PPR=1`); it did not help on held-out questions, so it is off.

**Hooks.** `SessionStart` (orientation, catch-up brief, archive catch-up, re-anchoring after compaction) · `UserPromptSubmit` (other chats' news when there is some; the relevant-memory pack, ≤ ~400 tokens, only when the push is on: `/cortex push on`, `/cortex all` or `CORTEX_PUSH=1`) · `PreToolUse` / `PostToolUse` (protect script-owned files, add provenance, lint) · `Stop` (archive the chat, capture records in the background, logging nudge). All are silent outside CORTEX projects, and the v8 ones stay silent in projects still on v5.

---

## 📊 Measured, not claimed

Every claim here has a dated entry in [`research/EXPERIMENTS.md`](research/EXPERIMENTS.md) (pre-registered before the run, nulls and corrections included) and a summary in [`research/FINDINGS.md`](research/FINDINGS.md). "Held-out" sets were never used for tuning; the protected ones are run through a sealed evaluator that reports totals only. Raw results stay local because they contain private project text; the tools to reproduce them are in `tests/tools/`.

**The headline: against an agent grepping Claude Code's own transcripts, CORTEX scored 0.815 vs 0.506 (+31 points, 61% higher; pre-registered, #69). The chat archive is what makes memory work, and CORTEX is what creates and maintains it. Even against a strong agent grepping the archive CORTEX built, grep at its best, CORTEX's search matches its accuracy; in a 35-task coding test, it did so with 35% less context.**

| Question | Result | Data |
|---|---|---|
| Does it beat an agent grepping Claude Code's own transcripts? | Yes, by 31 points: 0.815 vs 0.506, +0.309 [+0.231, +0.383] (61% higher), confirmed by a second, stricter judge; +0.078 [+0.014, +0.144] on a project with pre-cleaned transcripts | dev, pre-registered, 2 runs per arm (#69) |
| Does project memory help at all? | Yes, a lot: .73-.78 with any memory vs .15 without, on questions about the history | dev answers (E6) |
| How does it compare with an agent that greps the archive CORTEX built (grep at its best)? | Same accuracy, statistically equal on 300 held-out LongMemEval questions: free -0.005 [-0.043, +0.035], 24,000-character cap -0.015 [-0.052, +0.022], while reading 51-82% more tool output (candidate profile) | held-out, sealed (finding 8) |
| Does it help after a compaction? | Its repair pins restore 48 of 90 lost details vs 9 of 90 for a forced grep on the next prompt | dev, retrieval level (#63) |
| Should memory be pushed into every message? | Not by default: replayed on 463 real prompts it fired on 89% at ~350 tokens, 29% repeated, and nothing in its own scores tells when history matters | real prompts (#65, #67) |
| When history matters but nobody asks, does always-on memory beat on-demand grep? | No clear win: +0.119 [0.000, +0.238] vs on-demand grep (21 tasks x 2 runs; push on with the candidate profile); over all 35 tasks, controls included, 35% fewer input tokens and 60% less tool output; it beats no memory (+0.31) but pads irrelevant tasks more, and the grep agent searched on 73-82% of tasks anyway | dev answers (#64 stage 2) |
| How often did the user restate something memory already held? | 29.4% [25.4%, 33.7%] of 463 typed prompts restated, corrected or enforced something established earlier; how much of it memory already held is not yet measured | real sessions (#66) |
| Do local embeddings help? | Retrieval yes (+52-89% of the needed evidence on low-overlap questions at equal context); answers no | held-out retrieval (E5), dev answers (E6, #37) |

**What didn't work, published on purpose:** the development "beats grep" readings did not replicate held-out; the per-message push (above); the subject graph (no held-out gain); records-first v7 (below curated v5); "facts as separate documents" (hurt retrieval); v8's snippet pack as the only way in (the agent read snippets instead of the archive). Statistical power is stated with every result: 90 questions resolve about 8 points, 22 tasks about 30.

<details>
<summary>v8-era measurements (2026-11-02/04)</summary>


Tested on a real project (7 chats, 6,107 transcript lines) with questions written by separate agents that saw only the transcripts. Gold evidence lines were never shown to the builder. Raw results stay local because they contain private project text; the tools to reproduce them are in `tests/tools/`.

**Retrieval** (share of the lines each answer comes from that appear in the result pack; strict ±3 lines; no LLM judge involved):

| | v7 search | v8 search |
|---|---:|---:|
| 90 held-out questions, all | 0.531 | **0.609** (+7.8 pts) |
| held-out, relational (60) | 0.468 | **0.561** (+9.3 pts) |
| held-out, finds ≥1 source line | 0.789 | **0.856** |
| 64 development questions | 0.627 | **0.746** |

**Answer accuracy on the 90 held-out questions** (Claude Sonnet answering, majority-of-3 per-fact judge, mean of 2 runs per arm):

| | v5 | grep over notes | v7 | v8 | grep over notes + **CORTEX chat archive** |
|---|---:|---:|---:|---:|---:|
| overall | 0.828 | 0.806 | 0.792 | 0.797 | **0.903** |
| relational (60) | 0.800 | 0.787 | 0.771 | 0.787 | **0.892** |
| control (20) | 0.863 | 0.838 | 0.812 | 0.738 | **0.912** |
| "not in memory" (10) | 0.925 | 0.850 | 0.875 | **0.975** | 0.950 |

- **The chat archive is the big, significant win.** Giving the agent the same notes plus the archive raised accuracy from 0.806 to 0.903 (+9.7 points, 95% CI +4.4 to +15.3), and beat v5 by +7.5 (CI +1.7 to +13.3).
- **v8's search tool doesn't turn the archive into better answers yet.** v8 scored 0.797, level with v5, v7 and grep, and 10.6 points behind plain grep over the same CORTEX archive (CI −16.9 to −4.7). The transcripts show why: with v8, Claude read search snippets, opened only about a quarter of the pointers, and grepped the archive itself in 7 of 90 questions. With plain grep it read the raw chat lines about twice per question. The search pack works as another summary, and summaries lose detail.
- **Use the archive directly.** For specific questions (names, numbers, exact wording, how things connect), `grep -rn -i <term> memory/chats/ memory/` and read around the hits. The next version makes this the default path: fuller passages from `memory_search`, and rules that send Claude to the archive for specifics. That change needs a fresh question set before any claim is made about it.

**What didn't work, published on purpose:**
- **v8's search as the only way in:** see above. Retrieval improved (+7.8 points of source lines in the pack), but answers didn't, because the agent read snippets instead of the archive.
- **The graph:** typed relations plus Personalized PageRank never beat plain ranking on held-out questions. It's off by default.
- **Records-first v7:** it scored below curated v5 on unseen questions (0.792 vs 0.828, not significant). That's why v8 makes the raw archive the stored value and records the index.
- **"Facts as separate documents"** hurt retrieval (it matches LongMemEval's finding). Facts work as keys on the raw passage.
- **The first judge was the main error source:** it marked complete answers partial. It was rebuilt as per-fact grading, majority of 3.
- **Statistical power:** 90 questions only resolve differences of about 8 points. Smaller differences above are directional, not proven.

</details>

---

## 🚀 Install

**Requirements:** [Claude Code](https://claude.com/claude-code) and Python 3.9 or newer as `python3` (with SQLite FTS5, which standard builds include).

```bash
git clone https://github.com/arth17singh/cortex.git
cd cortex
./install.sh
```

That copies the skill to `~/.claude/skills/cortex` and offers to register the hooks and the memory tools. Other options:

```bash
./install.sh --hooks            # skill, hooks and memory tools without prompting
./install.sh --no-hooks         # skill only
./install.sh --link             # symlink instead: `git pull` here updates the skill everywhere
./install.sh --project          # install into this project only (./.claude/, project-scoped tools)
./install.sh --uninstall-hooks  # remove the hooks and the memory tools again
```

An existing install is moved to `cortex-backups/cortex.bak-<timestamp>`, never overwritten. `settings.json` is backed up before any change, and other hooks are left alone. By hand: merge [`hooks/settings-snippet.json`](hooks/settings-snippet.json) into `~/.claude/settings.json` and run `claude mcp add --scope user cortex -- python3 ~/.claude/skills/cortex/scripts/cortex_mcp.py`.

### Updating and upgrading projects

```bash
cd cortex && git pull && ./install.sh --hooks
```

Then run `/cortex upgrade` once in each project. It shows a dry run (chats, lines, estimated model calls), backs up `memory/`, and moves the project to the current format. A v7 project takes seconds; a v5 project needs a backfill of records from its past chats, which takes minutes. Projects you don't upgrade keep working as before.

---

## ⚡ Quick start

```text
/cortex start                 # record this chat from now on (builds memory/ on first run)
/cortex all                   # backfill past chats that aren't tracked yet
/cortex recall why did we pick Postgres over DynamoDB?
/cortex brief                 # what changed lately, across every chat
/cortex timeline auth service # one subject's history, old -> new
/cortex open-items            # questions and proposals still waiting for a decision
/cortex decisions             # write memory/DECISIONS.md
/cortex status                # coverage, settings, size, next suggested action
```

---

## 🧰 Commands

| Command | What it does |
|---|---|
| `/cortex help` | Lists the commands, with a short status line |
| `/cortex push on\|off\|status [--project]` | Switches the per-message memory push for this chat (or the project); off by default, switched on for a project by `/cortex all`; `/cortex off` silences it too |
| `/cortex upgrade` | Moves a project to the current format (dry run first, backs up, refuses while another chat is open) |
| `/cortex start [--from-chat-start]` | Records this chat from now on (or from its first line) |
| `/cortex all [options]` | Backfills untracked past chats; safe to re-run. Options: `only <chat>`, `since DATE`, `last N`, `exclude X`, `include-skipped`, `--yes` |
| `/cortex recall <question>` | Answers from memory with exact pointers, quotes and match strength |
| `/cortex brief [since DATE]` | Catch-up: what changed across every chat (default: last 3 days) |
| `/cortex timeline <subject>` | One subject's history, old → new, with reasons and pointers |
| `/cortex open-items` | Unresolved questions and proposals, oldest first |
| `/cortex decisions` | Renders the decision log `memory/DECISIONS.md` |
| `/cortex verify` | Records naming code files that changed or vanished since they were recorded |
| `/cortex status` | Coverage, settings, memory size against budget, warnings |
| `/cortex save [note]` | Full checkpoint, or a note even when paused |
| `/cortex pause` / `resume` | Stops or restarts **saving** (this chat, or `--project`). Memory is still read |
| `/cortex pause --read` / `resume --read` | Stops or restarts **reading** from that point on; the chat is still saved |
| `/cortex off` / `on` | Turns CORTEX off entirely from that point on: no reading, no saving, no archiving |
| `/cortex exclude <chat>` / `include <chat>` | Permanently leaves a chat out of memory (and its archive), or puts it back |
| `/cortex forget <topic>` | Finds every mention (records, notes, archive), shows exact deletions, keeps it from coming back |
| `/cortex audit` | Checks memory is consistent, not duplicated and within its caps |
| `/cortex selftest` | Quizzes memory on recent decisions with a fresh agent, and repairs every miss |
| `/cortex config [key=value]` | `recording`, `commit`, `timezone`, `exclude-default`, `logs`, `rules`, `selftest`, `hooks` |

### Native tools (what Claude calls)

| Tool | Purpose |
|---|---|
| `memory_search(question, alternatives?)` | Records, rejected options, changes and archive passages, with pointers and match strength |
| `memory_open(pointer)` | The exact words behind a pointer (`"<chat8> L<a>-<b>"` or `"<file>:<line>"`) |
| `memory_timeline(subject)` | One subject's history |
| `memory_brief(since?)` | What changed lately across all chats |
| `memory_record(type, subjects, statement, why?, …)` | Record a decision, rejection, fact, … (dedupe and conflict checks included) |
| `memory_grep(pattern)` | Exact search (word, name, number, regex) of every past chat and the memory notes, with surrounding lines |

---

## 📁 What's in this repo

```
cortex/
├── install.sh                       installer (copy / --link / --project, hooks + memory tools)
├── hooks/
│   ├── settings-snippet.json        the hook entries, ready to merge
│   └── install_hooks.py             safe, idempotent merge/remove into settings.json
├── skills/cortex/
│   ├── SKILL.md                     every /cortex subcommand's behaviour
│   ├── guide/cortex-user-guide.html illustrated user guide
│   ├── reference/                   rules.md (v8), rules-v5.md, CLAUDE.md block, hooks-v8.json, mcp.json, templates
│   └── scripts/
│       ├── cortex_search.py         the search: pack, pointers, --open, match strength
│       ├── cortex_index.py          incremental SQLite FTS5 index + subject graph
│       ├── cortex_archive.py        redacted, line-addressed chat archive
│       ├── cortex_mcp.py            the native memory tools (local MCP server, stdio)
│       ├── cortex_tools.py          brief, timeline, open-items, decisions, verify, live updates, re-anchoring
│       ├── cortex_write.py          the only write path for records
│       ├── cortex_capture.py        Stop hook: archive + background record capture
│       ├── cortex_inject.py         UserPromptSubmit hook: other chats' news; relevant memory when the push is on
│       ├── cortex_guard.py          PreToolUse/PostToolUse: ownership, provenance, lint
│       ├── cortex_hook.py           SessionStart/Stop: orientation, catch-up, re-anchor, nudges
│       ├── cortex_backfill.py       records from past chats (Haiku, background), with conflict judging
│       ├── cortex_upgrade.py        v5 / v7 → v8 migration
│       ├── cortex_lib.py, cortex_render.py, ledger_scan.py, extract_transcript.py, cortex_status.py, selftest.py
├── research/                        protocol, experiment ledger, findings, datasets, literature record, paper outline
├── research_notes/                  literature reviews, design critiques, failure diagnoses, benchmarks
└── tests/tools/                     the evaluation harness (runner, per-fact judge, retrieval check, arm builder)
```

---

## 💡 Good to know

- **The archive is local and kept out of git** through the repository's `.git/info/exclude` (never a `.gitignore` inside `memory/chats/`: Claude Code's grep honours `.gitignore` files, and one there hid the whole archive from the agent). `memory/.cache/` carries its own `.gitignore`. Secrets and email addresses are masked when chats are archived.
- **Transcripts expire, the archive doesn't.** Claude Code deletes old transcripts after `cleanupPeriodDays` (30 by default). CORTEX archives each chat as it goes, so set that up early in a project.
- **Background model use is small:** one Haiku call after substantive replies in v8 projects (capture), and a one-time backfill on upgrade from v5. Search itself never calls a model.
- **`/cortex` is user-invoked only.** The skill sets `disable-model-invocation`; Claude uses the memory tools on its own.
- **Uninstall:** `./install.sh --uninstall-hooks`, delete `~/.claude/skills/cortex`, and remove the CORTEX block from your project's `CLAUDE.md` (between `<!-- CORTEX:BEGIN -->` and `<!-- CORTEX:END -->`). Your `memory/` folder is yours to keep or delete.

---

## 👤 Author

Designed, built and evaluated by **Arth Singh** ([github.com/arth17singh](https://github.com/arth17singh)), working with Claude Code and multi-agent research workflows: the setting CORTEX was built for, and the one it was tested in.

## 📄 License

[MIT](LICENSE)
