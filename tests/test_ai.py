"""The greedy one-tick bot: refuses crashes and walks towards the dot."""

from snake_mp.ai import ALL_DIRECTIONS, choose_direction, choose_moves, _candidates, _projected_bodies, _safety
from snake_mp.board import Board
from snake_mp.config import GameConfig, SnakeSetup
from snake_mp.directions import Direction, opposite
from snake_mp.game import Game
from snake_mp.rules import evaluate_step
from snake_mp.snake import Snake


def duel():
    """A small fixed round the bot can be reasoned about by eye."""

    return GameConfig(width=12, height=8, seed=5)


def test_the_bot_weighs_every_heading_it_knows():
    assert ALL_DIRECTIONS == (Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT)


def test_the_bot_only_tries_straight_on_and_the_two_turns():
    snake = Snake(((5, 4), (4, 4), (3, 4)), Direction.RIGHT)
    assert _candidates(snake) == (Direction.RIGHT, Direction.UP, Direction.DOWN)


def test_the_bot_never_offers_to_fold_back_onto_the_neck():
    snake = Snake(((5, 4), (4, 4), (3, 4)), Direction.RIGHT)
    assert opposite(Direction.RIGHT) not in _candidates(snake)


def test_a_corner_cell_only_has_two_way_out():
    assert _safety(Board(12, 8), set(), (0, 0)) == 2


def test_a_middle_cell_opens_all_four_headings():
    assert _safety(Board(12, 8), set(), (6, 4)) == 4


def test_bodies_block_the_way_out():
    assert _safety(Board(12, 8), {(7, 4), (6, 5)}, (6, 4)) == 2


def test_the_forecast_drops_the_tail_tip_the_snake_leaves_behind():
    board = Board(12, 8)
    snake = Snake(((5, 4), (4, 4), (3, 4)), Direction.RIGHT)
    outcome = evaluate_step(board, (snake,), None)
    assert _projected_bodies((snake,), outcome) == [((6, 4), (5, 4), (4, 4))]


def test_a_growing_snake_keeps_its_tail_tip_in_the_forecast():
    board = Board(12, 8)
    snake = Snake(((5, 4), (4, 4), (3, 4)), Direction.RIGHT)
    outcome = evaluate_step(board, (snake,), (6, 4))
    assert _projected_bodies((snake,), outcome) == [((6, 4), (5, 4), (4, 4), (3, 4))]


def test_a_snake_that_has_no_head_left_stays_where_it_fell():
    board = Board(12, 8)
    snake = Snake(((5, 4), (4, 4), (3, 4)), Direction.RIGHT)
    snake.kill()
    outcome = evaluate_step(board, (snake,), None)
    assert _projected_bodies((snake,), outcome) == [((5, 4), (4, 4), (3, 4))]


def test_the_bot_refuses_a_heading_that_runs_into_the_wall():
    left = SnakeSetup(name="P1", head=(0, 4), length=3, direction=Direction.LEFT, symbol="a", head_symbol="A", color=2)
    right = SnakeSetup(name="P2", head=(9, 4), length=3, direction=Direction.RIGHT, symbol="b", head_symbol="B", color=4)
    game = Game(GameConfig(setups=(left, right), width=12, height=8))
    game.food.position = (0, 0)
    assert choose_direction(game, 0) is Direction.UP


def test_the_bot_walks_straight_when_the_dot_is_dead_ahead():
    game = Game(duel())
    game.food.position = (11, 4)
    assert choose_direction(game, 0) is Direction.RIGHT


def test_the_bot_does_not_walk_into_a_head_on_collision_it_could_win():
    first = SnakeSetup(name="P1", head=(5, 4), length=3, direction=Direction.RIGHT, symbol="a", head_symbol="A", color=2)
    second = SnakeSetup(name="P2", head=(6, 4), length=3, direction=Direction.LEFT, symbol="b", head_symbol="B", color=4)
    game = Game(GameConfig(setups=(first, second), width=12, height=8))
    game.food.position = (5, 0)
    assert choose_direction(game, 0) is Direction.UP
    assert choose_direction(game, 1) is Direction.UP


def test_a_snake_with_nowhere_to_go_keeps_its_heading():
    game = Game(duel())
    # a synthetic jam, so the bot has to fall back on straight on
    trapped = Snake(((5, 4), (5, 3), (4, 3), (4, 4)), Direction.RIGHT)
    blocker = Snake(((6, 4), (5, 5), (0, 0)), Direction.RIGHT)
    game.snakes = (trapped, blocker)
    assert choose_direction(game, 0) is Direction.RIGHT


def test_the_opening_moves_of_a_fixed_round_are_reproducible():
    game = Game(duel())
    assert choose_moves(game) == {0: Direction.DOWN, 1: Direction.LEFT}


def test_the_bot_only_answers_for_the_snakes_still_on_the_board():
    game = Game(duel())
    moves = choose_moves(game)
    assert sorted(moves) == [0, 1]
    for index, direction in moves.items():
        assert direction in _candidates(game.snakes[index])
