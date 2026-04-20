# Aegis

Aegis is a small local-first policy service for MCP-style tool requests. It helps developers put a clear, inspectable decision layer in front of tool calls: classify the request, evaluate it against simple YAML rules, return `allow` / `deny` / `approve`, and record the result locally in SQLite.

## Why This Exists

Early MCP experiments often jump straight from "tool request received" to "tool executed." Aegis exists to make that decision step visible, testable, and easy to reason about without pulling in cloud infrastructure or a large policy system.

## What V1 Does

This v1 intentionally stays small:

1. Receive a tool request over HTTP.
2. Detect the tool type from the tool name if needed.
3. Evaluate policy rules in order.
4. Return `allow`, `deny`, or `approve`.
5. Log the decision to SQLite.
6. Expose a small read-only recent logs endpoint for local inspection.

## What V1 Does Not Do Yet

- act as a full MCP proxy
- execute tools
- manage users, auth, or sessions
- sync policy or logs anywhere
- provide cloud or enterprise features

## The Problem Aegis Solves

Aegis gives you a minimal answer to one narrow question:

"Before this tool call runs, what should happen to it?"

For local development and demos, that means:

- one HTTP endpoint to evaluate a request
- one simple YAML policy file to control outcomes
- one local SQLite log to show what happened and why

## How First-Match Policy Works

Rules are checked from top to bottom.

- The first rule that matches the request wins.
- A rule can match on `tool_name`, `tool_type`, and `arguments`.
- If no rule matches, Aegis returns the policy file's `default_action`.
- The response includes the matched rule name and a short reason string so the outcome is easy to verify.

Plain English example:

- if the request is `shell.exec` with `command=ls`, the `allow_safe_shell_ls` rule matches first, so the result is `allow`
- if the request is `shell.exec` with `command=rm -rf /tmp/test`, the `deny_destructive_shell_rm_rf` rule matches, so the result is `deny`
- if the request is `db.query` with `query_type=UPDATE`, the `approve_db_update_review` rule matches, so the result is `approve`

## Project Layout

```text
app/
  config.py
  logger.py
  main.py
  models.py
  policy_engine.py
  routes.py
  utils.py
configs/
  policy.example.yaml
requirements.txt
tests/
  test_api.py
```

## Quickstart

```bash
git clone https://github.com/samisayyed1/aegis-mcp.git
cd aegis-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The app listens on `http://127.0.0.1:8000`.

Policies are loaded from `configs/policy.example.yaml`.

## Run Tests

```bash
source .venv/bin/activate
python3 -m pytest
```

## Demo Flow

Recommended 60-90 second demo:

1. Start the app locally.
2. Show an `allow` decision for a safe shell command.
3. Show a `deny` decision for a destructive shell command.
4. Show an `approve` decision for a database write.
5. End by showing the recent local log rows.

Run these in a second terminal while the app is running:

```bash
curl -X POST http://127.0.0.1:8000/policy/evaluate \
  -H "Content-Type: application/json" \
  -d '{"tool_name":"shell.exec","arguments":{"command":"ls"}}'
```

```bash
curl -X POST http://127.0.0.1:8000/policy/evaluate \
  -H "Content-Type: application/json" \
  -d '{"tool_name":"shell.exec","arguments":{"command":"rm -rf /tmp/test"}}'
```

```bash
curl -X POST http://127.0.0.1:8000/policy/evaluate \
  -H "Content-Type: application/json" \
  -d '{"tool_name":"db.query","arguments":{"query_type":"UPDATE"}}'
```

Then inspect the recent local log rows:

```bash
curl http://127.0.0.1:8000/logs/recent
```

The endpoint returns up to 20 recent rows with:

- `timestamp`
- `tool_name`
- `tool_type`
- `decision`
- `matched_rule`
- `reason`

## Example API Responses

Allow example:

```json
{
  "decision": "allow",
  "tool_type": "execution",
  "matched_rule": "allow_safe_shell_ls",
  "reason": "Matched rule 'allow_safe_shell_ls'."
}
```

Deny example:

```json
{
  "decision": "deny",
  "tool_type": "execution",
  "matched_rule": "deny_destructive_shell_rm_rf",
  "reason": "Matched rule 'deny_destructive_shell_rm_rf'."
}
```

Approve example:

```json
{
  "decision": "approve",
  "tool_type": "database",
  "matched_rule": "approve_db_update_review",
  "reason": "Matched rule 'approve_db_update_review'."
}
```

The decision response is intentionally small:

- `decision`: the policy result
- `tool_type`: the detected or provided tool category
- `matched_rule`: the first rule that matched, or `null` if the default action was used
- `reason`: a short explanation of why that result was returned

## Example Recent Logs Response

```json
[
  {
    "timestamp": "2026-04-20T05:01:23.456789+00:00",
    "tool_name": "shell.exec",
    "tool_type": "execution",
    "decision": "allow",
    "matched_rule": "allow_safe_shell_ls",
    "reason": "Matched rule 'allow_safe_shell_ls'."
  }
]
```

## Readable Error Example

If a required field is missing, the API returns a small validation error instead of a large default FastAPI payload:

```json
{
  "error": "Invalid request body",
  "details": [
    {
      "field": "tool_name",
      "message": "Field required"
    }
  ]
}
```
