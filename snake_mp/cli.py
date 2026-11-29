"""Command line entry point: `python -m snake_mp`."""

from __future__ import annotations

import argparse
import sys

from .ai import choose_direction
from .config import GameConfig
from .curses_ui import run
from .game import Game
from .render import build_frame, frame_text, scoreboard

DEFAULT_WIDTH = 40
DEFAULT_HEIGHT = 18
DEFAULT_FPS = 8.33


def build_parser() -> argparse.ArgumentParser:
    """The knobs the game exposes on the command line."""

    parser = argparse.ArgumentParser(
        prog="snake_mp",
        description="Two player snake in the terminal: WASD versus the arrow keys.",
        epilog="Examples: python -m snake_mp --player2 ai        python -m snake_mp --headless --seed 7",
    )
    parser.add_argument("--width", type=int, default=None, metavar="CELLS", help="playground width (terminal mode shrinks it to fit)")
    parser.add_argument("--height", type=int, default=None, metavar="CELLS", help="playground height (terminal mode shrinks it to fit)")
    parser.add_argument("--fps", type=float, default=None, metavar="TICKS", help="ticks per second (default %s)" % DEFAULT_FPS)
    parser.add_argument("--delay", type=int, default=None, metavar="MS", help="milliseconds per tick, overrides --fps")
    parser.add_argument("--growth", type=int, default=None, metavar="CELLS", help="extra body cells per dot eaten (default 1)")
    parser.add_argument("--dots", type=int, default=None, metavar="DOTS", help="dots a snake must eat to win the round")
    parser.add_argument("--seed", type=int, default=None, metavar="N", help="seed the dot placements (same seed, same round)")
    parser.add_argument("--player1", choices=("human", "ai"), default="human", help="who steers snake 1 (default human)")
    parser.add_argument("--player2", choices=("human", "ai"), default="human", help="who steers snake 2 (default human)")
    parser.add_argument("--headless", nargs="?", type=int, const=200, default=None, metavar="TICKS", help="run without a terminal, print frames and stop after TICKS ticks")
    parser.add_argument("--frames", type=int, default=10, metavar="N", help="print every N-th frame in headless mode (default 10)")
    parser.add_argument("--version", action="store_true", help="print the version and exit")
    return parser


def apply_options(args) -> GameConfig:
    """Fold the parsed options into a :class:`GameConfig`."""

    config = GameConfig()
    if args.width:
        config.width = args.width
    if args.height:
        config.height = args.height
    if args.fps:
        config.tick_delay_ms = max(1, int(1000 / args.fps))
    if args.delay:
        config.tick_delay_ms = args.delay
    if args.growth:
        config.growth_per_dot = args.growth
    if args.dots:
        config.dots_to_win = args.dots
    config.seed = args.seed
    return config


def humans_for(args) -> Tuple[bool, ...]:
    """Which snakes the keyboard steers (the rest go to the bot)."""

    return (args.player1 == "human", args.player2 == "human")


def main(argv=None) -> int:
    """Parse the options and start the round (or the headless demo)."""

    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print("snake-mp 1.0.0")
        return 0

    config = apply_options(args)
    humans = humans_for(args)

    if args.headless is not None:
        return _headless(config, humans, max_ticks=args.headless, every=args.frames)
    if not sys.stdout.isatty():
        print("no terminal attached, falling back to --headless frames")
        return _headless(config, humans, max_ticks=200, every=args.frames)
    return run(config, humans)


def _headless(config: GameConfig, humans, max_ticks: int, every: int) -> int:
    """Drive a round with the built-in bot and print frames instead of animating."""

    if any(humans):
        print("headless mode has no keyboard, both snakes are steered by the bot")
    game = Game(config)
    print(build_frame(game)[0])
    for tick in range(max_ticks):
        if game.is_over():
            break
        for index in game.alive_players():
            game.set_direction(index, choose_direction(game, index))
        game.step()
        if every and (tick + 1) % every == 0:
            print("\n".join(build_frame(game)))
    print("\n" + "\n".join(build_frame(game)))
    print(scoreboard(game))
    print(game.result_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
