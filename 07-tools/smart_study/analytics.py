"""Generic assessment analytics. Callers own and store all learner data privately."""

ERROR_CATEGORIES = (
    "concept", "recall", "method", "calculation", "reading", "time_management"
)


def summarize_attempts(attempts):
    """Summarize generic attempt records without retaining identifying information.

    Each record requires correct (bool), duration_seconds (non-negative number),
    and error_category (known category or None).
    """
    rows = list(attempts)
    if not rows:
        return {
            "attempts": 0, "correct": 0, "incorrect": 0,
            "accuracy": None, "mean_duration_seconds": None,
            "error_counts": {category: 0 for category in ERROR_CATEGORIES},
        }

    correct = 0
    durations = []
    errors = {category: 0 for category in ERROR_CATEGORIES}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise TypeError(f"attempt {index} must be a dictionary")
        if not isinstance(row.get("correct"), bool):
            raise TypeError(f"attempt {index}: correct must be boolean")
        duration = row.get("duration_seconds")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)):
            raise TypeError(f"attempt {index}: duration_seconds must be numeric")
        if duration < 0:
            raise ValueError(f"attempt {index}: duration_seconds cannot be negative")
        category = row.get("error_category")
        if category is not None and category not in ERROR_CATEGORIES:
            raise ValueError(f"attempt {index}: unknown error category")
        correct += int(row["correct"])
        durations.append(float(duration))
        if not row["correct"] and category is not None:
            errors[category] += 1

    total = len(rows)
    return {
        "attempts": total,
        "correct": correct,
        "incorrect": total - correct,
        "accuracy": round(correct / total, 4),
        "mean_duration_seconds": round(sum(durations) / total, 2),
        "error_counts": errors,
    }
