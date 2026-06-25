from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol


class EnterpriseRouteMode(str, Enum):
    CLASSIC = "classic"
    AGENTIC = "agentic"
    WORKFLOW = "workflow"
    KNOWLEDGE = "knowledge"


@dataclass(frozen=True)
class EnterpriseRouteDecision:
    mode: EnterpriseRouteMode
    reason: str
    confidence: float
    signals: list[str] = field(default_factory=list)


class EnterpriseRunner(Protocol):
    def run(self, text: str) -> Any:
        ...


@dataclass
class EnterpriseAgentRouter:
    """Choose the safest execution lane for an enterprise request.

    The router is intentionally conservative: standard read-only business tasks
    stay on the deterministic classic lane, while ambiguous multi-step goals,
    knowledge-heavy questions, and approval-like requests are separated early.
    """

    classic_runner: EnterpriseRunner | None = None
    agentic_runner: EnterpriseRunner | None = None
    workflow_runner: EnterpriseRunner | None = None
    knowledge_runner: EnterpriseRunner | None = None

    def decide(self, text: str, metadata: dict[str, Any] | None = None) -> EnterpriseRouteDecision:
        metadata = metadata or {}
        normalized = text.lower()
        signals: list[str] = []

        if bool(metadata.get("requires_approval")) or _contains_any(
            normalized,
            ("approve", "approval", "confirm", "write back", "release", "delete", "下单", "审批", "确认", "写回", "删除"),
        ):
            signals.append("approval_or_write_intent")
            return EnterpriseRouteDecision(
                mode=EnterpriseRouteMode.WORKFLOW,
                reason="Request may require human approval, write-back, or workflow tracking.",
                confidence=0.86,
                signals=signals,
            )

        if bool(metadata.get("knowledge_only")) or _contains_any(
            normalized,
            ("sop", "policy", "rule", "field", "definition", "知识", "规则", "字段", "口径", "制度", "流程"),
        ):
            signals.append("knowledge_or_policy_query")
            return EnterpriseRouteDecision(
                mode=EnterpriseRouteMode.KNOWLEDGE,
                reason="Request is primarily about rules, SOPs, fields, or business definitions.",
                confidence=0.78,
                signals=signals,
            )

        if bool(metadata.get("complex_goal")) or _contains_any(
            normalized,
            ("why", "root cause", "diagnose", "compare", "multi-step", "investigate", "为什么", "原因", "诊断", "分析一下", "对比", "全链路"),
        ):
            signals.append("complex_or_exploratory_goal")
            return EnterpriseRouteDecision(
                mode=EnterpriseRouteMode.AGENTIC,
                reason="Request is exploratory or multi-step, so the model should observe results before choosing the next action.",
                confidence=0.74,
                signals=signals,
            )

        signals.append("standard_read_only_business_task")
        return EnterpriseRouteDecision(
            mode=EnterpriseRouteMode.CLASSIC,
            reason="Request appears to be a standard read-only task suitable for the deterministic classic lane.",
            confidence=0.7,
            signals=signals,
        )

    def run(self, text: str, metadata: dict[str, Any] | None = None) -> Any:
        decision = self.decide(text, metadata=metadata)
        runner = self._runner_for(decision.mode)
        if runner is None:
            return {"route": decision, "result": None}
        return {"route": decision, "result": runner.run(text)}

    def _runner_for(self, mode: EnterpriseRouteMode) -> EnterpriseRunner | None:
        return {
            EnterpriseRouteMode.CLASSIC: self.classic_runner,
            EnterpriseRouteMode.AGENTIC: self.agentic_runner,
            EnterpriseRouteMode.WORKFLOW: self.workflow_runner,
            EnterpriseRouteMode.KNOWLEDGE: self.knowledge_runner,
        }[mode]


def _contains_any(text: str, needles: tuple[str, ...]) -> bool:
    return any(needle in text for needle in needles)
