"""Tests for direct directory resolution."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from cpath.resolver import find_directories


class DirectoryResolverTests(unittest.TestCase):
    def test_finds_single_exact_match_case_insensitively(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_root:
            root = Path(temporary_root)
            expected = root / "projects" / "HiveCode"
            expected.mkdir(parents=True)

            matches = find_directories("HIVECODE", root)

        self.assertEqual(matches, [expected])

    def test_returns_no_matches(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_root:
            matches = find_directories("missing", Path(temporary_root))

        self.assertEqual(matches, [])

    def test_returns_multiple_matches_in_deterministic_order(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_root:
            root = Path(temporary_root)
            later = root / "z-parent" / "Project"
            earlier = root / "a-parent" / "project"
            later.mkdir(parents=True)
            earlier.mkdir(parents=True)

            matches = find_directories("PROJECT", root)

        self.assertEqual(matches, [earlier, later])

    def test_handles_spaces_quotes_parentheses_and_unicode(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_root:
            root = Path(temporary_root)
            expected = root / "work" / "Mike's (Café) $Project"
            expected.mkdir(parents=True)

            matches = find_directories("MIKE'S (CAFÉ) $PROJECT", root)

        self.assertEqual(matches, [expected])

    def test_includes_search_root_when_its_name_matches(self) -> None:
        with tempfile.TemporaryDirectory(prefix="CPath-") as temporary_root:
            root = Path(temporary_root)

            matches = find_directories(root.name.swapcase(), root)

        self.assertEqual(matches, [root])


if __name__ == "__main__":
    unittest.main()
