"""Gere, salve e explore um labirinto no terminal."""

import sys
from pathlib import Path

from configuration import load_config
from display import run


def main() -> None:
    """Valide a linha de comando e apresente erros sem traceback."""
    try:
        if len(sys.argv) != 2:
            raise ValueError("uso: python3 a_maze_ing.py config.txt")
        run(load_config(Path(sys.argv[1])))
    except (KeyboardInterrupt, EOFError):
        print()
    except (OSError, ValueError, OverflowError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
