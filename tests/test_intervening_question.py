from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, evaluate_answer_proof


class InterveningQuestionTests(unittest.TestCase):
    def setUp(self):
        self.q1 = EvidenceSpan("q1", "Which instrument measured the temperature?", "host", 1, "v1")
        self.r1 = EvidenceSpan("r1", "We moved the sample to another room.", "guest", 2, "v1")
        self.q2 = EvidenceSpan("q2", "How did you move it?", "host", 3, "v1")
        self.r2 = EvidenceSpan("r2", "We carried it in an insulated box.", "guest", 4, "v1")
        self.primary = AnswerProof(
            self.q1, (self.r1,), "measuring instrument", "sample relocation",
            "shifted", "complete", gap="Instrument not identified.", respondent_id="guest",
        )

    def with_followup(self, **kwargs):
        return replace(self.primary, later_question=self.q2, later_answer=self.r2, **kwargs)

    def test_new_question_does_not_answer_original_question(self):
        first = self.with_followup(later_answer_scope="related_scope")
        second = AnswerProof(
            self.q2, (self.r2,), "transport method", "insulated box",
            "matched", "complete", respondent_id="guest",
        )
        self.assertEqual(evaluate_answer_proof(first), "answered_other_question")
        self.assertEqual(evaluate_answer_proof(second), "answered")
        self.assertEqual(first.evidence_refs, ("q1", "r1", "q2", "r2"))

    def test_intervening_question_requires_explicit_scope(self):
        with self.assertRaisesRegex(ValueError, "explicit.*scope"):
            evaluate_answer_proof(self.with_followup())

    def test_later_reply_can_explicitly_answer_both(self):
        proof = self.with_followup(later_answer_scope="same_scope")
        proof = replace(proof, later_answer=replace(self.r2, quote="In a box; we used a thermocouple."))
        self.assertEqual(evaluate_answer_proof(proof), "answered_later")

    def test_gaps_remain_insufficient(self):
        proof = self.with_followup(later_answer_scope="related_scope")
        self.assertEqual(evaluate_answer_proof(replace(proof, window="source_gap")), "insufficient")
        self.assertEqual(evaluate_answer_proof(replace(proof, window="open")), "pending")

    def test_question_belongs_to_current_transcript_and_precedes_answer(self):
        proof = self.with_followup(later_answer_scope="related_scope")
        for question in (replace(self.q2, source_id="v2"), replace(self.q2, source_position=5)):
            with self.subTest(question=question), self.assertRaises(ValueError):
                evaluate_answer_proof(replace(proof, later_question=question))

    def test_question_without_later_reply_cannot_fill_later_slot(self):
        with self.assertRaisesRegex(ValueError, "later answer"):
            evaluate_answer_proof(replace(self.primary, later_question=self.q2))

    def test_same_turn_is_not_possible_across_an_intervening_question(self):
        with self.assertRaisesRegex(ValueError, "later turn"):
            evaluate_answer_proof(self.with_followup(
                later_answer_scope="same_scope", later_answer_timing="same_turn",
            ))


if __name__ == "__main__":
    unittest.main()
