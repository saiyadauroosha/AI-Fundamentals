import unittest

from ai_fundamentals import LightsOutPuzzle, make_puzzle


def pressed_subset_state(rows, cols, mask):
    """Independent oracle: toggle each cell by the parity of nearby presses."""
    return tuple(
        tuple(
            bool(sum(
                (mask >> (press_row * cols + press_col)) & 1
                for press_row in range(rows)
                for press_col in range(cols)
                if abs(row - press_row) + abs(col - press_col) <= 1
            ) % 2)
            for col in range(cols)
        )
        for row in range(rows)
    )


class LightsOutTests(unittest.TestCase):
    def test_corner_and_center_toggle(self):
        corner = make_puzzle(3, 3)
        corner.perform_move(0, 0)
        self.assertEqual(corner.get_board(), [
            [True, True, False], [True, False, False], [False, False, False]
        ])
        center = make_puzzle(3, 3)
        center.perform_move(1, 1)
        self.assertEqual(center.get_board(), [
            [False, True, False], [True, True, True], [False, True, False]
        ])

    def test_pressing_twice_restores_board(self):
        puzzle = make_puzzle(2, 3)
        puzzle.perform_move(0, 1)
        before = puzzle.get_board()
        puzzle.perform_move(1, 2)
        puzzle.perform_move(1, 2)
        self.assertEqual(puzzle.get_board(), before)

    def test_board_and_copy_are_independent(self):
        supplied = [[False, False], [False, False]]
        puzzle = LightsOutPuzzle(supplied)
        supplied[0][0] = True
        returned = puzzle.get_board()
        returned[0][1] = True
        child = puzzle.copy()
        child.perform_move(0, 0)
        self.assertTrue(puzzle.is_solved())
        self.assertFalse(child.is_solved())

    def test_successors_leave_original_unchanged(self):
        puzzle = make_puzzle(2, 3)
        children = list(puzzle.successors())
        self.assertEqual(len(children), 6)
        self.assertEqual(len({tuple(map(tuple, child.get_board())) for _, child in children}), 6)
        self.assertTrue(puzzle.is_solved())
        self.assertEqual([move for move, _ in children],
                         [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)])

    def test_already_solved(self):
        self.assertEqual(make_puzzle(2, 2).find_solution(), [])

    def test_every_2_by_3_board_matches_exhaustive_press_subsets(self):
        # Presses commute and pressing twice cancels. All 2**6 subsets therefore
        # give an independent minimum-length oracle, without another BFS solver.
        best = {}
        for mask in range(1 << 6):
            state = pressed_subset_state(2, 3, mask)
            best[state] = min(best.get(state, 99), mask.bit_count())
        for mask in range(1 << 6):
            state = tuple(tuple(bool(mask & (1 << (row * 3 + col)))
                                for col in range(3)) for row in range(2))
            with self.subTest(mask=mask):
                puzzle = LightsOutPuzzle(state)
                solution = puzzle.find_solution()
                self.assertEqual(tuple(map(tuple, puzzle.get_board())), state)
                if state not in best:
                    self.assertIsNone(solution)
                else:
                    self.assertIsNotNone(solution)
                    self.assertEqual(len(solution), best[state])
                    for move in solution:
                        puzzle.perform_move(*move)
                    self.assertTrue(puzzle.is_solved())

    def test_scramble_is_reproducible_and_solvable(self):
        first, second = make_puzzle(3, 3), make_puzzle(3, 3)
        first.scramble(seed=42)
        second.scramble(seed=42)
        self.assertEqual(first.get_board(), second.get_board())
        solution = first.find_solution()
        self.assertIsNotNone(solution)
        for move in solution:
            first.perform_move(*move)
        self.assertTrue(first.is_solved())

    def test_invalid_boards_and_dimensions(self):
        for board in ([], [[]], [[False], [False, True]]):
            with self.assertRaises(ValueError):
                LightsOutPuzzle(board)
        with self.assertRaises(TypeError):
            LightsOutPuzzle([[1]])
        for dimensions in ((0, 2), (2, 0), (-1, 2)):
            with self.assertRaises(ValueError):
                make_puzzle(*dimensions)
        with self.assertRaises(TypeError):
            make_puzzle(True, 2)

    def test_invalid_moves_leave_board_unchanged(self):
        puzzle = make_puzzle(2, 2)
        for move in ((-1, 0), (2, 0), (0, 2), (False, 0)):
            with self.assertRaises((TypeError, ValueError, IndexError)):
                puzzle.perform_move(*move)
            self.assertTrue(puzzle.is_solved())


if __name__ == "__main__":
    unittest.main()
