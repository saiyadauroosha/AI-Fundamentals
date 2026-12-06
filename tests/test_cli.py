from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CommandLineTests(unittest.TestCase):
    def run_cli(self, *arguments):
        return subprocess.run(
            [sys.executable, "-m", "ai_fundamentals", *arguments],
            cwd=ROOT, capture_output=True, text=True, timeout=20,
        )

    def test_demo_matches_saved_output(self):
        result = self.run_cli("demo")
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = (ROOT / "examples" / "demo_output.txt").read_text()
        self.assertEqual(result.stdout, expected)

    def test_queens_display_and_no_solution(self):
        result = self.run_cli("queens", "4", "--limit", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[1, 3, 0, 2]", result.stdout)
        self.assertIn("Displayed 1 solution", result.stdout)
        result = self.run_cli("queens", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No solution.", result.stdout)

    def test_other_puzzle_commands(self):
        result = self.run_cli("lights-out")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Solved after applying moves: True", result.stdout)
        result = self.run_cli("disks", "5", "3", "--distinct")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Shortest move count: 5", result.stdout)

    def test_invalid_input_is_reported_cleanly(self):
        for arguments in (("queens", "-1"), ("queens", "4", "--limit", "0"),
                          ("disks", "2", "3")):
            result = self.run_cli(*arguments)
            self.assertEqual(result.returncode, 2)
            self.assertIn("error:", result.stderr)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
