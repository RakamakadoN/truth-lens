from dataclasses import replace
import unittest

from truth_lens.mirror import AnswerFrame, QuestionReview, question_review_errors


class SameTopicFrameTests(unittest.TestCase):
    def test_same_topic_forecast_not_adopted_can_be_recorded_without_a_pivot(self):
        review = QuestionReview(
            "host:2", "leading", phrase="So output will rise every month?",
            neutral_question="What trend do you expect, and with what uncertainty?",
        )
        frame = AnswerFrame(
            "output will rise every month", "declined", "guest:3",
            "The aim is to stabilize output; no monthly forecast is given.",
        )
        self.assertIsNone(review.move)
        self.assertEqual(question_review_errors(replace(review, answer_frame=frame)), [])

    def test_stance_is_not_confirmed_without_reply_evidence(self):
        review = QuestionReview("host:4", "accountability")
        unknown = AnswerFrame("the upgrade starts Monday")
        self.assertEqual(question_review_errors(replace(review, answer_frame=unknown)), [])
        self.assertTrue(question_review_errors(replace(review, answer_frame=replace(unknown, disposition="confirmed"))))

    def test_clarification_is_not_automatically_a_pressure_label(self):
        frame = AnswerFrame("the upgrade has been approved", "qualified", "guest:6", "Only a pilot is approved.")
        review = QuestionReview("host:5", "accountability", answer_frame=frame)
        self.assertEqual(question_review_errors(review), [])
        self.assertTrue(question_review_errors(replace(review, answer_frame=replace(frame, reply_reading=""))))

    def test_open_question_needs_no_candidate_answer(self):
        self.assertEqual(question_review_errors(QuestionReview("host:8", "neutral")), [])
        self.assertTrue(question_review_errors(QuestionReview(
            "host:8", "neutral", answer_frame=AnswerFrame("  "),
        )))
