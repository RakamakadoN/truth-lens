"""Compare annotated recording, event, and public-availability windows."""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

TimeRelation = Literal["by_interview", "after_interview", "overlap", "unknown"]
AreaRelation = Literal["local", "connected", "unrelated", "unknown"]
Status = Literal["contemporaneous", "later_only", "out_of_scope", "uncertain"]
ReleaseConfirmation = Literal["yes", "no", "uncertain"]


@dataclass(frozen=True)
class TimeWindow:
    """Inclusive earliest and latest possible instants, normalized to UTC."""

    start: datetime
    end: datetime

    def __post_init__(self):
        for name in ("start", "end"):
            value = getattr(self, name)
            if value.utcoffset() is None:
                raise ValueError("explicit offset or timezone required")
            object.__setattr__(self, name, value.astimezone(timezone.utc))
        if self.end < self.start:
            raise ValueError("end precedes start")


@dataclass(frozen=True)
class InterviewAnchor:
    recorded: TimeWindow | None
    source: str
    location: str = ""  # Verified location or relevant interview setting.
    published: TimeWindow | None = None  # Not a substitute for recording time.


@dataclass(frozen=True)
class ContextItem:
    claim: str
    occurred: TimeWindow | None
    public_from: TimeWindow | None
    area_relation: AreaRelation
    source: str
    area_source: str = ""


@dataclass(frozen=True)
class ContextAssessment:
    status: Status
    occurrence: TimeRelation
    availability: TimeRelation
    confirmed_by_release: ReleaseConfirmation = "uncertain"


def _compare(event: TimeWindow | None, recording: TimeWindow | None) -> TimeRelation:
    if event is None or recording is None:
        return "unknown"
    if event.end <= recording.start:
        return "by_interview"
    if event.start > recording.end:
        return "after_interview"
    return "overlap"


def _release_confirmation(anchor: InterviewAnchor, item: ContextItem) -> ReleaseConfirmation:
    release = anchor.published
    if release is None or (anchor.recorded is not None and release.end < anchor.recorded.start):
        return "uncertain"
    occurrence = _compare(item.occurred, release)
    availability = _compare(item.public_from, release)
    if "after_interview" in (occurrence, availability):
        return "no"
    if occurrence == availability == "by_interview":
        return "yes"
    return "uncertain"


def assess_context(anchor: InterviewAnchor, item: ContextItem) -> ContextAssessment:
    """Classify admissibility only, not awareness, materiality, or influence."""
    if not (anchor.source.strip() and item.source.strip() and item.claim.strip()):
        return ContextAssessment("uncertain", "unknown", "unknown")
    occurrence = _compare(item.occurred, anchor.recorded)
    availability = _compare(item.public_from, anchor.recorded)
    geography_known = bool(anchor.location.strip() and item.area_source.strip())
    if item.area_relation == "unrelated" and geography_known:
        status = "out_of_scope"
    elif "after_interview" in (occurrence, availability):
        status = "later_only"
    elif occurrence == availability == "by_interview" and geography_known and item.area_relation in {"local", "connected"}:
        status = "contemporaneous"
    else:
        status = "uncertain"
    return ContextAssessment(status, occurrence, availability, _release_confirmation(anchor, item))
