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
