from dataclasses import replace
import unittest

from truth_lens.answer_proof import (
    AnswerProof, ClarificationFollowup, EvidenceSpan, PriorReference, evaluate_answer_proof,
)
from truth_lens.gate import Challenge, Finding, publication_errors


class AnswerSourceTests(unittest.TestCase):
    def setUp(self):
        self.q = EvidenceSpan("q", "Did questions vary by campus?", "host", 5, "edition-a")
        self.r = EvidenceSpan("r", "We had participants from seven campuses.", "guest", 6, "edition-a")
        self.proof = AnswerProof(self.q, (self.r,), "differences by campus", "breadth of attendance",
                                 "shifted", "complete", "No comparison of questions.")
        self.later = EvidenceSpan("l", "Yes, the focus shifted from cost to transport.", "guest", 9, "edition-a")

    def test_ordinal_from_another_transcript_cannot_resolve_question(self):
        with self.assertRaisesRegex(ValueError, "one transcript edition"):
            evaluate_answer_proof(replace(self.proof, later_answer=replace(self.later, source_id="edition-b")))

    def test_other_edition_cannot_supply_initial_reply_or_clarification(self):
        with self.assertRaisesRegex(ValueError, "one transcript edition"):
            evaluate_answer_proof(replace(self.proof, replies=(replace(self.r, source_id="edition-b"),)))
        followup = ClarificationFollowup("same_scope", EvidenceSpan("f", "By campus?", "host", 8, "edition-b"))
        with self.assertRaisesRegex(ValueError, "one transcript edition"):
            evaluate_answer_proof(replace(self.proof, relation="clarification_requested",
                                          clarification_followup=followup, later_answer=self.later))

    def test_partial_and_malformed_edition_labels_are_rejected(self):
        for source_id in (None, "", " edition-a", 1):
            with self.subTest(source_id=source_id), self.assertRaisesRegex(ValueError, "one transcript edition"):
                evaluate_answer_proof(replace(self.proof, replies=(replace(self.r, source_id=source_id),)))

    def test_same_edition_can_resolve_and_prior_source_remains_external(self):
        self.assertEqual(evaluate_answer_proof(replace(self.proof, later_answer=self.later)), "answered_later")
        earlier = PriorReference("same_scope", replace(self.later, source_id="archive"))
        self.assertEqual(evaluate_answer_proof(replace(self.proof, prior_reference=earlier,
                                                      relation="prior_reference")), "reaffirmed_prior")

    def test_a_segment_finding_cannot_relabel_the_card_source(self):
        finding = Finding("f", 22, self.proof.evidence_refs, source_id="edition-a", kind="answer_mismatch")
        review = (Challenge("f", "Could this address questions?", "The reply only gives attendance.", "survived", 1),)
        self.assertEqual(publication_errors(finding, review, answer_proof=self.proof), [])
        for source_id in ("edition-b", ""):
            with self.subTest(source_id=source_id):
                errors = publication_errors(replace(finding, source_id=source_id), review, answer_proof=self.proof)
                self.assertIn("answer card transcript edition must match the finding", errors)
