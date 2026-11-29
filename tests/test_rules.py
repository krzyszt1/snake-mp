"""The pure rule engine: predict one tick without mutating anything."""

import pytest

from snake_mp.board import Board
from snake_mp.directions import Direction
from snake_mp.rules import (
    CRASH_HEAD_ON,
    CRASH_OPPONENT,
    CRASH_SELF,
    CRASH_WALL,
    StepOutcome,
    describe,
    evaluate_step,
)
from snake_mp.snake import Snake


def test_step_predicts_both_heads_without_touching_the_snakes():
    board = Board(12, 8)
    first = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT, name="P1")
    second = Snake(((8, 4), (9, 4), (10, 4)), Direction.LEFT, name="P2")
    outcome = evaluate_step(board, (first, second), None)
    assert outcome.new_heads == ((4, 4), (7, 4))
    assert outcome.crashed == frozenset()
    assert outcome.reasons == {}
    assert outcome.ate == (False, False)
    assert outcome.grow == (False, False)
    assert outcome.head_on is False
    assert [snake.body for snake in (first, second)] == [
        [(3, 4), (2, 4), (1, 4)],
        [(8, 4), (9, 4), (10, 4)],
    ]


def test_predicting_an_empty_field_is_a_quiet_tick():
    outcome = evaluate_step(Board(12, 8), (), None)
    assert outcome.new_heads == ()
    assert outcome.crashed == frozenset()
    assert outcome.reasons == {}
    assert outcome.head_on is False
    assert outcome.both_crashed is False


def test_leaving_the_playground_crashes_into_the_wall():
    board = Board(12, 8)
    first = Snake(((0, 4), (1, 4), (2, 4)), Direction.LEFT)
    outcome = evaluate_step(board, (first,), None)
    assert outcome.new_heads == ((-1, 4),)
    assert outcome.crashed == frozenset({0})
    assert outcome.reasons == {0: (CRASH_WALL,)}
    assert outcome.ate == (False,)
    assert outcome.grow == (False,)


def test_two_snakes_aiming_at_one_cell_kill_each_other():
    board = Board(12, 8)
    first = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    second = Snake(((5, 4), (6, 4), (7, 4)), Direction.LEFT)
    outcome = evaluate_step(board, (first, second), None)
    assert outcome.new_heads == ((4, 4), (4, 4))
    assert outcome.head_on is True
    assert outcome.both_crashed is True
    assert outcome.crashed == frozenset({0, 1})
    assert outcome.reasons == {0: (CRASH_HEAD_ON,), 1: (CRASH_HEAD_ON,)}


def test_swapping_heads_is_a_head_on_collision_too():
    board = Board(12, 8)
    first = Snake(((4, 4), (3, 4), (2, 4)), Direction.RIGHT)
    second = Snake(((5, 4), (6, 4), (7, 4)), Direction.LEFT)
    outcome = evaluate_step(board, (first, second), None)
    assert outcome.new_heads == ((5, 4), (4, 4))
    assert outcome.head_on is True
    assert outcome.both_crashed is True
    assert outcome.crashed == frozenset({0, 1})
    assert outcome.reasons == {0: (CRASH_HEAD_ON,), 1: (CRASH_HEAD_ON,)}


def test_claiming_the_dot_only_needs_the_head_to_land_on_it():
    board = Board(12, 8)
    first = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    second = Snake(((8, 4), (9, 4), (10, 4)), Direction.LEFT)
    outcome = evaluate_step(board, (first, second), (4, 4))
    assert outcome.ate == (True, False)
    assert outcome.grow == (True, False)
    assert outcome.crashed == frozenset()
    assert outcome.new_heads == ((4, 4), (7, 4))


def test_a_snake_that_crashed_on_an_earlier_tick_never_claims_the_dot():
    board = Board(12, 8)
    first = Snake(((5, 4), (6, 4), (7, 4), (7, 5), (6, 5)), Direction.RIGHT)
    first.kill()
    outcome = evaluate_step(board, (first,), (6, 4))
    assert outcome.new_heads == (None,)
    assert outcome.crashed == frozenset()
    assert outcome.ate == (False,)
    assert outcome.grow == (False,)


def test_the_dot_is_claimed_before_body_collisions_are_weighed():
    # rules.py weighs the dot right after the wall/head-on pass, so a snake that
    # bites itself later in the same tick still counts the cell it moved onto.
    board = Board(12, 8)
    first = Snake(((5, 4), (6, 4), (7, 4), (7, 5), (6, 5)), Direction.RIGHT)
    outcome = evaluate_step(board, (first,), (6, 4))
    assert outcome.new_heads == ((6, 4),)
    assert outcome.crashed == frozenset({0})
    assert outcome.reasons == {0: (CRASH_SELF,)}
    assert outcome.ate == (True,)
    assert outcome.grow == (True,)


