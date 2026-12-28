import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from print_results import basic_metric


def result(identifier, success, calls=1):
    return {
        "id": identifier,
        "message": "Success." if success else "Failure.",
        "count_dict": {
            "success_turn_num": int(success), "total_turn_num": 1,
            "correct_call_num": calls if success else 0, "total_call_num": calls,
        },
        "resp_eval": None,
    }


class ResultTests(unittest.TestCase):
    def report(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.jsonl"
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            output = io.StringIO()
            with redirect_stdout(output):
                basic_metric(str(path))
            return output.getvalue()

    def test_partial_run_uses_observed_counts(self):
        report = self.report([result("Hotel-1", True), result("Hotel-2", False),
                              result("Cross-1", False), result("Cross-2", False)])
        self.assertIn("Domain Success Rate: {'Hotel': 50.0, 'Cross': 0.0}", report)
        self.assertIn("Overall Success Rate: 25.0", report)
        self.assertIn("Overall Call Accuracy: 25.0", report)

    def test_no_calls(self):
        report = self.report([result("Hotel-1", False, calls=0)])
        self.assertIn("Overall Call Accuracy: 0", report)

    def test_full_run(self):
        rows = [result(f"{name}-{i}", i % 2 == 0)
                for name in ("Hotel", "Flight", "Attraction", "Car", "Cross")
                for i in range(400 if name == "Cross" else 150)]
        report = self.report(rows)
        self.assertIn("Overall Success Rate: 50.0", report)
        self.assertIn("Overall Call Accuracy: 50.0", report)
