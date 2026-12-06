from itertools import permutations
import math
import unittest

from ai_fundamentals import solve_distinct_disks, solve_identical_disks


def start_and_goal(length, n, distinct):
    labels = tuple(range(n)) if distinct else (1,) * n
    return (labels + (None,) * (length - n),
            (None,) * (length - n) + (tuple(reversed(labels)) if distinct else labels))


def enumeration_distance(start, goal):
    """Independent tiny-board oracle using all states and Floyd-Warshall."""
    states = list(set(permutations(start)))
    distances = [[math.inf] * len(states) for _ in states]
    for i, before in enumerate(states):
        distances[i][i] = 0
        for j, after in enumerate(states):
            changed = [index for index in range(len(before)) if before[index] != after[index]]
            if len(changed) != 2:
                continue
            source = next((index for index in changed if before[index] is not None), None)
            target = next((index for index in changed if before[index] is None), None)
            if source is None or target is None:
                continue
            if after[source] is not None or after[target] != before[source]:
                continue
            gap = abs(target - source)
            if gap == 1 or (gap == 2 and before[(source + target) // 2] is not None):
                distances[i][j] = 1
    for via in range(len(states)):
        for source in range(len(states)):
            for target in range(len(states)):
                distances[source][target] = min(
                    distances[source][target],
                    distances[source][via] + distances[via][target],
                )
    return distances[states.index(start)][states.index(goal)]


class DiskTests(unittest.TestCase):
    def assert_solution(self, length, n, distinct, solution):
        start, goal = start_and_goal(length, n, distinct)
        board = list(start)
        for source, target in solution:
            self.assertTrue(0 <= source < length and 0 <= target < length)
            self.assertIsNotNone(board[source])
            self.assertIsNone(board[target])
            self.assertIn(abs(target - source), (1, 2))
            if abs(target - source) == 2:
                self.assertIsNotNone(board[(source + target) // 2])
            board[target], board[source] = board[source], None
        self.assertEqual(tuple(board), goal)

    def test_small_boards_match_independent_minimum_distance(self):
        for distinct, solver in ((False, solve_identical_disks), (True, solve_distinct_disks)):
            for length in range(5):
                for n in range(length + 1):
                    with self.subTest(distinct=distinct, length=length, n=n):
                        start, goal = start_and_goal(length, n, distinct)
                        minimum = enumeration_distance(start, goal)
                        solution = solver(length, n)
                        if math.isinf(minimum):
                            self.assertIsNone(solution)
                        else:
                            self.assertIsNotNone(solution)
                            self.assertEqual(len(solution), minimum)
                            self.assert_solution(length, n, distinct, solution)

    def test_larger_example_paths(self):
        for distinct, solver, expected in ((False, solve_identical_disks, 4),
                                           (True, solve_distinct_disks, 5)):
            solution = solver(5, 3)
            self.assertEqual(len(solution), expected)
            self.assert_solution(5, 3, distinct, solution)

    def test_empty_and_already_solved(self):
        for solver in (solve_identical_disks, solve_distinct_disks):
            self.assertEqual(solver(0, 0), [])
            self.assertEqual(solver(5, 0), [])
            self.assertEqual(solver(1, 1), [])
        self.assertEqual(solve_identical_disks(3, 3), [])

    def test_full_distinct_board_cannot_reverse(self):
        self.assertIsNone(solve_distinct_disks(3, 3))

    def test_invalid_dimensions(self):
        for solver in (solve_identical_disks, solve_distinct_disks):
            for dimensions in ((-1, 0), (2, -1), (2, 3)):
                with self.assertRaises(ValueError):
                    solver(*dimensions)
            for dimensions in ((True, 0), (3, 1.5)):
                with self.assertRaises(TypeError):
                    solver(*dimensions)


if __name__ == "__main__":
    unittest.main()
