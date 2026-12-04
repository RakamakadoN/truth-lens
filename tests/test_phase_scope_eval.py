import unittest

from truth_lens.answer_proof import (
    AnswerProof, EvidenceSpan, PUBLISHABLE_MISMATCHES, evaluate_answer_proof,
)
from truth_lens.orbit import Turn, assess_orbit


class PhaseScopeEvalTests(unittest.TestCase):
    def test_phase_distinction_answers_timing_without_answering_safeguards(self):
        q = EvidenceSpan("q", "Which steps start now, and how are the records protected?")
        r = EvidenceSpan("a", "Inventory starts today; hearings wait for the board.")
        timing = AnswerProof(q, (r,), "timing by phase", "inventory today; hearings after board",
                             "matched", "complete")
        safety = AnswerProof(q, (r,), "record safeguards", "", "missing", "open",
                             "No safeguard stated in the observed reply.")
        self.assertEqual(evaluate_answer_proof(timing), "answered")
        self.assertEqual(evaluate_answer_proof(safety), "pending")
        orbit = assess_orbit(("timing", "safeguards"), (Turn("a", "reply", ("timing",)),), "complete")
        self.assertEqual((orbit.label, orbit.answered, orbit.unanswered),
                         ("partially_answered", ("timing",), ("safeguards",)))

    def test_later_same_scope_safeguard_resolves_only_its_component(self):
        orbit = assess_orbit(
            ("timing", "safeguards"),
            (Turn("a", "reply", ("timing",)), Turn("b", "reply", ("safeguards",))),
            "complete",
        )
        self.assertEqual(orbit.label, "answered_later")
        self.assertEqual([(x.part, x.span) for x in orbit.answer_spans],
                         [("timing", "a"), ("safeguards", "b")])

    def test_premise_dispute_is_not_a_publishable_mismatch_label(self):
        q = EvidenceSpan("q", "Why did you cancel the inventory?")
        r = EvidenceSpan("a", "It did not stop; the hearings were postponed.")
        proof = AnswerProof(q, (r,), "reason for alleged cancellation", "distinguishes the two steps",
                            "premise_disputed", "complete")
        verdict = evaluate_answer_proof(proof)
        self.assertEqual(verdict, "premise_disputed")
        self.assertNotIn(verdict, PUBLISHABLE_MISMATCHES)
