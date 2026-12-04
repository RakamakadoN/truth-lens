"""Deterministic structural gate; does not establish factual truth."""
from dataclasses import dataclass
from typing import Literal

from .answer_proof import AnswerProof, PUBLISHABLE_MISMATCHES, evaluate_answer_proof
from .argument_review import ARGUMENT_AGENTS, ArgumentReview, argument_review_errors
from .cross_border import CROSS_BORDER_AGENTS, CrossBorderReview, cross_border_errors
from .sampling import SamplingAudit
from .visual import VisualObservation, visual_errors

@dataclass(frozen=True)
class Finding:
    id: str
    agent: int
    evidence: tuple[str, ...]
    scope: Literal["segment", "sample", "interview"] = "segment"
    source_id: str = ""
    kind: Literal["general", "answer_mismatch", "visual_observation", "cross_border", "argument_review"] = "general"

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
    answer_proof: AnswerProof | None = None, visual: VisualObservation | None = None,
    cross_border: CrossBorderReview | None = None, argument_review: ArgumentReview | None = None,
) -> list[str]:
    errors = []
    if not finding.id.strip() or finding.agent not in (*range(1, 21), *range(22, 49)):
        errors.append("invalid finding identity")
    if finding.scope not in {"segment", "sample", "interview"}:
        errors.append("invalid finding scope")
    if finding.scope == "interview" and (
        sampling is None or finding.source_id != sampling.source_id
        or not finding.source_id.strip() or sampling.permitted_scope != "interview"
    ):
        errors.append("whole-interview scope requires a matching complete sampling audit")
    if finding.kind not in {"general", "answer_mismatch", "visual_observation", "cross_border", "argument_review"}:
        errors.append("invalid finding kind")
    if finding.kind == "answer_mismatch":
        if finding.scope != "segment" or answer_proof is None:
            errors.append("answer mismatch requires a segment-level evidence card")
        else:
            try:
                verdict = evaluate_answer_proof(answer_proof)
            except ValueError as exc:
                errors.append("invalid answer evidence: " + str(exc))
            else:
                if answer_proof.question.source_id is not None and answer_proof.question.source_id != finding.source_id:
                    errors.append("answer card transcript edition must match the finding")
                if verdict not in PUBLISHABLE_MISMATCHES:
                    errors.append("answer mismatch is not established in this window")
                if not set(answer_proof.evidence_refs).issubset(finding.evidence):
                    errors.append("finding must cite the evidence card's question and replies")
    if finding.agent == 41 and finding.kind != "visual_observation":
        errors.append("Agent 41 findings must use the visual observation record")
    if finding.kind == "visual_observation":
        if finding.scope != "segment" or visual is None:
            errors.append("visual finding requires a timecoded segment record")
        else:
            errors.extend(visual_errors(visual))
            if visual.feature == "unknown":
                errors.append("unobserved video feature is a limitation, not a finding")
            if visual.source_id != finding.source_id or visual.evidence_ref not in finding.evidence:
                errors.append("visual source and clip must match the finding")
    if finding.agent in CROSS_BORDER_AGENTS and finding.kind != "cross_border":
        errors.append("country-perspective findings must use the cross-border record")
    if finding.kind == "cross_border":
        if cross_border is None or cross_border.agent != finding.agent:
            errors.append("cross-border finding needs the originating role's record")
        else:
            errors.extend(cross_border_errors(cross_border))
            if not cross_border.evidence_refs or not cross_border.evidence_refs.issubset(finding.evidence):
                errors.append("cite the sources for the cross-border record")
    if finding.agent in ARGUMENT_AGENTS and finding.kind != "argument_review":
        errors.append("argument-role findings require the argument review record")
    if finding.kind == "argument_review":
        if argument_review is None or argument_review.agent != finding.agent:
            errors.append("argument finding requires the originating role's card")
        else:
            errors.extend(argument_review_errors(argument_review))
            if not argument_review.evidence_refs or not argument_review.evidence_refs.issubset(finding.evidence):
                errors.append("cite all sources used in the argument review")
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
