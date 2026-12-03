from dataclasses import replace
import unittest

from truth_lens.calibration import LabelBatch, compare_labels
from truth_lens.gate import Challenge, Finding, publication_errors
from truth_lens.sampling import QuestionEntry, audit_sampling


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.units = ("q1", "q2", "q3", "q4")
        self.labels = ("direct", "partial", "unobserved")
        self.a = LabelBatch("A", "v1", (("q1", "direct"), ("q2", "partial"), ("q3", "unobserved")))
        self.b = LabelBatch("B", "v1", (("q1", "direct"), ("q2", "direct")))

    def test_preserves_mismatches_and_missing_pairs(self):
        r = compare_labels(self.units, self.labels, self.a, self.b)
        self.assertEqual((r.assigned, r.paired, r.agreed, r.agreement_rate), (4, 2, 1, 0.5))
        self.assertEqual(r.disagreements, (("q2", "partial", "direct"),))
        self.assertEqual(r.unpaired, ("q3", "q4"))
        self.assertEqual(r.confusion, (("direct", "direct", 1), ("partial", "direct", 1)))

    def test_no_pairs_do_not_produce_an_agreement_score(self):
        self.assertIsNone(compare_labels(self.units, self.labels, self.a, replace(self.b, labels=())).agreement_rate)

    def test_same_reviewer_or_mixed_rubric_rejected(self):
        for b in (replace(self.b, reviewer="A"), replace(self.b, rubric="v2")):
            with self.subTest(b=b), self.assertRaises(ValueError):
                compare_labels(self.units, self.labels, self.a, b)

    def test_duplicate_or_unassigned_unit_and_unregistered_label_rejected(self):
        for bad in ((("q1", "direct"), ("q1", "partial")), (("q9", "direct"),), (("q1", "false"),)):
            with self.subTest(b=bad), self.assertRaises(ValueError):
                compare_labels(self.units, self.labels, self.a, replace(self.b, labels=bad))


class SamplingTests(unittest.TestCase):
    def test_selected_questions_never_become_full_interview_claim(self):
        rows = (
            QuestionEntry("q1", "analyzed"),
            QuestionEntry("q2", "not_selected", "outside pre-registered sample"),
            QuestionEntry("q3", "source_gap", "answer cut from the file"),
        )
        r = audit_sampling("interview-A", rows, inventory_complete=False)
        self.assertEqual((r.listed, r.analyzed, r.permitted_scope), (3, 1, "sample"))
        self.assertEqual(r.omissions, rows[1:])

    def test_gaps_or_an_empty_inventory_do_not_pass(self):
        self.assertEqual(audit_sampling("i", (), inventory_complete=True).permitted_scope, "none")
        rows = (QuestionEntry("q1", "analyzed"),)
        self.assertEqual(audit_sampling("i", rows, inventory_complete=False).permitted_scope, "sample")
        with self.assertRaises(ValueError):
            audit_sampling("i", (QuestionEntry("q1", "source_gap"),), inventory_complete=False)
        with self.assertRaises(ValueError):
            audit_sampling("i", rows * 2, inventory_complete=True)

    def test_whole_interview_scope_needs_matching_complete_audit_and_review(self):
        complete = audit_sampling("interview-A", (QuestionEntry("q1", "analyzed"),), inventory_complete=True)
        f = Finding("f", 33, ("turn:1",), scope="interview", source_id="interview-A")
        review = Challenge("f", "check omitted questions", "inventory complete", "survived", 1)
        self.assertEqual(publication_errors(f, (review,), sampling=complete), [])
        self.assertTrue(publication_errors(f, (review,)))
        self.assertTrue(publication_errors(replace(f, source_id="interview-B"), (review,), sampling=complete))
        self.assertTrue(publication_errors(f, (), sampling=complete))
        self.assertEqual(publication_errors(Finding("cal", 32, ("unit:1",)), (
            replace(review, finding_id="cal"),
        )), [])
