"""Tunable knobs: playground size, tick rate, starting line-ups and win target."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from .directions import Direction, opposite, apply

Position = Tuple[int, int]

#: This game is a duel: exactly two snakes share one dot.
PLAYERS = 2


@dataclass(frozen=True)
class SnakeSetup:
    """Where a snake starts: head cell, length and the heading it faces."""

    name: str
    head: Position
    length: int
    direction: Direction
    symbol: str = "o"
    head_symbol: str = "O"
    color: int = -1


def start_cells(setup: SnakeSetup) -> Tuple[Position, ...]:
    """Return the cells a snake occupies at kick-off, head first.

    The body trails behind the head along the opposite heading, so a snake never
    starts with its neck in front of its face.
    """

    backwards = opposite(setup.direction)
    dx, dy = backwards.value
    x, y = setup.head
    return tuple((x + dx * step, y + dy * step) for step in range(setup.length))


def default_snake_setups(width: int, height: int) -> Tuple[SnakeSetup, SnakeSetup]:
    """A symmetric duel: both snakes start on the middle row facing each other."""

    row = height // 2
    return (
        SnakeSetup(
            name="P1",
            head=(3, row),
            length=3,
            direction=Direction.RIGHT,
            symbol="a",
            head_symbol="A",
            color=2,
        ),
        SnakeSetup(
            name="P2",
            head=(width - 4, row),
            length=3,
            direction=Direction.LEFT,
            symbol="b",
            head_symbol="B",
            color=4,
        ),
    )


@dataclass
class GameConfig:
    """All the knobs a round of snake needs."""

    width: int = 40
    height: int = 18
    tick_delay_ms: int = 120
    growth_per_dot: int = 1
    dots_to_win: Optional[int] = None
    seed: Optional[int] = None
    food_symbol: str = "*"
    setups: Optional[Tuple[SnakeSetup, ...]] = None

    def snake_setups(self, width: int, height: int) -> Tuple[SnakeSetup, ...]:
        return tuple(self.setups) if self.setups else default_snake_setups(width, height)
