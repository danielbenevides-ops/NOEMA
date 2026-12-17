"""Detect repeated failures within a single context."""


def needs_revision(history: list, action: str) -> bool:
    """Flag an action when both of its last two attempts failed.

    Supply chronological episodes from one context. Other actions do not
    count towards the streak or clear it. Only binary feedback is meaningful
    for the attempts used in this decision. The history is never modified.
    """
    if not isinstance(action, str):
        raise TypeError("action must be a string")

    failures = 0
    for episode in reversed(history):
        if episode.action != action:
            continue
        if episode.outcome == 1:
            return False
        if episode.outcome != 0:
            raise ValueError("revision requires binary outcomes (0 or 1)")
        failures += 1
        if failures == 2:
            return True
    return False
