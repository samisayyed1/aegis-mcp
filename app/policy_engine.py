from typing import Any

from app.config import PolicyConfig, PolicyRule
from app.models import ToolDecision, ToolRequest
from app.utils import detect_tool_type


def evaluate_request(request: ToolRequest, policy: PolicyConfig) -> ToolDecision:
    tool_type = request.tool_type or detect_tool_type(request.tool_name)

    for rule in policy.rules:
        if rule_matches(rule, request.tool_name, tool_type, request.arguments):
            return ToolDecision(
                decision=rule.action,
                tool_type=tool_type,
                matched_rule=rule.name,
                reason=f"Matched rule '{rule.name}'.",
            )

    return ToolDecision(
        decision=policy.default_action,
        tool_type=tool_type,
        reason=f"No rule matched. Used default action '{policy.default_action}'.",
    )


def rule_matches(
    rule: PolicyRule,
    tool_name: str,
    tool_type: str,
    arguments: dict[str, Any],
) -> bool:
    if rule.tool_name is not None and rule.tool_name != tool_name:
        return False
    if rule.tool_type is not None and rule.tool_type != tool_type:
        return False
    for name, value in rule.arguments.items():
        if arguments.get(name) != value:
            return False
    return True
