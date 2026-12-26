import json
import math
import unittest

from menzarath.results import to_json, to_primitive
from menzarath.structure import Node, Structure


class ResultSerializationTests(unittest.TestCase):
    def test_serializes_dataclass(self):
        structure = Structure(
            Node(
                identifier="root",
                label="root",
                size=1,
                size_unit="items",
            )
        )

        primitive = to_primitive(structure)

        self.assertEqual(primitive["root"]["identifier"], "root")
        self.assertEqual(primitive["root"]["size"], 1.0)

    def test_serializes_deterministically(self):
        first = to_json({"b": 2, "a": 1})
        second = to_json({"a": 1, "b": 2})

        self.assertEqual(first, second)

    def test_pretty_output(self):
        result = to_json({"ok": True}, pretty=True)

        self.assertIn("\n", result)
        self.assertEqual(json.loads(result), {"ok": True})

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            to_json({"value": math.nan})

    def test_rejects_non_string_object_keys(self):
        with self.assertRaises(TypeError):
            to_json({1: "value"})


if __name__ == "__main__":
    unittest.main()