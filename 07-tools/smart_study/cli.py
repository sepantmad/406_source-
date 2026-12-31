"""Offline command-line interface for generic Smart Study calculations.

Input is JSON on stdin; output is JSON on stdout. Nothing is saved or transmitted.
"""
import argparse
import json
import sys

from smart_study import (
    allocate_minutes,
    next_review_days,
    priority_score,
    score_assessment,
    summarize_attempts,
    prerequisite_order,
)


def execute(command, payload):
    if command == "priority":
        return {"priority": priority_score(**payload)}
    if command == "review":
        return {"days": next_review_days(**payload)}
    if command == "assessment":
        return score_assessment(**payload)
    if command == "plan":
        return {"allocations": allocate_minutes(
            payload["topics"],
            payload["total_minutes"],
            payload.get("minimum_block", 15),
            payload.get("block_size", 5),
        )}
    if command == "analytics":
        return summarize_attempts(payload["attempts"])
    if command == "prerequisites":
        return {"order": prerequisite_order(payload["nodes"], payload["edges"])}
    raise ValueError("unknown command")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline Smart Study calculator")
    parser.add_argument(
        "command",
        choices=("priority", "review", "assessment", "plan", "analytics", "prerequisites"),
    )
    args = parser.parse_args(argv)
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise ValueError("JSON input must be an object")
        result = execute(args.command, payload)
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        print(f"smart-study: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
