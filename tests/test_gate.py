import unittest
from truth_lens.gate import Finding, Challenge, publication_errors

class GateTests(unittest.TestCase):
    def setUp(self):
        self.f = Finding("F1", 10, ("source:1",))
        self.r = Challenge("F1", "check scope", "scope verified", "survived", 1)

    def test_reviewed(self):
        self.assertEqual(publication_errors(self.f, (self.r,)), [])

    def test_no_review(self):
        self.assertTrue(publication_errors(self.f, ()))

    def test_no_evidence(self):
        self.assertTrue(publication_errors(Finding("F1", 10, ()), (self.r,)))

    def test_unresolved(self):
        self.assertTrue(publication_errors(self.f, (Challenge("F1", "scope", "unknown", "unresolved", 1),)))

    def test_wrong_finding(self):
        self.assertTrue(publication_errors(self.f, (Challenge("F2", "scope", "verified", "survived", 1),)))

    def test_revision_requires_review(self):
        self.assertTrue(publication_errors(self.f, (Challenge("F1", "scope", "changed", "revised", 1),)))

if __name__ == "__main__":
    unittest.main()
