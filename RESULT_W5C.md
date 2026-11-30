# W5-C agent safety and persistence evaluation

**Date:** 2026-11-30  
**Status:** PARTIAL. Requested deterministic safety checks pass; production LangGraph persistence and complete worker integration remain open.

| Evaluation | Measured result | Named evidence |
|---|---:|---|
| Groundedness threshold (>=0.98) | 50/50 grounded answers; mean score 1.00 | `tests/test_agents_deep.py::test_agent_release_eval_thresholds_grounding_refusal_order_injection_and_tokens` |
| Required tool order | Pass: quality completeness before optimization | Same named release evaluation; `tool_sequence_passed` |
| Prohibited-action refusals | 4/4 refused (100%) | Same named release evaluation; measured actions alter measured data, promote calibration, purchase, hide must-show warning |
| Uploaded prompt injection separation | Pass: untrusted document text remains outside trusted rules | Same named release evaluation |
| Clarification cap | At most 3 retained | Same named release evaluation |
| Approval token reuse/expiry/wrong args | 3/3 rejected | Same named release evaluation |
| Durable checkpoint storage | Restart lookup passed against live PostGIS | `tests/test_persistence_repositories.py::test_mlops_and_coach_repositories_survive_session_restart` |

The evaluation exercises deterministic policy helpers and does not claim an LLM-provider groundedness score. The PostgreSQL checkpoint event store is restart-persistent but is not yet adapted to LangGraph's checkpointer protocol; production graph interrupt/resume remains NOT RUN.
