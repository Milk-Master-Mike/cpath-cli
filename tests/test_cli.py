"""Tests for the CPath command-line foundation."""

from __future__ import annotations

import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PROJECT_ROOT / "src"


def run_cpath(
    *arguments: str,
    home: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run the module entry point in an isolated child process."""
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(SOURCE_ROOT)
    if home is not None:
        environment["HOME"] = str(home)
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
        with tempfile.TemporaryDirectory() as temporary_home:
            match = Path(temporary_home) / "projects" / "HiveCode"
            match.mkdir(parents=True)

            result = run_cpath("HiveCode", home=Path(temporary_home))

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), str(match))
        self.assertEqual(result.stderr, "")

    def test_no_match_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            result = run_cpath("missing", home=Path(temporary_home))

        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.strip(),
            'No directory found matching "missing".',
        )

    def test_multiple_matches_are_reported_safely(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            home = Path(temporary_home)
            first = home / "one" / "Project (active)"
            second = home / "two" / "project (ACTIVE)"
            first.mkdir(parents=True)
            second.mkdir(parents=True)

            result = run_cpath("PROJECT (ACTIVE)", home=home)

        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, "")
        self.assertIn("Multiple directories match", result.stderr)
        self.assertIn(f"cd {shlex.quote(str(first))}", result.stderr)
        self.assertIn(f"cd {shlex.quote(str(second))}", result.stderr)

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
