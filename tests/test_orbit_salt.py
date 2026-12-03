import unittest

from truth_lens.orbit import Turn, assess_orbit
from truth_lens.salt import Interpretation, interpretation_errors
from truth_lens.gate import Finding, Challenge, publication_errors


class OrbitTests(unittest.TestCase):
    def test_first_nonanswer_is_not_final(self):
        result = assess_orbit(("date",), (Turn("a1", "reply"),), "open")
        self.assertEqual(result.label, "open")
        self.assertEqual(result.unanswered, ("date",))

    def test_first_complete_answer_is_still_provisional_until_end(self):
        turns = (Turn("a1", "reply", ("date",)),)
        self.assertEqual(assess_orbit(("date",), turns, "open").label, "open")
        self.assertEqual(assess_orbit(("date",), turns, "complete").label, "answered_initially")

    def test_respondent_returns_and_answers_without_a_new_question(self):
        turns = (Turn("a1", "reply"), Turn("b1", "other_topic"), Turn("a2", "reply", ("date",)))
        r = assess_orbit(("date",), turns, "complete")
        self.assertEqual(r.label, "answered_later")
        self.assertEqual([(s.span, s.initiator) for s in r.returns], [("a2", "respondent")])

    def test_interviewer_reasks_but_mention_does_not_count_as_answer(self):
        turns = (Turn("a1", "reply"), Turn("q2", "interviewer_reopens"), Turn("a2", "respondent_mention"))
        r = assess_orbit(("date",), turns, "complete")
        self.assertEqual(r.label, "returned_without_answer")
        self.assertEqual(r.returns[0].initiator, "interviewer")
        self.assertEqual(r.answered, ())

    def test_later_reply_covers_only_one_part_and_gap_blocks_final_label(self):
        turns = (Turn("a1", "reply"), Turn("b1", "other_topic"), Turn("a2", "reply", ("date",)))
        self.assertEqual(assess_orbit(("date", "cost"), turns, "complete").label, "partially_answered")
        r = assess_orbit(("date", "cost"), turns, "source_gap")
        self.assertEqual(r.label, "insufficient_evidence")
        self.assertEqual(r.answered, ("date",))

    def test_closed_exchange_with_no_return(self):
        turns = (Turn("a1", "reply"), Turn("b1", "other_topic"))
        self.assertEqual(assess_orbit(("date",), turns, "complete").label, "not_answered_in_observed_exchange")

    def test_split_reply_can_close_original_question_after_a_return(self):
        turns = (Turn("a1", "reply", ("date",)), Turn("b1", "other_topic"),
                 Turn("q2", "interviewer_reopens"), Turn("a2", "reply", ("cost",)))
        r = assess_orbit(("date", "cost"), turns, "complete")
        self.assertEqual(r.label, "answered_later")
        self.assertEqual(r.answered, ("date", "cost"))
        self.assertEqual([(x.span, x.initiator) for x in r.returns], [("q2", "interviewer")])

    def test_respondent_can_return_without_answering(self):
        turns = (Turn("a1", "reply"), Turn("b1", "other_topic"), Turn("a2", "respondent_mention"))
        r = assess_orbit(("date",), turns, "complete")
        self.assertEqual(r.label, "returned_without_answer")
        self.assertEqual(r.returns[0].initiator, "respondent")

    def test_unrelated_turn_cannot_supply_an_answer_or_unknown_component(self):
        for turn in (Turn("a2", "other_topic", ("date",)), Turn("a2", "reply", ("cost",))):
            with self.subTest(turn=turn), self.assertRaises(ValueError):
                assess_orbit(("date",), (turn,), "complete")


class SaltTests(unittest.TestCase):
    def test_supported_requires_the_respondents_words(self):
        self.assertTrue(interpretation_errors(Interpretation("interviewer:q2", "speaker", ("q2",), (), "supported")))
        self.assertFalse(interpretation_errors(Interpretation("interviewer:q2", "speaker", ("q2",), ("a1",), "supported")))

    def test_dropped_qualifier_cannot_be_recorded_as_supported(self):
        record = Interpretation("agent:04", "speaker", ("f1",), ("a2",), "supported",
                                ("dropped_qualification",), "Conditional wording")
        self.assertIn("flagged reading cannot be marked supported", interpretation_errors(record))

    def test_alternative_is_required_for_a_challenge(self):
        base = ("agent:07", "speaker", ("f2",), ("a3",), "qualified", ("certainty_inflation",))
        self.assertTrue(interpretation_errors(Interpretation(*base)))
        self.assertFalse(interpretation_errors(Interpretation(*base, "Possibility, not prediction.")))

    def test_no_source_can_abstain_not_assert_motive(self):
        self.assertFalse(interpretation_errors(Interpretation("agent:08", "speaker", ("f3",), (), "unresolved")))
        self.assertTrue(interpretation_errors(Interpretation("agent:08", "speaker", ("f3",), ("a4",), "guessed_intent")))

    def test_new_roles_can_submit_findings_but_critic_stays_separate(self):
        r = (Challenge("F", "objection", "response", "survived", 1),)
        for agent in (22, 23):
            self.assertEqual(publication_errors(Finding("F", agent, ("s",)), r), [])
        self.assertIn("invalid finding identity", publication_errors(Finding("F", 21, ("s",)), r))
