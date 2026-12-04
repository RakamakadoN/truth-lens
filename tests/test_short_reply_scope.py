import unittest

from truth_lens.coverage import QuestionPart, assess_coverage


class ShortReplyScopeTests(unittest.TestCase):
    def test_frequency_answer_does_not_complete_a_separate_general_question(self):
        # Fictional prompt: Is reviewing work part of your method, and do you review it every day?
        # Fictional reply: Never daily; the method itself was not described.
        narrow = QuestionPart("daily-frequency", "answered", ("reply:frequency",))
        broad = QuestionPart("method", "omitted")
        coverage = assess_coverage((broad, narrow))
        self.assertEqual(coverage.label, "partial")
        self.assertEqual(coverage.answered, ("daily-frequency",))
        self.assertEqual(coverage.omitted, ("method",))

    def test_explicit_broad_reply_completes_the_two_parts_without_retagging_the_short_reply(self):
        narrow = QuestionPart("daily-frequency", "answered", ("reply:frequency",))
        broad = QuestionPart("method", "answered", ("reply:method",))
        coverage = assess_coverage((broad, narrow))
        self.assertEqual(coverage.label, "complete")
        self.assertEqual(coverage.answered, ("method", "daily-frequency"))
        self.assertFalse(coverage.omitted)
