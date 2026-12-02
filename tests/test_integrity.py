import unittest
from truth_lens.integrity import Evidence, Review, fingerprint, validate

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.e = (Evidence("E1", "https://example.org", "original"),)
        self.r = (Review(fingerprint("claim", self.e), "objection", "response", "survived", 1),)

    def test_valid(self):
        self.assertEqual(validate("claim", self.e, self.r), [])

    def test_changed_claim(self):
        self.assertIn("stale review", validate("changed", self.e, self.r))

    def test_changed_evidence(self):
        self.assertIn("stale review", validate("claim", (Evidence("E1", "https://example.org", "changed"),), self.r))

    def test_duplicate(self):
        self.assertIn("duplicate evidence ID", validate("claim", self.e * 2, self.r))

    def test_missing_review(self):
        self.assertIn("missing review", validate("claim", self.e, ()))

    def test_unresolved(self):
        r = Review(fingerprint("claim", self.e), "objection", "response", "unresolved", 1)
        self.assertTrue(validate("claim", self.e, (r,)))
