"""Plain text frames: the cell maps, the header line, the frame itself."""

import pytest

from snake_mp.config import GameConfig
from snake_mp.game import Game
from snake_mp.render import (
    EMPTY,
    FOOD_COLOR,
    WALL,
    build_frame,
    cell_colors,
    cell_symbols,
    crash_reason,
    frame_text,
    header,
    scoreboard,
)


@pytest.fixture()
def game():
    """A small round, built the way the renderer sees it."""

    return Game(GameConfig(width=8, height=5, seed=7))


@pytest.fixture()
def finished(game: Game):
    """The same round once both snakes have run into something."""

    while not game.is_over() and game.tick < 10:
        game.step()
    return game


def test_the_wall_and_the_empty_cell_are_single_characters():
    assert WALL == "="
    assert EMPTY == " "


def test_the_dot_takes_the_terminal_colour():
    assert FOOD_COLOR == 3


def test_the_head_is_drawn_differently_from_the_body(game):
    symbols = cell_symbols(game)
    snake = game.snakes[0]
    assert symbols[snake.body[0]] == snake.head_symbol
    assert symbols[snake.body[1]] == snake.symbol


def test_the_dot_is_drawn_with_the_food_symbol(game):
    assert cell_symbols(game)[game.food.position] == game.config.food_symbol


def test_the_empty_cells_are_left_out_of_the_cell_map(game):
    assert (0, 0) not in cell_symbols(game)


def test_the_snakes_keep_their_own_colour(game):
    colors = cell_colors(game)
    for snake in game.snakes:
        for cell in snake.body:
            assert colors[cell] == snake.color
    assert colors[game.food.position] == FOOD_COLOR


def test_the_header_shows_the_tick_the_scores_and_the_dot(game):
    x, y = game.food.position
    assert header(game) == f"tick {game.tick} | P1 0  P2 0 | dot at x={x} y={y}"


def test_the_header_says_so_when_the_dot_is_gone(game):
    game.food.position = None
    assert header(game).endswith("no dot left")


def test_the_header_names_the_reason_the_round_stopped(finished):
    assert header(finished).endswith(finished.status.value.upper())


def test_the_frame_is_the_board_plus_the_border_and_the_header(game):
    frame = build_frame(game)
    assert len(frame) == game.board.height + 3
    assert frame[0] == header(game)
    assert frame[1] == WALL * (game.board.width + 2)
    assert frame[-1] == WALL * (game.board.width + 2)
    for line in frame[2:-1]:
        assert line.startswith("|") and line.endswith("|")
        assert len(line) == game.board.width + 2


def test_the_frame_shows_the_dot_at_its_cell(game):
    x, y = game.food.position
    assert build_frame(game)[y + 2][x + 1] == game.config.food_symbol


def test_the_frame_text_is_the_frame_with_newlines(game):
    assert frame_text(game) == "\n".join(build_frame(game))


def test_the_scoreboard_names_the_reason_the_round_stopped(finished):
    assert scoreboard(finished) == f"P1 0  P2 0 | {finished.result_text()}"


def test_a_snake_that_is_still_alone_has_no_reason_yet(game):
    assert crash_reason(game, 0) == "still alive"


def test_the_reason_a_snake_crashed_is_written_out(finished):
    assert crash_reason(finished, 0) != "still alive"
