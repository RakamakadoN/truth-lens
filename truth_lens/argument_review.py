"""Check sourced argument cards; they are not legal judgments."""

from dataclasses import dataclass
from typing import Literal

ARGUMENT_AGENTS = frozenset({45, 46, 47, 48})
Side = Literal["for", "against"]
Conclusion = Literal["leans_for", "leans_against", "unresolved"]


@dataclass(frozen=True)
class Argument:
    side: Side
    claim: str
    evidence: tuple[str, ...]
    limitation: str


@dataclass(frozen=True)
class Impact:
    direction: Literal["benefit", "harm"]
    status: Literal["observed", "claimed", "conditional"]
    affected: str
    description: str
    evidence: tuple[str, ...]
    condition: str = ""


@dataclass(frozen=True)
class ArgumentReview:
    agent: int
    proposition: str
    arguments: tuple[Argument, ...]
    impacts: tuple[Impact, ...] = ()
    conclusion: Conclusion | None = None
    rationale: str = ""

    @property
    def evidence_refs(self) -> frozenset[str]:
        return frozenset(ref for row in (*self.arguments, *self.impacts) for ref in row.evidence if ref.strip())


def argument_review_errors(record: ArgumentReview) -> list[str]:
    errors = []
    if record.agent not in ARGUMENT_AGENTS or not record.proposition.strip():
        errors.append("identify the role and the exact proposition under review")
    if not record.arguments:
        errors.append("at least one evidenced argument required")
    sides = set()
    for row in record.arguments:
        if row.side not in {"for", "against"}:
            errors.append("unknown side")
        sides.add(row.side)
        if not row.claim.strip() or not any(s.strip() for s in row.evidence) or not row.limitation.strip():
            errors.append("argument needs claim, evidence and limitation")
    assigned = {45: "against", 46: "for", 47: "against"}
    if record.agent in assigned and assigned[record.agent] not in sides:
        errors.append("include the role's assigned side of the exact proposition")
    if record.agent == 48:
        if record.conclusion not in {"leans_for", "leans_against", "unresolved"} or not record.rationale.strip():
            errors.append("comparison needs a bounded conclusion or abstention with reasons")
        if record.conclusion in {"leans_for", "leans_against"} and not {"for", "against"} <= sides:
            errors.append("do not prefer a side without comparing both evidenced arguments")
    elif record.conclusion is not None:
        errors.append("advocacy roles may not issue a comparative conclusion")
    for row in record.impacts:
        if row.direction not in {"benefit", "harm"} or row.status not in {"observed", "claimed", "conditional"}:
            errors.append("unknown impact type")
        if not all(s.strip() for s in (row.affected, row.description)) or not any(s.strip() for s in row.evidence):
            errors.append("impact requires affected people, description and sources")
        if row.status == "conditional" and not row.condition.strip():
            errors.append("state what the conditional impact depends on")
    return errors
