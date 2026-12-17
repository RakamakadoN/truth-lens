import unittest
from truth_lens.answer_proof import AnswerProof, EvidenceSpan, evaluate_answer_proof


class DistinctReplyEvidence(unittest.TestCase):
    def proof(self, reply_ref):
        return AnswerProof(
            EvidenceSpan("seg1", "When?", "host"),
            (EvidenceSpan(reply_ref, "Tomorrow.", "guest"),),
            "date", "tomorrow", "matched", "complete", respondent_id="guest",
        )

    def test_distinct(self):
        self.assertEqual(evaluate_answer_proof(self.proof("seg2")), "answered")

    def test_same_segment_with_padding(self):
        with self.assertRaisesRegex(ValueError, "distinct segment"):
            evaluate_answer_proof(self.proof(" seg1 "))
