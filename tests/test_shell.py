"""Integration tests for the CPath Bash bridge."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BRIDGE = PROJECT_ROOT / "shell" / "bash" / "cpath.bash"


def run_bash(script: str, *, home: Path, arguments: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a clean Bash process with the development CPath command on PATH."""
    environment = os.environ.copy()
    environment["HOME"] = str(home)
    environment["PATH"] = f"{PROJECT_ROOT}{os.pathsep}{environment['PATH']}"
    environment.pop("PYTHONPATH", None)
    return subprocess.run(
        ["bash", "--noprofile", "--norc", "-c", script, "bash", *arguments],
        cwd=home,
        env=environment,
        capture_output=True,
        check=False,
        text=True,
    )


NAVIGATION_SCRIPT = f"""
source {str(BRIDGE)!r}
cpath "$1"
status=$?
printf '__CPATH_STATUS__=%s\\n' "$status"
pwd -P
"""


class BashBridgeTests(unittest.TestCase):
    def test_options_are_forwarded_without_attempting_navigation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            home = Path(temporary_home)

            result = run_bash(
                f"source {str(BRIDGE)!r}; cpath -version; pwd -P",
                home=home,
                arguments=[],
            )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines(), ["cpath 0.1.0", str(home)])

    def test_changes_current_shell_directory_for_single_match(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            home = Path(temporary_home)
            expected = home / "projects" / "HiveCode"
            expected.mkdir(parents=True)

            result = run_bash(NAVIGATION_SCRIPT, home=home, arguments=["hivecode"])

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            ["__CPATH_STATUS__=0", str(expected)],
        )
        self.assertEqual(result.stderr, "")

    def test_no_match_preserves_current_directory_and_status(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            home = Path(temporary_home)

            result = run_bash(NAVIGATION_SCRIPT, home=home, arguments=["missing"])

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            ["__CPATH_STATUS__=1", str(home)],
        )
        self.assertIn("No directory found", result.stderr)

    def test_multiple_matches_preserve_current_directory_and_status(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            home = Path(temporary_home)
            (home / "one" / "Project").mkdir(parents=True)
            (home / "two" / "project").mkdir(parents=True)

            result = run_bash(NAVIGATION_SCRIPT, home=home, arguments=["PROJECT"])

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            ["__CPATH_STATUS__=3", str(home)],
        )
        self.assertIn("Multiple directories match", result.stderr)

    def test_special_characters_are_not_evaluated(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            home = Path(temporary_home)
            name = "Mike's (Café); $(touch SHOULD_NOT_EXIST) *"
            expected = home / "projects" / name
            expected.mkdir(parents=True)

            result = run_bash(NAVIGATION_SCRIPT, home=home, arguments=[name])

            marker_exists = (home / "SHOULD_NOT_EXIST").exists()

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            ["__CPATH_STATUS__=0", str(expected)],
        )
        self.assertFalse(marker_exists)

    def test_bridge_can_be_sourced_from_bash_aliases(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_home:
            home = Path(temporary_home)
            bash_aliases = home / ".bash_aliases"
            bash_aliases.write_text(f"source {str(BRIDGE)!r}\n", encoding="utf-8")

            result = run_bash(
                'source "$HOME/.bash_aliases"; type -t cpath',
                home=home,
                arguments=[],
            )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "function")


if __name__ == "__main__":
    unittest.main()
