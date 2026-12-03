from dataclasses import replace
import unittest

from truth_lens.cross_border import CountryView, CrossBorderReview, Scenario, cross_border_errors
from truth_lens.gate import Challenge, Finding, publication_errors


class CrossBorderTests(unittest.TestCase):
    def setUp(self):
        self.a = CountryView("A", "Water ministry", "documented", "Seeks more regular summer supply.", ("a:1",))
        self.b = CountryView("B", "Energy ministry", "unknown")
        self.comparison = CrossBorderReview(42, "Shared river releases", "Spring 2025", (self.a, self.b))

    def test_unknown_actor_position_is_not_invented_or_equally_weighted(self):
        self.assertEqual(cross_border_errors(self.comparison), [])
        self.assertTrue(cross_border_errors(replace(self.comparison, positions=(
            self.a, replace(self.b, statement="Probably opposes it."),
        ))))
        self.assertTrue(cross_border_errors(replace(self.comparison, positions=(self.a,))))

    def test_official_position_needs_an_institution_and_reference(self):
        for bad in (replace(self.a, actor=""), replace(self.a, evidence=())):
            self.assertTrue(cross_border_errors(replace(self.comparison, positions=(bad, self.b))))

    def test_inferred_interest_is_not_a_documented_objective(self):
        h = CountryView("A", "Water ministry", "inferred", "May seek lower volatility.", ("a:1",),
                        alternative="The main concern could instead be maintenance.",
                        check="Review the published budget and agreement draft.")
        r = CrossBorderReview(43, "Shared river releases", "Spring 2025", (h,))
        self.assertEqual(cross_border_errors(r), [])
        self.assertTrue(cross_border_errors(replace(r, positions=(replace(h, alternative=""),))))

    def test_geopolitical_scenario_needs_baseline_trigger_mechanism_and_check(self):
        action = Scenario("Current bilateral agreement", "If a joint schedule is signed",
                          "Better coordination could reduce uncertainty", "Compare published schedules")
        r = replace(self.comparison, agent=44, scenario=action)
        self.assertEqual(cross_border_errors(r), [])
        self.assertTrue(cross_border_errors(replace(r, scenario=replace(action, trigger=""))))
        self.assertTrue(cross_border_errors(replace(self.comparison, scenario=action)))

    def test_review_gate_cannot_substitute_other_country_sources_or_skip_challenge(self):
        finding = Finding("f", 42, ("a:1",), kind="cross_border")
        critique = Challenge("f", "Who is represented?", "Government ministry, not public opinion", "survived", 1)
        self.assertEqual(publication_errors(finding, (critique,), cross_border=self.comparison), [])
        self.assertTrue(publication_errors(replace(finding, evidence=("different:1",)),
                                           (critique,), cross_border=self.comparison))
        self.assertTrue(publication_errors(finding, (critique,)))
        self.assertTrue(publication_errors(finding, (), cross_border=self.comparison))
