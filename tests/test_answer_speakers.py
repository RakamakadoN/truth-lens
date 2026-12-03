from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, ClarificationFollowup, EvidenceSpan, evaluate_answer_proof


class AnswerSpeakerTests(unittest.TestCase):
    def setUp(self):
        self.question = EvidenceSpan("turn:1", "What day does the exhibition open?", speaker_id="host")
        self.pause = EvidenceSpan("turn:2", "I need to check my notes.", speaker_id="guest")
        self.valid = EvidenceSpan("turn:4", "Saturday.", speaker_id="guest")
        self.proof = AnswerProof(
            question=self.question, replies=(self.pause,), expected="opening day",
            supplied="", relation="explicit_uncertainty", window="complete",
            respondent_id="guest", later_answer=self.valid,
        )

    def test_tagged_guest_can_resolve_and_missing_window_remains_insufficient(self):
        self.assertEqual(evaluate_answer_proof(self.proof), "answered_later")
        self.assertEqual(evaluate_answer_proof(replace(self.proof, window="source_gap")), "insufficient")

    def test_specific_words_from_the_host_or_unknown_speaker_do_not_resolve(self):
        for speaker in ("host", None):
            with self.subTest(speaker=speaker), self.assertRaisesRegex(ValueError, "respondent"):
                evaluate_answer_proof(replace(self.proof, later_answer=replace(self.valid, speaker_id=speaker)))

    def test_a_direct_reply_must_have_the_declared_speaker_too(self):
        p = replace(self.proof, later_answer=None, relation="matched", supplied="Saturday",
                    replies=(replace(self.valid, speaker_id="host"),))
        with self.assertRaisesRegex(ValueError, "respondent"):
            evaluate_answer_proof(p)
        self.assertEqual(evaluate_answer_proof(replace(p, replies=(self.valid,))), "answered")

    def test_known_speaker_does_not_override_a_changed_question(self):
        p = replace(
            self.proof, relation="clarification_requested", gap="Opening day or booking day?",
            later_answer=None,
            clarification_followup=ClarificationFollowup(
                "changed_scope", EvidenceSpan("turn:3", "When does booking open?", speaker_id="host")
            ),
        )
        self.assertEqual(evaluate_answer_proof(p), "clarification_rescoped")
        with self.assertRaisesRegex(ValueError, "same-scope"):
            evaluate_answer_proof(replace(p, later_answer=self.valid))

    def test_unlabelled_legacy_inputs_keep_their_previous_behavior(self):
        p = replace(self.proof, respondent_id=None, replies=(replace(self.pause, speaker_id=None),),
                    later_answer=replace(self.valid, speaker_id=None))
        self.assertEqual(evaluate_answer_proof(p), "answered_later")
