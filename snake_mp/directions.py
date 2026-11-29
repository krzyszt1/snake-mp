"""Axis-aligned movement directions and the turns a snake is allowed to make."""

from __future__ import annotations

from enum import Enum
from typing import Tuple

Position = Tuple[int, int]


class Direction(Enum):
    """The four legal snake headings. The enum value is the ``(dx, dy)`` delta."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


#: Headings listed clockwise, which is what relative turns are computed from.
CLOCKWISE = (Direction.UP, Direction.RIGHT, Direction.DOWN, Direction.LEFT)

OPPOSITE = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
}


def delta(direction: Direction) -> Position:
    """Return the ``(dx, dy)`` step for ``direction``."""

    return direction.value


def apply(position: Position, direction: Direction) -> Position:
    """Return the cell reached from ``position`` by moving one step."""

    dx, dy = direction.value
    x, y = position
    return (x + dx, y + dy)


def opposite(direction: Direction) -> Direction:
    """Return the heading that points exactly the other way."""

    return OPPOSITE[direction]


def is_reversal(current: Direction, requested: Direction) -> bool:
    """True when ``requested`` would flip the snake back onto its own neck."""

    return requested is opposite(current)


def turn_left(direction: Direction) -> Direction:
    """Return the heading 90 degrees counter-clockwise from ``direction``."""

    index = CLOCKWISE.index(direction)
    return CLOCKWISE[(index - 1) % len(CLOCKWISE)]


def turn_right(direction: Direction) -> Direction:
    """Return the heading 90 degrees clockwise from ``direction``."""

    index = CLOCKWISE.index(direction)
    return CLOCKWISE[(index + 1) % len(CLOCKWISE)]


def manhattan(a: Position, b: Position) -> int:
    """Return the number of steps between two cells ignoring walls."""

    return abs(a[0] - b[0]) + abs(a[1] - b[1])
