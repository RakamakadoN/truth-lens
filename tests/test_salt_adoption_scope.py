from dataclasses import replace
import unittest

from truth_lens.salt import Interpretation, interpretation_errors


class SaltAdoptionScopeTests(unittest.TestCase):
    def setUp(self):
        self.record = Interpretation("host", "guest", ("editorial:1",), ("guest:2",), "supported")
        self.speakers = {"editorial:1": "host", "host:2": "host", "guest:2": "guest", "guest:3": "guest"}

    def test_agreement_with_a_separate_statement_does_not_support_editorial_reading(self):
        for adoption in ({"guest:2": "host:2"}, {}, {"guest:2": " "}):
            with self.subTest(adoption=adoption):
                errors = interpretation_errors(
                    self.record, speaker_by_span=self.speakers, use_by_span={"guest:2": "explicit_adoption"},
                    adoption_by_span=adoption,
                )
                self.assertIn("no respondent evidence supporting the declared claim scope", errors)

    def test_same_proposition_and_independent_own_statement_are_controls(self):
        for use, adoption in (("explicit_adoption", {"guest:2": "editorial:1"}), ("own_statement", {})):
            with self.subTest(use=use):
                self.assertEqual(interpretation_errors(
                    self.record, speaker_by_span=self.speakers, use_by_span={"guest:2": use},
                    adoption_by_span=adoption,
                ), [])

    def test_a_report_and_an_unrelated_yes_do_not_add_up_to_adoption(self):
        record = replace(self.record, respondent_spans=("guest:2", "guest:3"))
        errors = interpretation_errors(
            record, speaker_by_span=self.speakers,
            use_by_span={"guest:2": "reported", "guest:3": "explicit_adoption"},
            adoption_by_span={"guest:3": "host:2"},
        )
        self.assertIn("no respondent evidence supporting the declared claim scope", errors)

    def test_opt_in_requires_speaker_and_quote_scope_annotations(self):
        errors = interpretation_errors(self.record, adoption_by_span={"guest:2": "editorial:1"})
        self.assertIn("quote-scope check requires both speaker and span-use maps", errors)
