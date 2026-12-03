from dataclasses import replace
import unittest

from truth_lens.gate import Challenge, Finding, publication_errors
from truth_lens.perspectives import INTERPRETIVE_PERSPECTIVES, Perspective, perspective_errors


class LanguageAndLivedContextTests(unittest.TestCase):
    def hypothesis(self, agent):
        return Perspective(agent, "hypothesis", "One possible reading", ("q:1", "a:2"),
                           assumptions=("The nearby contrast matters.",),
                           alternative="It is an ordinary transition.",
                           verification="Check nearby turns and the original edition.",
                           excerpt="Для начала рассмотрим это.", scope="This published exchange")

    def test_seven_new_roles_enter_the_same_review_gate(self):
        self.assertEqual(set(INTERPRETIVE_PERSPECTIVES), set(range(34, 41)))
        for agent in INTERPRETIVE_PERSPECTIVES:
            f = Finding(f"F{agent}", agent, ("source:1",))
            r = Challenge(f.id, "check wording", "compare with original", "survived", 1)
            self.assertEqual(publication_errors(f, (r,)), [])
            self.assertTrue(publication_errors(f, ()))

    def test_language_and_philology_require_original_excerpt_and_context(self):
        for agent in (34, 35):
            p = replace(self.hypothesis(agent), language="ru")
            self.assertEqual(perspective_errors(p), [])
            self.assertTrue(perspective_errors(replace(p, excerpt="")))
            self.assertTrue(perspective_errors(replace(p, language="")))

    def test_subtext_and_hints_cannot_be_declared_observed_private_intent(self):
        for agent in (36, 37):
            p = self.hypothesis(agent)
            self.assertEqual(perspective_errors(p), [])
            self.assertTrue(perspective_errors(replace(p, kind="observation", assumptions=())))
            self.assertTrue(perspective_errors(replace(p, alternative="")))
            self.assertTrue(perspective_errors(replace(p, excerpt="")))

    def test_cultural_inference_needs_context_outside_the_quote(self):
        p = self.hypothesis(38)
        self.assertTrue(perspective_errors(p))
        grounded = replace(p, context_evidence=("archive:1", "oral-history:2"))
        self.assertEqual(perspective_errors(grounded), [])
        self.assertTrue(perspective_errors(replace(grounded, scope="")))
        self.assertTrue(perspective_errors(replace(grounded, context_evidence=("archive:1", "archive:1"))))

    def test_wellbeing_and_family_scenarios_need_scope_and_practical_path(self):
        for agent in (39, 40):
            p = replace(self.hypothesis(agent), kind="scenario", affected="Households with children",
                        horizon="Next semester", mechanism="Travel time may fall if the bus runs.")
            self.assertEqual(perspective_errors(p), [])
            self.assertTrue(perspective_errors(replace(p, mechanism="")))
            self.assertTrue(perspective_errors(replace(p, scope="")))
