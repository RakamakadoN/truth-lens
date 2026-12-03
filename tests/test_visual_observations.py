from dataclasses import replace
import unittest

from truth_lens.gate import Challenge, Finding, publication_errors
from truth_lens.visual import VisualObservation, visual_errors


class VisualObservationTests(unittest.TestCase):
    def setUp(self):
        self.obs = VisualObservation(
            "episode-v1", "shot:5", "clip:05", "speaker-A",
            12000, 14600, "posture", "arms_crossed",
        )

    def test_visible_positions_do_not_score_character_or_honesty(self):
        self.assertEqual(visual_errors(self.obs), [])
        for word in ("closed_personality", "deceptive", "afraid"):
            self.assertTrue(visual_errors(replace(self.obs, feature=word)))
        self.assertTrue(visual_errors(replace(self.obs, category="face")))

    def test_occluded_or_offscreen_annotates_uncertainty_not_absence(self):
        for state in ("occluded", "offscreen", "unclear"):
            self.assertTrue(visual_errors(replace(self.obs, visibility=state)))
            self.assertEqual(visual_errors(replace(self.obs, feature="unknown", visibility=state)), [])

    def test_dont_infer_movement_across_edit(self):
        turn = replace(self.obs, category="head", feature="head_turn")
        self.assertTrue(visual_errors(replace(turn, crosses_cut=True)))
        self.assertTrue(visual_errors(replace(turn, end_ms=turn.start_ms)))
        self.assertEqual(visual_errors(turn), [])

    def test_invalid_or_missing_timecodes_and_reference_fail(self):
        self.assertTrue(visual_errors(replace(self.obs, start_ms=-1)))
        self.assertTrue(visual_errors(replace(self.obs, end_ms=10000)))
        self.assertTrue(visual_errors(replace(self.obs, evidence_ref="")))

    def test_agent_cannot_publish_without_visible_evidence_and_critical_review(self):
        finding = Finding("v1", 41, ("clip:05",), source_id="episode-v1", kind="visual_observation")
        review = Challenge("v1", "check crop", "hands and torso are visible", "survived", 1)
        self.assertEqual(publication_errors(finding, (review,), visual=self.obs), [])
        self.assertTrue(publication_errors(finding, (review,)))
        self.assertTrue(publication_errors(finding, (), visual=self.obs))
        self.assertTrue(publication_errors(replace(finding, source_id="other"), (review,), visual=self.obs))
        self.assertTrue(publication_errors(replace(finding, kind="general"), (review,), visual=self.obs))
