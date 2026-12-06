import unittest
from dataclasses import replace

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, evaluate_answer_proof

class InterveningQuestionSpeakerTests(unittest.TestCase):
    def setUp(self):
        def span(ref, quote, speaker, pos):
            return EvidenceSpan(ref, quote, speaker, pos, "synthetic-edition-1")

        self.proof = AnswerProof(
            span("q1", "Did your team complete the field test?", "host1", 1),
            (span("a1", "We are preparing new equipment.", "guest", 2),),
            "whether the field test was completed", "equipment preparations", "shifted",
            "complete", gap="No completion status given yet.", respondent_id="guest",
            later_question=span("q2", "And is the test complete?", "guest", 3),
            later_answer=span("a2", "Yes, we completed it.", "guest", 4),
            later_answer_scope="same_scope",
        )

    def test_respondent_self_question_is_not_an_interviewer_turn(self):
        with self.assertRaisesRegex(ValueError, "cannot be attributed to the respondent"):
            evaluate_answer_proof(self.proof)

    def test_another_interviewer_can_ask_the_followup(self):
        second_host = replace(self.proof.later_question, speaker_id="host2")
        self.assertEqual(evaluate_answer_proof(replace(self.proof, later_question=second_host)),
                         "answered_later")

    def test_legacy_without_later_question_speaker_remains_supported(self):
        unknown = replace(self.proof.later_question, speaker_id=None)
        self.assertEqual(evaluate_answer_proof(replace(self.proof, later_question=unknown)),
                         "answered_later")

    def test_self_question_does_not_prevent_a_real_same_turn_answer(self):
        self.assertEqual(evaluate_answer_proof(replace(
            self.proof, later_question=None, later_answer_timing="same_turn",
        )), "answered")
