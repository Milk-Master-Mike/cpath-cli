"""Direct directory resolution for CPath."""

from __future__ import annotations

import os
from pathlib import Path


def find_directories(name: str, root: Path | None = None) -> list[Path]:
    """Find exact, case-insensitive directory-name matches below ``root``.

    The search does not follow directory symlinks and silently skips locations
    that the current user cannot read. Results are absolute and deterministic.
    """
    search_root = (root if root is not None else Path.home()).expanduser().resolve()
    target = name.casefold()
    matches: list[Path] = []

    if search_root.name.casefold() == target:
        matches.append(search_root)

    def ignore_walk_error(_: OSError) -> None:
        return None

    for current_root, directory_names, _ in os.walk(
        search_root,
        followlinks=False,
        onerror=ignore_walk_error,
    ):
        directory_names.sort(key=str.casefold)
        current_path = Path(current_root)
        matches.extend(
            (current_path / directory_name).absolute()
            for directory_name in directory_names
            if directory_name.casefold() == target
        )

    return sorted(matches, key=lambda path: os.fspath(path).casefold())
