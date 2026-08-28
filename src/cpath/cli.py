"""Command-line interface for CPath."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import sys

from cpath import __version__

SUCCESS = 0
USAGE_ERROR = 2


class CPathArgumentParser(argparse.ArgumentParser):
    """Argument parser with concise, CPath-specific error output."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(USAGE_ERROR, f"cpath: error: {message}\n")


def build_parser() -> argparse.ArgumentParser:
    """Build the CPath argument parser."""
    parser = CPathArgumentParser(
        prog="cpath",
        add_help=False,
        description="Find and navigate to a directory by name.",
    )
    parser.add_argument(
        "-help",
        action="help",
        help="show this help message and exit",
    )
    parser.add_argument(
        "-version",
        action="version",
        version=f"cpath {__version__}",
        help="show the installed version and exit",
    )
    parser.add_argument("directory", nargs="?", help="directory name to resolve")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CPath CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.directory is None:
        parser.error("a directory name is required")

    # Resolution is added in Milestone 1, Phase 2. Reaching this point confirms
    # that the Phase 1 command contract accepted a directory-name argument.
    return SUCCESS
