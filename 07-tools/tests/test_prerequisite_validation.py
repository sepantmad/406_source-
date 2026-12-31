import unittest

from scripts.validate_prerequisite_graph import validate_rows


class PrerequisiteGraphValidationTests(unittest.TestCase):
    def setUp(self):
        self.topics = [{"topic_id": "A"}, {"topic_id": "B"}, {"topic_id": "C"}]

    def edge(self, prerequisite="A", dependent="B", relationship="required_skill",
             evidence="textbook page 12", status="verified", notes=""):
        return {
            "prerequisite_topic_id": prerequisite,
            "dependent_topic_id": dependent,
            "relationship_type": relationship,
            "evidence_source": evidence,
            "verification_status": status,
            "notes": notes,
        }

    def test_accepts_evidence_backed_acyclic_edge(self):
        self.assertEqual(validate_rows(self.topics, [self.edge()]), [])

    def test_verified_edge_requires_evidence(self):
        errors = validate_rows(self.topics, [self.edge(evidence="")])
        self.assertTrue(any("require evidence_source" in error for error in errors))

    def test_rejects_unknown_topic(self):
        errors = validate_rows(self.topics, [self.edge(prerequisite="UNKNOWN")])
        self.assertTrue(any("unknown topic ID" in error for error in errors))

    def test_rejects_cycle_in_verified_edges(self):
        errors = validate_rows(self.topics, [
            self.edge("A", "B"), self.edge("B", "A")
        ])
        self.assertTrue(any("cycle" in error for error in errors))

    def test_rejects_duplicate_edge(self):
        errors = validate_rows(self.topics, [self.edge(), self.edge()])
        self.assertTrue(any("duplicate prerequisite edge" in error for error in errors))

    def test_allows_proposed_edge_without_evidence(self):
        self.assertEqual(validate_rows(
            self.topics, [self.edge(evidence="", status="proposed")]
        ), [])

    def test_proposed_cycle_does_not_block_active_graph(self):
        self.assertEqual(validate_rows(self.topics, [
            self.edge("A", "B", status="proposed", evidence=""),
            self.edge("B", "A", status="proposed", evidence=""),
        ]), [])

    def test_rejected_cycle_does_not_block_active_graph(self):
        self.assertEqual(validate_rows(self.topics, [
            self.edge("A", "B", status="rejected", notes="No curriculum evidence"),
            self.edge("B", "A", status="rejected", notes="No curriculum evidence"),
        ]), [])

    def test_rejected_edge_requires_rationale(self):
        errors = validate_rows(self.topics, [
            self.edge(status="rejected", notes="")
        ])
        self.assertTrue(any("require a rationale" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
