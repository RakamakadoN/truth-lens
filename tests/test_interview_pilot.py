import unittest

from truth_lens.orbit import Turn, assess_orbit
from truth_lens.salt import Interpretation, interpretation_errors


class InterviewPilot(unittest.TestCase):
    def test_comment_is_not_a_detour_and_later_answer_keeps_exact_spans(self):
        parts = ("best", "least")
        turns = (Turn("a-background", "reply"),
                 Turn("interviewer-comment", "interviewer_aside"),
                 Turn("a-explicit", "reply", ("best", "least")))
        result = assess_orbit(parts, turns, "complete")
        self.assertEqual(result.label, "answered_later")
        self.assertEqual(result.returns, ())
        self.assertEqual([(x.part, x.span) for x in result.answer_spans],
                         [("best", "a-explicit"), ("least", "a-explicit")])

    def test_same_topic_aside_does_not_erase_a_real_prior_break(self):
        turns = (Turn("a1", "reply"), Turn("break", "other_topic"),
                 Turn("aside", "interviewer_aside"), Turn("a2", "reply", ("best",)))
        result = assess_orbit(("best",), turns, "complete")
        self.assertEqual([(x.span, x.initiator) for x in result.returns], [("a2", "respondent")])
        self.assertEqual(result.answer_spans[0].span, "a2")

    def test_each_covered_part_retains_its_own_evidence(self):
        turns = (Turn("a1", "reply", ("best",)), Turn("a2", "reply", ("least",)))
        result = assess_orbit(("best", "least"), turns, "complete")
        self.assertEqual([(x.part, x.span) for x in result.answer_spans],
                         [("best", "a1"), ("least", "a2")])

    def test_salt_can_distinguish_research_plan_from_entire_career(self):
        reading = Interpretation("agent:04", "respondent", ("reading",), ("a-plan",),
                                 "qualified", ("scope_expansion",),
                                 "An early research plan, not the entire career path.")
        self.assertEqual(interpretation_errors(reading), [])
        inflated = Interpretation("agent:04", "respondent", ("reading",), ("a-plan",),
                                  "supported", ("scope_expansion",))
        self.assertIn("flagged reading cannot be marked supported", interpretation_errors(inflated))
