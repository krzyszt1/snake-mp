"""The shared movement vocabulary: four headings, turns and reversals."""

from snake_mp.directions import CLOCKWISE, OPPOSITE, Direction
from snake_mp.directions import apply, delta, is_reversal, manhattan, opposite
from snake_mp.directions import turn_left, turn_right


def test_directions_are_the_four_compass_headings():
    assert list(Direction) == [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
    assert {direction.value for direction in Direction} == {(0, -1), (0, 1), (-1, 0), (1, 0)}


def test_direction_value_is_the_step_it_takes():
    assert Direction.UP.value == (0, -1)
    assert Direction.DOWN.value == (0, 1)
    assert Direction.LEFT.value == (-1, 0)
    assert Direction.RIGHT.value == (1, 0)
    assert delta(Direction.UP) == (0, -1)
    assert delta(Direction.LEFT) == (-1, 0)


def test_apply_moves_one_cell_per_heading():
    assert apply((5, 4), Direction.UP) == (5, 3)
    assert apply((5, 4), Direction.DOWN) == (5, 5)
    assert apply((5, 4), Direction.LEFT) == (4, 4)
    assert apply((5, 4), Direction.RIGHT) == (6, 4)


def test_apply_lets_a_snake_walk_off_the_playground():
    # Wall detection is the board's job, so apply happily names an off-board cell.
    assert apply((0, 4), Direction.LEFT) == (-1, 4)
    assert apply((11, 7), Direction.DOWN) == (11, 8)


def test_turns_follow_the_clockwise_table():
    assert CLOCKWISE == (Direction.UP, Direction.RIGHT, Direction.DOWN, Direction.LEFT)
    assert turn_right(Direction.UP) is Direction.RIGHT
    assert turn_left(Direction.UP) is Direction.LEFT
    assert turn_right(Direction.LEFT) is Direction.UP


def test_turns_are_quarter_way_round_and_never_flip():
    for heading in Direction:
        left, right = turn_left(heading), turn_right(heading)
        assert left is not right
        assert left is not opposite(heading)
        assert right is not opposite(heading)
        assert turn_left(turn_right(heading)) is heading
        assert turn_right(turn_left(heading)) is heading


def test_reversal_matches_the_opposite_table():
    for heading in Direction:
        assert opposite(heading) is OPPOSITE[heading]
        assert opposite(opposite(heading)) is heading
        assert is_reversal(heading, opposite(heading))
        assert not is_reversal(heading, heading)
        assert not is_reversal(heading, turn_left(heading))


def test_manhattan_distance_counts_steps_between_cells():
    assert manhattan((0, 0), (10, 0)) == 10
    assert manhattan((6, 4), (6, 4)) == 0
    assert manhattan((1, 2), (4, 6)) == 7
    assert manhattan((4, 4), (1, 7)) == manhattan((1, 7), (4, 4))
