import unittest

from truth_lens.orbit import ReplyLimit, Turn, assess_orbit


class OrbitSpeakerTests(unittest.TestCase):
    def test_other_participant_cannot_supply_answer_or_limit(self):
        for turn in (Turn("b", "reply", ("course",), speaker_id="guest-b"),
                     Turn("b", "reply", limits=(ReplyLimit("course", "uncertain"),), speaker_id="guest-b"),
                     Turn("b", "reply", ("course",))):
            with self.subTest(turn=turn), self.assertRaisesRegex(ValueError, "declared respondent"):
                assess_orbit(("course",), (turn,), "complete", respondent_id="guest-a")

    def test_other_participant_does_not_consume_the_first_reply(self):
        turns = (Turn("b", "other_speaker", speaker_id="guest-b"),
                 Turn("a", "reply", ("course",), speaker_id="guest-a"))
        r = assess_orbit(("course",), turns, "complete", respondent_id="guest-a")
        self.assertEqual((r.label, r.first_reply, r.returns), ("answered_initially", "a", ()))

    def test_cospeaker_does_not_erase_a_topic_return(self):
        turns = (Turn("a1", "reply", speaker_id="guest-a"), Turn("off", "other_topic"),
                 Turn("b", "other_speaker", speaker_id="guest-b"),
                 Turn("a2", "reply", ("course",), speaker_id="guest-a"))
        r = assess_orbit(("course",), turns, "complete", respondent_id="guest-a")
        self.assertEqual(r.label, "answered_later")
        self.assertEqual([(s.span, s.initiator) for s in r.returns], [("a2", "respondent")])

    def test_other_participant_cannot_be_labeled_with_target_identity(self):
        t = Turn("a", "other_speaker", speaker_id="guest-a")
        with self.assertRaisesRegex(ValueError, "other speaker"):
            assess_orbit(("course",), (t,), "complete", respondent_id="guest-a")

    def test_mismatched_mentions_cannot_establish_return(self):
        t = Turn("b", "respondent_mention", speaker_id="guest-b")
        with self.assertRaisesRegex(ValueError, "declared respondent"):
            assess_orbit(("course",), (Turn("off", "other_topic"), t), "complete", respondent_id="guest-a")
