"""Solve small Lights Out boards with breadth-first search."""

from collections import deque
from collections.abc import Iterator, Sequence
import random
from typing import Optional

from ._validation import nonnegative_integer

Move = tuple[int, int]


class LightsOutPuzzle:
    """A rectangular Boolean board: True is on; False is off.

    Pressing a cell toggles itself and its in-bounds orthogonal neighbors.
    Input boards and returned boards are copied to avoid accidental aliasing.
    """

    def __init__(self, board: Sequence[Sequence[bool]]) -> None:
        copied = [list(row) for row in board]
        if not copied or not copied[0]:
            raise ValueError("board must have at least one row and one column")
        width = len(copied[0])
        if any(len(row) != width for row in copied):
            raise ValueError("board must be rectangular")
        if any(not isinstance(cell, bool) for row in copied for cell in row):
            raise TypeError("board cells must be True or False")
        self._board = copied
        self.rows = len(copied)
        self.cols = width

    def get_board(self) -> list[list[bool]]:
        """Return an independent copy of the current board."""
        return [row[:] for row in self._board]

    def _state(self) -> tuple[tuple[bool, ...], ...]:
        return tuple(tuple(row) for row in self._board)

    def perform_move(self, row: int, col: int) -> None:
        nonnegative_integer(row, "row")
        nonnegative_integer(col, "col")
        if row >= self.rows or col >= self.cols:
            raise IndexError("move is outside the board")
        for r, c in ((row, col), (row - 1, col), (row + 1, col),
                     (row, col - 1), (row, col + 1)):
            if 0 <= r < self.rows and 0 <= c < self.cols:
                self._board[r][c] = not self._board[r][c]

    def scramble(self, seed: Optional[int] = None) -> None:
        """Apply random legal moves; a seed makes the sequence reproducible.

        Scrambling a solved board produces a solvable board. Applying this
        method to an arbitrary unsolvable board does not make it solvable.
        """
        rng = random.Random(seed)
        for row in range(self.rows):
            for col in range(self.cols):
                if rng.random() < 0.5:
                    self.perform_move(row, col)

    def is_solved(self) -> bool:
        return not any(cell for row in self._board for cell in row)

    def copy(self) -> "LightsOutPuzzle":
        return LightsOutPuzzle(self._board)

    def successors(self) -> Iterator[tuple[Move, "LightsOutPuzzle"]]:
        """Yield each legal press and the independent board it produces."""
        for row in range(self.rows):
            for col in range(self.cols):
                child = self.copy()
                child.perform_move(row, col)
                yield (row, col), child

    def find_solution(self) -> Optional[list[Move]]:
        """Return a shortest press sequence, [] if solved, or None if impossible.

        Each press costs one move, so BFS's first solved state has minimum
        length. Seen states are recorded when queued. The original board
        remains unchanged. The state space can have up to 2**(rows * cols)
        boards, making this a solver for small boards.
        """
        frontier = deque([(self.copy(), [])])
        seen = {self._state()}
        while frontier:
            puzzle, moves = frontier.popleft()
            if puzzle.is_solved():
                return moves
            for move, child in puzzle.successors():
                state = child._state()
                if state not in seen:
                    seen.add(state)
                    frontier.append((child, moves + [move]))
        return None


def make_puzzle(rows: int, cols: int) -> LightsOutPuzzle:
    """Create an all-off board with positive integer dimensions."""
    nonnegative_integer(rows, "rows")
    nonnegative_integer(cols, "cols")
    if rows == 0 or cols == 0:
        raise ValueError("rows and cols must both be positive")
    return LightsOutPuzzle([[False] * cols for _ in range(rows)])
