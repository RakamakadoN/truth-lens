import unittest

from truth_lens.sampling import QuestionEntry, TopicCoverage, audit_sampling


class TopicSamplingTests(unittest.TestCase):
    def test_equal_totals_can_hide_a_completely_uncovered_topic(self):
        def row(uid, topic, selected):
            return QuestionEntry(uid, "analyzed" if selected else "not_selected",
                                 "" if selected else "outside sample", topic)
        skewed = audit_sampling("edition", (
            row("a", "urban", True), row("b", "urban", True),
            row("c", "rural", False), row("d", "rural", False),
        ), inventory_complete=True)
        balanced = audit_sampling("edition", (
            row("a", "urban", True), row("b", "urban", False),
            row("c", "rural", True), row("d", "rural", False),
        ), inventory_complete=True)
        self.assertEqual((skewed.listed, skewed.analyzed), (balanced.listed, balanced.analyzed))
        self.assertEqual(skewed.by_topic, (TopicCoverage("urban", 2, 2), TopicCoverage("rural", 2, 0)))
        self.assertEqual(balanced.by_topic, (TopicCoverage("urban", 2, 1), TopicCoverage("rural", 2, 1)))
        self.assertEqual(balanced.permitted_scope, "sample")

    def test_unknown_topics_remain_visible_and_do_not_change_inventory_scope(self):
        report = audit_sampling("edition", (
            QuestionEntry("known", "analyzed", topic="  energy "),
            QuestionEntry("gap", "source_gap", "clipped"),
            QuestionEntry("unlabeled", "analyzed", topic=" "),
        ), inventory_complete=False)
        self.assertEqual(report.by_topic, (TopicCoverage("energy", 1, 1), TopicCoverage(None, 2, 1)))
        self.assertEqual(sum(t.listed for t in report.by_topic), report.listed)
        self.assertEqual(sum(t.analyzed for t in report.by_topic), report.analyzed)
        self.assertEqual(report.permitted_scope, "sample")
