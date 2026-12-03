from dataclasses import replace
import unittest
from truth_lens.answer_proof import AnswerProof, ClarificationFollowup, EvidenceSpan, evaluate_answer_proof


class ClarificationTests(unittest.TestCase):
    def setUp(self):
        self.original = AnswerProof(
            EvidenceSpan("q", "When was the maintenance date decided?"),
            (EvidenceSpan("askback", "Which maintenance date?"),),
            "time of decision", "", "clarification_requested", "open",
            gap="identity of maintenance window")

    def test_open_closed_and_missing_are_distinct(self):
        self.assertEqual(evaluate_answer_proof(self.original), "clarification_pending")
        self.assertEqual(evaluate_answer_proof(replace(self.original, window="complete")),
                         "clarification_unresolved")
        self.assertEqual(evaluate_answer_proof(replace(self.original, window="source_gap")),
                         "insufficient")

    def test_changed_request_is_not_recorded_as_answer_to_original(self):
        x = replace(self.original, window="complete", clarification_followup=ClarificationFollowup(
            "changed_scope", EvidenceSpan("next-q", "Will there be maintenance this evening?")))
        self.assertEqual(evaluate_answer_proof(x), "clarification_rescoped")
        self.assertIn("next-q", x.evidence_refs)
        with self.assertRaises(ValueError):
            evaluate_answer_proof(replace(x, later_answer=EvidenceSpan("a", "There will not be maintenance.")))

    def test_same_scope_resolves_only_with_distinct_later_excerpt(self):
        x = replace(self.original, window="complete", clarification_followup=ClarificationFollowup(
            "same_scope", EvidenceSpan("next-q", "When was Friday maintenance decided?")))
        self.assertEqual(evaluate_answer_proof(x), "clarification_unresolved")
        answer = replace(x, later_answer=EvidenceSpan("later", "Yesterday."))
        self.assertEqual(evaluate_answer_proof(answer), "answered_later")
        for y in (replace(answer, later_answer_timing="same_turn"),
                  replace(answer, later_answer=EvidenceSpan("next-q", "Yesterday."))):
            with self.assertRaises(ValueError):
                evaluate_answer_proof(y)

    def test_clarification_requires_exact_ambiguity_and_reply(self):
        with self.assertRaises(ValueError):
            evaluate_answer_proof(replace(self.original, gap=""))
        self.assertEqual(evaluate_answer_proof(replace(self.original, replies=())), "insufficient")
