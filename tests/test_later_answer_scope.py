from dataclasses import replace
import unittest

from truth_lens.answer_proof import (
    AnswerProof, ClarificationFollowup, EvidenceSpan, evaluate_answer_proof,
)
from truth_lens.gate import Challenge, Finding, publication_errors


class LaterAnswerScopeTests(unittest.TestCase):
    def setUp(self):
        self.proof = AnswerProof(
            EvidenceSpan("q", "What reason did the designer give at the launch?", "host", 1),
            (EvidenceSpan("r", "I did not hear the designer at the launch.", "guest", 2),),
            "reason the designer gave at the launch", "", "explicit_uncertainty", "complete",
            respondent_id="guest", later_answer_timing="same_turn",
            later_answer=EvidenceSpan("context", "At rehearsal she mentioned a deadline.", "guest", 3),
        )

    def mark(self, proof, scope):
        return replace(proof, later_answer_scope=scope)

    def test_related_context_does_not_settle_explicit_uncertainty(self):
        p = self.mark(self.proof, "related_scope")
        self.assertEqual(evaluate_answer_proof(p), "explicit_uncertainty")
        self.assertEqual(p.evidence_refs, ("q", "r", "context"))
        self.assertEqual(evaluate_answer_proof(replace(p, window="source_gap")), "insufficient")

    def test_actual_same_scope_reply_can_resolve(self):
        p = self.mark(replace(self.proof, later_answer=EvidenceSpan(
            "answer", "I checked my notes: at launch she said there was a deadline.", "guest", 3,
        )), "same_scope")
        self.assertEqual(evaluate_answer_proof(p), "answered")
        self.assertEqual(evaluate_answer_proof(replace(p, later_answer_timing="later_turn")),
                         "answered_later")

    def test_related_context_still_needs_coverage_and_citation_for_mismatch(self):
        p = self.mark(replace(self.proof, relation="shifted", supplied="rehearsal discussion",
                              gap="No reason from the launch was given."), "related_scope")
        self.assertEqual(evaluate_answer_proof(replace(p, window="open")), "pending")
        f = Finding("F", 5, p.evidence_refs, kind="answer_mismatch")
        review = Challenge("F", "Does this establish the launch reason?", "Only rehearsal.", "survived", 1)
        self.assertEqual(publication_errors(f, (review,), answer_proof=p), [])
        self.assertTrue(publication_errors(replace(f, evidence=("q", "r")), (review,), answer_proof=p))

    def test_related_context_does_not_resolve_a_clarification(self):
        p = self.mark(replace(
            self.proof, relation="clarification_requested", gap="launch or rehearsal",
            later_answer_timing="later_turn",
            clarification_followup=ClarificationFollowup(
                "same_scope", EvidenceSpan("follow-up", "I am asking about the launch.", "host", 3),
            ),
            later_answer=replace(self.proof.later_answer, source_position=4),
        ), "related_scope")
        self.assertEqual(evaluate_answer_proof(p), "clarification_unresolved")


    def test_scope_annotation_must_be_recognized_and_supported_by_an_excerpt(self):
        for p in (
            self.mark(self.proof, "unsupported"),
            self.mark(replace(self.proof, later_answer=None, later_answer_timing="later_turn"),
                      "related_scope"),
        ):
            with self.subTest(p=p), self.assertRaisesRegex(ValueError, "later answer scope"):
                evaluate_answer_proof(p)
