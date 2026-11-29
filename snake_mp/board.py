"""The playground: a rectangle of cells surrounded by solid walls."""

from __future__ import annotations

from typing import Iterator, Tuple

Position = Tuple[int, int]

#: Smallest playable area we accept. Anything tinier cannot fit two snakes.
MIN_INNER_SIZE = 5


class Board:
    """The playable area only. Wall art is drawn outside of these coordinates.

    Coordinates are ``(x, y)`` with ``x`` growing to the right and ``y`` growing
    downwards, which matches how terminals address characters.
    """

    def __init__(self, width: int, height: int) -> None:
        if isinstance(width, bool) or isinstance(height, bool):
            raise TypeError("Board size must be given in whole cells")
        if not isinstance(width, int) or not isinstance(height, int):
            raise TypeError("Board size must be given in whole cells")
        if width < MIN_INNER_SIZE or height < MIN_INNER_SIZE:
            raise ValueError(
                f"Playground must be at least {MIN_INNER_SIZE}x{MIN_INNER_SIZE} cells, "
                f"got {width}x{height}"
            )
        self.width = width
        self.height = height

    def inside(self, position: Position) -> bool:
        """True when ``position`` is a playable cell."""

        x, y = position
        return 0 <= x < self.width and 0 <= y < self.height

    def in_bounds(self, x: int, y: int) -> bool:
        """True when the raw coordinates address a playable cell."""

        return 0 <= x < self.width and 0 <= y < self.height

    @property
    def size(self) -> Tuple[int, int]:
        return (self.width, self.height)

    @property
    def cell_count(self) -> int:
        return self.width * self.height

    @property
    def centre(self) -> Position:
        return (self.width // 2, self.height // 2)

    def cells(self) -> Iterator[Position]:
        """Yield every playable cell, row by row, top left to bottom right."""

        for y in range(self.height):
            for x in range(self.width):
                yield (x, y)

    def rows(self) -> Iterator[Tuple[Position, ...]]:
        """Yield one tuple of cells per row."""

        for y in range(self.height):
            yield tuple((x, y) for x in range(self.width))

    def __repr__(self) -> str:
        return f"Board(width={self.width}, height={self.height})"
