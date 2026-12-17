"""Bounded in-process history of observations supplied by the agent."""

from collections import deque
from dataclasses import dataclass
from math import isfinite
from threading import Lock


@dataclass(frozen=True)
class Episode:
    context: str
    action: str
    outcome: float


def _check_context(context: str) -> None:
    if not isinstance(context, str):
        raise TypeError("context must be a string")


class EpisodicMemory:
    """Keep the last capacity observations globally, including repeated events.

    Context matching is exact. Forgetting removes local entries only. It
    cannot erase snapshots already returned to callers or external logs.
    """

    def __init__(self, capacity: int = 64):
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an integer")
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self._events = deque(maxlen=capacity)
        self._lock = Lock()

    def __len__(self) -> int:
        with self._lock:
            return len(self._events)

    def remember(self, context: str, action: str, outcome: float) -> None:
        """Record a finite outcome, evicting the oldest event when full."""
        _check_context(context)
        if not isinstance(action, str):
            raise TypeError("action must be a string")
        if isinstance(outcome, bool) or not isinstance(outcome, (int, float)):
            raise TypeError("outcome must be a number")
        value = float(outcome)
        if not isfinite(value):
            raise ValueError("outcome must be finite")
        with self._lock:
            self._events.append(Episode(context, action, value))

    def recall(self, context: str) -> list[Episode]:
        """Return a chronological snapshot, oldest first."""
        _check_context(context)
        with self._lock:
            return [e for e in self._events if e.context == context]

    def forget(self, context: str) -> int:
        """Remove all matching events and return the number removed."""
        _check_context(context)
        with self._lock:
            old = self._events
            self._events = deque(
                (e for e in old if e.context != context), maxlen=old.maxlen
            )
            return len(old) - len(self._events)
