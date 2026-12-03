"""Check an explicit interpretation record; do not infer meaning or motives."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

Status = Literal["supported", "qualified", "not_supported", "unresolved"]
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


def interpretation_errors(
    record: Interpretation, *, speaker_by_span: Mapping[str, str] | None = None,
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
    if set(record.flags) - _FLAGS:
        errors.append("unknown overreach flag")
    if record.flags and record.status == "supported":
        errors.append("flagged reading cannot be marked supported")
    if record.status in {"qualified", "not_supported"} and not record.alternative.strip():
        errors.append("a narrower reading or reason for withholding is required")
    return errors
