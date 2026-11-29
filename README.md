# Snake MP

Two-player snake in the terminal: both duellists share one keyboard, one
playground and a single dot. Everything is plain Python standard library — no
third-party packages, no build step, no assets.

```text
$ python3 -m snake_mp --headless 2 --frames 3 --seed 7 --width 12 --height 8
headless mode has no keyboard, both snakes are steered by the bot
tick 0 | P1 0  P2 0 | dot at x=5 y=3

tick 2 | P1 0  P2 0 | dot at x=5 y=3
==============
|            |
|            |
|            |
|    A*      |
|   aa Bbb   |
|            |
|            |
|            |
==============
P1 0  P2 0
round still running
```

## Requirements

- CPython 3.12 (developed on 3.12.16), standard library only.
- A terminal for the interactive game: the front-end in
  [`snake_mp/curses_ui.py`](snake_mp/curses_ui.py) uses the stdlib `curses`
  module, which stock Windows does not provide. Headless mode works
  everywhere and needs no terminal.

## Playing

```bash
python3 -m snake_mp     # package entry point (snake_mp/__main__.py)
python3 main.py         # same duel through main.py
make play               # same thing through the Makefile
```

The duel opens in the terminal and sizes itself to the window (see
`curses_ui.fit_size`).

### Controls

| Player | Steers with | Body / head | Colour |
| ------ | ----------- | ----------- | ------ |
| P1 | `w` `a` `s` `d` | `a` / `A` | green (`color=2`) |
| P2 | arrow keys | `b` / `B` | red (`color=4`) |

Other keys, from [`snake_mp/input.py`](snake_mp/input.py) and the curses front-end:

| Key | Effect |
| --- | ------ |
| `h`, `H`, `?` | show the control legend (`P1 w/a/s/d   P2 arrows   q quits`) |
| `q`, `Q`, `Esc` | quit the game |
| `r` | after a finished round, start another duel (any key except the quit keys restarts; the banner says `press r to duel again, q to quit`) |

Only the freshest key per player counts: pressing left and then up between two
ticks means up (`InputBuffer.record` / `InputBuffer.take`).

Other symbols on screen: `*` the shared dot, `=` top/bottom walls, `|` side
walls, and a one-line status header (`tick N | P1 s  P2 s | dot at x=… y=…`,
which also gains the round status in caps once the duel ends —
`tick 20 | P1 3  P2 1 | dot at x=6 y=0 | TARGET REACHED`).

## Command line

All flags are optional; `python3 -m snake_mp --help` prints the same list.

| Flag | Default | Meaning |
| ---- | ------- | ------- |
| `--width CELLS`, `--height CELLS` | `40`, `18` | playground size in cells (the board needs at least 5×5, and 8 cells wide for the default line-up) |
| `--fps TICKS` | `8.33` | ticks per second; sets the tick delay to `max(1, 1000 // fps)` ms |
| `--delay MS` | `120` | milliseconds per tick; applied after `--fps`, so it wins when both are given |
| `--growth CELLS` | `1` | extra body cells queued up when a snake eats the dot |
| `--dots DOTS` | none | dots a snake must eat to end the round (`GameStatus.TARGET_REACHED`) |
| `--seed N` | none | seed the dot placements (same seed, same round) |
| `--player1`, `--player2` | `human` | `human` or `ai` per seat (`choices=("human", "ai")`) |
| `--headless [TICKS]` | `200` | run without a terminal, print frames and stop after TICKS ticks |
| `--frames N` | `10` | print every N-th frame in headless mode |
| `--version` | — | print `snake-mp 1.0.0` and exit |

```bash
make play                                        # human vs human
python3 -m snake_mp --width 60 --height 24 --seed 1234
python3 -m snake_mp --dots 5                     # first to five dots wins
python3 -m snake_mp --player1 ai --player2 ai    # watch two bots duel
python3 -m snake_mp --headless --seed 7          # `make demo`
python3 -m snake_mp --headless 40 --frames 4 --width 20 --height 10
```

