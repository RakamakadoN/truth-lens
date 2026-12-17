"""Validate an auditable question–answer comparison, not the transcript itself."""

from dataclasses import dataclass
from typing import Literal

Relation = Literal[
    "matched", "partial", "shifted", "missing",
    "premise_disputed", "explicit_uncertainty", "explicit_refusal", "prior_reference", "clarification_requested", "unknown",
]
Window = Literal["open", "complete", "source_gap"]
AnswerTiming = Literal["same_turn", "later_turn"]
Verdict = Literal[
    "pending", "insufficient", "answered", "answered_later", "partial",
    "answered_other_question", "not_answered", "premise_disputed",
    "explicit_uncertainty", "explicit_refusal", "reaffirmed_prior", "prior_reference_unresolved",
    "clarification_pending", "clarification_unresolved", "clarification_rescoped",
]
_MISMATCH = {"partial", "shifted", "missing"}
_EXPLICIT = {"premise_disputed", "explicit_uncertainty", "explicit_refusal"}
PUBLISHABLE_MISMATCHES = frozenset({"partial", "answered_other_question", "not_answered"})


@dataclass(frozen=True)
class EvidenceSpan:
    ref: str
    quote: str
    # Optional annotated identity of the person speaking these words in the source.
    speaker_id: str | None = None
    # Optional positive ordinal of a distinct excerpt within this transcript. Not a timecode.
    source_position: int | None = None
    # Optional canonical identity of the specific transcript edition.
    source_id: str | None = None


@dataclass(frozen=True)
class PriorReference:
    # An annotator must confirm antecedent and requested scope; not a text classifier.
    scope: Literal["same_scope", "related_scope"]
    excerpt: EvidenceSpan


@dataclass(frozen=True)
class ClarificationFollowup:
    # Compare the actual requested component, not just thematic similarity.
    scope: Literal["same_scope", "changed_scope"]
    question: EvidenceSpan


@dataclass(frozen=True)
class FramingQualification:
    # Human-annotated limitation on the framing, not a factual refutation.
    focus: str
    evidence: EvidenceSpan


@dataclass(frozen=True)
class AnswerProof:
    question: EvidenceSpan
    replies: tuple[EvidenceSpan, ...]
    expected: str
    supplied: str
    relation: Relation
    window: Window
    gap: str = ""
    later_answer: EvidenceSpan | None = None
    later_answer_timing: AnswerTiming = "later_turn"
    prior_reference: PriorReference | None = None
    clarification_followup: ClarificationFollowup | None = None
    framing_qualification: FramingQualification | None = None
    respondent_id: str | None = None
    # None retains the implicit same-scope behavior for legacy single-question records.
    later_answer_scope: Literal["same_scope", "related_scope"] | None = None
    # A distinct interviewer question immediately prompting the later answer.
    # When present, scope must be checked against the original requested component.
    later_question: EvidenceSpan | None = None

    @property
    def evidence_refs(self) -> tuple[str, ...]:
        later = tuple(s for s in (self.later_question, self.later_answer) if s is not None)
        earlier = (self.prior_reference.excerpt,) if self.prior_reference and self.prior_reference.excerpt is not None else ()
        followup = (self.clarification_followup.question,) if self.clarification_followup else ()
        frame = (self.framing_qualification.evidence,) if self.framing_qualification else ()
        return tuple(s.ref for s in (self.question, *self.replies, *later, *earlier, *followup, *frame))


