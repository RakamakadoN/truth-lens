"""Deterministic structural gate; does not establish factual truth."""
from dataclasses import dataclass
from typing import Literal

from .sampling import SamplingAudit

@dataclass(frozen=True)
class Finding:
    id: str
    agent: int
    evidence: tuple[str, ...]
    scope: Literal["segment", "sample", "interview"] = "segment"
    source_id: str = ""

@dataclass(frozen=True)
class Challenge:
    finding_id: str
    objection: str
    response: str
    status: Literal["survived", "revised", "withdrawn", "unresolved"]
    round: int
    critic: int = 21
    arbiter: int = 15

def publication_errors(
    finding: Finding, reviews: tuple[Challenge, ...], *, sampling: SamplingAudit | None = None,
) -> list[str]:
    errors = []
    if not finding.id.strip() or finding.agent not in (*range(1, 21), *range(22, 34)):
        errors.append("invalid finding identity")
    if finding.scope not in {"segment", "sample", "interview"}:
        errors.append("invalid finding scope")
    if finding.scope == "interview" and (
        sampling is None or finding.source_id != sampling.source_id
        or not finding.source_id.strip() or sampling.permitted_scope != "interview"
    ):
        errors.append("whole-interview scope requires a matching complete sampling audit")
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
