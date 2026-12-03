from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, evaluate_answer_proof
from truth_lens.gate import Challenge, Finding, publication_errors


class AnswerProofTests(unittest.TestCase):
    def setUp(self):
        self.q = EvidenceSpan("q:1", "When will the bridge reopen?")
        self.a = EvidenceSpan("a:2", "The repair team has enough equipment.")
        self.p = AnswerProof(
            question=self.q, replies=(self.a,), expected="reopening date",
            supplied="equipment availability", relation="shifted", window="complete",
            gap="No date or time range was given.",
        )

    def test_adjacent_substitution_is_not_same_as_answer(self):
        self.assertEqual(evaluate_answer_proof(self.p), "answered_other_question")
        for x in (replace(self.p, supplied=""), replace(self.p, gap=""),
                  replace(self.p, supplied="Reopening date")):
            with self.subTest(x=x), self.assertRaises(ValueError):
                evaluate_answer_proof(x)

    def test_gap_and_open_window_do_not_support_final_omission(self):
        self.assertEqual(evaluate_answer_proof(replace(self.p, window="open")), "pending")
        self.assertEqual(evaluate_answer_proof(replace(self.p, window="source_gap")), "insufficient")
        self.assertEqual(evaluate_answer_proof(replace(self.p, replies=())), "insufficient")

    def test_later_specific_answer_supersedes_initial_shift(self):
        later = EvidenceSpan("a:4", "It is scheduled to reopen Monday.")
        self.assertEqual(evaluate_answer_proof(replace(self.p, later_answer=later)), "answered_later")

    def test_qualified_forecast_in_same_turn_overrides_initial_refusal(self):
        p = AnswerProof(
            EvidenceSpan("q:10", "Will the observatory open in the next year?"),
            (EvidenceSpan("a:11", "I would rather not predict it."),),
            "forecast within one year", "", "explicit_refusal", "complete",
            later_answer=EvidenceSpan("a:12", "I do not expect it to open in that year."),
            later_answer_timing="same_turn",
        )
        self.assertEqual(evaluate_answer_proof(p), "answered")
        self.assertEqual(p.evidence_refs, ("q:10", "a:11", "a:12"))
        self.assertEqual(evaluate_answer_proof(replace(p, window="source_gap")), "insufficient")
        self.assertEqual(evaluate_answer_proof(replace(p, later_answer_timing="later_turn")), "answered_later")
        with self.assertRaises(ValueError):
            evaluate_answer_proof(replace(p, later_answer=None))
        with self.assertRaises(ValueError):
            evaluate_answer_proof(replace(p, later_answer_timing="guess"))

    def test_limiting_comment_without_forecast_does_not_supersede_refusal(self):
        p = replace(self.p, relation="explicit_refusal", gap="", replies=(
            EvidenceSpan("a:2", "I would rather not predict it."),
            EvidenceSpan("a:3", "The operating costs are high."),
        ))
        self.assertEqual(evaluate_answer_proof(p), "explicit_refusal")

    def test_uncertainty_refusal_and_premise_correction_remain_distinct(self):
        for relation in ("explicit_uncertainty", "explicit_refusal", "premise_disputed"):
            with self.subTest(relation=relation):
                p = replace(self.p, relation=relation, supplied="", gap="")
                self.assertEqual(evaluate_answer_proof(p), relation)

    def test_short_direct_answer_does_not_owe_extra_practical_details(self):
        p = AnswerProof(EvidenceSpan("q:4", "Do you support it?"), (EvidenceSpan("a:5", "Yes."),),
                        "stated position", "support", "matched", "complete")
        self.assertEqual(evaluate_answer_proof(p), "answered")

    def test_publication_requires_a_mismatch_with_linked_source_spans(self):
        f = Finding("F", 5, ("q:1", "a:2"), kind="answer_mismatch")
        review = Challenge("F", "consider later answer", "checked and not found", "survived", 1)
        self.assertEqual(publication_errors(f, (review,), answer_proof=self.p), [])
        self.assertTrue(publication_errors(f, (review,)))
        self.assertTrue(publication_errors(replace(f, evidence=("q:1",)), (review,), answer_proof=self.p))
        self.assertTrue(publication_errors(f, (review,), answer_proof=replace(self.p, window="open")))
        self.assertTrue(publication_errors(f, (review,), answer_proof=replace(
            self.p, later_answer=EvidenceSpan("a:4", "Monday."),
        )))
