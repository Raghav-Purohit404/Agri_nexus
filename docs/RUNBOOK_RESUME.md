# Runbook: Resuming After an Interruption

1. Read `docs/UPDATE_LOG.md` `# RESUME_HERE` block first to identify `last_completed_task` and `in_progress_task`.
2. Inspect `docs/PENDING.md` to see all remaining tasks grouped by wave and exact next steps.
3. Check `tasks.yaml` for machine-readable task states (`status: DONE | IN_PROGRESS | BLOCKED | TODO`).
4. Review `docs/DEVELOPER_TODO.md` for any external blockers (PostGIS daemon, credentials, field data).
5. If unblocking PostGIS: execute `docker compose up -d postgis` and verify with `pytest tests/test_migrations.py`.
6. Verify your local virtual environment: run `.\.venv311\Scripts\python.exe -m pytest` to confirm baseline is green.
7. Run `.\tasks.ps1 lint` (or `make lint`) to check ruff and mypy compliance across touched files.
8. Pick the `in_progress_task` or the first TODO task in `tasks.yaml`.
9. When completing a task: update `tasks.yaml`, `status.yaml`, `docs/UPDATE_LOG.md`, run `tools/gen_status.py`, commit `[<task-id>] <summary>`.
10. Check `git status` and `git log -1` to confirm clean working tree before stopping.
