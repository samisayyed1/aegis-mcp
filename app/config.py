from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


Decision = Literal["allow", "deny", "approve"]


class PolicyRule(BaseModel):
    name: str
    action: Decision
    tool_type: str | None = None
    tool_name: str | None = None
    arguments: dict[str, Any] = Field(default_factory=dict)


class PolicyConfig(BaseModel):
    default_action: Decision = "approve"
    rules: list[PolicyRule] = Field(default_factory=list)


def load_policy(path: str | Path) -> PolicyConfig:
    with Path(path).open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}
    return PolicyConfig.model_validate(data)
