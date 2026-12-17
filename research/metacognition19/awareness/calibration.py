"""Estimate recent success rates from externally observed binary outcomes."""

from collections import OrderedDict, deque
from hashlib import blake2b


def _key(context: str) -> bytes:
    if not isinstance(context, str):
        raise TypeError("context must be a string")
    if not context.strip():
        raise ValueError("context cannot be blank")
    # Fixed-size keys bound retained memory even for long contexts.
    return blake2b(context.encode("utf-8"), digest_size=32).digest()


class Calibration:
    """Laplace-smoothed success frequency in a sliding window per context.

    Each instance belongs to one agent. Contexts should identify comparable
    predictions, including the action when different actions have distinct odds.
    Record verified outcomes only. A score of 0.5 also covers missing evidence.
    """

    def __init__(self, capacity: int = 128, window: int = 32):
        for name, value in (("capacity", capacity), ("window", window)):
            if type(value) is not int:
                raise TypeError(f"{name} must be an integer")
            if value < 1:
                raise ValueError(f"{name} must be positive")
        self._capacity = capacity
        self._window = window
        self._history: OrderedDict[bytes, deque[bool]] = OrderedDict()

    def predict(self, context: str) -> float:
        """Return the estimated success probability without changing history."""
        outcomes = self._history.get(_key(context))
        if not outcomes:
            return 0.5
        return (1 + sum(outcomes)) / (2 + len(outcomes))

    def update(self, context: str, success: bool) -> None:
        """Add one outcome, evicting the least recently updated context if full."""
        if type(success) is not bool:
            raise TypeError("success must be a bool")
        key = _key(context)
        if key in self._history:
            self._history.move_to_end(key)
        else:
            self._history[key] = deque(maxlen=self._window)
            if len(self._history) > self._capacity:
                self._history.popitem(last=False)
        self._history[key].append(success)

    def forget(self, context: str) -> None:
        """Remove all observations for a context, if present."""
        self._history.pop(_key(context), None)
