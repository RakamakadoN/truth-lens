"""Check an explicit interpretation record; do not infer meaning or motives."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

Status = Literal["supported", "qualified", "not_supported", "unresolved"]
SpanUse = Literal["own_statement", "reported", "explicit_adoption", "unclear"]
ClaimScope = Literal["own_position", "reported_statement"]
_FLAGS = frozenset({
    "dropped_qualification", "question_as_position", "scope_expansion",
    "certainty_inflation", "unsupported_intent",
})


@dataclass(frozen=True)
class Interpretation:
    proposer: str
    attributed_to: str
    proposed_spans: tuple[str, ...]
    respondent_spans: tuple[str, ...]
    status: Status
    flags: tuple[str, ...] = ()
    alternative: str = ""
    claim_scope: ClaimScope = "own_position"


def interpretation_errors(
    record: Interpretation, *, speaker_by_span: Mapping[str, str] | None = None,
    use_by_span: Mapping[str, SpanUse] | None = None,
    adoption_by_span: Mapping[str, str] | None = None,
) -> list[str]:
    errors = []
    if not record.proposer.strip() or not record.attributed_to.strip():
        errors.append("proposer and attributed speaker are required")
    if not any(s.strip() for s in record.proposed_spans):
        errors.append("missing source for proposed reading")
    if record.status not in {"supported", "qualified", "not_supported", "unresolved"}:
        errors.append("unknown interpretation status")
    if record.status != "unresolved" and not any(s.strip() for s in record.respondent_spans):
        errors.append("observed reading requires respondent evidence")
    if speaker_by_span is not None and record.status != "unresolved":
        for span in record.respondent_spans:
            owner = speaker_by_span.get(span)
            if not owner:
                errors.append(f"unverified speaker for respondent span: {span}")
            elif owner != record.attributed_to:
                errors.append(f"respondent span belongs to a different speaker: {span}")
    if record.claim_scope not in ("own_position", "reported_statement"):
        errors.append("unknown claim scope")
    if record.status != "unresolved" and (
        use_by_span is not None or adoption_by_span is not None or record.claim_scope == "reported_statement"
    ):
        if speaker_by_span is None or use_by_span is None:
            errors.append("quote-scope check requires both speaker and span-use maps")
        else:
            uses = [use_by_span.get(span) for span in record.respondent_spans]
            for span, use in zip(record.respondent_spans, uses):
                if use not in ("own_statement", "reported", "explicit_adoption"):
                    errors.append(f"unverified speech scope for respondent span: {span}")
            admissible = ({"own_statement", "explicit_adoption"} if record.claim_scope == "own_position"
                          else {"reported", "explicit_adoption"})
            # In an annotated interview, a nearby "yes" cannot endorse a
            # different proposal by the same host or editorial narrator.
            if record.status == "supported" and not any(
                use in admissible and (
                    use != "explicit_adoption" or adoption_by_span is None
                    or adoption_by_span.get(span) in record.proposed_spans
                )
                for span, use in zip(record.respondent_spans, uses)
            ):
                errors.append("no respondent evidence supporting the declared claim scope")
    if set(record.flags) - _FLAGS:
        errors.append("unknown overreach flag")
    if record.flags and record.status == "supported":
        errors.append("flagged reading cannot be marked supported")
    if record.status in {"qualified", "not_supported"} and not record.alternative.strip():
        errors.append("a narrower reading or reason for withholding is required")
    return errors
