"""A small greedy bot so one player can leave the duel to the machine.

It only ever looks one tick ahead: it refuses headings that crash, never picks a
head-on collision it can win outright, and otherwise walks towards the dot.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from .board import Board
from .directions import Direction, apply, manhattan, opposite, turn_left, turn_right
from .rules import evaluate_step
from .snake import Snake

ALL_DIRECTIONS = (Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT)


def _candidates(snake: Snake) -> Tuple[Direction, ...]:
    """Headings worth trying: straight on first, then the two turns."""

    return (snake.direction, turn_left(snake.direction), turn_right(snake.direction))


def _projected_bodies(snakes: Tuple[Snake, ...], outcome) -> List[Tuple[Tuple[int, int], ...]]:
    """Where every snake would end up after the tick the outcome describes."""

    bodies: List[Tuple[Tuple[int, int], ...]] = []
    for index, snake in enumerate(snakes):
        head = outcome.new_heads[index]
        if head is None:
            bodies.append(tuple(snake.body))
            continue
        body = [head] + list(snake.body)
        if not outcome.grow[index]:
            body.pop()
        bodies.append(tuple(body))
    return bodies


def _safety(board: Board, occupied, cell) -> int:
    """How many headings would still be open to the snake from a cell."""

    open_heads = 0
    for direction in ALL_DIRECTIONS:
        nxt = apply(cell, direction)
        if not board.inside(nxt) or nxt in occupied:
            continue
        open_heads += 1
    return open_heads


def choose_direction(game, player: int) -> Direction:
    """The heading the bot would steer a snake into for the next tick."""

    board: Board = game.board
    snake: Snake = game.snakes[player]
    food = game.food.position

    best_score = None
    best_direction = None
    for preference, direction in enumerate(_candidates(snake)):
        trial = tuple(candidate.copy() for candidate in game.snakes)
        trial[player].direction = direction
        outcome = evaluate_step(board, trial, food)

        if player in outcome.crashed:
            continue
        if outcome.head_on:
            continue

        new_head = outcome.new_heads[player]
        if new_head is None:
            continue

        bodies = _projected_bodies(trial, outcome)
        own_body = bodies[player]
        blockers = set(own_body[:-1])
        for index, body in enumerate(bodies):
            if index != player:
                blockers |= set(body)
        safety = _safety(board, blockers, new_head)
        distance = manhattan(new_head, food) if food is not None else 0
        score = (-safety, distance, preference)

        if best_score is None or score < best_score:
            best_score = score
            best_direction = direction

    if best_direction is None:
        return snake.direction
    return best_direction


def choose_moves(game) -> Dict[int, Direction]:
    """Headings for every snake the bot is steering."""

    return {index: choose_direction(game, index) for index in game.alive_players()}
