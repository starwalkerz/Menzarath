import unittest

from menzarath.analysis import analyze, classify_depth
from menzarath.structure import Node, Structure


class AnalysisTests(unittest.TestCase):
    def test_depth_categories(self):
        self.assertEqual(classify_depth(1), "1")
        self.assertEqual(classify_depth(2), "2")
        self.assertEqual(classify_depth(3), "3")
        self.assertEqual(classify_depth(4), "4+")
        self.assertEqual(classify_depth(12), "4+")

    def test_invalid_depth(self):
        with self.assertRaises(ValueError):
            classify_depth(0)

        with self.assertRaises(TypeError):
            classify_depth(True)

    def test_analysis(self):
        structure = Structure(
            Node(
                identifier="root",
                label="root",
                size=10,
                size_unit="items",
                children=(
                    Node(
                        identifier="child",
                        label="child",
                        size=4,
                        size_unit="items",
                    ),
                ),
            )
        )

        result = analyze(structure)

        self.assertEqual(result.depth, 2)
        self.assertEqual(result.depth_category, "2")
        self.assertEqual(result.node_count, 2)
        self.assertEqual(result.relation_count, 0)
        self.assertEqual(result.nodes_per_level, ((1, 1), (2, 1)))
        self.assertEqual(result.measurements[0].count, 2)
        self.assertEqual(result.measurements[0].mean, 7.0)


if __name__ == "__main__":
    unittest.main()