from dataclasses import replace
from datetime import datetime
import unittest

from truth_lens.contemporary import ContextItem, InterviewAnchor, TimeWindow, assess_context
from truth_lens.gate import Challenge, Finding, publication_errors


def window(start, end=None):
    return TimeWindow(datetime.fromisoformat(start), datetime.fromisoformat(end or start))


class ContemporaryTests(unittest.TestCase):
    def setUp(self):
        self.anchor = InterviewAnchor(
            window("2025-03-03T09:00:00+05:00"), source="recording-log", location="Pavlodar",
        )
        self.item = ContextItem(
            "Baseline report", window("2025-03-02T09:00:00+05:00"),
            window("2025-03-03T03:00:00+00:00"), "local", "dated-release", "local-area-source",
        )

    def test_available_at_recording_across_time_zones(self):
        self.assertEqual(assess_context(self.anchor, self.item).status, "contemporaneous")
        self.assertEqual(assess_context(self.anchor, self.item).availability, "by_interview")

    def test_later_revision_cannot_represent_what_was_public_then(self):
        later = replace(self.item, public_from=window("2025-03-03T10:00:00+05:00"))
        result = assess_context(self.anchor, later)
        self.assertEqual((result.status, result.occurrence, result.availability),
                         ("later_only", "by_interview", "after_interview"))

    def test_planned_event_differs_from_its_earlier_announcement(self):
        future = replace(self.item, occurred=window("2025-03-04T09:00:00+05:00"))
        self.assertEqual(assess_context(self.anchor, future).status, "later_only")
        self.assertEqual(assess_context(self.anchor, future).availability, "by_interview")

    def test_date_without_time_cannot_resolve_same_day_order(self):
        coarse = replace(self.anchor, recorded=window(
            "2025-03-03T00:00:00+05:00", "2025-03-03T23:59:59.999999+05:00",
        ))
        self.assertEqual(assess_context(coarse, self.item).availability, "overlap")
        self.assertEqual(assess_context(coarse, self.item).status, "uncertain")

    def test_missing_recording_or_geographic_link_does_not_pass(self):
        self.assertEqual(assess_context(replace(self.anchor, recorded=None), self.item).status, "uncertain")
        self.assertEqual(assess_context(replace(self.anchor, location=""), self.item).status, "uncertain")
        self.assertEqual(assess_context(self.anchor, replace(self.item, area_source="")).status, "uncertain")
        self.assertEqual(assess_context(self.anchor, replace(self.item, area_relation="unrelated")).status,
                         "out_of_scope")

    def test_other_region_requires_a_documented_connection(self):
        linked = replace(self.item, area_relation="connected", area_source="joint-policy-source")
        self.assertEqual(assess_context(self.anchor, linked).status, "contemporaneous")

    def test_no_guessed_timezone_or_inverted_window(self):
        for start, end in (("2025-03-03T09:00:00", None),
                           ("2025-03-03T09:00:00+05:00", "2025-03-03T08:00:00+05:00")):
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                window(start, end)

    def test_agent_25_still_needs_independent_review(self):
        f = Finding("C1", 25, ("dated-release",))
        self.assertEqual(publication_errors(f, (Challenge("C1", "check date", "confirmed", "survived", 1),)), [])
        self.assertTrue(publication_errors(f, ()))
