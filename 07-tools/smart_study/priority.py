"""Deterministic topic prioritization without user-specific state."""

WEIGHTS = {
    "exam_weight": 0.30,
    "prerequisite_value": 0.15,
    "weakness": 0.25,
    "score_gain": 0.20,
    "time_efficiency": 0.10,
}
FIELDS = tuple(WEIGHTS)


def priority_score(**signals: float) -> float:
    """Return a 0–5 weighted priority score from five 0–5 signals."""
    missing = set(FIELDS) - set(signals)
    extra = set(signals) - set(FIELDS)
    if missing or extra:
        raise ValueError(
            f"Expected exactly {FIELDS}; missing={sorted(missing)}, extra={sorted(extra)}"
        )

    total = 0.0
    for field, weight in WEIGHTS.items():
        value = signals[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{field} must be numeric")
        if not 0 <= value <= 5:
            raise ValueError(f"{field} must be between 0 and 5")
        total += float(value) * weight
    return round(total, 3)
