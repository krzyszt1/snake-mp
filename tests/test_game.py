"""The match state: whose turn it is, what the tick did, whether it ended."""

import random

import pytest

from snake_mp.config import GameConfig, SnakeSetup
from snake_mp.directions import Direction
from snake_mp.game import Game, GameStatus
from snake_mp.rules import CRASH_SELF, CRASH_WALL


def duel(**knobs):
    """A 12×8 duel with a fixed seed so every test reads the same opening."""

    return GameConfig(width=12, height=8, seed=5, **knobs)


def test_a_round_starts_ongoing_on_the_configured_board():
    game = Game(duel())
    assert game.board.size == (12, 8)
    assert game.tick == 0
    assert game.status is GameStatus.ONGOING
    assert game.winner is None
    assert game.crash_tags == {}
    assert game.last_outcome is None
    assert game.is_over() is False
    assert [snake.name for snake in game.snakes] == ["P1", "P2"]
    assert game.scores() == {"P1": 0, "P2": 0}


def test_a_round_without_a_config_still_gets_a_board():
    game = Game()
    assert game.board.size == (40, 18)
    assert game.status is GameStatus.ONGOING


def test_the_playground_minimum_applies_to_the_whole_round():
    with pytest.raises(ValueError, match=r"at least 5x5 cells, got 5x3"):
        Game(GameConfig(width=5, height=3, seed=1))


def test_the_duel_needs_exactly_two_starting_positions():
    lone = SnakeSetup(name="X", head=(3, 4), length=3, direction=Direction.RIGHT)
    with pytest.raises(ValueError, match="exactly two snakes"):
        Game(duel(setups=(lone,)))


def test_a_lineup_outside_the_playground_is_rejected():
    outside = SnakeSetup(name="X", head=(12, 4), length=3, direction=Direction.RIGHT)
    inside = SnakeSetup(name="Y", head=(8, 4), length=3, direction=Direction.LEFT)
    with pytest.raises(ValueError, match=r"snake 1 starts outside the playground at \(12, 4\)"):
        Game(duel(setups=(outside, inside)))


def test_two_snakes_may_not_share_their_opening_cells():
    first = SnakeSetup(name="X", head=(3, 4), length=3, direction=Direction.RIGHT)
    second = SnakeSetup(name="Y", head=(3, 4), length=3, direction=Direction.LEFT)
    with pytest.raises(ValueError, match="start on the same cell"):
        Game(duel(setups=(first, second)))


def test_the_seed_on_the_table_overrides_the_one_in_the_config():
    config = GameConfig(width=12, height=8, seed=1)
    seeded_at_the_table = Game(config, seed=11)
    seeded_in_the_config = Game(config)
    assert seeded_at_the_table.food.position != seeded_in_the_config.food.position
    assert Game(duel()).food.position == Game(duel()).food.position


def test_the_dot_never_starts_inside_a_snake():
    game = Game(duel())
    assert game.food.position is not None
    assert game.board.inside(game.food.position)
    assert game.food.position not in game.occupied_cells()


def test_a_snake_may_be_steer_towards_any_neighbouring_lane():
    game = Game(duel())
    assert game.set_direction(0, Direction.UP) is True
    assert game.snakes[0].direction is Direction.UP
    assert game.set_direction(0, Direction.UP) is False
    assert game.set_direction(0, Direction.RIGHT) is True
    assert game.snakes[0].direction is Direction.RIGHT


def test_a_snake_may_not_fold_back_on_itself():
    game = Game(duel())
    assert game.set_direction(0, Direction.LEFT) is False
    assert game.snakes[0].direction is Direction.RIGHT


def test_a_wheel_that_is_not_a_direction_is_rejected():
    game = Game(duel())
    with pytest.raises(TypeError, match="four Direction members"):
        game.set_direction(0, "north")


def test_a_dead_snake_ignores_the_wheel():
    game = Game(duel())
    for _ in range(3):
        game.step()
    assert game.status is GameStatus.DRAW
    assert game.alive_players() == ()
    assert game.set_direction(0, Direction.UP) is False
    assert game.snakes[0].direction is Direction.RIGHT


def test_setting_the_whole_wheel_at_once_steers_both_snakes():
    game = Game(duel())
    accepted = game.set_directions({0: Direction.DOWN, 1: Direction.UP})
    assert accepted == {0: True, 1: True}
    assert game.snakes[0].direction is Direction.DOWN
    assert game.snakes[1].direction is Direction.UP


def test_the_wheel_reports_the_requests_it_had_to_let_go():
    game = Game(duel())
    accepted = game.set_directions({0: Direction.RIGHT, 1: Direction.RIGHT})
    assert accepted == {0: False, 1: False}
    assert game.snakes[0].direction is Direction.RIGHT
    assert game.snakes[1].direction is Direction.LEFT


def test_the_wheel_must_answer_for_every_snake_on_the_table():
    game = Game(duel())
    with pytest.raises(IndexError, match="tuple index out of range"):
        game.set_direction(2, Direction.UP)


def test_the_random_source_can_be_handed_to_the_table():
    rng = random.Random(3)
    game = Game(duel(), rng=rng)
    assert game.rng is rng
    assert game.food.position in game.free_cells()


