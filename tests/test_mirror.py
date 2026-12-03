import unittest
from dataclasses import replace

from truth_lens.gate import Challenge, Finding, publication_errors
from truth_lens.mirror import QuestionReview, TopicMove, question_review_errors


class MirrorTests(unittest.TestCase):
    def setUp(self):
        self.hard = QuestionReview(
            question_span="host:12", form="accountability",
            neutral_question="What caused the documented delay?",
        )
        self.leading = QuestionReview(
            question_span="host:14", form="loaded_premise",
            phrase="Why did you hide the results?",
            premise="The results were deliberately hidden",
            premise_status="unestablished",
            neutral_question="When were the results published, and why then?",
        )

    def test_hard_follow_up_is_not_a_directional_accusation(self):
        self.assertEqual(question_review_errors(self.hard), [])
        self.assertTrue(question_review_errors(replace(self.hard, premise="hidden")))

    def test_loaded_premise_needs_exact_phrase_and_unpackaging(self):
        self.assertEqual(question_review_errors(self.leading), [])
        for field in ("phrase", "premise", "neutral_question"):
            with self.subTest(field=field):
                self.assertTrue(question_review_errors(replace(self.leading, **{field: ""})))
        self.assertTrue(question_review_errors(replace(self.leading, premise_status="not_applicable")))

    def test_secondary_claim_in_a_quoted_question_is_not_a_host_assertion(self):
        quoted = replace(self.hard, form="neutral", neutral_question="")
        self.assertEqual(question_review_errors(quoted), [])

    def test_proposed_topic_shift_can_be_resisted(self):
        proposed = TopicMove("results", "resignation", "guest:11")
        record = replace(self.leading, move=proposed)
        self.assertEqual(question_review_errors(record), [])
        self.assertEqual(question_review_errors(replace(record, move=replace(
            proposed, uptake="resisted", response_span="guest:15",
        ))), [])
        self.assertTrue(question_review_errors(replace(record, move=replace(proposed, uptake="followed"))))
        self.assertTrue(question_review_errors(replace(record, move=replace(proposed, from_topic="resignation"))))

    def test_missing_context_does_not_establish_pressure(self):
        record = replace(self.leading, context_complete=False)
        self.assertTrue(question_review_errors(record))
        self.assertEqual(question_review_errors(QuestionReview("host:14", "unresolved", context_complete=False)), [])

    def test_gate_requires_critic_and_arbiter_for_mirror(self):
        finding = Finding("M1", 24, ("host:14",))
        good = Challenge("M1", "could be a direct challenge", "premise not established", "survived", 1)
        self.assertEqual(publication_errors(finding, (good,)), [])
        self.assertTrue(publication_errors(finding, ()))
        self.assertTrue(publication_errors(replace(finding, agent=21), (good,)))
