"""A single snake: an ordered chain of occupied cells plus its growth state."""

from __future__ import annotations

from typing import Sequence, Tuple

from .directions import Direction

Position = Tuple[int, int]

#: A classical snake starts three cells long.
MIN_START_LENGTH = 3


class Snake:
    """One competitor. ``body[0]`` is always the head, ``body[-1]`` the tail tip.

    The snake never decides for itself where to go: callers set :attr:`direction`
    (from keyboard input or from the AI module) and then call :meth:`move`.
    """

    def __init__(
        self,
        cells: Sequence[Position],
        direction: Direction,
        *,
        name: str = "snake",
        symbol: str = "o",
        head_symbol: str = "O",
        color: int = -1,
    ) -> None:
        body = list(cells)
        if not body:
            raise ValueError("A snake needs at least one cell")
        if len(set(body)) != len(body):
            raise ValueError("A snake cannot start with overlapping cells")
        if len(body) < MIN_START_LENGTH:
            raise ValueError(f"A snake needs at least {MIN_START_LENGTH} cells to start")
        if not isinstance(direction, Direction):
            raise TypeError("direction must be one of the four Direction members")

        self.body: list[Position] = body
        self.direction: Direction = direction
        self.pending_growth: int = 0
        self.alive: bool = True
        self.score: int = 0
        self.name: str = name
        self.symbol: str = symbol
        self.head_symbol: str = head_symbol
        self.color: int = color

    # -- geometry ---------------------------------------------------------

    def head(self) -> Position:
        return self.body[0]

    def tail(self) -> Position:
        return self.body[-1]

    def length(self) -> int:
        return len(self.body)

    def cells(self) -> frozenset:
        return frozenset(self.body)

    def contains(self, position: Position) -> bool:
        return position in self.body

    def neck(self) -> Position:
        """Return the cell right behind the head, i.e. the forbidden one."""

        if len(self.body) < 2:
            return self.head()
        return self.body[1]

    # -- movement bookkeeping --------------------------------------------

    def growing_next(self) -> bool:
        """True when the next move must keep the tail tip (extra length)."""

        return self.pending_growth > 0

    def vacated_cells(self, grow: bool) -> frozenset:
        """Cells this snake leaves free when it moves.

        A growing snake keeps its tail, so nothing is vacated.
        """

        if grow:
            return frozenset()
        return frozenset((self.tail(),))

    def occupied_after_move(self, grow: bool) -> frozenset:
        """Cells the snake covers at the end of the tick, head excluded."""

        return self.cells() - self.vacated_cells(grow)

    def move(self, new_head: Position, *, grow: bool) -> None:
        """Advance the snake one cell onto ``new_head``.

        ``grow`` must come from the rules module: it tells whether the tail tip
        stays put this tick (the snake just ate the dot or still owes growth).
        """

        self.body.insert(0, new_head)
        if grow:
            if self.pending_growth > 0:
                self.pending_growth -= 1
        else:
            self.body.pop()

    def eat(self, growth: int = 1) -> None:
        """Claim the dot: score a point and owe ``growth`` extra segments."""

        if not isinstance(growth, int) or growth < 0:
            raise ValueError("growth must be a non-negative whole number")
        self.score += 1
        self.pending_growth += growth

    # -- life and death ---------------------------------------------------

    def kill(self) -> None:
        self.alive = False

    def revive(self) -> None:
        self.alive = True

    def reset(self, cells: Sequence[Position], direction: Direction) -> None:
        """Put the snake back at a starting position for a fresh round."""

        body = list(cells)
        if not body:
            raise ValueError("A snake needs at least one cell")
        if len(set(body)) != len(body):
            raise ValueError("A snake cannot start with overlapping cells")
        if len(body) < MIN_START_LENGTH:
            raise ValueError(f"A snake needs at least {MIN_START_LENGTH} cells to start")
        if not isinstance(direction, Direction):
            raise TypeError("direction must be one of the four Direction members")

        self.body = body
        self.direction = direction
        self.pending_growth = 0
        self.alive = True
        self.score = 0

    def copy(self) -> "Snake":
        return Snake(
            self.body,
            self.direction,
            name=self.name,
            symbol=self.symbol,
            color=self.color,
        )

    def __repr__(self) -> str:
        state = "alive" if self.alive else "dead"
        return f"Snake(name={self.name!r}, length={self.length()}, {state})"