def test_a_tick_moves_both_snakes_and_reports_what_happened():
    game = Game(duel())
    outcome = game.step()
    assert outcome.new_heads == ((4, 4), (7, 4))
    assert game.tick == 1
    assert game.snakes[0].head() == (4, 4)
    assert game.last_outcome is outcome


def test_the_tick_that_ends_the_round_is_reported_as_a_draw():
    game = Game(duel())
    for _ in range(3):
        game.step()
    assert game.tick == 3
    assert game.status is GameStatus.DRAW
    assert game.winner is None
    assert game.crash_tags == {0: ("head-on",), 1: ("head-on",)}
    assert game.alive_players() == ()
    assert game.dead_players() == (0, 1)
    assert game.result_text() == "both snakes crashed: head-on collision / head-on collision"


def test_one_snake_hitting_the_wall_hands_the_duel_to_the_other():
    west = SnakeSetup(name="X", head=(10, 2), length=3, direction=Direction.RIGHT)
    east = SnakeSetup(name="Y", head=(1, 5), length=3, direction=Direction.DOWN)
    game = Game(duel(setups=(west, east)))
    for _ in range(2):
        outcome = game.step()
    assert outcome.new_heads == ((12, 2), (1, 7))
    assert outcome.crashed == frozenset({0})
    assert outcome.reasons == {0: (CRASH_WALL,)}
    assert game.status is GameStatus.CRASH
    assert game.winner == 1
    assert game.crash_tags == {0: (CRASH_WALL,)}
    assert game.alive_players() == (1,)
    assert game.dead_players() == (0,)
    assert game.result_text() == "Y wins, X hit the wall"


def test_a_snake_that_bites_itself_loses_the_duel_to_the_other():
    x_setup = SnakeSetup(name="X", head=(4, 4), length=5, direction=Direction.RIGHT)
    y_setup = SnakeSetup(name="Y", head=(9, 4), length=3, direction=Direction.LEFT)
    game = Game(duel(setups=(x_setup, y_setup)))
    for first, second in (
        (Direction.DOWN, Direction.LEFT),
        (Direction.RIGHT, Direction.LEFT),
        (Direction.UP, Direction.LEFT),
        (Direction.LEFT, Direction.DOWN),
    ):
        game.set_directions({0: first, 1: second})
        outcome = game.step()
    assert outcome.new_heads == ((4, 4), (6, 5))
    assert outcome.crashed == frozenset({0})
    assert outcome.reasons == {0: (CRASH_SELF,)}
    assert game.status is GameStatus.CRASH
    assert game.winner == 1
    assert game.result_text() == "Y wins, X bit itself"


def test_reaching_the_dot_target_ends_the_round_immediately():
    game = Game(duel(dots_to_win=1))
    game.food.place((4, 4))
    outcome = game.step()
    assert outcome.ate == (True, False)
    assert game.scores() == {"P1": 1, "P2": 0}
    assert game.status is GameStatus.TARGET_REACHED
    assert game.winner == 0
    assert game.is_over() is True
    assert game.result_text() == "P1 reached the target first"


def test_a_target_of_zero_ends_the_round_on_the_first_tick():
    game = Game(duel(dots_to_win=0))
    outcome = game.step()
    assert outcome.ate == (False, False)
    assert game.status is GameStatus.TARGET_REACHED
    assert game.winner == 0


def test_the_round_refuses_to_be_stepped_once_it_is_over():
    game = Game(duel())
    for _ in range(3):
        game.step()
    with pytest.raises(RuntimeError, match="call reset"):
        game.step()


def test_reset_kicks_off_a_fresh_round_on_the_same_board():
    game = Game(duel())
    opening = [game.step().new_heads for _ in range(3)]
    assert game.status is GameStatus.DRAW
    game.reset()
    assert game.tick == 0
    assert game.status is GameStatus.ONGOING
    assert game.winner is None
    assert game.crash_tags == {}
    assert game.last_outcome is None
    assert game.scores() == {"P1": 0, "P2": 0}
    assert game.snakes[0].body == [(3, 4), (2, 4), (1, 4)]
    assert game.snakes[0].direction is Direction.RIGHT
    assert game.snakes[0].alive
    assert [game.step().new_heads for _ in range(3)] == opening


def test_a_running_round_has_no_result_to_read_yet():
    game = Game(duel())
    game.step()
    assert game.result_text() == "round still running"


def test_a_full_playground_reads_out_loud():
    game = Game(duel())
    game.step()
    game.status = GameStatus.BOARD_FULL
    assert game.result_text() == "playground is full, the dot has nowhere to go"


def test_a_finished_round_without_a_victor_falls_back_to_a_bare_line():
    game = Game(duel())
    game.step()
    game.status = GameStatus.CRASH
    game.winner = None
    assert game.result_text() == "round over"


def test_the_round_knows_which_cells_are_taken():
    game = Game(duel())
    occupied = game.occupied_cells()
    assert len(occupied) == 6
    assert game.free_cells() == tuple(cell for cell in game.board.cells() if cell not in occupied)
    assert len(game.free_cells()) == 90


def test_scores_are_reported_by_name():
    game = Game(duel(dots_to_win=1))
    game.food.place((4, 4))
    game.step()
    assert game.scores() == {"P1": 1, "P2": 0}
    assert game.alive_players() == (0, 1)


def test_the_tick_needs_no_extra_arguments():
    game = Game(duel())
    with pytest.raises(TypeError, match="takes 1 positional argument"):
        game.step(5)
