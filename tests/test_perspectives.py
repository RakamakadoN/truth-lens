from dataclasses import replace
import unittest

from truth_lens.gate import Challenge, Finding, publication_errors
from truth_lens.perspectives import Perspective, perspective_errors, PERSPECTIVES


class PerspectiveTests(unittest.TestCase):
    def test_six_roles_are_distinct_and_reviewed(self):
        self.assertEqual(set(PERSPECTIVES), set(range(26, 32)))
        self.assertEqual(len(set(PERSPECTIVES.values())), 6)
        review = Challenge("f", "check the evidence", "evidence cited", "survived", 1)
        for agent in PERSPECTIVES:
            with self.subTest(agent=agent):
                finding = Finding("f", agent, ("turn:1",))
                self.assertEqual(publication_errors(finding, (review,)), [])
                self.assertTrue(publication_errors(finding, ()))
        self.assertTrue(publication_errors(Finding("f", 21, ("turn:1",)), (review,)))

    def test_ordinary_viewer_records_a_question_not_public_opinion(self):
        p = Perspective(27, "open_question", "When will the plan start?", ("turn:2",))
        self.assertEqual(perspective_errors(p), [])
        self.assertTrue(perspective_errors(replace(p, evidence=())))

    def test_hypothesis_needs_an_alternative_and_disconfirming_check(self):
        p = Perspective(
            28, "hypothesis", "The premise may depend on funding rather than authority.",
            ("turn:3",), assumptions=("Approval does not release funds.",),
            alternative="Both actions were taken together.", verification="Read the signed resolution.",
        )
        self.assertEqual(perspective_errors(p), [])
        self.assertTrue(perspective_errors(replace(p, alternative="")))
        self.assertTrue(perspective_errors(replace(p, verification="")))
        self.assertTrue(perspective_errors(replace(p, assumptions=("",))))

    def test_consequences_are_conditional_and_have_a_baseline_and_horizon(self):
        p = Perspective(
            31, "scenario", "Flood warnings could reach residents earlier.",
            ("turn:3",), assumptions=("The council funds the program.",),
            alternative="No approval; the existing service continues.",
            verification="Compare delivery times for the next two alerts.",
            affected="Residents in the service area", horizon="Next flood season",
            mechanism="A funded warning service can issue earlier notices.",
        )
        self.assertEqual(perspective_errors(p), [])
        for field in ("affected", "horizon", "mechanism", "alternative"):
            with self.subTest(field=field):
                self.assertTrue(perspective_errors(replace(p, **{field: ""})))

    def test_observation_does_not_accept_scenario_assumptions_as_evidence(self):
        p = Perspective(26, "observation", "The council vote is still pending.",
                        ("turn:1",), assumptions=("The proposal passes.",))
        self.assertTrue(perspective_errors(p))
