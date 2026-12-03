from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, PriorReference, evaluate_answer_proof


class PriorReferenceTests(unittest.TestCase):
    def setUp(self):
        self.proof = AnswerProof(
            EvidenceSpan("now:q", "Do you still back the proposal?"),
            (EvidenceSpan("now:a", "You know what I said Tuesday, and that has not changed."),),
            "position on the proposal", "explicit reference and reaffirmation", "prior_reference", "complete",
        )
        self.earlier = EvidenceSpan("earlier:a", "I support the proposal.")

    def test_checked_equivalent_scope_is_reaffirmation_not_direct_answer(self):
        p = replace(self.proof, prior_reference=PriorReference("same_scope", self.earlier))
        self.assertEqual(evaluate_answer_proof(p), "reaffirmed_prior")
        self.assertIn("earlier:a", p.evidence_refs)
        self.assertEqual(evaluate_answer_proof(replace(p, window="source_gap")), "insufficient")

    def test_context_is_not_the_same_as_exact_answer(self):
        p = replace(self.proof, prior_reference=PriorReference(
            "related_scope", EvidenceSpan("earlier:a", "The committee is qualified.")))
        self.assertEqual(evaluate_answer_proof(p), "prior_reference_unresolved")
        self.assertEqual(evaluate_answer_proof(self.proof), "prior_reference_unresolved")

    def test_matched_prior_needs_distinct_source(self):
        for excerpt in (None, self.proof.replies[0]):
            with self.subTest(excerpt=excerpt), self.assertRaises(ValueError):
                evaluate_answer_proof(replace(self.proof, prior_reference=PriorReference("same_scope", excerpt)))
