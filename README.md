# AI Fundamentals

Python puzzle solvers using backtracking and breadth-first search.

The current collection contains three search problems. Each has a small runnable
example, documented rules, and correctness checks. It uses the Python standard
library only.

## Run it

Use **Python 3.10 or newer**. From this folder:

```bash
python3 -m ai_fundamentals demo
python3 -m unittest discover -s tests -v
```

The demo enumerates the eight-queens solutions and solves small Lights Out and
disk-movement examples. The exact output from a verified run is saved in
[examples/demo_output.txt](examples/demo_output.txt).

Run one problem at a time:

```bash
python3 -m ai_fundamentals queens 8 --limit 1
python3 -m ai_fundamentals lights-out
python3 -m ai_fundamentals disks 5 3
python3 -m ai_fundamentals disks 5 3 --distinct
```

All coordinates and disk positions are **zero-based**. The queens command shows
up to `--limit` solutions; it does not claim to count all solutions when a display
limit is used.

## Problems and algorithms

| Problem | Goal | Approach |
| --- | --- | --- |
| N-Queens | Place one queen per row without shared columns or diagonals | Backtracking; stop exploring a partial board as soon as two queens attack |
| Lights Out | Turn every light off by pressing cells | Breadth-first search over board states |
| Identical disks | Move interchangeable disks from the left end to the right end | Breadth-first search over occupied and empty positions |
| Distinct disks | Move labelled disks to the right end in reverse order | Breadth-first search that also tracks each disk's identity |

### N-Queens

The list `[1, 3, 0, 2]` represents a four-queens solution: the queen in row 0 is
in column 1, the queen in row 1 is in column 3, and so on. Placing at most one
queen per row removes row conflicts by construction. The solver checks columns
and diagonals after each additional placement.

For eight queens the solver returns **92 distinct placements**. Rotations and
reflections are counted as separate placements.

```python
from ai_fundamentals import n_queens_solutions

print(list(n_queens_solutions(4)))
# [[1, 3, 0, 2], [2, 0, 3, 1]]
```

`num_placements_entire(n)` counts the ways to choose `n` cells from an `n * n`
board before conflict checks. `num_placements_one_in_row(n)` counts placements
with one queen per row before column and diagonal checks. These are search-space
counts, not counts of valid solutions.

### Lights Out

A press toggles the selected cell and its in-bounds neighbors above, below,
left, and right. `True` means a light is on. The goal is an all-`False` board.

```python
from ai_fundamentals import make_puzzle

puzzle = make_puzzle(3, 3)
puzzle.perform_move(1, 1)
moves = puzzle.find_solution()
print(moves)  # [(1, 1)]

if moves is not None:
    for row, col in moves:
        puzzle.perform_move(row, col)
print(puzzle.is_solved())  # True
```

Every press has the same cost, so breadth-first search returns a shortest move
sequence. `find_solution()` leaves the original board unchanged. It returns
`[]` for an already-solved board and `None` for an unsolvable board. Board inputs,
copies, and the lists returned by `get_board()` do not share mutable rows.

### Linear disk movement

A disk may slide one position into an empty cell, or jump two positions over
one occupied cell into an empty cell. Both left and right moves are allowed.
Every move has cost one. A move is returned as `(source, target)`.

For distinct disks, a four-cell example starts as `(0, 1, None, None)` and aims
for `(None, None, 1, 0)`. For identical disks, only the occupied positions matter.

```python
from ai_fundamentals import solve_identical_disks, solve_distinct_disks

print(solve_identical_disks(5, 3))
# [(1, 3), (0, 1), (2, 4), (1, 2)]

print(solve_distinct_disks(5, 3))
# [(1, 3), (2, 1), (0, 2), (2, 4), (1, 2)]
```

The solvers return a shortest move list, `[]` if the goal is already reached,
and `None` if the goal cannot be reached. The empty case `(length=0, n=0)` returns
`[]`. Length and disk count must be nonnegative integers with `n <= length`.

## What was checked

The local suite passed **24 tests on both Python 3.12.16 and Python 3.13.5** on
December 6, 2026. Python 3.10 syntax was checked, but that interpreter was not
available for a local runtime test. The GitHub Actions workflow is configured
to test Python 3.10 and 3.13 after publication; it has not run for this new
repository.

The checks include:

- Known N-Queens solution counts, including all 92 eight-queens placements;
  independent column and diagonal checks; and duplicate detection.
- Every one of the 64 possible 2-by-3 Lights Out boards, compared with an
  independent exhaustive button-subset oracle for solvability and minimum
  press count.
- Both disk variants for every `0 <= n <= length <= 4`, compared with an
  independently enumerated state graph and Floyd-Warshall minimum distances.
  Returned moves are also checked for legality and their final state.
- Input boundaries, board-copy independence, deterministic scrambling, and
  the command-line examples.

These small exhaustive checks support correctness on those instances. They do
not constitute exhaustive verification for arbitrary board sizes.

A one-time migration check also compared the revised solvers with the original
submission on 127 supported-input examples. The solution lists and returned
paths matched exactly. This comparison excludes intentionally changed input
validation and the newly supported empty distinct-disk case.

## Source layout

| Path | Contents |
| --- | --- |
| `ai_fundamentals/queens.py` | N-Queens placement counts, validation, and backtracking |
| `ai_fundamentals/lights_out.py` | Board operations and breadth-first search |
| `ai_fundamentals/disks.py` | Identical and distinct disk solvers |
| `ai_fundamentals/__main__.py` | Command-line examples |
| `tests/` | Correctness, shortest-path, boundary, and command-line checks |
| `examples/demo_output.txt` | Output captured from the runnable demo |

## Scope and learning

This collection explores how a problem's representation changes its search
space, how partial checks prune N-Queens branches, and why BFS finds shortest
paths when all moves cost the same. Seen-state tracking prevents repeated work
on the same puzzle state.

Search costs grow quickly. An `r`-by-`c` Lights Out board can have up to
`2 ** (r * c)` states, and disk identity creates additional states. The examples
and tests deliberately use small boards. The repository contains no measured
performance comparison against optimized puzzle solvers.

