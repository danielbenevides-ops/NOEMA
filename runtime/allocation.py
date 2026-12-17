"""Unit-cost simulation only. Both callbacks are trusted, in-process code."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    pulls: tuple[int, ...]
    rewards: tuple[int, ...]


def allocate(policy, observe, arms, budget):
    if type(arms) is not int or arms <= 0 or type(budget) is not int or budget < 0:
        raise ValueError("expected positive arm count and nonnegative budget")
    pulls = [0] * arms
    rewards = [0] * arms
    for step in range(budget):
        arm = policy(step, tuple(pulls), tuple(rewards))
        if type(arm) is not int or not 0 <= arm < arms:
            raise ValueError("invalid allocation")
        reward = observe(step, arm)
        if type(reward) is not int or reward not in (0, 1):
            raise ValueError("expected binary reward")
        pulls[arm] += 1
        rewards[arm] += reward
    return Result(tuple(pulls), tuple(rewards))
