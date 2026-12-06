"""Find shortest linear disk-movement solutions with breadth-first search."""

from collections import deque
from collections.abc import Iterator
from typing import Optional

from ._validation import nonnegative_integer

Move = tuple[int, int]
State = tuple[Optional[int], ...]


def _successors(state: State) -> Iterator[tuple[Move, State]]:
    for source, disk in enumerate(state):
        if disk is None:
            continue
        for offset in (-1, 1, -2, 2):
            target = source + offset
            if not 0 <= target < len(state) or state[target] is not None:
                continue
            if abs(offset) == 2 and state[(source + target) // 2] is None:
                continue
            child = list(state)
            child[target], child[source] = child[source], None
            yield (source, target), tuple(child)


def _shortest_path(start: State, goal: State) -> Optional[list[Move]]:
    frontier = deque([start])
    # Store one predecessor per state instead of copying each path in the queue.
    previous: dict[State, Optional[tuple[State, Move]]] = {start: None}
    while frontier:
        state = frontier.popleft()
        if state == goal:
            result = []
            link = previous[state]
            while link is not None:
                parent, move = link
                result.append(move)
                link = previous[parent]
            result.reverse()
            return result
        for move, child in _successors(state):
            if child not in previous:
                previous[child] = (state, move)
                frontier.append(child)
    return None


def _check_inputs(length: int, n: int) -> None:
    nonnegative_integer(length, "length")
    nonnegative_integer(n, "n")
    if n > length:
        raise ValueError("n must not exceed length")


def solve_identical_disks(length: int, n: int) -> Optional[list[Move]]:
    """Move n interchangeable disks from the left end to the right end.

    A disk slides one cell into an empty cell, or jumps two cells over one
    occupied cell into an empty cell. Both directions are allowed. Return
    a shortest list of (source, target) moves, or None when impossible.
    Empty and already-solved boards return [].
    """
    _check_inputs(length, n)
    start = (1,) * n + (None,) * (length - n)
    goal = (None,) * (length - n) + (1,) * n
    return _shortest_path(start, goal)


def solve_distinct_disks(length: int, n: int) -> Optional[list[Move]]:
    """Move labelled disks to the right end, reversing their order.

    Disk labels start at 0. For example, (0, 1, None, None) must become
    (None, None, 1, 0). Movement rules match solve_identical_disks.
    Return a shortest move list, None when impossible, or [] if solved.
    """
    _check_inputs(length, n)
    start = tuple(range(n)) + (None,) * (length - n)
    goal = (None,) * (length - n) + tuple(reversed(range(n)))
    return _shortest_path(start, goal)
