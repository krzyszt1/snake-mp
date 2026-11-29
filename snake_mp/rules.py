"""The classical snake rules expressed as pure functions.

Nothing here renders, reads input or touches randomness, which is what makes the
game easy to test: a step is "given these snakes and this dot, what happens".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple

from .board import Board
from .directions import apply
from .snake import Snake

Position = Tuple[int, int]

#: Human readable crash tags used by the front-ends and the tests.
CRASH_WALL = "wall"
CRASH_SELF = "self"
CRASH_OPPONENT = "opponent"
CRASH_HEAD_ON = "head-on"


@dataclass(frozen=True)
class StepOutcome:
    """What one tick did to every snake, before anything was mutated."""

    crashed: FrozenSet[int] = field(default_factory=frozenset)
    reasons: Dict[int, Tuple[str, ...]] = field(default_factory=dict)
    ate: Tuple[bool, ...] = ()
    grow: Tuple[bool, ...] = ()
    new_heads: Tuple[Optional[Position], ...] = ()
    head_on: bool = False
    both_crashed: bool = False


def evaluate_step(board: Board, snakes: Sequence[Snake], food_position: Optional[Position]) -> StepOutcome:
    """Predict the next tick without moving a single snake.

    The rules applied, in order:

    * a snake that would leave the playground crashes into a wall;
    * two snakes aiming at the same cell, or swapping heads, crash together;
    * a snake whose target cell is covered by any snake body crashes;
    * the tail tip a moving snake vacates this very tick is *not* blocking, so
      tail chasing stays legal;
    * a snake may only claim the dot when it survives the tick.
    """

    count = len(snakes)
    new_heads: List[Optional[Position]] = [
        apply(snake.head(), snake.direction) if snake.alive else None for snake in snakes
    ]
    reasons: Dict[int, List[str]] = {}
    crashed: set[int] = set()

    def crash(index: int, reason: str) -> None:
        if new_heads[index] is None:
            return
        tags = reasons.setdefault(index, [])
        if reason not in tags:
            tags.append(reason)
        crashed.add(index)

    for index, target in enumerate(new_heads):
        if target is not None and not board.inside(target):
            crash(index, CRASH_WALL)

    for first in range(count):
        for second in range(first + 1, count):
            left, right = new_heads[first], new_heads[second]
            if left is None or right is None:
                continue
            same_cell = left == right
            swapped = left == snakes[second].head() and right == snakes[first].head()
            if same_cell or swapped:
                crash(first, CRASH_HEAD_ON)
                crash(second, CRASH_HEAD_ON)

    ate = tuple(
        snake.alive
        and new_heads[index] is not None
        and index not in crashed
        and new_heads[index] == food_position
        for index, snake in enumerate(snakes)
    )
    grow = tuple(ate[index] or (snake.alive and snake.pending_growth > 0) for index, snake in enumerate(snakes))

    vacated: List[set] = [
        set(snakes[index].vacated_cells(grow[index])) if snakes[index].alive else set()
        for index in range(count)
    ]

    for index, target in enumerate(new_heads):
        if target is None or index in crashed:
            continue
        for other in range(count):
            if other == index:
                continue
            if target in set(snakes[other].body) - vacated[other]:
                crash(index, CRASH_OPPONENT)

    for index, target in enumerate(new_heads):
        if target is None or index in crashed:
            continue
        if target in set(snakes[index].body) - vacated[index]:
            crash(index, CRASH_SELF)

    return StepOutcome(
        crashed=frozenset(crashed),
        reasons={index: tuple(tags) for index, tags in reasons.items()},
        ate=ate,
        grow=grow,
        new_heads=tuple(new_heads),
        head_on=any(CRASH_HEAD_ON in tags for tags in reasons.values()),
        both_crashed=len(crashed) >= 2,
    )


def describe(reasons: Tuple[str, ...]) -> str:
    """Turn crash tags into one short sentence for the game-over banner."""

    if not reasons:
        return "still rolling"
    text = " and ".join(reasons)
    return {
        CRASH_WALL: "hit the wall",
        CRASH_SELF: "bit itself",
        CRASH_OPPONENT: "hit the other snake",
        CRASH_HEAD_ON: "head-on collision",
    }.get(text, text)
