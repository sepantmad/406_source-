import unittest

from smart_study import next_review_days, priority_score


class PriorityTests(unittest.TestCase):
    def test_weighted_score(self):
        self.assertEqual(priority_score(
            exam_weight=5, prerequisite_value=5, weakness=5,
            score_gain=5, time_efficiency=5,
        ), 5.0)

    def test_rejects_missing_signal(self):
        with self.assertRaises(ValueError):
            priority_score(exam_weight=5)

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            priority_score(
                exam_weight=6, prerequisite_value=1, weakness=1,
                score_gain=1, time_efficiency=1,
            )


class ReviewTests(unittest.TestCase):
    def test_interval_progression(self):
        self.assertEqual(next_review_days(0, 0.7), 1)
        self.assertEqual(next_review_days(2, 0.7), 4)

    def test_low_confidence_shortens_interval(self):
        self.assertEqual(next_review_days(3, 0.2), 3)


if __name__ == "__main__":
    unittest.main()
