"""Deterministic structural gate; does not establish factual truth."""
from dataclasses import dataclass
from typing import Literal

@dataclass(frozen=True)
class Finding:
    id: str
    agent: int
    evidence: tuple[str, ...]

@dataclass(frozen=True)
class Challenge:
    finding_id: str
    objection: str
    response: str
    status: Literal["survived", "revised", "withdrawn", "unresolved"]
    round: int
    critic: int = 21
    arbiter: int = 15

def publication_errors(finding: Finding, reviews: tuple[Challenge, ...]) -> list[str]:
    errors = []
    if not finding.id.strip() or finding.agent not in (*range(1, 21), *range(22, 32)):
        errors.append("invalid finding identity")
    if not any(e.strip() for e in finding.evidence):
        errors.append("missing evidence")
    relevant = [r for r in reviews if r.finding_id == finding.id]
    if not relevant:
        errors.append("missing critical review")
    for r in relevant:
        if r.critic != 21 or r.arbiter != 15 or not 1 <= r.round <= 3:
            errors.append("invalid review metadata")
        if not r.objection.strip() or not r.response.strip():
            errors.append("incomplete challenge record")
        if r.status != "survived":
            errors.append("finding requires revision, withdrawal or resolution")
    return errors
