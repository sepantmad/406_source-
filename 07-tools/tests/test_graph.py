import unittest

from smart_study.graph import prerequisite_order


class PrerequisiteGraphTests(unittest.TestCase):
    def test_returns_prerequisite_first_order(self):
        order = prerequisite_order(
            ["limits", "functions", "derivatives"],
            [["functions", "limits"], ["limits", "derivatives"]],
        )
        self.assertEqual(order, ["functions", "limits", "derivatives"])

    def test_is_deterministic_for_independent_nodes(self):
        self.assertEqual(
            prerequisite_order(["z", "a", "m"], []),
            ["a", "m", "z"],
        )

    def test_rejects_cycle(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            prerequisite_order(["a", "b"], [["a", "b"], ["b", "a"]])

    def test_rejects_unknown_node(self):
        with self.assertRaises(ValueError):
            prerequisite_order(["a"], [["a", "b"]])

    def test_rejects_duplicate_nodes(self):
        with self.assertRaises(ValueError):
            prerequisite_order(["a", "a"], [])


if __name__ == "__main__":
    unittest.main()
