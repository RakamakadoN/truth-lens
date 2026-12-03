"""Follow a question across manually annotated turns; never infer speaker intent."""

from dataclasses import dataclass
from typing import Literal

TurnKind = Literal[
    "reply", "respondent_mention", "interviewer_reopens", "interviewer_aside", "other_topic",
]
End = Literal["open", "complete", "source_gap"]
Verdict = Literal[
    "open", "insufficient_evidence", "answered_initially", "answered_later",
    "partially_answered", "returned_without_answer", "not_answered_in_observed_exchange",
]


@dataclass(frozen=True)
class Turn:
    span: str
    kind: TurnKind
    answered: tuple[str, ...] = ()


@dataclass(frozen=True)
class TopicReturn:
    span: str
    initiator: Literal["respondent", "interviewer"]


@dataclass(frozen=True)
class AnswerSpan:
    part: str
    span: str


@dataclass(frozen=True)
class Orbit:
    label: Verdict
    first_reply: str | None
    answered: tuple[str, ...]
    unanswered: tuple[str, ...]
    returns: tuple[TopicReturn, ...]
    answer_spans: tuple[AnswerSpan, ...] = ()


def assess_orbit(parts: tuple[str, ...], turns: tuple[Turn, ...], end: End) -> Orbit:
    """Review one stable question ID; only respondent replies can satisfy its parts."""
    if not parts or len(set(parts)) != len(parts) or any(not part.strip() for part in parts):
        raise ValueError("question parts must be nonempty and unique")
    if end not in {"open", "complete", "source_gap"}:
        raise ValueError("invalid observation window")
    answered: set[str] = set()
    seen_spans: set[str] = set()
    returns: list[TopicReturn] = []
    evidence: list[AnswerSpan] = []
    first_reply = None
    first_complete = False
    away = False
    for turn in turns:
        span = turn.span.strip()
        if not span or span in seen_spans:
            raise ValueError("turns must carry distinct source spans")
        seen_spans.add(span)
        if turn.kind not in {
            "reply", "respondent_mention", "interviewer_reopens", "interviewer_aside", "other_topic",
        }:
            raise ValueError("unknown turn kind")
        if turn.answered and (turn.kind != "reply" or not set(turn.answered) <= set(parts)):
            raise ValueError("only a respondent reply may answer known question parts")
        if turn.kind == "interviewer_aside":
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
    elif returns:
        label = "returned_without_answer"
    else:
        label = "not_answered_in_observed_exchange"
    return Orbit(label, first_reply, tuple(p for p in parts if p in answered),
                 tuple(p for p in parts if p not in answered), tuple(returns), tuple(evidence))