def test_pending_growth_keeps_the_tail_without_eating():
    board = Board(12, 8)
    first = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    first.pending_growth = 2
    second = Snake(((8, 4), (9, 4), (10, 4)), Direction.LEFT)
    outcome = evaluate_step(board, (first, second), None)
    assert outcome.grow == (True, False)
    assert outcome.ate == (False, False)
    assert outcome.crashed == frozenset()


def test_hitting_the_other_snake_body_crashes_only_the_offender():
    board = Board(12, 8)
    chaser = Snake(((2, 3), (3, 3), (4, 3)), Direction.DOWN)
    runner = Snake(((4, 4), (3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    outcome = evaluate_step(board, (chaser, runner), None)
    assert outcome.new_heads == ((2, 4), (5, 4))
    assert outcome.crashed == frozenset({0})
    assert outcome.reasons == {0: (CRASH_OPPONENT,)}
    assert outcome.ate == (False, False)
    assert outcome.grow == (False, False)
    assert outcome.head_on is False


def test_following_a_tail_tip_that_moves_away_is_legal():
    board = Board(12, 8)
    chaser = Snake(((2, 3), (3, 3), (4, 3)), Direction.DOWN)
    leader = Snake(((4, 4), (3, 4), (2, 4)), Direction.RIGHT)
    outcome = evaluate_step(board, (chaser, leader), None)
    assert outcome.new_heads == ((2, 4), (5, 4))
    assert outcome.crashed == frozenset()
    assert outcome.reasons == {}


def test_a_short_snake_may_bite_its_own_vacating_tail_tip():
    board = Board(12, 8)
    first = Snake(((3, 3), (4, 3), (4, 4), (3, 4)), Direction.DOWN)
    outcome = evaluate_step(board, (first,), None)
    assert outcome.new_heads == ((3, 4),)
    assert outcome.crashed == frozenset()
    assert outcome.grow == (False,)


def test_a_growing_snake_may_not_bite_its_own_tail_tip():
    board = Board(12, 8)
    first = Snake(((3, 3), (4, 3), (4, 4), (3, 4)), Direction.DOWN)
    first.pending_growth = 1
    outcome = evaluate_step(board, (first,), None)
    assert outcome.grow == (True,)
    assert outcome.ate == (False,)
    assert outcome.crashed == frozenset({0})
    assert outcome.reasons == {0: (CRASH_SELF,)}


def test_dead_snakes_do_not_move_or_eat():
    board = Board(12, 8)
    first = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    first.kill()
    second = Snake(((8, 4), (9, 4), (10, 4)), Direction.LEFT)
    outcome = evaluate_step(board, (first, second), (7, 4))
    assert outcome.new_heads == (None, (7, 4))
    assert outcome.ate == (False, True)
    assert outcome.grow == (False, True)
    assert outcome.crashed == frozenset()
    assert outcome.reasons == {}


def test_both_crashed_counts_every_victim_of_the_tick():
    board = Board(12, 8)
    west = Snake(((0, 4), (1, 4), (2, 4)), Direction.LEFT)
    east = Snake(((11, 3), (10, 3), (9, 3)), Direction.RIGHT)
    bystander = Snake(((5, 6), (6, 6), (7, 6)), Direction.DOWN)
    outcome = evaluate_step(board, (west, east, bystander), None)
    assert outcome.new_heads == ((-1, 4), (12, 3), (5, 7))
    assert outcome.crashed == frozenset({0, 1})
    assert outcome.reasons == {0: (CRASH_WALL,), 1: (CRASH_WALL,)}
    assert outcome.both_crashed is True


def test_step_outcome_defaults_describe_a_quiet_tick():
    outcome = StepOutcome()
    assert outcome.crashed == frozenset()
    assert outcome.reasons == {}
    assert outcome.ate == ()
    assert outcome.grow == ()
    assert outcome.new_heads == ()
    assert outcome.head_on is False
    assert outcome.both_crashed is False


def test_describe_translates_each_crash_tag():
    assert describe((CRASH_WALL,)) == "hit the wall"
    assert describe((CRASH_SELF,)) == "bit itself"
    assert describe((CRASH_OPPONENT,)) == "hit the other snake"
    assert describe((CRASH_HEAD_ON,)) == "head-on collision"


def test_describe_of_a_live_snake_reads_like_a_running_round():
    assert describe(()) == "still rolling"


def test_describe_joins_several_tags_with_and():
    assert describe((CRASH_WALL, CRASH_SELF)) == "wall and self"


def test_evaluate_step_takes_exactly_the_world_it_predicts():
    board = Board(12, 8)
    first = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    with pytest.raises(TypeError, match="takes 3 positional arguments"):
        evaluate_step(board, (first,), None, 5)
