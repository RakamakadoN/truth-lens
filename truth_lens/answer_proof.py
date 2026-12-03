"""Validate an auditable question–answer comparison, not the transcript itself."""

from dataclasses import dataclass
from typing import Literal

Relation = Literal[
    "matched", "partial", "shifted", "missing",
    "premise_disputed", "explicit_uncertainty", "explicit_refusal", "prior_reference", "unknown",
]
Window = Literal["open", "complete", "source_gap"]
AnswerTiming = Literal["same_turn", "later_turn"]
Verdict = Literal[
    "pending", "insufficient", "answered", "answered_later", "partial",
    "answered_other_question", "not_answered", "premise_disputed",
    "explicit_uncertainty", "explicit_refusal", "reaffirmed_prior", "prior_reference_unresolved",
]
_MISMATCH = {"partial", "shifted", "missing"}
_EXPLICIT = {"premise_disputed", "explicit_uncertainty", "explicit_refusal"}
PUBLISHABLE_MISMATCHES = frozenset({"partial", "answered_other_question", "not_answered"})


@dataclass(frozen=True)
class EvidenceSpan:
    ref: str
    quote: str


@dataclass(frozen=True)
class PriorReference:
    # An annotator must confirm antecedent and requested scope; not a text classifier.
    scope: Literal["same_scope", "related_scope"]
    excerpt: EvidenceSpan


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

    @property
    def evidence_refs(self) -> tuple[str, ...]:
        later = (self.later_answer,) if self.later_answer else ()
        earlier = (self.prior_reference.excerpt,) if self.prior_reference and self.prior_reference.excerpt is not None else ()
        return tuple(s.ref for s in (self.question, *self.replies, *later, *earlier))


def evaluate_answer_proof(proof: AnswerProof) -> Verdict:
    """Apply source-window guards to explicit semantic annotations."""
    spans = (proof.question, *proof.replies)
    if proof.later_answer is not None:
        spans += (proof.later_answer,)
    earlier = proof.prior_reference
    if earlier is not None:
        if (proof.relation != "prior_reference" or earlier.scope not in {"same_scope", "related_scope"}
                or earlier.excerpt is None):
            raise ValueError("a prior-source assessment needs an excerpt and checked scope")
        spans += (earlier.excerpt,)
    if any(not (s.ref.strip() and s.quote.strip()) for s in spans):
        raise ValueError("evidence needs a reference and exact excerpt")
    if len(set(proof.evidence_refs)) != len(spans):
        raise ValueError("quote slots require distinct segment references")
    if not proof.expected.strip():
        raise ValueError("identify the requested answer component")
    if proof.window not in {"open", "complete", "source_gap"}:
        raise ValueError("unknown observation window")
    r = proof.relation
    if r not in {"matched", "unknown", "prior_reference"} | _MISMATCH | _EXPLICIT:
        raise ValueError("unknown answer relation")
    if proof.later_answer_timing not in {"same_turn", "later_turn"}:
        raise ValueError("unknown timing for the resolving excerpt")
    if proof.later_answer_timing == "same_turn" and proof.later_answer is None:
        raise ValueError("same-turn resolution requires its own excerpt")
    if proof.window == "source_gap":
        return "insufficient"
    if proof.later_answer is not None:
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
