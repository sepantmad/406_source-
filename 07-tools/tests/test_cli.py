import io
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

from smart_study.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, command, payload):
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO(json.dumps(payload))):
            with redirect_stdout(output):
                code = main([command])
        return code, json.loads(output.getvalue())

    def test_priority_command(self):
        code, result = self.run_cli("priority", {
            "exam_weight": 5, "prerequisite_value": 5, "weakness": 5,
            "score_gain": 5, "time_efficiency": 5,
        })
        self.assertEqual(code, 0)
        self.assertEqual(result["priority"], 5.0)

    def test_review_command(self):
        code, result = self.run_cli("review", {"success_streak": 3, "confidence": 0.9})
        self.assertEqual(code, 0)
        self.assertEqual(result, {"days": 9})

    def test_assessment_command(self):
        code, result = self.run_cli("assessment", {
            "correct": 8, "incorrect": 2, "unanswered": 0, "penalty": 0.25
        })
        self.assertEqual(code, 0)
        self.assertEqual(result["net_score"], 7.5)
        self.assertEqual(result["accuracy"], 0.8)

    def test_plan_command(self):
        code, result = self.run_cli("plan", {
            "total_minutes": 30,
            "topics": [{
                "id": "algebra", "exam_weight": 5, "prerequisite_value": 5,
                "weakness": 5, "score_gain": 5, "time_efficiency": 5,
            }]
        })
        self.assertEqual(code, 0)
        self.assertEqual(result["allocations"][0]["topic_id"], "algebra")
        self.assertEqual(result["allocations"][0]["minutes"], 30)

    def test_analytics_command(self):
        code, result = self.run_cli("analytics", {"attempts": [
            {"correct": True, "duration_seconds": 30, "error_category": None},
            {"correct": False, "duration_seconds": 60, "error_category": "concept"},
        ]})
        self.assertEqual(code, 0)
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(result["accuracy"], 0.5)
        self.assertEqual(result["error_counts"]["concept"], 1)

    def test_prerequisite_command(self):
        code, result = self.run_cli("prerequisites", {
            "nodes": ["functions", "limits", "derivatives"],
            "edges": [["functions", "limits"], ["limits", "derivatives"]],
        })
        self.assertEqual(code, 0)
        self.assertEqual(result["order"], ["functions", "limits", "derivatives"])

    def test_invalid_input_returns_error_code(self):
        errors = io.StringIO()
        with patch("sys.stdin", io.StringIO(
            '{"correct":-1,"incorrect":0,"unanswered":0}'
        )):
            with redirect_stdout(io.StringIO()), redirect_stderr(errors):
                code = main(["assessment"])
        self.assertEqual(code, 2)
        self.assertIn("cannot be negative", errors.getvalue())

    def test_non_object_json_returns_error_code(self):
        errors = io.StringIO()
        with patch("sys.stdin", io.StringIO("[]")):
            with redirect_stdout(io.StringIO()), redirect_stderr(errors):
                code = main(["assessment"])
        self.assertEqual(code, 2)
        self.assertIn("JSON input must be an object", errors.getvalue())

    def test_invalid_json_returns_error_code(self):
        errors = io.StringIO()
        with patch("sys.stdin", io.StringIO("{")):
            with redirect_stdout(io.StringIO()), redirect_stderr(errors):
                code = main(["assessment"])
        self.assertEqual(code, 2)
        self.assertIn("smart-study:", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
