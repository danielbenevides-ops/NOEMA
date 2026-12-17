"""Trusted driver for sequential actions with known positive integer costs."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Run:
    spent: int
    history: tuple


def schedule(costs, budget, choose, execute):
    costs = tuple(costs)
    if not costs or any(type(c) is not int or c <= 0 for c in costs):
        raise ValueError("invalid costs")
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid budget")
    spent = 0
    history = []
    while budget - spent >= min(costs):
        allowed = tuple(i for i, c in enumerate(costs) if spent + c <= budget)
        arm = choose(tuple(history), costs, allowed)
        if type(arm) is not int or arm not in allowed:
            raise ValueError("unaffordable or invalid arm")
        reward, done = execute(spent, arm)
        if type(reward) is not int or reward not in (0, 1) or type(done) is not bool:
            raise ValueError("bad observation")
        history.append((arm, reward))
        spent += costs[arm]
        if done:
            break
    return Run(spent, tuple(history))
