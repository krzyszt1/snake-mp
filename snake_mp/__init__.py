"""Multiplayer terminal snake for two players sharing one keyboard.

The package is split by role:

* :mod:`snake_mp.board` draws the walls and answers "is this cell inside?";
* :mod:`snake_mp.snake` holds one snake (body, direction, score, alive);
* :mod:`snake_mp.food` places the single shared dot;
* :mod:`snake_mp.directions` is the shared movement vocabulary both snakes use;
* :mod:`snake_mp.rules` decides what one tick does (move, eat, crash);
* :mod:`snake_mp.game` owns a round (board + two snakes + one dot + rules);
* :mod:`snake_mp.config` carries the tunable knobs;
* :mod:`snake_mp.input` maps keys to headings;
* :mod:`snake_mp.render` paints frames as plain text;
* :mod:`snake_mp.curses_ui` is the curses front-end;
* :mod:`snake_mp.ai` is the greedy bot;
* :mod:`snake_mp.cli` is the command line entry point.
"""

from .ai import choose_direction
from .board import Board
from .cli import main
from .config import GameConfig, SnakeSetup, default_snake_setups
from .directions import Direction, apply, opposite, turn_left, turn_right
from .food import Food
from .game import Game, GameStatus
from .input import CONTROLS, InputBuffer
from .render import build_frame, frame_text, scoreboard
from .rules import (
    CRASH_HEAD_ON,
    CRASH_OPPONENT,
    CRASH_SELF,
    CRASH_WALL,
    StepOutcome,
    describe,
    evaluate_step,
)
from .snake import Snake

__all__ = [
    "Board",
    "Snake",
    "Food",
    "Direction",
    "Game",
    "GameStatus",
    "GameConfig",
    "SnakeSetup",
    "default_snake_setups",
    "InputBuffer",
    "CONTROLS",
    "StepOutcome",
    "CRASH_HEAD_ON",
    "CRASH_OPPONENT",
    "CRASH_SELF",
    "CRASH_WALL",
    "evaluate_step",
    "describe",
    "build_frame",
    "frame_text",
    "scoreboard",
    "choose_direction",
    "main",
]

__version__ = "1.0.0"
