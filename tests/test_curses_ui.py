"""The curses front-end: the parts that need no real terminal are the sizing
rules and the key names it hands the input tables."""

from curses import KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_UP

from snake_mp.curses_ui import COLOUR_FOOD, COLOUR_SNAKES, EMPTY, HEADER_ROWS, MIN_BOARD, QUIT_KEYS, WALL, WALL_ROWS, _key_name, fit_size
from snake_mp.config import GameConfig


def test_the_walls_are_the_frame_the_renderer_draws():
    assert WALL == "="
    assert EMPTY == " "


def test_the_frame_leaves_room_for_the_scoreboard_and_the_walls():
    assert HEADER_ROWS == 1
    assert WALL_ROWS == 2


def test_the_smallest_board_the_game_accepts_is_the_smallest_the_front_end_draws():
    assert MIN_BOARD == 5


def test_the_colours_match_the_ones_the_renderer_asks_for():
    assert COLOUR_SNAKES == (2, 4)
    assert COLOUR_FOOD == 3


def test_leaving_by_key_is_the_same_word_the_front_ends_share():
    assert QUIT_KEYS == ("q", "Q", "<Esc>")


def test_a_roomy_terminal_honours_the_board_the_round_asked_for():
    assert fit_size(24, 80, GameConfig(width=40, height=18)) == (40, 18)


def test_a_snug_terminal_shrinks_the_board_to_whatever_fits():
    assert fit_size(10, 20, GameConfig(width=40, height=18)) == (18, 7)


def test_a_board_that_already_fits_is_left_alone():
    assert fit_size(24, 80, GameConfig(width=20, height=10)) == (20, 10)


def test_a_terminal_smaller_than_the_game_still_gets_the_smallest_legal_board():
    assert fit_size(6, 6, GameConfig(width=40, height=18)) == (5, 5)


def test_the_arrow_codes_become_the_names_the_input_tables_use():
    assert _key_name(KEY_UP) == "<Up>"
    assert _key_name(KEY_DOWN) == "<Down>"
    assert _key_name(KEY_LEFT) == "<Left>"
    assert _key_name(KEY_RIGHT) == "<Right>"


def test_the_end_of_a_timeout_key_is_an_empty_key():
    assert _key_name(-1) == ""


def test_the_escape_code_is_spelled_out_so_the_quit_words_match():
    assert _key_name(27) == "<Esc>"


def test_a_printable_code_becomes_the_character_itself():
    assert _key_name(ord("w")) == "w"


def test_a_code_that_means_nothing_is_dropped():
    assert _key_name(0) == ""
    assert _key_name(400) == ""
