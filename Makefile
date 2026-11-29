# Two player snake in the terminal.
#
#   make          build the byte-compiled package (no dependencies to install)
#   make play     start the duel (needs a terminal)
#   make demo     print frames with the built-in bot, no terminal needed
#   make test     run the pytest suite
#   make clean    drop caches and build artefacts

PYTHON ?= python3

.PHONY: all build play demo test clean help

all: build

build:
	$(PYTHON) -m compileall -q snake_mp main.py

play:
	$(PYTHON) -m snake_mp

demo:
	$(PYTHON) -m snake_mp --headless --seed 7

test:
	$(PYTHON) -m pytest -q

clean:
	rm -rf __pycache__ */__pycache__ snake_mp/__pycache__ build dist *.egg-info
	find . -name "*.pyc" -delete

help:
	@printf 'targets: build play demo test clean\n'
