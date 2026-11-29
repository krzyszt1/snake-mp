"""The tunable knobs and the starting line-ups they describe."""

import pytest

from snake_mp.config import PLAYERS, GameConfig, SnakeSetup, default_snake_setups, start_cells
from snake_mp.directions import Direction, apply, opposite


def test_default_config_is_a_wide_duel():
    config = GameConfig()
    assert (config.width, config.height) == (40, 18)
    assert config.tick_delay_ms == 120
    assert config.growth_per_dot == 1
    assert config.dots_to_win is None
    assert config.seed is None
    assert config.food_symbol == "*"
    assert config.setups is None


def test_custom_lineups_replace_the_default_pair():
    setup = SnakeSetup(
        name="X",
        head=(4, 4),
        length=4,
        direction=Direction.DOWN,
        symbol="x",
        head_symbol="X",
        color=5,
    )
    config = GameConfig(setups=(setup,))
    assert config.snake_setups(12, 8) == (setup,)


def test_default_lineup_faces_both_snakes_at_each_other():
    first, second = default_snake_setups(12, 8)
    assert first.name == "P1" and second.name == "P2"
    assert first.head == (3, 4) and first.direction is Direction.RIGHT
    assert second.head == (8, 4) and second.direction is Direction.LEFT
    assert (first.symbol, first.head_symbol, first.color) == ("a", "A", 2)
    assert (second.symbol, second.head_symbol, second.color) == ("b", "B", 4)


def test_default_lineup_sits_on_the_middle_row():
    first, second = default_snake_setups(12, 9)
    assert first.head == (3, 4)
    assert second.head == (8, 4)


def test_start_cells_trail_behind_the_head():
    rightwards = SnakeSetup(name="R", head=(4, 4), length=3, direction=Direction.RIGHT)
    assert start_cells(rightwards) == ((4, 4), (3, 4), (2, 4))
    downwards = SnakeSetup(name="D", head=(4, 4), length=3, direction=Direction.DOWN)
    assert start_cells(downwards) == ((4, 4), (4, 3), (4, 2))
    upwards = SnakeSetup(name="U", head=(6, 6), length=4, direction=Direction.UP)
    assert start_cells(upwards) == ((6, 6), (6, 7), (6, 8), (6, 9))


def test_start_cells_never_put_the_neck_in_front_of_the_face():
    for direction in Direction:
        setup = SnakeSetup(name="N", head=(6, 6), length=3, direction=direction)
        cells = start_cells(setup)
        assert cells[0] == (6, 6)
        assert cells[1] == apply((6, 6), opposite(direction))


def test_playground_is_a_duel():
    assert PLAYERS == 2


def test_lineup_is_read_only():
    setup = SnakeSetup(name="X", head=(4, 4), length=3, direction=Direction.RIGHT)
    with pytest.raises(AttributeError, match="cannot assign to field"):
        setup.name = "Y"
