import sqlite3
from pathlib import Path

from app.models import DecisionLog, RecentDecisionLog


class DecisionLogger:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS decision_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tool_name TEXT NOT NULL,
                    tool_type TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    matched_rule TEXT,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            columns = {
                row[1]
                for row in connection.execute("PRAGMA table_info(decision_logs)")
            }
            if "reason" not in columns:
                connection.execute(
                    "ALTER TABLE decision_logs ADD COLUMN reason TEXT NOT NULL DEFAULT ''"
                )

    def log(self, entry: DecisionLog) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                INSERT INTO decision_logs (
                    tool_name,
                    tool_type,
                    decision,
                    matched_rule,
                    reason,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.tool_name,
                    entry.tool_type,
                    entry.decision,
                    entry.matched_rule,
                    entry.reason,
                    entry.created_at.isoformat(),
                ),
            )

    def fetch_recent(self, limit: int = 20) -> list[RecentDecisionLog]:
        with sqlite3.connect(self.path) as connection:
            rows = connection.execute(
                """
                SELECT created_at, tool_name, tool_type, decision, matched_rule, reason
                FROM decision_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            RecentDecisionLog(
                timestamp=row[0],
                tool_name=row[1],
                tool_type=row[2],
                decision=row[3],
                matched_rule=row[4],
                reason=row[5],
            )
            for row in rows
        ]
