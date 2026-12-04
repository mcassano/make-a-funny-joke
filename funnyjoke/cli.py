"""Command-line entry point."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__, ui
from .fake import FakeLLM
from .llm import DEFAULT_MODEL, LLMError, OpenRouter
from .workshop import Workshop

BANNER = """\
make-a-funny-joke
Ask an LLM for a joke and you get something shaped like a joke. This walks you
through how comedy writers get to funny: your point of view, banning the
obvious, lots of swings, and your ratings steering every round.
Type 'back' to revisit a step, 'quit' to stop (your session is saved)."""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="funnyjoke", description="Guided workshop for writing a genuinely funny joke with an LLM.")
    p.add_argument("--model", help=f"OpenRouter model id (default: $OPENROUTER_MODEL or {DEFAULT_MODEL})")
    p.add_argument("--temperature", type=float, default=1.0, help="sampling temperature (default: 1.0)")
    p.add_argument("--out", type=Path, default=Path.cwd(), help="where jokes.md and sessions/ are written (default: current directory)")
    p.add_argument("--dry-run", action="store_true", help="use canned responses instead of calling the API")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.dry_run:
        llm = FakeLLM()
    else:
        try:
            llm = OpenRouter(model=args.model, temperature=args.temperature)
        except LLMError as e:
            print(f"error: {e}\nCopy .env.example to .env and add your key, or try --dry-run.")
            return 2
    print(ui.bold(BANNER.splitlines()[0]))
    print(ui.dim("\n".join(BANNER.splitlines()[1:])))
    session = Workshop(llm, args.out).run()
    return 0 if session.final else 1
