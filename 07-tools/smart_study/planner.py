"""Deterministic time-budget allocation; no learner state or persistence."""

from .priority import FIELDS, priority_score


def allocate_minutes(topics, total_minutes, minimum_block=15, block_size=5):
    """Allocate a finite study budget by priority using discrete time blocks.

    Each topic is a mapping with a unique id and the five priority signals.
    Returns allocations in descending priority order. Remaining minutes may be
    unused when the budget cannot satisfy minimum blocks.
    """
    if isinstance(total_minutes, bool) or not isinstance(total_minutes, int):
        raise TypeError("total_minutes must be an integer")
    if isinstance(minimum_block, bool) or not isinstance(minimum_block, int):
        raise TypeError("minimum_block must be an integer")
    if isinstance(block_size, bool) or not isinstance(block_size, int):
        raise TypeError("block_size must be an integer")
    if total_minutes < 0 or minimum_block <= 0 or block_size <= 0:
        raise ValueError("minutes must be non-negative and block sizes positive")
    if minimum_block % block_size:
        raise ValueError("minimum_block must be a multiple of block_size")

    prepared = []
    seen = set()
    for topic in topics:
        if not isinstance(topic, dict) or not isinstance(topic.get("id"), str) or not topic["id"]:
            raise ValueError("each topic needs a non-empty string id")
        if topic["id"] in seen:
            raise ValueError("topic ids must be unique")
        seen.add(topic["id"])
        signals = {field: topic[field] for field in FIELDS if field in topic}
        score = priority_score(**signals)
        prepared.append((topic["id"], score))

    prepared.sort(key=lambda item: (-item[1], item[0]))
    allocations = {topic_id: 0 for topic_id, _ in prepared}
    remaining = total_minutes
    for topic_id, _ in prepared:
        if remaining < minimum_block:
            break
        allocations[topic_id] = minimum_block
        remaining -= minimum_block

    # Distribute remaining blocks proportionally by priority, deterministically.
    while remaining >= block_size and prepared:
        eligible = [(topic_id, score) for topic_id, score in prepared if score > 0]
        if not eligible:
            break
        topic_id, _ = max(
            eligible,
            key=lambda item: (item[1] / (allocations[item[0]] + block_size), item[1], item[0]),
        )
        allocations[topic_id] += block_size
        remaining -= block_size

    return [
        {"topic_id": topic_id, "priority": score, "minutes": allocations[topic_id]}
        for topic_id, score in prepared if allocations[topic_id] > 0
    ]
