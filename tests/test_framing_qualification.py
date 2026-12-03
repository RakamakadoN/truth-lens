from dataclasses import replace
import unittest
from truth_lens.answer_proof import AnswerProof, EvidenceSpan, FramingQualification, evaluate_answer_proof


class FramingQualificationTests(unittest.TestCase):
    def setUp(self):
        self.base = AnswerProof(
            EvidenceSpan("q", "How do you feel seeing your lab's device in public use?"),
            (EvidenceSpan("a", "I am glad to have been one of its contributors."),),
            "personal reaction", "glad to have contributed", "matched", "complete")
        self.frame = FramingQualification("individual credit",
            EvidenceSpan("f", "Many teams designed and tested it; the credit is shared."))

    def test_answer_keeps_separate_framing_evidence(self):
        p = replace(self.base, framing_qualification=self.frame)
        self.assertEqual(evaluate_answer_proof(p), "answered")
        self.assertEqual(p.evidence_refs, ("q","a","f"))
        self.assertEqual(evaluate_answer_proof(replace(p, window="source_gap")), "insufficient")

    def test_reframing_alone_does_not_fill_requested_component(self):
        p = replace(
            self.base, relation="missing", supplied="", gap="personal reaction", framing_qualification=self.frame)
        self.assertEqual(evaluate_answer_proof(p), "not_answered")
        self.assertEqual(evaluate_answer_proof(replace(p,replies=())), "insufficient")

    def test_requires_localized_and_distinct_qualification(self):
        for q in (FramingQualification("",self.frame.evidence),
                  FramingQualification("credit",EvidenceSpan("a","Credit is shared.")),
                  FramingQualification("credit",EvidenceSpan("x",""))):
            with self.subTest(q=q), self.assertRaises(ValueError):
                evaluate_answer_proof(replace(self.base,framing_qualification=q))
