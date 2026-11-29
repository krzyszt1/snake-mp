"""curses front-end: draws the playground and reads both players' keys.

This is the only module that talks to the terminal, so the game logic stays
testable without a screen.
"""

from __future__ import annotations

import curses
from dataclasses import replace
from typing import Dict, Tuple

from .board import Board
from .config import GameConfig
from .game import Game
from .input import HELP_KEYS, InputBuffer, QUIT_KEYS
from .render import cell_colors, cell_symbols, crash_reason, header, scoreboard
from .ai import choose_direction

WALL = "="
EMPTY = " "
HEADER_ROWS = 1
WALL_ROWS = 2
MIN_BOARD = 5
COLOUR_SNAKES = (2, 4)
COLOUR_FOOD = 3


def fit_size(rows: int, cols: int, config: GameConfig) -> Tuple[int, int]:
    """The biggest playground that fits this terminal window."""

    wanted_width = config.width
    wanted_height = config.height
    width = min(wanted_width, cols - 2) if wanted_width else cols - 2
    height = min(wanted_height, rows - HEADER_ROWS - WALL_ROWS) if wanted_height else rows - 3
    width = max(MIN_BOARD, width)
    height = max(MIN_BOARD, height)
    return width, height


def init_colours(stdscr) -> Dict[int, int]:
    """Map our colour indices onto curses colour pairs (empty if no colour support)."""

    pairs: Dict[int, int] = {}
    if not curses.has_colors():
        return pairs
    for index in (1, 2, 3, 4, 5, 6, 7):
        try:
            curses.init_pair(index, index, curses.COLOR_BLACK)
        except curses.error:
            continue
        pairs[index] = index
    return pairs


def _put(stdscr, y: int, x: int, text: str, colour: int = -1) -> None:
    """Write text at a position, ignoring anything that would fall off screen."""

    rows, cols = stdscr.getmaxyx()
    if y < 0 or y > rows - 2:
        return
    for offset, char in enumerate(text):
        column = x + offset
        if column < 0 or column > cols - 2:
            continue
        try:
            if colour >= 0:
                stdscr.addch(y, column, char, curses.color_pair(colour))
            else:
                stdscr.addch(y, column, char)
        except curses.error:
            return


def draw(stdscr, game, colours: Dict[int, int]) -> None:
    """Paint one round: status line, bordered playground, snakes and the dot."""

    board: Board = game.board
    symbols = cell_symbols(game)
    colors = cell_colors(game)
    _put(stdscr, 0, 0, header(game))
    wall = WALL * (board.width + 2)
    _put(stdscr, HEADER_ROWS, 0, wall)
    for index, row in enumerate(board.rows()):
        y = HEADER_ROWS + 1 + index
        _put(stdscr, y, 0, "|")
        for column, cell in enumerate(row):
            colour = colors.get(cell, -1)
            if colour not in colours:
                colour = -1
            _put(stdscr, y, 1 + column, symbols.get(cell, EMPTY), colour)
        _put(stdscr, y, board.width + 1, "|")
    _put(stdscr, HEADER_ROWS + 1 + board.height, 0, wall)
    stdscr.clrtobot()
    stdscr.refresh()


def _round(stdscr, game, humans: Tuple[bool, ...], colours: Dict[int, int]) -> bool:
    """Play one round. Returns False when the player asked to quit mid-round."""

    buffer = InputBuffer(len(game.snakes))
    while not game.is_over():
        draw(stdscr, game, colours)
        stdscr.timeout(game.config.tick_delay_ms)
        while True:
            key = _key_name(stdscr.getch())
            if key == "":
                break
            if key in QUIT_KEYS:
                return False
            if key in HELP_KEYS:
                _put(stdscr, 0, 0, "P1 w/a/s/d   P2 arrows   q quits")
                continue
            buffer.record(key)
        headings = buffer.take()
        for index, human in enumerate(humans):
            if not human:
                game.set_direction(index, choose_direction(game, index))
            elif index in headings:
                game.set_direction(index, headings[index])
        game.step()
    draw(stdscr, game, colours)
    return True


def _key_name(code: int) -> str:
    """Turn a curses key code into the key names the input tables use."""

    if code == -1:
        return ""
    named = {
        curses.KEY_UP: "<Up>",
        curses.KEY_DOWN: "<Down>",
        curses.KEY_LEFT: "<Left>",
        curses.KEY_RIGHT: "<Right>",
    }
    if code in named:
        return named[code]
    if code == 27:
        return "<Esc>"
    if 0 < code < 256:
        return chr(code)
    return ""


def show_result(stdscr, game, colours: Dict[int, int]) -> str:
    """Draw the game-over banner and wait for the next key press."""

    lines = [
        f"round over after {game.tick} ticks",
        scoreboard(game),
        game.result_text(),
    ]
    for index in range(len(game.snakes)):
        lines.append(f"snake {index + 1}: {crash_reason(game, index)}")
    lines.append("press r to duel again, q to quit")
    for y, line in enumerate(lines):
        _put(stdscr, y, 0, line)
    stdscr.clrtobot()
    stdscr.refresh()
    stdscr.nodelay(False)
    return _key_name(stdscr.getch())


def main_loop(stdscr, config: GameConfig, humans: Tuple[bool, ...]) -> int:
    """Rounds back to back until the player quits."""

    colours = init_colours(stdscr)
    rounds = 0
    while True:
        rows, cols = stdscr.getmaxyx()
        width, height = fit_size(rows, cols, config)
        round_config = replace(config, width=width, height=height)
        game = Game(round_config)
        if not _round(stdscr, game, humans, colours):
            return 0
        rounds += 1
        key = show_result(stdscr, game, colours)
        if key in QUIT_KEYS:
            return 0


def run(config: GameConfig, humans: Tuple[bool, ...] = (True, True)) -> int:
    """Open the terminal and hand the duel over to curses."""

    return curses.wrapper(main_loop, config, humans)
