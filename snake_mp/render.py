"""Plain text frames: used by the tests, the headless demo and CI logs.

The curses front-end reuses the same cell maps, so the coloured terminal picture
and these plain frames always agree.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from .board import Board
from .config import GameConfig
from .game import Game, GameStatus
from .rules import describe

Position = Tuple[int, int]

WALL = "="
EMPTY = " "
FOOD_COLOR = 3


def cell_symbols(game: Game) -> Dict[Position, str]:
    """Where each printable character goes; empty cells are left out."""

    symbols: Dict[Position, str] = {}
    for snake in game.snakes:
        for index, cell in enumerate(snake.body):
            symbols[cell] = snake.head_symbol if index == 0 else snake.symbol
    if game.food.position is not None:
        symbols[game.food.position] = game.config.food_symbol
    return symbols


def cell_colors(game: Game) -> Dict[Position, int]:
    """Which curses colour each cell wants; -1 means the terminal default."""

    colors: Dict[Position, int] = {}
    for snake in game.snakes:
        for index, cell in enumerate(snake.body):
            colors[cell] = snake.color
    if game.food.position is not None:
        colors[game.food.position] = FOOD_COLOR
    return colors


def header(game: Game) -> str:
    """The status line drawn above the playground."""

    scores = "  ".join(f"{snake.name} {snake.score}" for snake in game.snakes)
    parts = [f"tick {game.tick}", scores]
    if game.food.position is None:
        parts.append("no dot left")
    else:
        x, y = game.food.position
        parts.append(f"dot at x={x} y={y}")
    if game.status is not GameStatus.ONGOING:
        parts.append(game.status.value.upper())
    return " | ".join(parts)


def build_frame(game: Game) -> List[str]:
    """The whole round as text lines: header, bordered playground, bottom wall."""

    board: Board = game.board
    symbols = cell_symbols(game)
    lines: List[str] = [header(game)]
    lines.append(WALL * (board.width + 2))
    for row in board.rows():
        lines.append("|" + "".join(symbols.get(cell, EMPTY) for cell in row) + "|")
    lines.append(WALL * (board.width + 2))
    return lines


def frame_text(game: Game) -> str:
    return "\n".join(build_frame(game))


def scoreboard(game: Game) -> str:
    """Scores plus why the round ended, for the game-over banner."""

    scores = "  ".join(f"{snake.name} {snake.score}" for snake in game.snakes)
    if game.is_over():
        return f"{scores} | {game.result_text()}"
    return scores


def crash_reason(game: Game, player: int) -> str:
    """Why a snake died, or 'still alive' while the round runs."""

    tags = game.crash_tags.get(player)
    if tags is None:
        return "still alive"
    return describe(tags)
