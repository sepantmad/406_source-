import unittest

from smart_study.analytics import summarize_attempts
from smart_study.assessment import score_assessment
from smart_study.planner import allocate_minutes
from smart_study.graph import prerequisite_order


class PrerequisiteGraphTests(unittest.TestCase):
    def test_deterministic_prerequisite_order(self):
        self.assertEqual(
            prerequisite_order(
                ["derivatives", "functions", "limits"],
                [["functions", "limits"], ["limits", "derivatives"]],
            ),
            ["functions", "limits", "derivatives"],
        )

    def test_rejects_cycle(self):
        with self.assertRaises(ValueError):
            prerequisite_order(["a", "b"], [["a", "b"], ["b", "a"]])

    def test_rejects_unknown_node(self):
        with self.assertRaises(ValueError):
            prerequisite_order(["a"], [["a", "missing"]])



SIGNALS = {
    "exam_weight": 5,
    "prerequisite_value": 4,
    "weakness": 5,
    "score_gain": 4,
    "time_efficiency": 3,
}


class ExtendedEngineTests(unittest.TestCase):
    def test_assessment_metrics(self):
        result = score_assessment(6, 2, 2, penalty=0.25)
        self.assertEqual(result["total"], 10)
        self.assertEqual(result["accuracy"], 0.75)
        self.assertEqual(result["net_score"], 5.5)

    def test_empty_assessment_accuracy_is_unknown(self):
        self.assertIsNone(score_assessment(0, 0, 0)["accuracy"])

    def test_assessment_rejects_negative_counts(self):
        with self.assertRaises(ValueError):
            score_assessment(1, -1, 0)

    def test_analytics(self):
        result = summarize_attempts([
            {"correct": True, "duration_seconds": 30, "error_category": None},
            {"correct": False, "duration_seconds": 60, "error_category": "concept"},
        ])
        self.assertEqual(result["accuracy"], 0.5)
        self.assertEqual(result["mean_duration_seconds"], 45)
        self.assertEqual(result["error_counts"]["concept"], 1)

    def test_empty_analytics(self):
        self.assertIsNone(summarize_attempts([])["accuracy"])

    def test_analytics_rejects_unknown_error_category(self):
        with self.assertRaises(ValueError):
            summarize_attempts([
                {"correct": False, "duration_seconds": 10, "error_category": "guess"}
            ])

    def test_planner_respects_budget_and_priority(self):
        topics = [
            {"id": "lower", **{**SIGNALS, "weakness": 1}},
            {"id": "higher", **SIGNALS},
        ]
        result = allocate_minutes(topics, 60)
        self.assertEqual(sum(item["minutes"] for item in result), 60)
        self.assertEqual(result[0]["topic_id"], "higher")
        self.assertGreater(result[0]["minutes"], result[1]["minutes"])

    def test_planner_rejects_duplicate_ids(self):
        with self.assertRaises(ValueError):
            allocate_minutes([{"id": "x", **SIGNALS}, {"id": "x", **SIGNALS}], 30)

    def test_planner_does_not_force_all_budget_when_scores_zero(self):
        zero = {key: 0 for key in SIGNALS}
        result = allocate_minutes([{"id": "x", **zero}], 30)
        self.assertEqual(result[0]["minutes"], 15)


if __name__ == "__main__":
    unittest.main()
