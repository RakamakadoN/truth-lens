"""Check annotated perspectives. Does not impersonate audiences or predict outcomes."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal

PERSPECTIVES = MappingProxyType({
    26: "policy_practitioner",
    27: "everyday_viewer",
    28: "critical_analyst",
    29: "political_scientist",
    30: "defense_and_civil_protection",
    31: "consequences",
})
Kind = Literal["observation", "open_question", "hypothesis", "scenario"]


@dataclass(frozen=True)
class Perspective:
    agent: int
    kind: Kind
    text: str
    evidence: tuple[str, ...]
    assumptions: tuple[str, ...] = ()
    alternative: str = ""
    verification: str = ""
    affected: str = ""
    horizon: str = ""
    mechanism: str = ""


def perspective_errors(record: Perspective) -> list[str]:
    errors = []
    if record.agent not in PERSPECTIVES:
        errors.append("unknown perspective")
    if not record.text.strip() or not any(s.strip() for s in record.evidence):
        errors.append("finding and source reference are required")
    if record.kind not in {"observation", "open_question", "hypothesis", "scenario"}:
        errors.append("unknown perspective record type")
    if record.kind in {"hypothesis", "scenario"}:
        if not any(s.strip() for s in record.assumptions):
            errors.append("state the assumptions")
        if not record.alternative.strip() or not record.verification.strip():
            errors.append("state the alternative and a way to check it")
    if record.kind == "observation" and record.assumptions:
        errors.append("do not attach assumptions as observed evidence")
    if record.agent == 31 and record.kind in {"hypothesis", "scenario"}:
        if not all(s.strip() for s in (record.affected, record.horizon, record.mechanism)):
            errors.append("name the affected group, timeframe and possible mechanism")
    return errors
