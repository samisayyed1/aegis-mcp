import sqlite3

from fastapi.testclient import TestClient

from app.main import create_app


def write_policy(path) -> None:
    path.write_text(
        """default_action: approve

rules:
  - name: allow_safe_shell_ls
    action: allow
    tool_name: shell.exec
    arguments:
      command: ls

  - name: deny_destructive_shell_rm_rf
    action: deny
    tool_name: shell.exec
    arguments:
      command: rm -rf /tmp/test

  - name: approve_db_update_review
    action: approve
    tool_name: db.query
    arguments:
      query_type: UPDATE
""",
        encoding="utf-8",
    )


def fetch_latest_log_row(db_path):
    with sqlite3.connect(db_path) as connection:
        return connection.execute(
            """
            SELECT tool_name, tool_type, decision, matched_rule
            , reason
            FROM decision_logs
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()


def test_allow_case_writes_log(tmp_path) -> None:
    policy_path = tmp_path / "policy.yaml"
    db_path = tmp_path / "aegis.db"
    write_policy(policy_path)
    client = TestClient(create_app(policy_path=policy_path, db_path=db_path))

    response = client.post(
        "/policy/evaluate",
        json={"tool_name": "shell.exec", "arguments": {"command": "ls"}},
    )

    assert response.status_code == 200
    assert response.json() == {
        "decision": "allow",
        "tool_type": "execution",
        "matched_rule": "allow_safe_shell_ls",
        "reason": "Matched rule 'allow_safe_shell_ls'.",
    }
    assert fetch_latest_log_row(db_path) == (
        "shell.exec",
        "execution",
        "allow",
        "allow_safe_shell_ls",
        "Matched rule 'allow_safe_shell_ls'.",
    )


def test_deny_case_writes_log(tmp_path) -> None:
    policy_path = tmp_path / "policy.yaml"
    db_path = tmp_path / "aegis.db"
    write_policy(policy_path)
    client = TestClient(create_app(policy_path=policy_path, db_path=db_path))

    response = client.post(
        "/policy/evaluate",
        json={"tool_name": "shell.exec", "arguments": {"command": "rm -rf /tmp/test"}},
    )

    assert response.status_code == 200
    assert response.json() == {
        "decision": "deny",
        "tool_type": "execution",
        "matched_rule": "deny_destructive_shell_rm_rf",
        "reason": "Matched rule 'deny_destructive_shell_rm_rf'.",
    }
    assert fetch_latest_log_row(db_path) == (
        "shell.exec",
        "execution",
        "deny",
        "deny_destructive_shell_rm_rf",
        "Matched rule 'deny_destructive_shell_rm_rf'.",
    )


def test_approve_case_writes_log(tmp_path) -> None:
    policy_path = tmp_path / "policy.yaml"
    db_path = tmp_path / "aegis.db"
    write_policy(policy_path)
    client = TestClient(create_app(policy_path=policy_path, db_path=db_path))

    response = client.post(
        "/policy/evaluate",
        json={"tool_name": "db.query", "arguments": {"query_type": "UPDATE"}},
    )

    assert response.status_code == 200
    assert response.json() == {
        "decision": "approve",
        "tool_type": "database",
        "matched_rule": "approve_db_update_review",
        "reason": "Matched rule 'approve_db_update_review'.",
    }
    assert fetch_latest_log_row(db_path) == (
        "db.query",
        "database",
        "approve",
        "approve_db_update_review",
        "Matched rule 'approve_db_update_review'.",
    )


def test_validation_error_is_readable(tmp_path) -> None:
    policy_path = tmp_path / "policy.yaml"
    db_path = tmp_path / "aegis.db"
    write_policy(policy_path)
    client = TestClient(create_app(policy_path=policy_path, db_path=db_path))

    response = client.post(
        "/policy/evaluate",
        json={"arguments": {"command": "ls"}},
    )

    assert response.status_code == 422
    assert response.json() == {
        "error": "Invalid request body",
        "details": [
            {
                "field": "tool_name",
                "message": "Field required",
            }
        ],
    }


def test_recent_logs_endpoint_returns_logged_decision(tmp_path) -> None:
    policy_path = tmp_path / "policy.yaml"
    db_path = tmp_path / "aegis.db"
    write_policy(policy_path)
    client = TestClient(create_app(policy_path=policy_path, db_path=db_path))

    client.post(
        "/policy/evaluate",
        json={"tool_name": "shell.exec", "arguments": {"command": "ls"}},
    )

    response = client.get("/logs/recent")

    assert response.status_code == 200
    assert response.json() == [
        {
            "timestamp": response.json()[0]["timestamp"],
            "tool_name": "shell.exec",
            "tool_type": "execution",
            "decision": "allow",
            "matched_rule": "allow_safe_shell_ls",
            "reason": "Matched rule 'allow_safe_shell_ls'.",
        }
    ]
