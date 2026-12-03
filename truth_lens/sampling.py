"""Check the scope supported by an explicitly audited question inventory."""

from dataclasses import dataclass
from typing import Literal

SelectionStatus = Literal["analyzed", "not_selected", "source_gap", "out_of_scope"]
PermittedScope = Literal["none", "sample", "interview"]


@dataclass(frozen=True)
class QuestionEntry:
    id: str
    status: SelectionStatus
    reason: str = ""
    topic: str | None = None


@dataclass(frozen=True)
class TopicCoverage:
    topic: str | None
    listed: int
    analyzed: int


@dataclass(frozen=True)
class SamplingAudit:
    source_id: str
    listed: int
    analyzed: int
    inventory_complete: bool
    omissions: tuple[QuestionEntry, ...]
    by_topic: tuple[TopicCoverage, ...] = ()

    @property
    def permitted_scope(self) -> PermittedScope:
        if not self.analyzed:
            return "none"
        if self.inventory_complete and self.listed == self.analyzed and not self.omissions:
            return "interview"
        return "sample"


def audit_sampling(
    source_id: str, questions: tuple[QuestionEntry, ...], *, inventory_complete: bool,
) -> SamplingAudit:
    if not source_id.strip():
        raise ValueError("source ID is required")
    seen = set()
    omissions = []
    topic_counts: dict[str | None, tuple[int, int]] = {}
    for question in questions:
        ident = question.id.strip()
        if not ident or ident in seen:
            raise ValueError("blank or duplicate question ID")
        seen.add(ident)
        if question.status not in {"analyzed", "not_selected", "source_gap", "out_of_scope"}:
            raise ValueError("unknown selection status")
        if question.status != "analyzed":
            if not question.reason.strip():
                raise ValueError("give a reason for the omission")
            omissions.append(question)
        topic = (question.topic or "").strip() or None
        listed, analyzed = topic_counts.get(topic, (0, 0))
        topic_counts[topic] = (listed + 1, analyzed + int(question.status == "analyzed"))
    return SamplingAudit(source_id, len(questions), len(questions) - len(omissions),
                         inventory_complete, tuple(omissions),
                         tuple(TopicCoverage(topic, *counts) for topic, counts in topic_counts.items()))
