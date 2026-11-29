# Farm Twin agents

Agents orchestrate registered services. They do not implement scientific
calculations. `tools.registry.ToolRegistry` validates strict Pydantic inputs,
checks the agent allow-list, applies scoped approval, executes with a timeout,
records a call row, emits evidence, and places large results behind an artifact
reference.

The package includes HMAC approval tokens, policy prohibitions, a deterministic
`PLAN_LANDUSE`, data-quality and placeholder-parameter gates, evidence-grounded
answer handling with one regeneration, a scripted `FakeLLM`, and a Python graph
fallback. LangGraph is optional.

## Current limits

- Approval state and audit entries are process-local; database-backed persistence
  and a PostgreSQL graph checkpointer remain unfinished.
- The catalog lists service tool names, but most handlers must be injected from
  the API/service layer. Unconfigured calls return a structured missing-service
  error.
- The current graph is an orchestration MVP; parallel fan-out, durable resume,
  tracing/cost budgets, and full worker prompts remain incomplete.

## Run checks

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_agents.py tests/test_agents_deep.py tests/test_dummy_agents.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/agents/ tests/test_agents.py tests/test_agents_deep.py tests/test_dummy_agents.py
```
