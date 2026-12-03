from dataclasses import replace
from datetime import datetime
import unittest

from truth_lens.contemporary import ContextItem, InterviewAnchor, TimeWindow, assess_context


def day(number):
    return TimeWindow(
        datetime.fromisoformat(f"2024-02-{number:02d}T00:00:00-06:00"),
        datetime.fromisoformat(f"2024-02-{number:02d}T23:59:59.999999-06:00"),
    )


class ReleaseContextTests(unittest.TestCase):
    def setUp(self):
        self.anchor = InterviewAnchor(day(1), "interview credits", "site", day(10))
        self.item = ContextItem("Sensor delivered", day(3), day(5), "local", "notice", "project")

    def test_intervening_event_is_public_by_release_but_not_contemporaneous(self):
        result = assess_context(self.anchor, self.item)
        self.assertEqual(result.status, "later_only")
        self.assertEqual(result.confirmed_by_release, "yes")

    def test_later_reporting_cannot_move_an_earlier_event_into_release_context(self):
        result = assess_context(self.anchor, replace(self.item, public_from=day(11)))
        self.assertEqual(result.confirmed_by_release, "no")

    def test_earlier_event_and_report_remain_valid_at_recording(self):
        item = replace(self.item, occurred=day(2), public_from=day(3))
        anchor = replace(self.anchor, recorded=day(4))
        result = assess_context(anchor, item)
        self.assertEqual((result.status, result.confirmed_by_release), ("contemporaneous", "yes"))

    def test_unknown_recording_is_not_replaced_by_release(self):
        result = assess_context(replace(self.anchor, recorded=None), self.item)
        self.assertEqual((result.status, result.confirmed_by_release), ("uncertain", "yes"))

    def test_same_day_no_exact_time_unknown_or_inconsistent_release(self):
        for release in (None, day(5)):
            with self.subTest(release=release):
                self.assertEqual(assess_context(replace(self.anchor, published=release), self.item).confirmed_by_release,
                                 "uncertain")
        impossible = replace(self.anchor, recorded=day(6), published=day(5))
        self.assertEqual(assess_context(impossible, self.item).confirmed_by_release, "uncertain")
