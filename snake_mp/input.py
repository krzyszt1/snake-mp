"""Keyboard controls for two players sharing one terminal."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

from .directions import Direction, opposite

#: Player one steers with WASD, player two with the arrow keys.
WASD_KEYS = {"w": Direction.UP, "a": Direction.LEFT, "s": Direction.DOWN, "d": Direction.RIGHT}
ARROW_KEYS = {"<Up>": Direction.UP, "<Down>": Direction.DOWN, "<Left>": Direction.LEFT, "<Right>": Direction.RIGHT}

CONTROLS: Tuple[Dict[str, Direction], ...] = (WASD_KEYS, ARROW_KEYS)

#: Keys that leave the game, and keys that show the control scheme.
QUIT_KEYS: Tuple[str, ...] = ("q", "Q", "<Esc>")
HELP_KEYS: Tuple[str, ...] = ("h", "H", "?")

#: Human readable legends for the help screen and the README.
CONTROL_LEGEND: Tuple[Tuple[str, ...], ...] = (
    ("WASD", "w = up, a = left, s = down, d = right"),
    ("arrows", "arrow keys steer the second snake"),
)


def direction_for_key(key: str, player: int) -> Optional[Direction]:
    """Which heading a key gives a player, or None when the key is unrelated."""

    table = CONTROLS[player] if 0 <= player < len(CONTROLS) else {}
    return table.get(key)


def key_for_direction(direction: Direction, player: int) -> str:
    """The key a player presses to steer in a heading (for help text)."""

    if player == 0:
        return direction.name.lower()
    return f"<{direction.name.capitalize()}>"


class InputBuffer:
    """Remember the last key each player pressed since the previous tick.

    Only the freshest key counts: pressing left and then up between two ticks
    means the player meant up, which is what a fast duellist expects.
    """

    def __init__(self, players: int = 2) -> None:
        self.players: int = players
        self.pending: Dict[int, Direction] = {}

    def record(self, key: str) -> bool:
        """Store the key for whichever player owns it; report whether it matched."""

        for player in range(self.players):
            direction = direction_for_key(key, player)
            if direction is not None:
                self.pending[player] = direction
                return True
        return False

    def take(self) -> Dict[int, Direction]:
        """Hand over the buffered headings and clear the buffer for next tick."""

        headings = dict(self.pending)
        self.pending.clear()
        return headings

    def clear(self) -> None:
        self.pending.clear()

    def pending_copy(self) -> Dict[int, Direction]:
        return dict(self.pending)


def is_reversal(current: Direction, requested: Direction) -> bool:
    """True when a player tried to turn the snake back onto its own neck."""

    return requested is opposite(current)
