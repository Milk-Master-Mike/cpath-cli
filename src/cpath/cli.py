"""Command-line interface for CPath."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import shlex
import sys

from cpath import __version__
from cpath.resolver import find_directories

SUCCESS = 0
NOT_FOUND = 1
USAGE_ERROR = 2
MULTIPLE_MATCHES = 3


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

    matches = find_directories(args.directory)
    if not matches:
        print(
            f'No directory found matching "{args.directory}".',
            file=sys.stderr,
        )
        return NOT_FOUND

    if len(matches) > 1:
        print(
            f'Multiple directories match "{args.directory}":',
            file=sys.stderr,
        )
        for match in matches:
            print(f"cd {shlex.quote(str(match))}", file=sys.stderr)
        return MULTIPLE_MATCHES

    print(matches[0])
    return SUCCESS
