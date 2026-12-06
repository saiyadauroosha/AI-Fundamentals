"""Run small, reproducible demonstrations from the project directory."""

import argparse
from itertools import islice
from typing import Optional

from .disks import solve_distinct_disks, solve_identical_disks
from .lights_out import make_puzzle
from .queens import n_queens_solutions


def show_lights_out() -> None:
    puzzle = make_puzzle(3, 3)
    puzzle.perform_move(1, 1)
    print("Lights Out (3 x 3; True means on)")
    for row in puzzle.get_board():
        print(f"  {row}")
    moves = puzzle.find_solution()
    print(f"Shortest solution (zero-based row, column): {moves}")
    if moves is not None:
        for move in moves:
            puzzle.perform_move(*move)
    print(f"Solved after applying moves: {puzzle.is_solved()}")


def demo() -> None:
    print("AI Fundamentals: Search Puzzles")
    print()
    solutions = list(n_queens_solutions(8))
    print(f"N-Queens (n=8): {len(solutions)} solutions")
    print(f"First solution (column per row): {solutions[0]}")
    print()
    show_lights_out()
    print()
    for label, solver in (("Identical", solve_identical_disks),
                          ("Distinct", solve_distinct_disks)):
        moves = solver(5, 3)
        print(f"{label} disks (length=5, disks=3): {moves}")
        print(f"Shortest move count: {len(moves) if moves is not None else 'no solution'}")


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="run all three demonstrations")
    queens = commands.add_parser("queens", help="display N-Queens solutions")
    queens.add_argument("n", type=int)
    queens.add_argument("--limit", type=int, default=2,
                        help="maximum solutions to display (default: 2)")
    commands.add_parser("lights-out", help="solve a fixed Lights Out example")
    disks = commands.add_parser("disks", help="solve a linear disk puzzle")
    disks.add_argument("length", type=int)
    disks.add_argument("n", type=int, help="number of disks")
    disks.add_argument("--distinct", action="store_true",
                       help="label disks and reverse their order at the goal")
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            demo()
        elif args.command == "queens":
            if args.limit < 1:
                parser.error("--limit must be positive")
            displayed = 0
            for solution in islice(n_queens_solutions(args.n), args.limit):
                print(solution)
                displayed += 1
            if displayed == 0:
                print("No solution.")
            else:
                print(f"Displayed {displayed} solution(s); limit: {args.limit}.")
        elif args.command == "lights-out":
            show_lights_out()
        elif args.command == "disks":
            solver = solve_distinct_disks if args.distinct else solve_identical_disks
            moves = solver(args.length, args.n)
            if moves is None:
                print("No solution.")
            else:
                print(f"Moves (zero-based source, target): {moves}")
                print(f"Shortest move count: {len(moves)}")
    except (TypeError, ValueError, IndexError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
