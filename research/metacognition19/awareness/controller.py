"""One controller per serial agent session. No execution or self-grading."""
import json
from collections import OrderedDict
from dataclasses import dataclass

from .attention import select
from .calibration import Calibration
from .memory import EpisodicMemory
from .reflection import needs_revision


@dataclass(frozen=True)
class Decision:
    context: str
    focus: tuple[str, ...]
    action: str
    confidence: float
    flagged: tuple[str, ...]
    review: bool


def key(context, action):
    return json.dumps([context, action], ensure_ascii=True)


class Controller:
    def __init__(self):
        self._memory = EpisodicMemory()
        self._scores = Calibration()
        self._keys = OrderedDict()
        self._pending = None

    def choose(self, context, signals):
        if self._pending is not None:
            raise RuntimeError("resolve the previous decision first")
        if not isinstance(context, str) or not context.strip() or len(context) > 256:
            raise ValueError("use a short context ID")
        if not isinstance(signals, dict) or not 1 <= len(signals) <= 256:
            raise ValueError("expected 1 to 256 proposals")
        focus = tuple(select(signals, 3))
        if any(not a.strip() or len(a) > 1024 for a in signals):
            raise ValueError("invalid action ID")
        history = self._memory.recall(context)
        flagged = tuple(a for a in focus if needs_revision(history, a))
        scores = {a: self._scores.predict(key(context, a)) for a in focus}
        # Repeated failures trigger a short-term penalty, not a permanent ban.
        # An independent reviewer must clear a fully flagged set.
        viable = [a for a in focus if a not in flagged or scores[a] >= .65]
        action = max(viable or focus, key=lambda a: scores[a] - .15 * (a in flagged))
        self._pending = Decision(context, focus, action, scores[action],
                                 flagged, len(flagged) == len(focus))
        return self._pending

    def propose(self, agent, directory, cycle, context):
        """Preserve the original propose API's ordering as salience."""
        if self._pending is not None:
            raise RuntimeError("resolve the previous decision first")
        rows = agent.propose(directory, cycle)
        if not rows:
            return None
        return self.choose(context, {a: 1/(i+1) for i, a in enumerate(rows)})

    def resolve(self, decision, success, *, reviewed=False):
        """Trusted evaluator supplies bool, or None to cancel without learning."""
        if decision is None or decision is not self._pending:
            raise ValueError("foreign, expired or duplicate decision")
        if success is not None:
            if decision.review and reviewed is not True:
                raise ValueError("external review required; cancel with None")
            if type(success) is not bool:
                raise TypeError("expected externally verified bool")
            c, a = decision.context, decision.action
            token = key(c, a)
            self._scores.update(token, success)
            self._keys[token] = c
            self._keys.move_to_end(token)
            if len(self._keys) > 128:
                self._keys.popitem(last=False)
            self._memory.remember(c, a, int(success))
        self._pending = None

    def forget(self, context):
        if self._pending is not None and self._pending.context == context:
            self._pending = None
        self._memory.forget(context)
        # Each action has a distinct calibration key. Remove even evicted episodes.
        for token, owner in list(self._keys.items()):
            if owner == context:
                self._scores.forget(token)
                del self._keys[token]