def evaluate_answer_proof(proof: AnswerProof) -> Verdict:
    """Apply source-window guards to explicit semantic annotations."""
    spans = (proof.question, *proof.replies)
    if proof.later_answer is not None:
        spans += (proof.later_answer,)
    if proof.respondent_id is not None:
        if not proof.respondent_id.strip() or proof.respondent_id != proof.respondent_id.strip():
            raise ValueError("respondent identity must be a nonblank canonical label")
        reply_spans = spans[1:]
        if any(span.speaker_id != proof.respondent_id for span in reply_spans):
            raise ValueError("reply and resolution evidence must be attributed to the declared respondent")
    later_question = proof.later_question
    if later_question is not None:
        speaker = later_question.speaker_id
        if speaker is not None and (
            not isinstance(speaker, str) or not speaker.strip() or speaker != speaker.strip()
        ):
            raise ValueError("an intervening question needs a canonical speaker label or None")
        if proof.respondent_id is not None and speaker == proof.respondent_id:
            raise ValueError("an intervening interviewer question cannot be attributed to the respondent")
        if proof.later_answer is None:
            raise ValueError("an intervening question needs a later answer")
        if proof.later_answer_timing != "later_turn":
            raise ValueError("an intervening question requires a later turn")
        if proof.later_answer_scope is None:
            raise ValueError("an intervening question requires an explicit answer scope")
        spans += (later_question,)
    earlier = proof.prior_reference
    if earlier is not None:
        if (proof.relation != "prior_reference" or earlier.scope not in {"same_scope", "related_scope"}
                or earlier.excerpt is None):
            raise ValueError("a prior-source assessment needs an excerpt and checked scope")
        if (proof.respondent_id is not None and earlier.scope == "same_scope"
                and earlier.excerpt.speaker_id != proof.respondent_id):
            raise ValueError("a same-scope prior excerpt must be attributed to the declared respondent")
        spans += (earlier.excerpt,)
    followup = proof.clarification_followup
    if followup is not None:
        if (proof.relation != "clarification_requested" or followup.scope not in {"same_scope", "changed_scope"}
                or followup.question is None):
            raise ValueError("a clarification needs a follow-up question and checked scope")
        speaker = followup.question.speaker_id
        if speaker is not None and (
            not isinstance(speaker, str) or not speaker.strip() or speaker != speaker.strip()
        ):
            raise ValueError("a clarification follow-up needs a canonical speaker label or None")
        if proof.respondent_id is not None and speaker == proof.respondent_id:
            raise ValueError("a clarification follow-up cannot be attributed to the respondent")
        spans += (followup.question,)
    framing = proof.framing_qualification
    if framing is not None:
        if not framing.focus.strip() or framing.evidence is None:
            raise ValueError("a framing qualification needs a specific focus and evidence")
        spans += (framing.evidence,)
    # Only the current exchange has a single ordering domain. Prior or framing
    # evidence can come from elsewhere and is not placed on this timeline.
    sequence = (proof.question, *proof.replies)
    if followup is not None:
        sequence += (followup.question,)
    if later_question is not None:
        sequence += (later_question,)
    if proof.later_answer is not None:
        sequence += (proof.later_answer,)
    source_ids = tuple(span.source_id for span in sequence)
    if any(source_id is not None for source_id in source_ids) and any(
        not isinstance(source_id, str) or not source_id.strip()
        or source_id != source_id.strip() or source_id != source_ids[0]
        for source_id in source_ids
    ):
        raise ValueError("current exchange must use one transcript edition")
    positions = tuple(span.source_position for span in sequence)
    if any(pos is not None for pos in positions):
        if any(type(pos) is not int or pos < 1 for pos in positions) or any(
            left >= right for left, right in zip(positions, positions[1:])
        ):
            raise ValueError("source order needs strictly increasing positive excerpt positions")
    if any(not (s.ref.strip() and s.quote.strip()) for s in spans):
        raise ValueError("evidence needs a reference and exact excerpt")
    if len({ref.strip() for ref in proof.evidence_refs}) != len(spans):
        raise ValueError("quote slots require distinct segment references")
    if not proof.expected.strip():
        raise ValueError("identify the requested answer component")
    if proof.window not in {"open", "complete", "source_gap"}:
        raise ValueError("unknown observation window")
    r = proof.relation
    if r not in {"matched", "unknown", "prior_reference", "clarification_requested"} | _MISMATCH | _EXPLICIT:
        raise ValueError("unknown answer relation")
    if proof.later_answer_timing not in {"same_turn", "later_turn"}:
        raise ValueError("unknown timing for the resolving excerpt")
    if proof.later_answer_timing == "same_turn" and proof.later_answer is None:
        raise ValueError("same-turn resolution requires its own excerpt")
    if proof.later_answer_scope not in {None, "same_scope", "related_scope"}:
        raise ValueError("unknown later answer scope")
    if proof.later_answer_scope == "related_scope" and proof.later_answer is None:
        raise ValueError("related later answer scope requires an excerpt")
    has_resolution = proof.later_answer is not None and proof.later_answer_scope != "related_scope"
    if r == "clarification_requested":
        if not proof.gap.strip():
            raise ValueError("name the exact ambiguity that prompted the clarification")
        if has_resolution and (
            not proof.replies or followup is None or followup.scope != "same_scope"
            or proof.later_answer_timing != "later_turn"
        ):
            raise ValueError("resolution requires an observed clarification and a same-scope later exchange")
        if proof.window == "source_gap" or not proof.replies:
            return "insufficient"
        if has_resolution:
            return "answered_later"
        if followup is not None and followup.scope == "changed_scope":
            return "clarification_rescoped"
        return "clarification_pending" if proof.window == "open" else "clarification_unresolved"
    if proof.window == "source_gap":
        return "insufficient"
    if proof.later_answer_timing == "same_turn" and not proof.replies:
        raise ValueError("same-turn resolution needs an observed initial reply excerpt")
    if has_resolution:
        return "answered" if proof.later_answer_timing == "same_turn" else "answered_later"
    if r == "unknown" or not proof.replies:
        return "insufficient"
    if r in _MISMATCH and proof.window == "open":
        return "pending"
    if r in _MISMATCH and not proof.gap.strip():
        raise ValueError("name the exact missing or substituted component")
    if r in {"matched", "partial", "shifted"} and not proof.supplied.strip():
        raise ValueError("name what the reply actually supplies")
    if r == "shifted" and proof.expected.strip().casefold() == proof.supplied.strip().casefold():
        raise ValueError("a substitution needs distinguishable expected and supplied targets")
    if r == "prior_reference":
        return "reaffirmed_prior" if earlier is not None and earlier.scope == "same_scope" else "prior_reference_unresolved"
    if r == "matched":
        return "answered"
    if r == "shifted":
        return "answered_other_question"
    if r == "missing":
        return "not_answered"
    return r
