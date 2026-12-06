import unittest

from ai_fundamentals import (
    n_queens_solutions,
    n_queens_valid,
    num_placements_entire,
    num_placements_one_in_row,
)


class QueensTests(unittest.TestCase):
    def test_known_solution_counts(self):
        for n, expected in ((0, 1), (1, 1), (2, 0), (3, 0), (4, 2), (5, 10), (8, 92)):
            with self.subTest(n=n):
                self.assertEqual(len(list(n_queens_solutions(n))), expected)

    def test_solutions_are_unique_and_non_attacking(self):
        solutions = list(n_queens_solutions(8))
        self.assertEqual(len(solutions), len({tuple(board) for board in solutions}))
        for board in solutions:
            self.assertEqual(len(board), 8)
            self.assertTrue(all(0 <= column < 8 for column in board))
            # Independent invariants: queens occupy distinct columns and diagonals.
            self.assertEqual(len(set(board)), 8)
            self.assertEqual(len({row - column for row, column in enumerate(board)}), 8)
            self.assertEqual(len({row + column for row, column in enumerate(board)}), 8)

    def test_partial_board_conflicts(self):
        for board in ([], [0], [0, 2], [1, 3, 0, 2]):
            self.assertTrue(n_queens_valid(board))
        for board in ([1, 1], [0, 1], [-1], [True], [1.5]):
            self.assertFalse(n_queens_valid(board))

    def test_placement_counts(self):
        for n, entire, one_in_row in ((0, 1, 1), (1, 1, 1), (2, 6, 4), (3, 84, 27)):
            self.assertEqual(num_placements_entire(n), entire)
            self.assertEqual(num_placements_one_in_row(n), one_in_row)

    def test_invalid_sizes(self):
        for function in (n_queens_solutions, num_placements_entire, num_placements_one_in_row):
            with self.assertRaises(ValueError):
                function(-1)
            for value in (True, 2.5, "4"):
                with self.subTest(function=function.__name__, value=value):
                    with self.assertRaises(TypeError):
                        function(value)

    def test_yielded_boards_are_independent(self):
        solutions = n_queens_solutions(4)
        first = next(solutions)
        first[0] = 99
        self.assertEqual(next(solutions), [2, 0, 3, 1])


if __name__ == "__main__":
    unittest.main()
