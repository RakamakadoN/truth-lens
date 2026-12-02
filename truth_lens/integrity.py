"""Content-bound review records. Integrity, not source authenticity."""
import hashlib
import json
from dataclasses import dataclass

@dataclass(frozen=True)
class Evidence:
    id: str
    source: str
    excerpt: str

@dataclass(frozen=True)
class Review:
    digest: str
    objection: str
    response: str
    decision: str
    round: int

def fingerprint(claim: str, evidence: tuple[Evidence, ...]) -> str:
    payload = [claim, sorted((e.id, e.source, e.excerpt) for e in evidence)]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()

def validate(claim: str, evidence: tuple[Evidence, ...], reviews: tuple[Review, ...]) -> list[str]:
    errors = []
    if not claim.strip() or not evidence:
        errors.append("missing claim or evidence")
    if any(not all(x.strip() for x in (e.id, e.source, e.excerpt)) for e in evidence):
        errors.append("incomplete evidence")
    if len({e.id for e in evidence}) != len(evidence):
        errors.append("duplicate evidence ID")
    digest = fingerprint(claim, evidence)
    if not reviews:
        errors.append("missing review")
    for r in reviews:
        if r.digest != digest:
            errors.append("stale review")
        if not 1 <= r.round <= 3 or not r.objection.strip() or not r.response.strip():
            errors.append("invalid review")
        if r.decision != "survived":
            errors.append("unresolved or rejected review")
    return errors
