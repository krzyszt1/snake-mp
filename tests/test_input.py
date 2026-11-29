"""Keyboard controls for two players sharing one terminal."""

import pytest

from snake_mp.directions import Direction
from snake_mp.input import (
    ARROW_KEYS,
    CONTROL_LEGEND,
    CONTROLS,
    HELP_KEYS,
    QUIT_KEYS,
    WASD_KEYS,
    InputBuffer,
    direction_for_key,
    is_reversal,
    key_for_direction,
)


@pytest.fixture()
def buffer():
    """An empty buffer for the two players of a round."""

    return InputBuffer()


def test_the_keyboard_is_laid_out_for_two_players_at_once():
    assert CONTROLS == (WASD_KEYS, ARROW_KEYS)


def test_the_letters_are_named_after_the_headings_they_steer():
    assert WASD_KEYS == {"w": Direction.UP, "a": Direction.LEFT, "s": Direction.DOWN, "d": Direction.RIGHT}
    assert ARROW_KEYS == {"<Up>": Direction.UP, "<Down>": Direction.DOWN, "<Left>": Direction.LEFT, "<Right>": Direction.RIGHT}


def test_the_letters_steer_the_first_snake_and_the_arrows_the_second():
    assert direction_for_key("d", 0) is Direction.RIGHT
    assert direction_for_key("<Left>", 1) is Direction.LEFT


def test_a_key_does_not_steal_the_other_players_snake():
    assert direction_for_key("d", 1) is None
    assert direction_for_key("<Left>", 0) is None


def test_a_key_that_means_nothing_is_simply_not_a_control():
    assert direction_for_key("z", 0) is None
    assert direction_for_key("<Esc>", 1) is None


def test_a_key_for_a_player_who_is_not_at_the_board_is_not_a_control():
    assert direction_for_key("w", 7) is None


def test_the_help_keys_and_the_quit_keys_are_written_down():
    assert HELP_KEYS == ("h", "H", "?")
    assert QUIT_KEYS == ("q", "Q", "<Esc>")


def test_the_legend_says_what_the_keys_do():
    assert CONTROL_LEGEND == (
        ("WASD", "w = up, a = left, s = down, d = right"),
        ("arrows", "arrow keys steer the second snake"),
    )


def test_the_help_text_names_the_key_for_a_heading():
    assert key_for_direction(Direction.UP, 0) == "up"
    assert key_for_direction(Direction.UP, 1) == "<Up>"


def test_pressing_a_steering_key_is_remembered_for_its_owner(buffer):
    assert buffer.record("w") is True
    assert buffer.pending_copy() == {0: Direction.UP}


def test_pressing_for_both_players_keeps_both_headings(buffer):
    buffer.record("w")
    buffer.record("<Down>")
    assert buffer.pending_copy() == {0: Direction.UP, 1: Direction.DOWN}


def test_only_the_freshest_key_counts(buffer):
    buffer.record("a")
    buffer.record("w")
    assert buffer.pending_copy() == {0: Direction.UP}


def test_a_key_that_is_not_a_control_is_ignored(buffer):
    assert buffer.record("z") is False
    assert buffer.pending_copy() == {}


def test_the_buffer_hands_over_the_headings_and_empties_itself(buffer):
    buffer.record("w")
    assert buffer.take() == {0: Direction.UP}
    assert buffer.pending_copy() == {}


def test_a_player_who_pressed_nothing_gets_no_heading_of_their_own(buffer):
    assert buffer.take() == {}


def test_a_buffer_for_one_player_ignores_the_second_players_keys():
    assert InputBuffer(players=1).record("<Left>") is False


def test_turning_back_onto_the_neck_is_a_reversal():
    assert is_reversal(Direction.RIGHT, Direction.LEFT) is True
    assert is_reversal(Direction.UP, Direction.DOWN) is True


def test_a_turn_that_keeps_the_snake_going_is_not_a_reversal():
    assert is_reversal(Direction.RIGHT, Direction.UP) is False
    assert is_reversal(Direction.RIGHT, Direction.RIGHT) is False
