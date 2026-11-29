"""The single shared dot that both snakes race for."""

from __future__ import annotations

import random
from typing import Optional, Sequence, Tuple

Position = Tuple[int, int]


class Food:
    """The contested dot. There is only ever one of them on the playground."""

    def __init__(self, position: Optional[Position] = None) -> None:
        self.position: Optional[Position] = position

    def place(self, position: Position) -> Position:
        self.position = position
        return self.position

    def clear(self) -> None:
        self.position = None

    def respawn(self, free_cells: Sequence[Position], rng: random.Random) -> Optional[Position]:
        """Put the dot on a free cell chosen by ``rng``.

        Returns the new position, or ``None`` when the playground is full and
        the dot cannot be reborn.
        """

        cells = list(free_cells)
        if not cells:
            self.position = None
            return None
        self.position = rng.choice(cells)
        return self.position

    @property
    def has_dot(self) -> bool:
        return self.position is not None

    def copy(self) -> "Food":
        return Food(self.position)

    def __repr__(self) -> str:
        return f"Food(position={self.position!r})"
