"""Place non-attacking queens using backtracking and partial-board pruning."""

from collections.abc import Iterator, Sequence
from math import comb

from ._validation import nonnegative_integer


def num_placements_entire(n: int) -> int:
    """Count ways to put n indistinguishable queens on an n-by-n board."""
    nonnegative_integer(n, "n")
    return comb(n * n, n)


def num_placements_one_in_row(n: int) -> int:
    """Count placements with one queen per row, before checking conflicts."""
    nonnegative_integer(n, "n")
    return n**n


def n_queens_valid(board: Sequence[int]) -> bool:
    """Check column and diagonal conflicts in a partial board.

    board[row] is the queen's column. Row uniqueness is implicit in this
    representation. Board width is not supplied, so this function checks
    conflicts and nonnegative integer columns, not a particular board size.
    """
    if any(isinstance(column, bool) or not isinstance(column, int) or column < 0
           for column in board):
        return False
    for row1 in range(len(board)):
        for row2 in range(row1 + 1, len(board)):
            if board[row1] == board[row2]:
                return False
            if abs(row1 - row2) == abs(board[row1] - board[row2]):
                return False
    return True


def n_queens_solutions(n: int) -> Iterator[list[int]]:
    """Yield every solution in deterministic column order.

    The empty board has one solution, []. Search stops down a branch as soon
    as its partial placement contains an attacking pair.
    """
    nonnegative_integer(n, "n")

    def search(board: list[int]) -> Iterator[list[int]]:
        if len(board) == n:
            yield board
            return
        for column in range(n):
            candidate = board + [column]
            if n_queens_valid(candidate):
                yield from search(candidate)

    return search([])
