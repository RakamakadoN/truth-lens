from dataclasses import replace
import unittest

from truth_lens.answer_proof import (
    AnswerProof, ClarificationFollowup, EvidenceSpan, PriorReference, evaluate_answer_proof,
)


def at(ref, quote, speaker, position):
    return EvidenceSpan(ref, quote, speaker, source_position=position)


class AnswerOrderTests(unittest.TestCase):
    def setUp(self):
        self.question = at("question", "What month will the new branch open?", "host", 4)
        self.reply = at("reply", "I need to check the calendar.", "guest", 6)
        self.later = at("answer", "It opens in June.", "guest", 10)
        self.proof = AnswerProof(
            self.question, (self.reply,), "opening month", "",
            "explicit_uncertainty", "complete", respondent_id="guest", later_answer=self.later,
        )

    def test_earlier_same_speaker_excerpt_cannot_be_later_resolution(self):
        earlier = at("earlier", "It opens in June.", "guest", 2)
        with self.assertRaisesRegex(ValueError, "source order"):
            evaluate_answer_proof(replace(self.proof, later_answer=earlier))

    def test_resolution_after_question_but_before_base_reply_is_invalid(self):
        too_soon = at("other-reply", "It opens in June.", "guest", 5)
        with self.assertRaisesRegex(ValueError, "source order"):
            evaluate_answer_proof(replace(self.proof, later_answer=too_soon))

    def test_ordered_resolution_retains_annotated_turn_timing(self):
        self.assertEqual(evaluate_answer_proof(self.proof), "answered_later")
        self.assertEqual(evaluate_answer_proof(replace(self.proof, later_answer_timing="same_turn")),
                         "answered")
        self.assertEqual(evaluate_answer_proof(replace(self.proof, window="source_gap")), "insufficient")

    def test_incomplete_and_malformed_positions_are_not_order_proof(self):
        for position in (None, 0, True, 6, "10"):
            with self.subTest(position=position), self.assertRaisesRegex(ValueError, "source order"):
                evaluate_answer_proof(replace(
                    self.proof, later_answer=replace(self.later, source_position=position),
                ))

    def test_a_clarifying_question_precedes_the_resolving_excerpt(self):
        follow_up = at("follow-up", "Which month, not the precise date?", "host", 8)
        proof = replace(self.proof, relation="clarification_requested", gap="month or date",
                        clarification_followup=ClarificationFollowup("same_scope", follow_up))
        self.assertEqual(evaluate_answer_proof(proof), "answered_later")
        out_of_order = at("second-question", "Which month?", "host", 11)
        with self.assertRaisesRegex(ValueError, "source order"):
            evaluate_answer_proof(replace(
                proof, clarification_followup=ClarificationFollowup("same_scope", out_of_order),
            ))

    def test_prior_source_is_not_part_of_current_excerpt_order(self):
        p = replace(self.proof, later_answer=None, relation="prior_reference",
                    prior_reference=PriorReference("same_scope",
                        EvidenceSpan("archive:1", "We open in June.", "guest")))
        self.assertEqual(evaluate_answer_proof(p), "reaffirmed_prior")
