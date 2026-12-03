from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, EvidenceSpan, PriorReference, evaluate_answer_proof


class PriorSpeakerTests(unittest.TestCase):
    def setUp(self):
        self.earlier = EvidenceSpan("turn:1", "Give new members a sample task first.", "guest")
        self.proof = AnswerProof(
            question=EvidenceSpan("turn:2", "How should new members start?", "host"),
            replies=(EvidenceSpan("turn:3", "I stand by the earlier recommendation.", "guest"),),
            expected="starting step", supplied="", relation="prior_reference", window="complete",
            prior_reference=PriorReference("same_scope", self.earlier), respondent_id="guest",
        )

    def test_someone_elses_or_unattributed_earlier_words_are_not_self_reaffirmation(self):
        for speaker in ("panelist", None):
            with self.subTest(speaker=speaker), self.assertRaisesRegex(ValueError, "prior excerpt"):
                evaluate_answer_proof(replace(
                    self.proof, prior_reference=PriorReference(
                        "same_scope", replace(self.earlier, speaker_id=speaker),
                    ),
                ))

    def test_same_speaker_and_scope_still_reaffirm(self):
        self.assertEqual(evaluate_answer_proof(self.proof), "reaffirmed_prior")

    def test_another_speakers_context_does_not_resolve_the_prior_reference(self):
        cross_speaker = PriorReference("related_scope", replace(self.earlier, speaker_id="panelist"))
        self.assertEqual(
            evaluate_answer_proof(replace(self.proof, prior_reference=cross_speaker)),
            "prior_reference_unresolved",
        )

    def test_legacy_and_source_gap_remain_distinct(self):
        legacy = replace(self.proof, respondent_id=None, prior_reference=PriorReference(
            "same_scope", replace(self.earlier, speaker_id=None),
        ))
        self.assertEqual(evaluate_answer_proof(legacy), "reaffirmed_prior")
        self.assertEqual(evaluate_answer_proof(replace(self.proof, window="source_gap")), "insufficient")
