"""EditionBridge command-line interface."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn

from editionbridge import __version__
from editionbridge.mapping import Crosswalk, map_plan
from editionbridge.model import InputError, load_plan
from editionbridge.render import render_crosswalk


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        self.print_usage(sys.stderr)
        self.exit(2, f"Error: {message}. Fix: run '{self.prog} --help' and correct the command.\n")


def _parser() -> argparse.ArgumentParser:
    parser = _Parser(
        prog="editionbridge",
        description="Convert reading assignments across print editions using shared landmarks.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser("validate", help="validate an input plan without writing files")
    validate.add_argument("input", type=Path, help="UTF-8 JSON plan")

    compile_command = commands.add_parser("compile", help="map a plan and create four artifacts")
    compile_command.add_argument("input", type=Path, help="UTF-8 JSON plan")
    compile_command.add_argument("--out", required=True, type=Path, help="new output directory")
    return parser


def _crosswalk(path: Path) -> Crosswalk:
    return map_plan(load_plan(path))


def _plural(count: int, singular: str) -> str:
    return singular if count == 1 else singular + "s"


def _validate(path: Path) -> None:
    crosswalk = _crosswalk(path)
    plan = crosswalk.plan
    print(
        f"Valid: {plan.work.title} — "
        f"{len(plan.editions)} {_plural(len(plan.editions), 'edition')}, "
        f"{len(plan.anchors)} {_plural(len(plan.anchors), 'anchor')}, "
        f"{len(plan.assignments)} {_plural(len(plan.assignments), 'assignment')}."
    )


def _compile(path: Path, output: Path) -> None:
    artifacts = render_crosswalk(_crosswalk(path))
    try:
        output.mkdir(parents=True, exist_ok=False)
    except FileExistsError as error:
        raise InputError(
            f"Output directory already exists: '{output}'. "
            "Fix: choose a new --out directory or move the existing directory aside."
        ) from error
    except OSError as error:
        raise InputError(
            f"Cannot create output directory '{output}': {error}. "
            "Fix: choose a writable path whose parent directory exists."
        ) from error
    try:
        for name, content in artifacts.items():
            (output / name).write_text(content, encoding="utf-8", newline="\n")
    except OSError as error:
        raise InputError(
            f"Cannot write output in '{output}': {error}. "
            "Fix: check available space and write permissions, then use a new output directory."
        ) from error
    print(f"Created {len(artifacts)} files in {output}")


def main(argv: Sequence[str] | None = None) -> int:
    """Run EditionBridge and return a process exit code."""

    args = _parser().parse_args(argv)
    try:
        if args.command == "validate":
            _validate(args.input)
        else:
            _compile(args.input, args.out)
    except InputError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0
