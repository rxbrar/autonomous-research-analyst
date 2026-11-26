# Design Decisions, Limitations & Future Work

## Goal
I selected an autonomous research analyst: it turns a broad natural-language research goal into a short plan, gathers current public evidence, and produces a structured report with source URLs.

## Design decisions
- **LLM-driven planning and orchestration:** the model chooses next actions and tools based on the goal and results; the application does not use a fixed task-specific response.
- **Three complementary tools:** web search discovers sources, webpage extraction inspects evidence, and a restricted calculator handles arithmetic.
- **Controlled execution:** only registered tools are executable. The calculator uses a restricted AST and does not evaluate arbitrary Python. URL fetching accepts only HTTP(S).
- **Bounded recovery:** tool errors are logged and retried a limited number of times; a tool-call budget prevents unbounded loops. A synthetic transient failure can be injected to demonstrate recovery.
- **Observability:** timestamps, tool inputs/outputs, errors, recovery events, source counts, and duration are saved in JSONL and summarized in a monitoring report.

## Test approach
Unit tests validate arithmetic, code rejection, tool registration, and URL policy. Synthetic trace cases cover normal research, numerical work, injected transient failure, empty goal, and tool-budget exhaustion. Synthetic transcripts are labeled separately. Live runs demonstrate research, injected failure recovery, and successful execution of two distinct tools in 6.67 seconds. All eight unit tests passed.

## Limitations
Search HTML can change, extracted text may be incomplete, and the LLM can make incorrect claims. Sources are collected and attached, but full claim-level fact-checking is not guaranteed. Prompt-injection defense is instructional rather than a formal sandbox. Live operation requires network access and an API key.

## What I would improve with more time
Use a stable search API, add source credibility scoring and claim-to-evidence verification, implement exponential backoff/rate limiting, run a labeled evaluation set measuring source coverage and task completion, and add persistent memory plus a richer dashboard.

