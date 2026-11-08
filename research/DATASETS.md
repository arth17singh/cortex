# Datasets

## Corpora used so far
| Id | Source | Size | Code | Use |
|---|---|---|---|---|
| D-shop | public repo `dstengle/D-shop-product` (MIT), Claude Code sessions exported with SpecStory | 20 chats | yes (code at the last chat's commit) | held-out test → development set after the 2026-11-07 failure analysis |
| D-hack | private hackathon project (author's own) | 62 chats | no | held-out test → development set after the 2026-11-07 failure analysis |
| D-bb | private hackathon project (author's own) | 7 chats + curated v5 notes | no | development / tuning |
| D-compact | 29 real Claude Code compactions from 9 of the author's private projects (incl. one 86k-line chat with 32 compactions) | 29 events; summaries 12–38k chars replacing 25–400k chars; pre-compaction context 163k–998k tokens (median 560k) | no | fresh test set (compaction survival, deep loss) |

Question sets: dev 64 (literal) + 90 held-out (literal, D-bb); semantic D-shop 90, D-hack 81, D-bb 19; compaction 199
(lost 129, deep-loss 12, control 29, abstention 29); proactive 27 (D-shop 14, D-hack 13).

Rejected corpora: non-English, or no license.

## Public benchmarks to adopt (for comparable, publishable numbers)
| Benchmark | Why | Notes |
|---|---|---|
| LongMemEval (S and M) | standard long-term chat memory; knowledge update, temporal reasoning, abstention; M tests scale | exact-match-friendly; adapt sessions to the chat-archive format |
| LoCoMo | widely reported; multi-session dialogue | community audit found answer-key and judge problems: report with our judge checks |
| MemoryAgentBench | accurate retrieval, test-time learning, long-range understanding, conflict resolution | MIT; FactConsolidation is exact-match |
| BEAM (100K / 500K tiers) | scale to 10M tokens, 10 abilities | synthetic conversations |
| Agent Memory Bench (AMB) | coding-agent tasks graded by execution, naive vs informed solutions, placebo arm | Apache-2.0; design to copy for coding tasks |
| "Is Grep All You Need?" setup | grep vs vector through Claude Code on LongMemEval-S | closest prior comparison to ours |

Planned: a public release of a coding-agent memory benchmark built only from public, licensed transcripts (SpecStory
exports of MIT/Apache repos), with the compaction-survival and proactive-constraint tasks introduced here.
