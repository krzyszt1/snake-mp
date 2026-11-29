"""Shared pieces the tests build their worlds from."""

import pytest

from snake_mp.board import Board
from snake_mp.directions import Direction
from snake_mp.food import Food
from snake_mp.snake import Snake


@pytest.fixture
def board():
    """A small playground: playable cells run from (1,1) to (11,7)."""

    return Board(12, 8)


@pytest.fixture
def faceoff_snakes():
    """Two three-cell snakes facing each other down the middle row."""

    p1 = Snake(((3, 4), (2, 4), (1, 4)), Direction.RIGHT, name="P1")
    p2 = Snake(((9, 4), (10, 4), (11, 4)), Direction.LEFT, name="P2")
    return p1, p2


@pytest.fixture
def dot(board):
    """A dot in the open, away from the faceoff snakes."""

    return Food(board, (6, 6))

