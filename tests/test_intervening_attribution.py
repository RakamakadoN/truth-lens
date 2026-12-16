"""Synthetic paired attribution regressions; no semantic inference."""
import unittest

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, evaluate_answer_proof


def verdict(speaker, scope="same_scope"):
    p = AnswerProof(
        question=EvidenceSpan("q", "When does it open?", "host"),
        replies=(EvidenceSpan("a", "It is a library.", "guest"),),
        expected="opening date", supplied="building use", relation="shifted",
        gap="No date.", window="complete", respondent_id="guest",
        later_question=EvidenceSpan("q2", "What date?", speaker),
        later_answer=EvidenceSpan("a2", "On Friday.", "guest"),
        later_answer_scope=scope,
    )
    return evaluate_answer_proof(p)


class InterveningAttribution(unittest.TestCase):
    def test_interviewer_and_legacy(self):
        for speaker in ("host", None):
            self.assertEqual(verdict(speaker), "answered_later")

    def test_interviewer_does_not_override_scope(self):
        self.assertEqual(verdict("host", "related_scope"), "answered_other_question")

    def test_no_respondent_as_interviewer(self):
        for speaker in ("guest", " guest ", "  ", " host", 7):
            with self.subTest(speaker=speaker), self.assertRaises(ValueError):
                verdict(speaker)
