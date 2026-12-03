"""Validate explicit interview-question annotations, not a transcript classifier."""

from dataclasses import dataclass
from typing import Literal

Form = Literal[
    "neutral", "accountability", "leading", "loaded_premise",
    "forced_binary", "personal_provocation", "unresolved",
]
PremiseStatus = Literal["not_applicable", "unestablished", "disputed", "established"]
Uptake = Literal["unknown", "followed", "partly_followed", "resisted"]
Disposition = Literal["unknown", "confirmed", "qualified", "declined"]
_PRESSURE_FORMS = {"leading", "loaded_premise", "forced_binary", "personal_provocation"}


@dataclass(frozen=True)
class TopicMove:
    from_topic: str
    proposed_topic: str
    prior_span: str
    uptake: Uptake = "unknown"
    response_span: str = ""


@dataclass(frozen=True)
class AnswerFrame:
    """A candidate answer explicitly offered in the host's turn."""

    candidate: str
    disposition: Disposition = "unknown"
    response_span: str = ""
    reply_reading: str = ""


@dataclass(frozen=True)
class QuestionReview:
    question_span: str
    form: Form
    phrase: str = ""
    neutral_question: str = ""
    premise: str = ""
    premise_status: PremiseStatus = "not_applicable"
    premise_evidence: tuple[str, ...] = ()
    move: TopicMove | None = None
    context_complete: bool = True
    answer_frame: AnswerFrame | None = None


def question_review_errors(review: QuestionReview) -> list[str]:
    errors = []
    if not review.question_span.strip():
        errors.append("missing question source")
    if review.form not in {"neutral", "accountability", "unresolved"} | _PRESSURE_FORMS:
        errors.append("unknown question form")
    if not review.context_complete and review.form != "unresolved":
        errors.append("insufficient local context for a question classification")
    if review.form in _PRESSURE_FORMS and not (review.phrase.strip() and review.neutral_question.strip()):
        errors.append("pressure requires the quoted phrase and a neutral alternative")
    if review.premise_status not in {"not_applicable", "unestablished", "disputed", "established"}:
        errors.append("unknown premise status")
    if bool(review.premise.strip()) != (review.premise_status != "not_applicable"):
        errors.append("premise text and status must be supplied together")
    if review.form == "loaded_premise" and not review.premise.strip():
        errors.append("identify the premise embedded in the question")
    if review.premise_status in {"established", "disputed"} and not any(
        span.strip() for span in review.premise_evidence
    ):
        errors.append("premise status requires supporting references")
    if review.move is not None:
        move = review.move
        topics = tuple(t.strip().casefold() for t in (move.from_topic, move.proposed_topic))
        if not all(topics) or topics[0] == topics[1] or not move.prior_span.strip():
            errors.append("a proposed shift needs distinct topics and prior evidence")
        if move.uptake not in {"unknown", "followed", "partly_followed", "resisted"}:
            errors.append("unknown topic uptake")
        if move.uptake != "unknown" and not move.response_span.strip():
            errors.append("a claim about uptake needs a response reference")
    if review.answer_frame is not None:
        frame = review.answer_frame
        if not frame.candidate.strip():
            errors.append("record the specific candidate answer")
        if frame.disposition not in {"unknown", "confirmed", "qualified", "declined"}:
            errors.append("unknown answer-frame disposition")
        if frame.disposition != "unknown" and not frame.response_span.strip():
            errors.append("answer-frame disposition requires a reply reference")
        if frame.disposition == "qualified" and not frame.reply_reading.strip():
            errors.append("describe how the reply narrows or qualifies the candidate")
    return errors
