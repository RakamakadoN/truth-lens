from dataclasses import replace
import unittest

from truth_lens.cross_border import CountryView, CrossBorderReview, cross_border_errors
from truth_lens.gate import Challenge, Finding, publication_errors


class CrossBorderExchangeTests(unittest.TestCase):
    def setUp(self):
        self.a = CountryView("A", "President", "documented", "Asks for safeguards.",
                             ("edition:a-reply",), response_coverage="on_record", exchange_ref="edition:a-reply")
        self.b = CountryView("B", "President", "documented", "Supports the project.",
                             ("ministry:later-summary",), response_coverage="source_gap", exchange_ref="edition:b-gap")
        self.review = CrossBorderReview(42, "Common proposal", "June 2025", (self.a, self.b))

    def test_documented_position_can_coexist_with_source_gap(self):
        self.assertEqual(cross_border_errors(self.review), [])
        self.assertEqual(self.review.evidence_refs, {
            "edition:a-reply", "ministry:later-summary", "edition:b-gap",
        })

    def test_marking_response_present_requires_citing_the_reply(self):
        b = replace(self.b, response_coverage="on_record")
        self.assertTrue(cross_border_errors(replace(self.review, positions=(self.a, b))))
        self.assertTrue(cross_border_errors(replace(self.review, positions=(self.a, replace(self.b, exchange_ref="")))))

    def test_not_asked_is_distinct_from_missing_audio_or_text(self):
        b = replace(self.b, basis="unknown", statement="", evidence=(),
                    response_coverage="not_asked", exchange_ref="edition:question-to-a")
        self.assertEqual(cross_border_errors(replace(self.review, positions=(self.a, b))), [])

    def test_finding_must_keep_the_gap_reference(self):
        review = Challenge("f", "is the response available", "the publisher marks a gap", "survived", 1)
        f = Finding("f", 42, ("edition:a-reply", "ministry:later-summary"), kind="cross_border")
        self.assertTrue(publication_errors(f, (review,), cross_border=self.review))
        f = replace(f, evidence=(*f.evidence, "edition:b-gap"))
        self.assertEqual(publication_errors(f, (review,), cross_border=self.review), [])
