"""The command line: the parser, folding options into a config, the entry point."""

import pytest

from snake_mp.cli import apply_options, build_parser, humans_for, main


@pytest.fixture()
def options():
    """Parse one command line the way :func:`main` does."""

    return build_parser().parse_args


@pytest.fixture()
def captured(capsys):
    """Run the tool with a captured stdout and hand back what it printed."""

    def run(*argv):
        code = main(list(argv))
        printed = capsys.readouterr().out
        return code, printed.splitlines()

    return run


def test_the_program_understands_its_own_name():
    assert build_parser().prog == "snake_mp"


def test_the_options_are_the_ones_the_manual_promises():
    parser = build_parser()
    assert sorted(action.dest for action in parser._actions if action.dest != "help") == [
        "delay",
        "dots",
        "fps",
        "frames",
        "growth",
        "headless",
        "height",
        "player1",
        "player2",
        "seed",
        "version",
        "width",
    ]


def test_every_option_has_a_long_form():
    parser = build_parser()
    for action in parser._actions:
        assert any(option.startswith("--") for option in action.option_strings)


def test_the_version_flag_needs_no_argument(options):
    assert options(["--version"]).version is True


def test_the_seats_are_only_ever_human_or_the_bot(options):
    assert options(["--player1", "ai", "--player2", "ai"]).player1 == "ai"


def test_an_unfamiliar_seat_is_turned_down():
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--player2", "spectator"])


def test_an_empty_command_line_keeps_the_default_round(options):
    config = apply_options(options([]))
    assert (config.width, config.height) == (40, 18)
    assert config.tick_delay_ms == 120
    assert config.seed is None


def test_the_board_size_survives_into_the_round(options):
    config = apply_options(options(["--width", "20", "--height", "10"]))
    assert (config.width, config.height) == (20, 10)


def test_the_frame_rate_is_carried_over_as_a_tick_delay(options):
    assert apply_options(options(["--fps", "10"])).tick_delay_ms == 100
    assert apply_options(options(["--fps", "3"])).tick_delay_ms == 333


def test_a_frame_rate_that_is_too_quick_for_any_board_still_ticks(options):
    assert apply_options(options(["--fps", "2000"])).tick_delay_ms == 1


def test_a_frame_rate_of_zero_is_no_frame_rate_at_all(options):
    assert apply_options(options(["--fps", "0"])).tick_delay_ms == 120


def test_the_delay_wins_whatever_the_frame_rate_says(options):
    assert apply_options(options(["--fps", "10", "--delay", "5"])).tick_delay_ms == 5


def test_the_growth_and_the_victory_are_carried_over(options):
    config = apply_options(options(["--growth", "3", "--dots", "4"]))
    assert config.growth_per_dot == 3
    assert config.dots_to_win == 4


def test_the_seed_is_copied_over_even_when_it_is_left_out(options):
    assert apply_options(options([])).seed is None
    assert apply_options(options(["--seed", "5"])).seed == 5


def test_the_keyboard_owns_both_snakes_by_default(options):
    assert humans_for(options([])) == (True, True)


def test_the_bot_takes_a_seat_the_player_does_not_claim(options):
    assert humans_for(options(["--player2", "ai"])) == (True, False)
    assert humans_for(options(["--player1", "ai", "--player2", "ai"])) == (False, False)


def test_the_version_flag_answers_and_leaves(captured):
    code, printed = captured("--version")
    assert code == 0
    assert printed == ["snake-mp 1.0.0"]


def test_a_headless_run_says_the_keyboard_is_not_there(captured):
    code, printed = captured("--headless", "1")
    assert code == 0
    assert printed[0] == "headless mode has no keyboard, both snakes are steered by the bot"


def test_a_headless_run_prints_the_frames_it_played(captured):
    code, printed = captured("--headless", "2", "--frames", "1", "--seed", "5", "--width", "12", "--height", "8")
    assert code == 0
    assert printed[1] == "tick 0 | P1 0  P2 0 | dot at x=1 y=7"
    assert sum(1 for line in printed if line.startswith("tick ")) == 4
    assert printed[-1] == "round still running"


def test_a_round_driven_from_a_pipe_falls_back_to_printed_frames(captured):
    code, printed = captured()
    assert code == 0
    assert printed[0] == "no terminal attached, falling back to --headless frames"
