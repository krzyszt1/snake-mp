"""Game: board + two snakes + one shared dot + rules, wired into a playable round.

No curses, no input and no printing live here, which is what lets the tests drive
a whole round with plain function calls.
"""

from __future__ import annotations

import random
from enum import Enum
from typing import Dict, List, Optional, Sequence, Tuple

from .board import Board
from .config import GameConfig, PLAYERS, SnakeSetup, default_snake_setups, start_cells
from .directions import Direction, opposite
from .food import Food
from .rules import describe, evaluate_step
from .snake import Snake


class GameStatus(Enum):
    """How far the round has gotten."""

    ONGOING = "ongoing"
    CRASH = "crash"
    DRAW = "draw"
    TARGET_REACHED = "target reached"
    BOARD_FULL = "board full"

class Game:
    """Owns one round. Pure logic: no curses, no input, no printing."""

    def __init__(self, config: Optional[GameConfig] = None, *, seed: Optional[int] = None, rng: Optional[random.Random] = None) -> None:
        self.config: GameConfig = config if config is not None else GameConfig()
        seed_value = seed if seed is not None else self.config.seed
        self.rng: random.Random = rng if rng is not None else random.Random(seed_value)
        self.board: Board = Board(self.config.width, self.config.height)

        setups = self._setups()
        if len(setups) != PLAYERS:
            raise ValueError("this game is built for exactly two snakes")

        snakes: List[Snake] = []
        for index, setup in enumerate(setups):
            snakes.append(
                Snake(
                    start_cells(setup),
                    setup.direction,
                    name=setup.name,
                    symbol=setup.symbol,
                    head_symbol=setup.head_symbol,
                    color=setup.color,
                )
            )
        self._check_lineup(snakes)
        self.snakes: Tuple[Snake, ...] = tuple(snakes)

        self.food: Food = Food()
        self._respawn_food()

        self.tick: int = 0
        self.status: GameStatus = GameStatus.ONGOING
        self.winner: Optional[int] = None
        self.crash_tags: Dict[int, Tuple[str, ...]] = {}
        self.last_outcome = None

    def _setups(self) -> Tuple[SnakeSetup, ...]:
        """The starting line-up for this board."""

        return self.config.snake_setups(self.board.width, self.board.height)

    def _check_lineup(self, snakes: Sequence[Snake]) -> None:
        for index, snake in enumerate(snakes):
            for cell in snake.body:
                if not self.board.inside(cell):
                    raise ValueError(
                        f"snake {index + 1} starts outside the playground at {cell}"
                    )
        for first in range(len(snakes)):
            for second in range(first + 1, len(snakes)):
                shared = snakes[first].cells() & snakes[second].cells()
                if shared:
                    raise ValueError(
                        f"snakes {first + 1} and {second + 1} start on the same cell {sorted(shared)[0]}"
                    )

    # -- steering ---------------------------------------------------------

    def set_direction(self, index: int, direction: Direction) -> bool:
        """Steer one snake. Reversals are ignored, like in classical snake."""

        if not isinstance(direction, Direction):
            raise TypeError("direction must be one of the four Direction members")
        snake = self.snakes[index]
        if not snake.alive or direction is snake.direction:
            return False
        if direction is opposite(snake.direction):
            return False
        snake.direction = direction
        return True

    def set_directions(self, directions: Dict[int, Direction]) -> Dict[int, bool]:
        """Steer several snakes at once; report which requests were accepted."""

        return {index: self.set_direction(index, direction) for index, direction in directions.items()}


    # -- the tick ---------------------------------------------------------

    def step(self):
        """Advance the round by one tick and return the :class:`StepOutcome`."""

        if self.status is not GameStatus.ONGOING:
            raise RuntimeError("round is over, call reset() to start a new one")

        outcome = evaluate_step(self.board, self.snakes, self.food.position)

        for index, snake in enumerate(self.snakes):
            if not snake.alive:
                continue
            target = outcome.new_heads[index]
            if target is None:
                continue
            snake.move(target, grow=outcome.grow[index])
            if outcome.ate[index]:
                snake.eat(self.config.growth_per_dot)

        for index in outcome.crashed:
            self.snakes[index].kill()
            self.crash_tags[index] = outcome.reasons[index]

        if any(outcome.ate):
            self._respawn_food()

        self.tick += 1
        self.last_outcome = outcome
        self._update_status()
        return outcome

    def reset(self) -> None:
        """Kick off a fresh round on the same board; scores are cleared too."""

        for snake, setup in zip(self.snakes, self._setups()):
            snake.reset(start_cells(setup), setup.direction)
        self.food.clear()
        self._respawn_food()
        self.tick = 0
        self.status = GameStatus.ONGOING
        self.winner = None
        self.crash_tags = {}
        self.last_outcome = None

    # -- board queries ----------------------------------------------------

    def occupied_cells(self) -> frozenset:
        return frozenset(cell for snake in self.snakes for cell in snake.body)

    def free_cells(self) -> Tuple[Tuple[int, int], ...]:
        taken = self.occupied_cells()
        return tuple(cell for cell in self.board.cells() if cell not in taken)

    def alive_players(self) -> Tuple[int, ...]:
        return tuple(index for index, snake in enumerate(self.snakes) if snake.alive)

    def dead_players(self) -> Tuple[int, ...]:
        return tuple(index for index, snake in enumerate(self.snakes) if not snake.alive)

    def _respawn_food(self) -> Optional[Tuple[int, int]]:
        """Reborn the dot on a free cell, or leave it off a full board."""

        self.food.clear()
        free = self.free_cells()
        if not free:
            return None
        return self.food.respawn(free, self.rng)

    def _update_status(self) -> None:
        dead = self.dead_players()
        if len(dead) == len(self.snakes):
            self.status = GameStatus.DRAW
            self.winner = None
            return
        if dead:
            self.status = GameStatus.CRASH
            self.winner = self.alive_players()[0]
            return
        target = self.config.dots_to_win
        if target is not None:
            finished = tuple(
                index for index, snake in enumerate(self.snakes) if snake.score >= target
            )
            if finished:
                self.status = GameStatus.TARGET_REACHED
                self.winner = max(finished, key=lambda index: self.snakes[index].score)
                return
        if self.food.position is None:
            self.status = GameStatus.BOARD_FULL
            self.winner = None

    def is_over(self) -> bool:
        return self.status is not GameStatus.ONGOING

    def scores(self) -> Dict[str, int]:
        return {snake.name: snake.score for snake in self.snakes}

    def result_text(self) -> str:
        """One line explaining how the round ended, for the game-over banner."""

        if self.status is GameStatus.ONGOING:
            return "round still running"
        if self.status is GameStatus.BOARD_FULL:
            return "playground is full, the dot has nowhere to go"
        if self.status is GameStatus.DRAW:
            reasons = " / ".join(describe(tags) for tags in self.crash_tags.values())
            return f"both snakes crashed: {reasons}"
        if self.winner is None:
            return "round over"
        winner = self.snakes[self.winner]
        if self.status is GameStatus.TARGET_REACHED:
            return f"{winner.name} reached the target first"
        losers = [index for index in self.dead_players() if index != self.winner]
        if not losers:
            losers = [index for index in self.crash_tags if index != self.winner]
        if not losers:
            return f"{winner.name} wins"
        loser_index = losers[0]
        return f"{winner.name} wins, {self.snakes[loser_index].name} {describe(self.crash_tags[loser_index])}"
