"""`python main.py` starts the same duel as `python -m snake_mp`."""

import sys

from snake_mp.cli import main

if __name__ == "__main__":
    sys.exit(main())
