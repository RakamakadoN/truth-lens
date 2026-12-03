from dataclasses import replace
import unittest

from truth_lens.argument_review import Argument, ArgumentReview, Impact, argument_review_errors
from truth_lens.gate import Challenge, Finding, publication_errors


class ArgumentReviewTests(unittest.TestCase):
    def setUp(self):
        self.claim = "Shorter opening hours make the service less accessible."
        self.pro = Argument("for", "Evening users lose the last slot.", ("a:1",), "Demand not measured.")
        self.contra = Argument("against", "A weekend slot could offset this.", ("a:2",), "Offset is not yet verified.")
        self.review = ArgumentReview(48, self.claim, (self.pro, self.contra),
                                     conclusion="unresolved", rationale="No usage data in the new timetable.")

    def test_opponent_strengthens_countercase_without_becoming_a_verdict(self):
        p = ArgumentReview(45, self.claim, (self.contra,))
        self.assertEqual(argument_review_errors(p), [])
        self.assertTrue(argument_review_errors(replace(p, arguments=(self.pro,))))
        self.assertTrue(argument_review_errors(replace(p, conclusion="leans_against")))

    def test_judge_can_abstain_but_cannot_prefer_a_side_without_both_cases(self):
        self.assertEqual(argument_review_errors(self.review), [])
        one = replace(self.review, arguments=(self.pro,))
        self.assertEqual(argument_review_errors(one), [])
        self.assertTrue(argument_review_errors(replace(one, conclusion="leans_for")))
        self.assertTrue(argument_review_errors(replace(self.review, rationale="")))

    def test_conditional_gain_and_observed_harm_stay_distinct(self):
        harm = Impact("harm", "observed", "Evening users", "One slot removed", ("a:1",))
        benefit = Impact("benefit", "conditional", "Weekend users", "An extra slot", ("a:2",),
                         condition="If the trial timetable is retained")
        good = replace(self.review, impacts=(harm, benefit))
        self.assertEqual(argument_review_errors(good), [])
        self.assertTrue(argument_review_errors(replace(good, impacts=(harm, replace(benefit, condition="")))))
        self.assertTrue(argument_review_errors(replace(good, impacts=(replace(harm, evidence=()),))))

    def test_originating_roles_have_distinct_tasks_and_need_sources(self):
        self.assertEqual(argument_review_errors(ArgumentReview(46, self.claim, (self.pro,))), [])
        self.assertEqual(argument_review_errors(ArgumentReview(47, self.claim, (self.contra,))), [])
        self.assertTrue(argument_review_errors(ArgumentReview(46, self.claim, (self.contra,))))
        self.assertTrue(argument_review_errors(ArgumentReview(47, self.claim, (replace(self.contra, evidence=()),))))

    def test_argument_gate_requires_card_from_same_role_and_linked_evidence(self):
        finding = Finding("f", 48, ("a:1", "a:2"), kind="argument_review")
        review = Challenge("f", "Did you check the hours?", "Both published schedules cited", "survived", 1)
        self.assertEqual(publication_errors(finding, (review,), argument_review=self.review), [])
        self.assertTrue(publication_errors(finding, (review,)))
        self.assertTrue(publication_errors(replace(finding, evidence=("a:1",)), (review,), argument_review=self.review))
        self.assertTrue(publication_errors(finding, (), argument_review=self.review))
