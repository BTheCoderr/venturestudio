# Autonomous runtime v0.1

Single-worker Python 3.11+ prototype, standard library only. No LLM calls by default, paid infrastructure, production writes, or outbound messaging. The worker automatically schedules hourly read-only GitHub reviews and stores actual API evidence in SQLite. Repository list is fixed in runtime.py. Results are samples, not exhaustive audits.

Run from the repository root with a private database path outside the public checkout:

    python3 autonomous/runtime.py once --db "$HOME/venturestudio-runtime.sqlite3"
    python3 autonomous/runtime.py run --db "$HOME/venturestudio-runtime.sqlite3"
    python3 autonomous/runtime.py status --db "$HOME/venturestudio-runtime.sqlite3"
    python3 autonomous/runtime.py pause --db "$HOME/venturestudio-runtime.sqlite3"

Use resume to resume new task claims. Pause does not cancel an in-flight request. Stop the process to terminate it. Optional GITHUB_READ_TOKEN must be a narrowly scoped read-only token supplied via environment, never committed. Public GitHub rate limits may cause retry failures. Do not run multiple workers against the same database. Keep database and evidence private; private repository metadata may be present.

Next milestones: independent verification, agent role registry, model-backed task planning with schema validation, approval gates, scoped execution adapters, budget enforcement, durable hosted scheduler and operational tests. Do not enable write tools or autonomous agent creation before these controls are implemented and tested.

## Optional local AI planning

Install Ollama separately and run a local model that fits your hardware. Set OLLAMA_MODEL to an already installed model name. The runtime calls only the loopback Ollama API, with at most one planning attempt per six-hour slot and five proposals per attempt. Proposals are stored as pending_review and are never executed. Failed or interrupted plans do not retry within the same slot. No cloud model fallback is configured. Local inference still consumes electricity and memory.

Run regression tests from the repository root:

    python3 -m unittest discover -s autonomous -p 'test_*.py' -v

Management priorities are initial policy choices, not measured business performance. QA validates evidence structure and source references, not independent factual accuracy. Revenue and growth roles are disabled placeholders. The runtime is single-worker only.
