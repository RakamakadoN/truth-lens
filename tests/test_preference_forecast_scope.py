from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, evaluate_answer_proof


class PreferenceForecastScopeTests(unittest.TestCase):
    def setUp(self):
        self.forecast = AnswerProof(
            EvidenceSpan("q", "Do you want annual workshop fees to fall?", "host", 1),
            (EvidenceSpan("forecast", "The model predicts they will rise less quickly.", "guest", 2),),
            expected="preferred direction for workshop fees",
            supplied="forecast for workshop fees",
            relation="shifted",
            window="complete",
            gap="The preferred direction was not stated.",
            respondent_id="guest",
            later_answer=EvidenceSpan("goal", "We want more available seats.", "guest", 3),
            later_answer_scope="related_scope",
        )

    def test_forecast_and_adjacent_goal_do_not_supply_a_preference(self):
        self.assertEqual(evaluate_answer_proof(self.forecast), "answered_other_question")
        self.assertEqual(self.forecast.evidence_refs, ("q", "forecast", "goal"))
        self.assertEqual(evaluate_answer_proof(replace(self.forecast, window="open")), "pending")
        self.assertEqual(evaluate_answer_proof(replace(self.forecast, window="source_gap")), "insufficient")

    def test_explicit_preference_can_answer_even_if_the_prediction_differs(self):
        proof = replace(
            self.forecast,
            later_answer=EvidenceSpan("preference", "I want workshop fees to fall.", "guest", 3),
            later_answer_scope="same_scope",
        )
        self.assertEqual(evaluate_answer_proof(proof), "answered_later")
