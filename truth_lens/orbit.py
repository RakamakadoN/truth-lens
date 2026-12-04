"""Follow a question across manually annotated turns; never infer speaker intent."""

from dataclasses import dataclass
from typing import Literal

TurnKind = Literal[
    "reply", "respondent_mention", "interviewer_reopens", "interviewer_aside", "other_topic", "other_speaker",
]
End = Literal["open", "complete", "source_gap"]
Verdict = Literal[
    "open", "insufficient_evidence", "answered_initially", "answered_later",
    "partially_answered", "explicitly_limited", "returned_without_answer", "not_answered_in_observed_exchange",
]


LimitKind = Literal["declined", "uncertain"]

@dataclass(frozen=True)
class ReplyLimit:
    part: str
    kind: LimitKind


@dataclass(frozen=True)
class Turn:
    span: str
    kind: TurnKind
    answered: tuple[str, ...] = ()
    limits: tuple[ReplyLimit, ...] = ()
    speaker_id: str | None = None


@dataclass(frozen=True)
class TopicReturn:
    span: str
    initiator: Literal["respondent", "interviewer"]


@dataclass(frozen=True)
class AnswerSpan:
    part: str
    span: str


@dataclass(frozen=True)
class LimitSpan:
    part: str
    kind: LimitKind
    span: str


@dataclass(frozen=True)
class Orbit:
    label: Verdict
    first_reply: str | None
    answered: tuple[str, ...]
    unanswered: tuple[str, ...]
    returns: tuple[TopicReturn, ...]
    answer_spans: tuple[AnswerSpan, ...] = ()
    limit_spans: tuple[LimitSpan, ...] = ()


def assess_orbit(parts: tuple[str, ...], turns: tuple[Turn, ...], end: End, *, respondent_id: str | None = None) -> Orbit:
    """Review one stable question ID; only respondent replies can satisfy its parts."""
    if not parts or len(set(parts)) != len(parts) or any(not part.strip() for part in parts):
        raise ValueError("question parts must be nonempty and unique")
    if end not in {"open", "complete", "source_gap"}:
        raise ValueError("invalid observation window")
    if respondent_id is not None and (
        not isinstance(respondent_id, str) or not respondent_id.strip() or respondent_id != respondent_id.strip()
    ):
        raise ValueError("declared respondent identity must be a nonblank canonical label")
    answered: set[str] = set()
    seen_spans: set[str] = set()
    returns: list[TopicReturn] = []
    evidence: list[AnswerSpan] = []
    limits: list[LimitSpan] = []
    first_reply = None
    first_complete = False
    away = False
    for turn in turns:
        span = turn.span.strip()
        if not span or span in seen_spans:
            raise ValueError("turns must carry distinct source spans")
        seen_spans.add(span)
        if turn.kind not in {
            "reply", "respondent_mention", "interviewer_reopens", "interviewer_aside", "other_topic", "other_speaker",
        }:
            raise ValueError("unknown turn kind")
        if respondent_id is not None and turn.kind in {"reply", "respondent_mention"} and turn.speaker_id != respondent_id:
            raise ValueError("reply or return must belong to the declared respondent")
        if turn.kind == "other_speaker" and (
            not isinstance(turn.speaker_id, str) or not turn.speaker_id.strip()
            or turn.speaker_id != turn.speaker_id.strip() or turn.speaker_id == respondent_id
        ):
            raise ValueError("other speaker must carry a distinct canonical identity")
        if turn.answered and (turn.kind != "reply" or not set(turn.answered) <= set(parts)):
            raise ValueError("only a respondent reply may answer known question parts")
        if turn.limits and (turn.kind != "reply" or any(
            limit.part not in parts or limit.kind not in {"declined", "uncertain"} for limit in turn.limits
        )):
            raise ValueError("an explicit limit must come from a respondent and name a known part")
        if turn.kind in {"interviewer_aside", "other_speaker"}:
            continue
        if turn.kind == "other_topic":
            away = True
            continue
        if turn.kind == "interviewer_reopens":
            if first_reply is not None or away:
                returns.append(TopicReturn(span, "interviewer"))
        elif away:
            returns.append(TopicReturn(span, "respondent"))
        away = False
        if turn.kind == "reply":
            answered.update(turn.answered)
            limits.extend(LimitSpan(limit.part, limit.kind, span) for limit in dict.fromkeys(turn.limits))
            evidence.extend(AnswerSpan(p, span) for p in dict.fromkeys(turn.answered))
            if first_reply is None:
                first_reply = span
                first_complete = len(answered) == len(parts)
    label: Verdict
    if end == "open":
        label = "open"
    elif end == "source_gap":
        label = "insufficient_evidence"
    elif len(answered) == len(parts):
        label = "answered_initially" if first_complete else "answered_later"
    elif answered:
        label = "partially_answered"
    elif {limit.part for limit in limits} == set(parts):
        label = "explicitly_limited"
    elif returns:
        label = "returned_without_answer"
    else:
        label = "not_answered_in_observed_exchange"
    return Orbit(label, first_reply, tuple(p for p in parts if p in answered),
                 tuple(p for p in parts if p not in answered), tuple(returns), tuple(evidence), tuple(limits))
