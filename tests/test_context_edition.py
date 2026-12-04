from dataclasses import replace
from datetime import datetime
import unittest

from truth_lens.contemporary import ContextItem, InterviewAnchor, TimeWindow, assess_context


def at(value):
    point = datetime.fromisoformat(value)
    return TimeWindow(point, point)


def day(date):
    return TimeWindow(datetime.fromisoformat(date + "T00:00:00+00:00"),
                      datetime.fromisoformat(date + "T23:59:59.999999+00:00"))


class ContextEditionTests(unittest.TestCase):
    def setUp(self):
        self.anchor = InterviewAnchor(at("2025-02-10T15:00:00+00:00"), "event log", "Town Hall")
        self.summary = ContextItem(
            "Provisional summary of an earlier building inspection",
            day("2025-01-08"), at("2025-02-10T14:00:00+00:00"),
            "local", "provisional edition", "building register",
        )

    def test_publication_of_summary_does_not_make_later_appendix_contemporaneous(self):
        appendix = replace(self.summary, claim="Itemized findings of the same inspection",
                           public_from=day("2025-04-02"), source="full edition")
        self.assertEqual(assess_context(self.anchor, self.summary).status, "contemporaneous")
        result = assess_context(self.anchor, appendix)
        self.assertEqual((result.status, result.occurrence, result.availability),
                         ("later_only", "by_interview", "after_interview"))

    def test_date_match_without_an_ordering_source_is_not_enough(self):
        uncertain = replace(self.summary, public_from=day("2025-02-10"))
        result = assess_context(self.anchor, uncertain)
        self.assertEqual((result.status, result.occurrence, result.availability),
                         ("uncertain", "by_interview", "overlap"))
