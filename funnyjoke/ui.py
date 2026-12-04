"""Terminal input helpers. Typing `back` or `quit` at any prompt is global."""

from __future__ import annotations

import re
import shutil
import sys
import textwrap


class Back(Exception):
    """User asked to return to the previous stage."""


class Quit(Exception):
    """User asked to stop."""


_COLOR = sys.stdout.isatty()


def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _COLOR else text


def bold(t: str) -> str:
    return _c("1", t)


def dim(t: str) -> str:
    return _c("2", t)


def accent(t: str) -> str:
    return _c("36", t)


def header(step: int, total: int, title: str, blurb: str) -> None:
    print()
    print(accent(f"── Step {step}/{total}: {title} ").ljust(60, "─"))
    for line in textwrap.wrap(blurb, _width()):
        print(dim(line))
    print()


def _width() -> int:
    return min(shutil.get_terminal_size((88, 20)).columns, 100) - 2


def say(text: str = "") -> None:
    print(text)


def numbered(items: list[str], start: int = 1) -> None:
    pad = len(str(len(items) + start - 1))
    w = _width() - pad - 3
    for i, item in enumerate(items, start):
        lines = textwrap.wrap(item, w) or [""]
        print(f"{bold(str(i).rjust(pad))}. {lines[0]}")
        for extra in lines[1:]:
            print(" " * (pad + 2) + extra)


def ask(prompt: str, default: str = "", required: bool = False) -> str:
    suffix = f" {dim('[' + default + ']')}" if default else ""
    while True:
        try:
            raw = input(f"{bold('›')} {prompt}{suffix} ").strip()
        except EOFError:
            raise Quit from None
        low = raw.lower()
        if low in ("quit", "exit", ":q"):
            raise Quit
        if low == "back":
            raise Back
        if not raw and default:
            return default
        if raw or not required:
            return raw
        print(dim("  (this one needs an answer)"))


def ask_lines(prompt: str, min_items: int = 0) -> list[str]:
    """Collect one item per line until a blank line."""
    print(f"{prompt} {dim('(one per line, blank line to finish)')}")
    items: list[str] = []
    while True:
        line = ask("", required=len(items) < min_items)
        if not line:
            return items
        items.append(line)


def parse_picks(raw: str, n: int) -> list[int]:
    """Parse '1 3 5', '1,3', '2-4' into sorted 0-based indexes within range."""
    picks: set[int] = set()
    for part in re.split(r"[,\s]+", raw.strip()):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            picks.update(range(min(lo, hi), max(lo, hi) + 1))
        elif part.isdigit():
            picks.add(int(part))
        else:
            raise ValueError(f"not a number: {part!r}")
    bad = [p for p in picks if not 1 <= p <= n]
    if bad:
        raise ValueError(f"out of range: {bad}")
    return sorted(p - 1 for p in picks)


def pick(prompt: str, n: int, allow_empty: bool = True) -> list[int]:
    while True:
        raw = ask(prompt)
        if not raw and allow_empty:
            return []
        try:
            picks = parse_picks(raw, n)
        except ValueError as e:
            print(dim(f"  {e}"))
            continue
        if picks or allow_empty:
            return picks


def pick_one(prompt: str, n: int) -> int:
    while True:
        raw = ask(prompt, required=True)
        if raw.isdigit() and 1 <= int(raw) <= n:
            return int(raw) - 1
        print(dim(f"  enter a number from 1 to {n}"))


def parse_ratings(raw: str, n: int) -> list[int]:
    """'3012' or '3 0 1 2' -> [3, 0, 1, 2]; must be exactly n digits 0-3."""
    digits = re.sub(r"[\s,]", "", raw)
    if not re.fullmatch(r"[0-3]*", digits):
        raise ValueError("use only the digits 0-3")
    if len(digits) != n:
        raise ValueError(f"expected {n} ratings, got {len(digits)}")
    return [int(d) for d in digits]


def rate(n: int) -> list[int]:
    while True:
        raw = ask(f"Rate all {n} (0-3 each, e.g. {'3012'[: min(n, 4)]}...):", required=True)
        try:
            return parse_ratings(raw, n)
        except ValueError as e:
            print(dim(f"  {e}"))
