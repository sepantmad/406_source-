"""Simple assessment metrics without learner identity or persistence."""


def score_assessment(correct, incorrect, unanswered, penalty=0.0):
    """Return raw counts, accuracy, and net score for a validated assessment."""
    values = (correct, incorrect, unanswered)
    if any(isinstance(value, bool) or not isinstance(value, int) for value in values):
        raise TypeError("question counts must be integers")
    if any(value < 0 for value in values):
        raise ValueError("question counts cannot be negative")
    if isinstance(penalty, bool) or not isinstance(penalty, (int, float)):
        raise TypeError("penalty must be numeric")
    if penalty < 0:
        raise ValueError("penalty cannot be negative")
    total = sum(values)
    attempted = correct + incorrect
    return {
        "total": total,
        "attempted": attempted,
        "correct": correct,
        "incorrect": incorrect,
        "unanswered": unanswered,
        "accuracy": round(correct / attempted, 4) if attempted else None,
        "net_score": round(correct - incorrect * penalty, 4),
    }