In headless mode there is no keyboard, so both snakes are steered by the bot
regardless of `--player1/--player2`, and the run is capped at `TICKS` ticks
(default 200). Frames print every `--frames` ticks, and the last frame, the
scoreboard (`P1 7  P2 5`) and the result line always print. The same fallback
also kicks in when stdout is not a terminal — a pipe, a CI job, `make play`
without a tty — where `snake_mp.cli.main()` prints
`no terminal attached, falling back to --headless frames` and runs 200 ticks.

## Rules

The rules live in [`snake_mp/rules.py`](snake_mp/rules.py) as pure functions —
nothing there renders, reads input or touches randomness, which is what makes the
whole suite testable. One tick is predicted by
`evaluate_step(board, snakes, food_position)` and returned as an immutable
`StepOutcome` before anything is mutated.

Order the checks are applied, in short:

1. a snake leaving the playground crashes into a wall (`CRASH_WALL`);
2. two snakes aiming at the same cell, or swapping heads, crash together
   (`CRASH_HEAD_ON`);
3. a snake whose target cell is covered by any snake crashes (`CRASH_OPPONENT`);
4. a snake running into its own body crashes (`CRASH_SELF`);
5. the tail tip a moving snake vacates this very tick is **not** blocking, so
   tail chasing stays legal;
6. a snake may only claim the dot when it survives the tick.

Steering notes:

- exactly two snakes share the dot (`config.PLAYERS = 2`); a `Game` built with
  any other line-up raises `ValueError`;
- each snake starts 3 cells long (`snake.MIN_START_LENGTH`) on the middle row,
  facing the other snake (`config.default_snake_setups`);
