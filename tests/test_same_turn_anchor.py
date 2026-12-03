from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, evaluate_answer_proof


class SameTurnAnchorTests(unittest.TestCase):
    def setUp(self):
        self.first = EvidenceSpan("reply:1", "I cannot be certain.", "guest", 2)
        self.proof = AnswerProof(
            question=EvidenceSpan("question", "What might explain the late delivery?", "host", 1),
            replies=(self.first,),
            expected="one possible explanation", supplied="a possible shipping delay",
            relation="explicit_uncertainty", window="complete", respondent_id="guest",
            later_answer=EvidenceSpan("reply:2", "It may be a shipping delay.", "guest", 3),
            later_answer_timing="same_turn",
        )

    def test_same_turn_resolution_requires_evidence_of_the_initial_reply(self):
        for window in ("complete", "open"):
            with self.subTest(window=window), self.assertRaisesRegex(ValueError, "initial reply"):
                evaluate_answer_proof(replace(self.proof, replies=(), window=window))

    def test_a_known_source_gap_remains_insufficient(self):
        self.assertEqual(evaluate_answer_proof(replace(self.proof, replies=(), window="source_gap")),
                         "insufficient")

    def test_actual_anchor_can_coexist_with_a_qualified_answer(self):
        self.assertEqual(evaluate_answer_proof(self.proof), "answered")
        self.assertEqual(evaluate_answer_proof(replace(self.proof, later_answer=None,
                                                      later_answer_timing="later_turn")),
                         "explicit_uncertainty")

    def test_a_single_observed_answer_can_be_annotated_directly(self):
        p = replace(self.proof, replies=(self.proof.later_answer,), later_answer=None,
                    relation="matched", later_answer_timing="later_turn")
        self.assertEqual(evaluate_answer_proof(p), "answered")

    def test_later_turn_does_not_use_the_same_turn_anchor_rule(self):
        self.assertEqual(evaluate_answer_proof(replace(self.proof, replies=(),
                                                      later_answer_timing="later_turn")),
                         "answered_later")
