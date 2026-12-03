import unittest

from truth_lens.coverage import QuestionPart, assess_coverage


class CoverageTests(unittest.TestCase):
    def test_direct_answer(self):
        r = assess_coverage((QuestionPart("decision", "answered", ("a1",)),))
        self.assertEqual(r.label, "complete")

    def test_disputed_premise_is_not_an_omission_or_a_fact_check(self):
        r = assess_coverage((QuestionPart("tradeoff", "premise_disputed", ("a2",)),))
        self.assertEqual(r.label, "premise_disputed")
        self.assertEqual(r.disputed, ("tradeoff",))
        self.assertEqual(r.omitted, ())

    def test_rebuttal_does_not_hide_a_separate_omission(self):
        r = assess_coverage((
            QuestionPart("price", "premise_disputed", ("a3",)),
            QuestionPart("deadline", "omitted"),
        ))
        self.assertEqual(r.label, "partial")
        self.assertEqual(r.omitted, ("deadline",))

    def test_acknowledged_uncertainty_is_not_an_omission(self):
        r = assess_coverage((
            QuestionPart("value", "explicit_uncertainty", ("a4",)),
        ))
        self.assertEqual(r.label, "acknowledged_unanswered")

    def test_refusal_is_recorded_without_guessing_legitimacy(self):
        r = assess_coverage((QuestionPart("value", "explicit_refusal", ("a4",)),))
        self.assertEqual(r.label, "acknowledged_unanswered")
        self.assertEqual(r.acknowledged, ("value",))

    def test_empty_or_unobserved_exchange_abstains(self):
        self.assertEqual(assess_coverage(()).label, "insufficient_evidence")
        r = assess_coverage((QuestionPart("value", "unobserved"),))
        self.assertEqual(r.label, "insufficient_evidence")
        self.assertEqual(r.omitted, ())

    def test_omission_only(self):
        r = assess_coverage((QuestionPart("value", "omitted"),))
        self.assertEqual(r.label, "unanswered")

    def test_positive_annotation_requires_a_span(self):
        for state in ("answered", "premise_disputed", "explicit_uncertainty", "explicit_refusal"):
            with self.subTest(state=state), self.assertRaises(ValueError):
                assess_coverage((QuestionPart("value", state, (" ",)),))

    def test_duplicate_part_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            assess_coverage((QuestionPart("value", "omitted"), QuestionPart(" value ", "unobserved")))
