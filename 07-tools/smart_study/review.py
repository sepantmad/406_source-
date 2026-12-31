"""Simple configurable spaced-retrieval interval helper."""


def next_review_days(success_streak: int, confidence: float) -> int:
    """Suggest a review interval in days; incorrect answers reset the streak."""
    if isinstance(success_streak, bool) or not isinstance(success_streak, int):
        raise TypeError("success_streak must be an integer")
    if success_streak < 0:
        raise ValueError("success_streak cannot be negative")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise TypeError("confidence must be numeric")
    if not 0 <= confidence <= 1:
        raise ValueError("confidence must be between 0 and 1")

    intervals = (1, 2, 4, 7, 14, 30)
    days = intervals[min(success_streak, len(intervals) - 1)]
    if confidence < 0.5:
        days = max(1, days // 2)
    elif confidence >= 0.85:
        days = min(45, round(days * 1.25))
    return days
