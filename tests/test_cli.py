"""Tests for the CPath command-line foundation."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PROJECT_ROOT / "src"


def run_cpath(*arguments: str) -> subprocess.CompletedProcess[str]:
    """Run the module entry point in an isolated child process."""
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(SOURCE_ROOT)
    return subprocess.run(
        [sys.executable, "-m", "cpath", *arguments],
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        check=False,
        text=True,
    )


class CPathCliTests(unittest.TestCase):
    def test_executable_entry_point(self) -> None:
        result = subprocess.run(
            [PROJECT_ROOT / "cpath", "-version"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            check=False,
            text=True,
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "cpath 0.1.0")

    def test_accepts_directory_name(self) -> None:
        result = run_cpath("HiveCode")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")

    def test_missing_directory_is_usage_error(self) -> None:
        result = run_cpath()

        self.assertEqual(result.returncode, 2)
        self.assertIn("a directory name is required", result.stderr)

    def test_extra_argument_is_usage_error(self) -> None:
        result = run_cpath("one", "two")

        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments: two", result.stderr)

    def test_help(self) -> None:
        result = run_cpath("-help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("usage: cpath", result.stdout)
        self.assertIn("directory name to resolve", result.stdout)

    def test_version(self) -> None:
        result = run_cpath("-version")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "cpath 0.1.0")


if __name__ == "__main__":
    unittest.main()
