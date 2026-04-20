from fastapi import APIRouter

from app.config import PolicyConfig
from app.logger import DecisionLogger
from app.models import DecisionLog, RecentDecisionLog, ToolDecision, ToolRequest
from app.policy_engine import evaluate_request


def build_router(policy: PolicyConfig, logger: DecisionLogger) -> APIRouter:
    router = APIRouter()

    @router.post("/evaluate", response_model=ToolDecision)
    def evaluate(request: ToolRequest) -> ToolDecision:
        decision = evaluate_request(request, policy)
        logger.log(
            DecisionLog(
                tool_name=request.tool_name,
                tool_type=decision.tool_type,
                decision=decision.decision,
                matched_rule=decision.matched_rule,
                reason=decision.reason,
            ),
        )
        return decision

    return router


def build_logs_router(logger: DecisionLogger) -> APIRouter:
    router = APIRouter()

    @router.get("/logs/recent", response_model=list[RecentDecisionLog])
    def recent_logs() -> list[RecentDecisionLog]:
        return logger.fetch_recent()

    return router
