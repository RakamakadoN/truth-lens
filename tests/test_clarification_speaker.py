from dataclasses import replace
import unittest

from truth_lens.answer_proof import AnswerProof, ClarificationFollowup, EvidenceSpan, evaluate_answer_proof


class ClarificationSpeakerTests(unittest.TestCase):
    def setUp(self):
        def span(ref, quote, speaker, pos):
            return EvidenceSpan(ref, quote, speaker, pos, "synthetic-edition")

        self.proof = AnswerProof(
            span("q", "How did you measure turnout?", "host", 1),
            (span("ask", "Do you mean registration or attendance?", "guest", 2),),
            "method for measuring turnout", "", "clarification_requested", "complete",
            gap="Ambiguous meaning of turnout.", respondent_id="guest",
            clarification_followup=ClarificationFollowup(
                "same_scope", span("q2", "How was event attendance counted?", "guest", 3)
            ),
            later_answer=span("a", "We counted check-ins.", "guest", 4),
        )

    def test_guest_cannot_supply_the_interviewer_followup(self):
        with self.assertRaisesRegex(ValueError, "clarification follow-up cannot be attributed to the respondent"):
            evaluate_answer_proof(self.proof)

    def test_interviewer_followup_is_valid(self):
        followup = self.proof.clarification_followup
        tagged = replace(followup, question=replace(followup.question, speaker_id="host"))
        self.assertEqual(evaluate_answer_proof(replace(self.proof, clarification_followup=tagged)),
                         "answered_later")

    def test_unknown_followup_speaker_preserves_legacy_behavior(self):
        followup = self.proof.clarification_followup
        untagged = replace(followup, question=replace(followup.question, speaker_id=None))
        self.assertEqual(evaluate_answer_proof(replace(self.proof, clarification_followup=untagged)),
                         "answered_later")

    def test_noncanonical_followup_identity_cannot_bypass_attribution(self):
        followup = self.proof.clarification_followup
        for label in (" guest ", "", "   ", "host ", 1):
            with self.subTest(label=label):
                question = replace(followup.question, speaker_id=label)
                proof = replace(self.proof, clarification_followup=replace(followup, question=question))
                with self.assertRaisesRegex(ValueError, "canonical speaker"):
                    evaluate_answer_proof(proof)
