# Prerequisite graph data contract

## Purpose

This file defines how prerequisite relationships may be recorded. It does not assert that any relationship exists in the curriculum. The graph remains empty until a relationship has a traceable source and review status.

## CSV schema

`prerequisite-graph.csv` uses these columns, in order:

1. `prerequisite_topic_id`: stable ID of the prerequisite topic.
2. `dependent_topic_id`: stable ID of the topic that depends on it.
3. `relationship_type`: one of `curriculum_sequence`, `required_skill`, or `conceptual`.
4. `evidence_source`: exact book/page, official curriculum statement, or documented pedagogical rationale.
5. `verification_status`: `proposed`, `verified`, or `rejected`.
6. `notes`: concise context, ambiguity, or reviewer explanation.

## Rules

- Edge direction is prerequisite → dependent.
- Both IDs must exist in `topic-catalog.csv`.
- Duplicate edges, self-dependencies, and cycles among verified edges are invalid.
- A `verified` edge must have a non-empty evidence source.
- A `proposed` edge may be recorded for later review but must not drive learner planning as a confirmed dependency.
- `rejected` edges are retained for audit only and must include the reason in `notes`.
- Proposed and rejected edges do not participate in active graph ordering or cycle checks.
- Never infer prerequisite links merely because topics appear consecutively in a book.
- Do not add personal weakness, mastery, scores, or learner-specific dependencies to this public file.

## Validation

Run from `07-tools`:

```bash
python -m scripts.validate_prerequisite_graph
python -m unittest discover -s tests -v
```

The validator checks topic IDs, relationship/status values, evidence for verified edges, rationale for rejected edges, duplicates, self-dependencies, and cycles in the verified graph. It does not decide whether educational evidence is persuasive; human review remains required.
