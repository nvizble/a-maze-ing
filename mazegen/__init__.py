"""API pública do gerador de labirintos."""

from .generator import EAST, SOUTH, MazeGenerator, move
from .pattern import Cell

__all__ = ["MazeGenerator", "Cell", "move", "EAST", "SOUTH"]
