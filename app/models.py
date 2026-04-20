from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


Decision = Literal["allow", "deny", "approve"]


class ToolRequest(BaseModel):
    tool_name: str
    tool_type: str | None = None
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolDecision(BaseModel):
    decision: Decision
    tool_type: str
    matched_rule: str | None = None
    reason: str


class DecisionLog(BaseModel):
    tool_name: str
    tool_type: str
    decision: Decision
    matched_rule: str | None = None
    reason: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class RecentDecisionLog(BaseModel):
    timestamp: str
    tool_name: str
    tool_type: str
    decision: Decision
    matched_rule: str | None = None
    reason: str
