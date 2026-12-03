"""Coverage aggregation for human-annotated question parts, not a transcript classifier."""

from dataclasses import dataclass
from typing import Literal

PartStatus = Literal[
    "answered", "premise_disputed", "explicit_uncertainty", "explicit_refusal",
    "omitted", "unobserved",
]
CoverageLabel = Literal[
    "complete", "partial", "premise_disputed", "acknowledged_unanswered",
    "unanswered", "insufficient_evidence",
]


@dataclass(frozen=True)
class QuestionPart:
    id: str
    status: PartStatus
    response_spans: tuple[str, ...] = ()


@dataclass(frozen=True)
class Coverage:
    label: CoverageLabel
    answered: tuple[str, ...]
    disputed: tuple[str, ...]
    acknowledged: tuple[str, ...]
    omitted: tuple[str, ...]
    unobserved: tuple[str, ...]


def assess_coverage(parts: tuple[QuestionPart, ...]) -> Coverage:
    """Aggregate explicit annotations without judging facts, intent or refusal grounds."""
    buckets: dict[str, list[str]] = {
        status: [] for status in (
            "answered", "premise_disputed", "explicit_uncertainty",
            "explicit_refusal", "omitted", "unobserved",
        )
    }
    seen: set[str] = set()
    for part in parts:
        ident = part.id.strip()
        if not ident or ident in seen:
            raise ValueError("blank or duplicate question-part id")
        if part.status not in buckets:
            raise ValueError("unknown question-part annotation")
        if part.status not in {"omitted", "unobserved"} and not any(
            span.strip() for span in part.response_spans
        ):
            raise ValueError("observed response requires a source span")
        seen.add(ident)
        buckets[part.status].append(ident)

    answered = tuple(buckets["answered"])
    disputed = tuple(buckets["premise_disputed"])
    acknowledged = tuple(
        part.id.strip() for part in parts
        if part.status in {"explicit_uncertainty", "explicit_refusal"}
    )
    omitted = tuple(buckets["omitted"])
    unobserved = tuple(buckets["unobserved"])
    label: CoverageLabel
    if not parts or unobserved:
        label = "insufficient_evidence"
    elif len(answered) == len(parts):
        label = "complete"
    elif omitted:
        label = "partial" if answered or disputed or acknowledged else "unanswered"
    elif acknowledged:
        label = "partial" if answered or disputed else "acknowledged_unanswered"
    else:
        label = "premise_disputed"

    return Coverage(label, answered, disputed, acknowledged, omitted, unobserved)
