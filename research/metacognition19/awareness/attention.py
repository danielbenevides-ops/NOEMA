"""Select a bounded, reproducible focus from signal saliences."""

from heapq import nsmallest


def select(signals: dict[str, float], limit: int = 3) -> list[str]:
    """Return up to limit names by decreasing salience, then Unicode name.

    Zero is a valid score. Validate all inputs even when the budget is zero.
    Use O(min(limit, len(signals))) auxiliary space for selection.
    """
    if not isinstance(signals, dict):
        raise TypeError("signals must be a dictionary")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")
    if limit < 0:
        raise ValueError("limit must be nonnegative")

    for name, score in signals.items():
        if not isinstance(name, str):
            raise TypeError("signal names must be strings")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise TypeError("salience must be numeric")
        if not 0 <= score <= 1:
            raise ValueError("salience must be finite and in [0, 1]")

    return nsmallest(limit, signals, key=lambda name: (-signals[name], name))
