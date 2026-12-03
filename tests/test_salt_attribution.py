from dataclasses import replace
import unittest

from truth_lens.salt import Interpretation, interpretation_errors


class SaltAttributionTests(unittest.TestCase):
    def setUp(self):
        self.record = Interpretation("host", "guest", ("editor:1",), ("narrator:2",), "supported")
        self.speakers = {"editor:1": "host", "narrator:2": "announcer", "guest:3": "guest"}

    def test_editorial_words_do_not_support_an_attributed_guest_claim(self):
        self.assertTrue(interpretation_errors(self.record, speaker_by_span=self.speakers))

    def test_guest_evidence_can_support_a_bounded_reading(self):
        verified = replace(self.record, respondent_spans=("guest:3",))
        self.assertEqual(interpretation_errors(verified, speaker_by_span=self.speakers), [])

    def test_unknown_ownership_does_not_pass_as_evidence(self):
        unknown = replace(self.record, respondent_spans=("unknown:4",))
        self.assertTrue(interpretation_errors(unknown, speaker_by_span=self.speakers))
        self.assertEqual(interpretation_errors(replace(unknown, status="unresolved", respondent_spans=()),
                                               speaker_by_span=self.speakers), [])

    def test_quote_inside_guest_turn_is_not_the_guests_position(self):
        quote = replace(self.record, respondent_spans=("guest:3",))
        self.assertTrue(interpretation_errors(quote, speaker_by_span=self.speakers,
            use_by_span={"guest:3": "reported"}))
        self.assertEqual(interpretation_errors(replace(quote, claim_scope="reported_statement"),
            speaker_by_span=self.speakers, use_by_span={"guest:3": "reported"}), [])

    def test_explicit_adoption_and_own_statement_are_controls(self):
        quote = replace(self.record, respondent_spans=("guest:3",))
        for use in ("own_statement", "explicit_adoption"):
            with self.subTest(use=use):
                self.assertEqual(interpretation_errors(quote, speaker_by_span=self.speakers,
                    use_by_span={"guest:3": use}), [])

    def test_unknown_quote_scope_does_not_pass(self):
        quote = replace(self.record, respondent_spans=("guest:3",))
        for mapping in ({}, {"guest:3": "unclear"}):
            self.assertTrue(interpretation_errors(quote, speaker_by_span=self.speakers,
                use_by_span=mapping))
        reported = replace(quote, claim_scope="reported_statement")
        self.assertTrue(interpretation_errors(reported, speaker_by_span=self.speakers))
        self.assertTrue(interpretation_errors(reported,
            use_by_span={"guest:3": "reported"}))

    def test_explicit_adoption_is_separate_from_bare_quote(self):
        quote = replace(self.record, respondent_spans=("guest:3", "guest:4"))
        speakers = self.speakers | {"guest:4": "guest"}
        self.assertEqual(interpretation_errors(quote, speaker_by_span=speakers,
            use_by_span={"guest:3": "reported", "guest:4": "explicit_adoption"}), [])