- reversals are ignored, like classical snake (`Game.set_direction` returns
  `False` for a flip onto the snake's own neck);
- `--growth` cells of growth queue up per dot, so growth can be spent over
  later ticks (`snake.pending_growth`).

A round ends in one of the `GameStatus` states: `ONGOING`, `CRASH` (one snake
dead, the other wins), `DRAW` (both dead), `TARGET_REACHED` (`--dots` reached),
`BOARD_FULL` (the dot has nowhere to go). `Game.result_text()` turns that into
the banner line, e.g. `P1 wins, P2 hit the wall`.

## Project layout

The package is split by role, so the game logic stays independent of the screen:

| Module | Role |
| ------ | ---- |
| `snake_mp/board.py` | the walled rectangle: `Board`, `inside`, `cells`, `rows` |
| `snake_mp/snake.py` | one snake: body chain, direction, score, alive, growth |
| `snake_mp/food.py` | the single shared `Food` dot and its respawn |
| `snake_mp/directions.py` | the four headings, turns, `opposite`, `manhattan` |
| `snake_mp/rules.py` | one tick as a pure function: `evaluate_step`, crash tags |
| `snake_mp/game.py` | owns a round: board + two snakes + dot + rules |
| `snake_mp/config.py` | the tunable knobs (`GameConfig`, `SnakeSetup`) |
| `snake_mp/input.py` | key → heading tables for two players (`CONTROLS`, `InputBuffer`) |
| `snake_mp/render.py` | frames as plain text (`build_frame`, `frame_text`, `scoreboard`) |
| `snake_mp/curses_ui.py` | the curses front-end (the only module touching the terminal) |
| `snake_mp/ai.py` | the one-look-ahead greedy bot (`choose_direction`, `choose_moves`) |
| `snake_mp/cli.py` | argument parsing and the human/headless wiring |

Coordinates are `(x, y)` with `x` growing right and `y` growing down, which is
how terminals address characters. `snake_mp/__init__.py` re-exports the public
surface (`__all__`) and carries `__version__ = "1.0.0"`.

## Using the engine as a library

The engine is importable without a terminal; the tests do exactly this.

```python
from snake_mp.ai import choose_moves
from snake_mp.config import GameConfig
from snake_mp.directions import Direction
from snake_mp.game import Game
from snake_mp.render import frame_text

game = Game(GameConfig(width=12, height=8, seed=7, dots_to_win=3))

game.set_direction(0, Direction.UP)          # steering returns True if accepted
outcome = game.step()                        # StepOutcome: ate, crashed, reasons, ...

while not game.is_over():
    game.set_directions(choose_moves(game))  # bot steers both snakes
    game.step()

print(game.result_text(), game.scores())     # 'P1 reached the target first' {'P1': 3, 'P2': 1}
print(frame_text(game).splitlines()[0])      # status header line
```

Run it from the repo root (`python3 script.py`) so `snake_mp` is importable, or
`python3 -m` a module inside the package.

`GameConfig(...)` knobs are `width`, `height`, `tick_delay_ms`, `growth_per_dot`,
`dots_to_win`, `seed`, `food_symbol`, `setups`. `Game(config)` also takes an
explicit `seed=` or a ready-made `rng=` for reproducible dot placement.

## Tests

```bash
make test                              # python3 -m pytest -q
python3 -m pytest -q                   # pytest.ini: testpaths = tests, pythonpath = .
python3 -m pytest tests/test_cli.py -v # one module at a time
```

The suite is **183 tests**, one file per module, and it runs in about 0.1s:

| Test file | Tests | Test file | Tests |
| --------- | ----- | --------- | ----- |
| `tests/test_ai.py` | 15 | `tests/test_food.py` | 8 |
| `tests/test_board.py` | 11 | `tests/test_game.py` | 30 |
| `tests/test_cli.py` | 20 | `tests/test_input.py` | 18 |
| `tests/test_config.py` | 8 | `tests/test_render.py` | 15 |
| `tests/test_curses_ui.py` | 14 | `tests/test_rules.py` | 20 |
| `tests/test_directions.py` | 8 | `tests/test_snake.py` | 16 |

The tests call the real APIs (`Game.step()`, `evaluate_step`, `build_frame`,
`InputBuffer`, the CLI parser) and never open `curses.wrapper`, so no terminal is
needed to exercise a whole round.

## Makefile

| Target | What it does |
| ------ | ------------ |
| `make`, `make build` | byte-compile the package (`compileall -q snake_mp main.py`) — there is nothing to install |
| `make play` | start the duel (needs a terminal) |
| `make demo` | print frames with the built-in bot (`python3 -m snake_mp --headless --seed 7`) |
| `make test` | run the pytest suite |
| `make clean` | drop `__pycache__`, caches and build artefacts |
| `make help` | list the targets |

`PYTHON ?= python3`, so `make play PYTHON=pypy3` (or similar) switches
interpreter.

## Notes & gotchas

- `Board` accepts 5×5 and up (`board.MIN_INNER_SIZE = 5`), but the default duel
  line-up puts the heads at `x = 3` and `x = width - 4`, so boards narrower than
  **8 cells** make the two snakes start on top of each other and `Game` raises
  `ValueError` (`Game._check_lineup`). Narrow boards need a custom `SnakeSetup`
  pair passed through `GameConfig.setups`.
- Two bots with no win target can wander forever: `ai.choose_direction` refuses
  headings that crash or force a head-on, so nothing is left to end the round.
  `--headless` caps the run at `TICKS` ticks (200 by default); in library code
  pass `dots_to_win=` or cap the loop on `game.tick`.
- The curses front-end shrinks the board to fit the window (`fit_size`) and
  clamps it to `MIN_BOARD = 5`, so a small terminal plays a small board even
  when `--width/--height` ask for a bigger one.
- Options are parsed with plain `int`/`float` types and folded into the config by
  `apply_options`, which only applies truthy values: `--fps 0`, `--delay 0` and
  `--width 0` are ignored and keep the defaults. A non-integer value exits with
  argparse's message (`snake_mp: error: argument --seed: invalid int value: 'banana'`,
  exit code 2), while an impossible board such as `--width -5` lets the `Board`
  check reach the top level (`ValueError: Playground must be at least 5x5 cells,
  got -5x18`, exit code 1).
- `.devcontainer/` holds a ready-made dev container; `.gitignore` keeps
  `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.coverage`, `dist/` and `build/`
  out of the repo.

