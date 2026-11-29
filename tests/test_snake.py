"""A single snake: an ordered chain of occupied cells plus its growth state."""

import pytest

from snake_mp.directions import Direction
from snake_mp.snake import MIN_START_LENGTH, Snake


def test_snake_starts_head_first():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT, name="P1")
    assert snake.head() == (3, 4)
    assert snake.tail() == (1, 4)
    assert snake.neck() == (2, 4)
    assert snake.length() == 3
    assert snake.contains((1, 4))
    assert not snake.contains((4, 4))
    assert snake.cells() == frozenset({(3, 4), (2, 4), (1, 4)})
    assert snake.alive
    assert snake.score == 0
    assert snake.pending_growth == 0
    assert snake.growing_next() is False


def test_snake_needs_three_distinct_cells_and_a_real_heading():
    with pytest.raises(ValueError, match="at least one cell"):
        Snake((), Direction.UP)
    with pytest.raises(ValueError, match="at least 3 cells"):
        Snake(((1, 1), (0, 1)), Direction.UP)
    with pytest.raises(ValueError, match="overlapping cells"):
        Snake(((1, 1), (1, 1), (0, 1)), Direction.UP)
    with pytest.raises(TypeError, match="four Direction members"):
        Snake(((1, 1), (0, 1), (0, 2)), "up")


def test_a_classical_snake_starts_three_cells_long():
    assert MIN_START_LENGTH == 3


def test_moving_keeps_the_snake_one_cell_longer_at_the_head():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    snake.move((4, 4), grow=False)
    assert snake.body == [(4, 4), (3, 4), (2, 4)]
    assert snake.length() == 3
    assert snake.pending_growth == 0


def test_growth_holds_the_tail_tip():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    snake.move((4, 4), grow=True)
    assert snake.body == [(4, 4), (3, 4), (2, 4), (1, 4)]
    assert snake.length() == 4


def test_move_demands_to_know_whether_the_tail_stays():
    with pytest.raises(TypeError, match="missing 1 required keyword"):
        Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT).move((4, 4))


def test_eating_scores_and_owes_growth():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    snake.eat(2)
    assert snake.score == 1
    assert snake.pending_growth == 2
    assert snake.growing_next()


def test_eating_owes_the_growth_before_it_extends_the_body():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    snake.eat(2)
    assert snake.length() == 3
    snake.move((4, 4), grow=True)
    assert snake.length() == 4
    assert snake.pending_growth == 1
    snake.move((5, 4), grow=True)
    assert snake.length() == 5
    assert snake.pending_growth == 0
    snake.move((6, 4), grow=False)
    assert snake.length() == 5


def test_eating_a_zero_growth_dot_still_scores():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    snake.eat(0)
    assert snake.score == 1
    assert snake.pending_growth == 0


def test_eat_rejects_growth_that_is_not_a_whole_number_of_cells():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    with pytest.raises(ValueError, match="non-negative whole number"):
        snake.eat(-1)
    with pytest.raises(ValueError, match="non-negative whole number"):
        snake.eat("2")


def test_vacated_and_occupied_helpers_agree_with_move():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    assert snake.vacated_cells(False) == frozenset({(1, 4)})
    assert snake.vacated_cells(True) == frozenset()
    assert snake.occupied_after_move(False) == frozenset({(3, 4), (2, 4)})
    assert snake.occupied_after_move(True) == frozenset({(3, 4), (2, 4), (1, 4)})


def test_kill_and_revive_flip_only_the_alive_flag():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    snake.eat(2)
    snake.kill()
    assert not snake.alive
    assert snake.body == [(3, 4), (2, 4), (1, 4)]
    assert snake.score == 1
    snake.revive()
    assert snake.alive


def test_reset_restarts_the_snake_clean():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT, name="P1", symbol="a")
    snake.eat(3)
    snake.kill()
    snake.reset(((1, 1), (0, 1), (0, 2)), Direction.DOWN)
    assert snake.body == [(1, 1), (0, 1), (0, 2)]
    assert snake.direction is Direction.DOWN
    assert snake.alive
    assert snake.score == 0
    assert snake.pending_growth == 0
    assert (snake.name, snake.symbol) == ("P1", "a")


def test_reset_demands_the_same_shape_a_new_snake_needs():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT)
    with pytest.raises(ValueError, match="at least 3 cells"):
        snake.reset(((1, 1), (0, 1)), Direction.UP)
    with pytest.raises(TypeError, match="four Direction members"):
        snake.reset(((1, 1), (0, 1), (0, 2)), None)


def test_copy_is_a_fresh_snake_of_the_same_shape():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT, name="P1", symbol="a", head_symbol="A", color=2)
    snake.eat(2)
    snake.move((4, 4), grow=True)
    clone = snake.copy()
    assert clone.body == snake.body
    assert clone.direction is snake.direction
    assert (clone.name, clone.symbol, clone.color) == ("P1", "a", 2)
    assert clone.score == 0
    assert clone.pending_growth == 0
    assert clone.alive
    # The copy falls back to the default head glyph, so it is only for logic tests.
    assert clone.head_symbol == "O"


def test_repr_shows_the_snake_as_a_competitor():
    snake = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT, name="P1")
    assert repr(snake) == "Snake(name='P1', length=3, alive)"
    snake.kill()
    assert repr(snake) == "Snake(name='P1', length=3, dead)"
