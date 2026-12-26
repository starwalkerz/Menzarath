import unittest

from menzarath.construction import Candidate, select_minimal


class ConstructionTests(unittest.TestCase):
    def setUp(self):
        self.candidates = [
            Candidate(
                identifier="original",
                expression="The original expression.",
                size=5,
                size_unit="words",
                preservation_score=1.0,
                source_identifier="source-1",
            ),
            Candidate(
                identifier="shorter",
                expression="Original expression.",
                size=2,
                size_unit="words",
                preservation_score=0.98,
                source_identifier="source-1",
            ),
            Candidate(
                identifier="too-short",
                expression="Original.",
                size=1,
                size_unit="words",
                preservation_score=0.5,
                source_identifier="source-1",
            ),
        ]

    def test_selects_smallest_eligible_candidate(self):
        result = select_minimal(
            source_identifier="source-1",
            candidates=self.candidates,
            preservation_threshold=0.95,
        )

        self.assertEqual(result.selected.identifier, "shorter")
        self.assertEqual(result.source_identifier, "source-1")
        self.assertEqual(result.eligible_candidates, 2)

    def test_default_threshold_requires_full_preservation(self):
        result = select_minimal(
            source_identifier="source-1",
            candidates=self.candidates,
        )

        self.assertEqual(result.selected.identifier, "original")

    def test_rejects_mixed_units_without_selection(self):
        candidates = self.candidates + [
            Candidate(
                identifier="milliseconds",
                expression="A movement",
                size=100,
                size_unit="milliseconds",
                preservation_score=1.0,
                source_identifier="source-1",
            ),
        ]

        with self.assertRaises(ValueError):
            select_minimal("source-1", candidates)

    def test_can_select_one_explicit_unit(self):
        candidates = self.candidates + [
            Candidate(
                identifier="milliseconds",
                expression="A movement",
                size=100,
                size_unit="milliseconds",
                preservation_score=1.0,
                source_identifier="source-1",
            ),
        ]

        result = select_minimal(
            "source-1",
            candidates,
            size_unit="words",
        )

        self.assertEqual(result.selected.identifier, "shorter")

    def test_rejects_wrong_source_identifier(self):
        with self.assertRaises(ValueError):
            select_minimal("other-source", self.candidates)

    def test_rejects_no_eligible_candidates(self):
        with self.assertRaises(ValueError):
            select_minimal(
                "source-1",
                self.candidates,
                preservation_threshold=1.0,
                size_unit="words",
            )

    def test_rejects_invalid_score(self):
        with self.assertRaises(ValueError):
            Candidate(
                identifier="bad",
                expression="bad",
                size=1,
                size_unit="words",
                preservation_score=1.5,
                source_identifier="source-1",
            )


if __name__ == "__main__":
    unittest.main()