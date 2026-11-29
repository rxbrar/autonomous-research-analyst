# Autonomous Research Analyst
### Agentic AI Engineer Intern — Take-Home Project

A small but functional LLM-driven agent that accepts a high-level research goal, creates a visible plan, selects and executes tools, handles failures, and produces a structured report with traces and run-monitoring output.

## Why this project
It demonstrates the assignment's core criteria: planning, tool orchestration, robustness, modular code, documentation, and evaluation/observability.

## Capabilities
- LLM-generated plan and tool decisions (not hard-coded task-specific responses)
- Three distinct tools: live web search, webpage text extraction, and restricted arithmetic
- Tool allowlist and input checks
- Error logging, bounded retry, and synthetic one-time failure injection
- Source registry, JSON/Markdown report, JSONL trace
- Monitoring JSON and HTML summary
- Unit tests for calculator safety, tool registry, and URL policy

## Architecture
See `submission/architecture.png` and `submission/architecture.mmd`.

## Requirements
Python 3.10+; internet access; an OpenAI API key or compatible chat-completions endpoint.

## Setup
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```
Set your key (never commit it):
```powershell
# Windows PowerShell
$env:OPENAI_API_KEY="your-key"
```
```bash
# macOS/Linux
export OPENAI_API_KEY="your-key"
```
Optional environment variables: `OPENAI_MODEL` (default `gpt-4o-mini`) and `OPENAI_BASE_URL` for a compatible provider.

## Groq setup (PowerShell)
```powershell
$env:OPENAI_BASE_URL="https://api.groq.com/openai/v1"
$env:OPENAI_MODEL="openai/gpt-oss-120b"
```
Use a valid key and a model available to your account.

## Run
```bash
python -m agent.cli --goal "Research three recent developments in AI agent evaluation and write a sourced brief"
```
Demonstrate a synthetic transient tool failure:
```bash
python -m agent.cli --goal "Compare current approaches to evaluating LLM agents" --inject-failure
```
The failure is clearly marked `SYNTHETIC_TEST_FAILURE` in the trace and should be used only for the robustness demonstration.

## Output
The output directory (default `artifacts/`) receives:
- `report.json` — structured report and run metadata
- `report.md` — human-readable report
- `trace.jsonl` — event-by-event run trace
- `monitoring.json` — run metrics
- `monitoring.html` — lightweight monitoring dashboard

## Tests
```bash
python -m unittest discover -s tests -v
```
Tests run without an API key and without live network calls.

The agent flow test uses scripted model responses and a sample search result. It runs the real calculator, checks recovery after an injected error, and verifies that reports and monitoring files are written. Use a configured provider to test live research.

## Interview walkthrough

- Trace a tool call from model response to tool validation and back into the model's conversation.
- Explain how the tool-call budget and retry limit bound a run.
- Show how a finding's citations are checked against the source registry and how the trace records an injected failure.

## Synthetic tests
See `submission/synthetic_test_traces.json`. Included sample transcript is explicitly synthetic; run the CLI to generate a real transcript from your own live execution.

## Assumptions and limitations
- Search uses DDGS with a Wikipedia API fallback. Provider access and relevance vary; Wikipedia fallback is not general web search.
- Page extraction is best-effort; JavaScript-heavy sites may not expose readable text.
- LLM tool selection and report quality depend on the selected model.
- The agent is bounded by a tool-call budget and retry limit.
- Web content is untrusted; the system prompt instructs the model to ignore page instructions, but stronger production prompt-injection isolation is future work.
- This is a prototype, not production software. Add rate limits, robust source verification, secret management, persistent state, and evaluation benchmarks before production use.

## Design decisions and future work
See `submission/design_writeup.md` (one-page summary).
