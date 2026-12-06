"""Small search algorithms derived from Saiyada Shahnawaz's AI coursework."""

from .disks import solve_distinct_disks, solve_identical_disks
from .lights_out import LightsOutPuzzle, make_puzzle
from .queens import (
    n_queens_solutions,
    n_queens_valid,
    num_placements_entire,
    num_placements_one_in_row,
)

__all__ = [
    "LightsOutPuzzle",
    "make_puzzle",
    "n_queens_solutions",
    "n_queens_valid",
    "num_placements_entire",
    "num_placements_one_in_row",
    "solve_distinct_disks",
    "solve_identical_disks",
]
