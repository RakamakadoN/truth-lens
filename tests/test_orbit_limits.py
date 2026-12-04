import unittest

from truth_lens.orbit import ReplyLimit, Turn, assess_orbit


class OrbitLimitsTests(unittest.TestCase):
    def test_explicit_limit_neither_answers_nor_silently_ignores_deadline(self):
        r = assess_orbit(("deadline",), (Turn("a1", "reply", limits=(ReplyLimit("deadline", "declined"),)),),
                         "complete")
        self.assertEqual(r.label, "explicitly_limited")
        self.assertEqual(r.answered, ())
        self.assertEqual(r.unanswered, ("deadline",))
        self.assertEqual([(x.part, x.kind, x.span) for x in r.limit_spans], [("deadline", "declined", "a1")])

    def test_later_answer_can_resolve_and_preserves_initial_limit(self):
        turns = (Turn("a1", "reply", limits=(ReplyLimit("deadline", "uncertain"),)),
                 Turn("q2", "interviewer_reopens"), Turn("a2", "reply", ("deadline",)))
        for window, label in (("open", "open"), ("source_gap", "insufficient_evidence"),
                              ("complete", "answered_later")):
            with self.subTest(window=window):
                r = assess_orbit(("deadline",), turns, window)
                self.assertEqual(r.label, label)
                self.assertEqual(r.limit_spans[0].span, "a1")

    def test_partial_answer_keeps_explicit_limit_distinct_from_untouched_component(self):
        turns = (Turn("a1", "reply", ("scope",), (ReplyLimit("deadline", "declined"),)),)
        r = assess_orbit(("scope", "deadline", "cost"), turns, "complete")
        self.assertEqual(r.label, "partially_answered")
        self.assertEqual(r.unanswered, ("deadline", "cost"))
        self.assertEqual([x.part for x in r.limit_spans], ["deadline"])
        s = assess_orbit(("deadline", "cost"), (Turn("a2", "reply", limits=turns[0].limits),), "complete")
        self.assertNotEqual(s.label, "explicitly_limited")

    def test_only_respondent_can_explicitly_limit_a_known_part(self):
        for turn in (Turn("q2", "interviewer_reopens", limits=(ReplyLimit("deadline", "declined"),)),
                     Turn("a1", "reply", limits=(ReplyLimit("cost", "declined"),)),
                     Turn("a1", "reply", limits=(ReplyLimit("deadline", "guessed"),))):
            with self.subTest(turn=turn), self.assertRaisesRegex(ValueError, "explicit limit"):
                assess_orbit(("deadline",), (turn,), "complete")
