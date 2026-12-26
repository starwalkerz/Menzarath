import unittest

from menzarath.adapters import structure_from_mapping


class AdapterTests(unittest.TestCase):
    def test_builds_structure_from_mapping(self):
        structure = structure_from_mapping({
            "root": {
                "identifier": "root",
                "label": "utterance",
                "size": 2,
                "size_unit": "seconds",
                "children": [
                    {
                        "identifier": "event-1",
                        "label": "movement",
                        "size": 1,
                        "size_unit": "seconds",
                    },
                ],
            },
            "relations": [
                {
                    "source": "root",
                    "target": "event-1",
                    "relation_type": "contains",
                },
            ],
        })

        self.assertEqual(structure.node_count(), 2)
        self.assertEqual(structure.relation_count(), 1)
        self.assertEqual(structure.depth(), 2)

    def test_requires_root(self):
        with self.assertRaises(ValueError):
            structure_from_mapping({})

    def test_rejects_missing_node_field(self):
        with self.assertRaises(ValueError):
            structure_from_mapping({
                "root": {
                    "identifier": "root",
                    "label": "root",
                },
            })

    def test_rejects_invalid_relations(self):
        with self.assertRaises(TypeError):
            structure_from_mapping({
                "root": {
                    "identifier": "root",
                    "label": "root",
                    "size": 1,
                    "size_unit": "items",
                },
                "relations": "not a list",
            })


if __name__ == "__main__":
    unittest.main()