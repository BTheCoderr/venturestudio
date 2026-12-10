# Autonomous runtime v0.1

Single-worker Python 3.11+ prototype, standard library only. No LLM calls, paid infrastructure, production writes, or outbound messaging. The worker automatically schedules hourly read-only GitHub reviews and stores actual API evidence in SQLite. Repository list is fixed in runtime.py. Results are samples, not exhaustive audits.

Run from the repository root with a private database path outside the public checkout:

    python3 autonomous/runtime.py once --db "$HOME/venturestudio-runtime.sqlite3"
    python3 autonomous/runtime.py run --db "$HOME/venturestudio-runtime.sqlite3"
    python3 autonomous/runtime.py status --db "$HOME/venturestudio-runtime.sqlite3"
    python3 autonomous/runtime.py pause --db "$HOME/venturestudio-runtime.sqlite3"

Use resume to resume new task claims. Pause does not cancel an in-flight request. Stop the process to terminate it. Optional GITHUB_READ_TOKEN must be a narrowly scoped read-only token supplied via environment, never committed. Public GitHub rate limits may cause retry failures. Do not run multiple workers against the same database. Keep database and evidence private; private repository metadata may be present.

Next milestones: independent verification, agent role registry, model-backed task planning with schema validation, approval gates, scoped execution adapters, budget enforcement, durable hosted scheduler and operational tests. Do not enable write tools or autonomous agent creation before these controls are implemented and tested.
