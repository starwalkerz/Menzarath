import json
import unittest
from io import StringIO

from menzarath.cli import process_line, run_jsonl


class CLITests(unittest.TestCase):
    def test_analyze_request(self):
        request = {
            "op": "analyze",
            "structure": {
                "root": {
                    "identifier": "root",
                    "label": "sentence",
                    "size": 4,
                    "size_unit": "words",
                    "children": [
                        {
                            "identifier": "child",
                            "label": "phrase",
                            "size": 2,
                            "size_unit": "words",
                        }
                    ],
                }
            },
        }

        response = json.loads(process_line(json.dumps(request)))

        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["depth"], 2)
        self.assertEqual(response["result"]["node_count"], 2)

    def test_invalid_request_returns_error(self):
        response = json.loads(process_line('{"op":"unknown"}'))

        self.assertFalse(response["ok"])
        self.assertEqual(
            response["error"]["type"],
            "ValueError",
        )

    def test_invalid_json_returns_error(self):
        response = json.loads(process_line("{invalid"))

        self.assertFalse(response["ok"])
        self.assertEqual(
            response["error"]["type"],
            "JSONDecodeError",
        )

    def test_jsonl_processes_multiple_lines(self):
        input_stream = StringIO(
            '{"op":"unknown"}\n'
            '{"op":"unknown"}\n'
        )
        output_stream = StringIO()

        status = run_jsonl(input_stream, output_stream)

        self.assertEqual(status, 0)

        lines = output_stream.getvalue().splitlines()

        self.assertEqual(len(lines), 2)
        self.assertFalse(json.loads(lines[0])["ok"])
        self.assertFalse(json.loads(lines[1])["ok"])


if __name__ == "__main__":
    unittest.main()