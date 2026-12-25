# Permission-Controlled AI Agent (learning project)

This is a deliberately small, local-first example of how to put safety controls
around an AI agent's **tools**. It uses SQLite so you can run and inspect it
without any extra services.

## What it demonstrates

1. **Tool permissions** — `viewer` can only list tasks; `editor` can use every
   tool. The allowlist is enforced by the agent before a tool runs.
2. **Pydantic validation** — every tool call is parsed and validated before it
   reaches the database. Invalid IDs, unknown fields, and blank task text are
   rejected.
3. **Human approval for database writes** — `add_task`, `complete_task`, and
   `delete_task` pause for an explicit `yes`. Reads do not.
4. **Structured execution logs** — one JSON log object is written for each
   important event. They are easy to search or send to a log system later.
5. **Docker isolation** — the example image runs as a non-root user. The
   compose configuration disables network access and only mounts a small data
   directory for the SQLite database.

> This is an educational pattern, not a complete production authorization
> system. Real systems also need identity/authentication, durable approvals,
> secret management, rate limits, audit-log retention, and a database account
> with least privilege.

## Quick start (local)

Requires Python 3.11+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.main --role editor
```

Paste one JSON tool call per prompt:

```json
{"tool":"add_task","title":"Learn Pydantic","priority":2}
```

Type `yes` when asked to approve it. Try a read:

```json
{"tool":"list_tasks"}
```

Try the limited role:

```powershell
python -m app.main --role viewer
```

`viewer` is denied when it requests a write tool, even if the JSON itself is
valid.

## Run with Docker

```powershell
docker compose run --rm agent --role editor
```

The database persists in `./data/agent.db` on the host. Docker Compose uses
`network_mode: none`; remove that only if your real agent needs a carefully
controlled network connection.

## Run tests

```powershell
pytest
```

## Design flow

```text
JSON request -> Pydantic validation -> role/tool policy -> approval (writes)
             -> SQLite tool -> JSON audit event
```

All authorization and approval decisions happen **before** a write reaches
SQLite. The `ToolResult` returned to the caller contains no raw database error
details, while the structured logs keep enough context to audit what happened.
