# CCA-F Exam Simulator — Claude Code Configuration

## Project Overview

This is a multi-agent exam simulator for the Claude Certified Architect Foundations (CCA-F)
certification. It is itself an exercise in agentic architecture — the system you are helping
build IS a live demonstration of the Domain 1 concepts being tested.

## Architecture: Multi-Agent System

This project uses a hub-and-spoke orchestration topology:

```
Orchestrator (orchestrator.py)
├── QuestionGenAgent      — generates scenario-based questions per domain/topic
├── GraderAgent           — scores user answers, explains correct reasoning
├── DistractorAnalyzer    — explains why each wrong answer is wrong (runs parallel with Grader)
└── AdaptiveEngine        — reads session history, decides next question domain/topic
```

Each agent is a **bounded Claude API call** with a tightly scoped system prompt.
Agents do NOT share internal reasoning — only structured outputs pass between them.

## Key Architectural Decisions

- `GraderAgent` and `DistractorAnalyzer` run in **parallel** via `asyncio.gather()`
- The orchestrator enforces **human-in-the-loop** — it genuinely awaits user input before routing
- Failed subagents trigger **graceful degradation**, not crashes (session continues with partial output)
- Session state persists to **SQLite** — every question attempt is logged for the adaptive engine
- The orchestrator never escalates permissions autonomously — minimal-footprint principle

## File Structure

```
.claude/
  settings.json         # Project-level tool permissions (committed)
  settings.local.json   # Local API key overrides (gitignored)
agents/
  orchestrator.py       # Hub — sequences all subagents, manages session state
  question_gen.py       # Subagent — generates questions from domain/topic input
  grader.py             # Subagent — grades answers, explains correct reasoning
  distractor_analyzer.py # Subagent — explains why each wrong answer fails
  adaptive_engine.py    # Subagent — recommends next domain/topic from history
data/
  database.py           # SQLite connection, query helpers
  models.py             # Dataclass definitions: Question, Attempt, Session, Performance
  schema.sql            # DB schema (source of truth)
  seed_questions.py     # Hand-written reference questions (few-shot examples)
scripts/
  init_db.py            # One-time DB initialization script
main.py                 # CLI entrypoint
```

## CCA-F Domain Reference

| Domain | Topic | Exam Weight |
|--------|-------|-------------|
| 1 | Agentic Architecture & Orchestration | 27% |
| 2 | Claude Code Configuration & Workflows | 20% |
| 3 | Prompt Engineering | 20% |
| 4 | Tool Design & MCP Integration | 18% |
| 5 | Context Management | 15% |

## Dev Guidelines for Claude Code

- Always run `python scripts/init_db.py` before first use to initialize the DB
- Never modify `data/schema.sql` without migrating the existing DB
- Agent system prompts live inside their respective agent files — keep them co-located
- When adding a new agent, register it in `agents/__init__.py` and document it here
- All Claude API calls use `claude-sonnet-4-20250514` — do not change the model
- Session state is the single source of truth — never infer performance from in-memory state

## Running the Project

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python scripts/init_db.py

# Start a session
python main.py

# Run tests
python -m pytest tests/
```
