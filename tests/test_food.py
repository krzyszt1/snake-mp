"""The single shared dot both snakes race for."""

import random

from snake_mp.food import Food


def test_dot_starts_on_the_requested_cell():
    assert Food((6, 6)).position == (6, 6)
    assert Food().position is None


def test_place_and_clear_move_the_only_dot():
    food = Food()
    assert food.place((2, 3)) == (2, 3)
    assert food.position == (2, 3)
    food.clear()
    assert food.position is None


def test_has_dot_tracks_the_position():
    food = Food()
    assert not food.has_dot
    food.place((1, 1))
    assert food.has_dot
    food.clear()
    assert not food.has_dot


def test_respawn_never_walks_off_the_free_cells():
    rng = random.Random(3)
    food = Food()
    cells = ((0, 0), (1, 0), (0, 1))
    picked = food.respawn(cells, rng)
    assert picked == food.position
    assert picked in cells


def test_respawn_is_deterministic_for_a_seeded_rng():
    cells = tuple((x, y) for y in range(3) for x in range(3))
    first = Food().respawn(cells, random.Random(9))
    second = Food().respawn(cells, random.Random(9))
    assert first == second


def test_respawn_leaves_the_dot_off_a_full_board():
    food = Food((1, 1))
    assert food.respawn((), random.Random(1)) is None
    assert food.position is None


def test_copy_is_an_independent_dot():
    original = Food((4, 4))
    duplicate = original.copy()
    duplicate.place((5, 5))
    assert original.position == (4, 4)
    assert duplicate.position == (5, 5)


def test_repr_shows_the_dot_as_a_cell():
    assert repr(Food((4, 4))) == "Food(position=(4, 4))"
    assert repr(Food()) == "Food(position=None)"
