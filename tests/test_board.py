"""Tests for the playground: bounds, iteration order and cell maps."""

import pytest

from snake_mp.board import Board
from snake_mp.directions import Direction, apply


def test_board_is_a_grid_of_cells():
    board = Board(12, 8)
    assert board.width == 12
    assert board.height == 8
    assert board.size == (12, 8)
    assert board.cell_count == 96


def test_board_needs_at_least_five_cells_per_side():
    with pytest.raises(ValueError, match="at least 5x5"):
        Board(4, 8)


def test_board_rejects_non_integer_sizes():
    with pytest.raises(TypeError, match="whole cells"):
        Board(8.0, 8)


def test_board_counts_a_boolean_as_a_size_error():
    with pytest.raises(TypeError, match="whole cells"):
        Board(True, 8)


def test_board_edges_are_inside():
    board = Board(12, 8)
    assert board.inside((0, 0))
    assert board.inside((11, 7))
    assert not board.inside((12, 7))
    assert not board.inside((0, -1))


def test_board_in_bounds_takes_raw_coordinates():
    board = Board(12, 8)
    assert board.in_bounds(11, 7)
    assert not board.in_bounds(11, 8)


def test_board_centre_floors_odd_dimensions():
    assert Board(12, 8).centre == (6, 4)
    assert Board(5, 5).centre == (2, 2)


def test_board_rows_run_left_to_right_top_to_bottom():
    rows = list(Board(12, 8).rows())
    assert len(rows) == 8
    assert rows[0] == tuple((x, 0) for x in range(12))
    assert rows[-1] == tuple((x, 7) for x in range(12))


def test_board_cells_are_yielded_row_by_row():
    cells = list(Board(12, 8).cells())
    assert len(cells) == 96
    assert cells[:3] == [(0, 0), (1, 0), (2, 0)]
    assert cells[-3:] == [(9, 7), (10, 7), (11, 7)]
    assert set(cells) == {cell for row in Board(12, 8).rows() for cell in row}


def test_board_repr_shows_its_size():
    assert repr(Board(12, 8)) == "Board(width=12, height=8)"


def test_board_answers_for_a_heading_the_snakes_use():
    board = Board(12, 8)
    assert board.inside(apply((11, 4), Direction.RIGHT)) is False
    assert board.inside(apply((0, 4), Direction.LEFT)) is False
    assert board.inside(apply((0, 0), Direction.UP)) is False
    assert board.inside(apply((11, 7), Direction.DOWN)) is False
