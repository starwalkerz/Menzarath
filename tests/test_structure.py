import unittest

from menzarath.structure import Node, Relation, Structure


def sample_structure():
    return Structure(
        root=Node(
            identifier="root",
            label="sentence",
            size=12,
            size_unit="words",
            children=(
                Node(
                    identifier="clause",
                    label="clause",
                    size=8,
                    size_unit="words",
                    children=(
                        Node(
                            identifier="phrase",
                            label="phrase",
                            size=3,
                            size_unit="words",
                        ),
                    ),
                ),
                Node(
                    identifier="second-clause",
                    label="clause",
                    size=4,
                    size_unit="words",
                ),
            ),
        ),
        relations=(
            Relation(
                source="clause",
                target="second-clause",
                relation_type="coordinates",
            ),
        ),
    )


class StructureTests(unittest.TestCase):
    def test_node_count(self):
        self.assertEqual(sample_structure().node_count(), 4)

    def test_depth(self):
        self.assertEqual(sample_structure().depth(), 3)

    def test_relation_count(self):
        self.assertEqual(sample_structure().relation_count(), 1)

    def test_nodes_per_level(self):
        self.assertEqual(
            sample_structure().nodes_per_level(),
            {1: 1, 2: 2, 3: 1},
        )

    def test_size_units(self):
        self.assertEqual(
            sample_structure().size_units(),
            ("words",),
        )

    def test_rejects_duplicate_identifiers(self):
        root = Node(
            identifier="root",
            label="root",
            size=1,
            size_unit="items",
            children=(
                Node(
                    identifier="duplicate",
                    label="first",
                    size=1,
                    size_unit="items",
                ),
                Node(
                    identifier="duplicate",
                    label="second",
                    size=1,
                    size_unit="items",
                ),
            ),
        )

        with self.assertRaises(ValueError):
            Structure(root)

    def test_rejects_missing_relation_endpoint(self):
        root = Node(
            identifier="root",
            label="root",
            size=1,
            size_unit="items",
        )

        with self.assertRaises(ValueError):
            Structure(
                root,
                (
                    Relation(
                        source="root",
                        target="missing",
                        relation_type="related",
                    ),
                ),
            )

    def test_rejects_negative_size(self):
        with self.assertRaises(ValueError):
            Node(
                identifier="root",
                label="root",
                size=-1,
                size_unit="items",
            )

    def test_rejects_invalid_child(self):
        with self.assertRaises(TypeError):
            Node(
                identifier="root",
                label="root",
                size=1,
                size_unit="items",
                children=("not a node",),
            )


if __name__ == "__main__":
    unittest.main()