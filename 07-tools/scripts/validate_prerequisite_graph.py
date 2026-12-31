"""Validate evidence-backed prerequisite edges against the public topic catalog."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "03-topic-maps/topic-catalog.csv"
GRAPH = ROOT / "03-topic-maps/prerequisite-graph.csv"
ALLOWED_RELATIONSHIPS = {"curriculum_sequence", "required_skill", "conceptual"}
ALLOWED_STATUSES = {"proposed", "verified", "rejected"}
FIELDS = [
    "prerequisite_topic_id", "dependent_topic_id", "relationship_type",
    "evidence_source", "verification_status", "notes",
]


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS and path == GRAPH:
            raise ValueError("prerequisite graph CSV columns do not match the specification")
        return list(reader)


def validate_rows(topics, edges):
    errors = []
    known = {row["topic_id"] for row in topics}
    seen = set()
    verified_edges = []
    for line, edge in enumerate(edges, start=2):
        prerequisite = edge.get("prerequisite_topic_id", "").strip()
        dependent = edge.get("dependent_topic_id", "").strip()
        relation = edge.get("relationship_type", "").strip()
        evidence = edge.get("evidence_source", "").strip()
        status = edge.get("verification_status", "").strip()
        notes = edge.get("notes", "").strip()
        key = (prerequisite, dependent)
        if not prerequisite or not dependent:
            errors.append(f"line {line}: both topic IDs are required")
        if key in seen:
            errors.append(f"line {line}: duplicate prerequisite edge {key}")
        seen.add(key)
        if prerequisite not in known or dependent not in known:
            errors.append(f"line {line}: edge references an unknown topic ID")
        if prerequisite and prerequisite == dependent:
            errors.append(f"line {line}: self-dependency is not allowed")
        if relation not in ALLOWED_RELATIONSHIPS:
            errors.append(f"line {line}: unsupported relationship_type {relation!r}")
        if status not in ALLOWED_STATUSES:
            errors.append(f"line {line}: unsupported verification_status {status!r}")
        if status == "verified" and not evidence:
            errors.append(f"line {line}: verified edges require evidence_source")
        if status == "rejected" and not notes:
            errors.append(f"line {line}: rejected edges require a rationale in notes")
        # Only verified edges form the active dependency graph. Proposed and
        # rejected rows are retained for review/audit, not learner planning.
        if status == "verified" and prerequisite in known and dependent in known:
            verified_edges.append((prerequisite, dependent))

    if not errors:
        from smart_study.graph import prerequisite_order
        try:
            prerequisite_order(sorted(known), verified_edges)
        except ValueError as exc:
            errors.append(str(exc))
    return errors


def validate(catalog_path=CATALOG, graph_path=GRAPH):
    topics = read_csv(catalog_path)
    edges = read_csv(graph_path)
    errors = []
    topic_ids = [row.get("topic_id", "") for row in topics]
    if any(not topic_id for topic_id in topic_ids):
        errors.append("topic catalog contains an empty topic_id")
    if len(topic_ids) != len(set(topic_ids)):
        errors.append("topic catalog contains duplicate topic_id values")
    if errors:
        return errors
    return validate_rows(topics, edges)


def main():
    try:
        errors = validate()
    except (OSError, ValueError, csv.Error) as exc:
        print(f"prerequisite graph: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("Prerequisite graph validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
