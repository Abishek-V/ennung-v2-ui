"""The words UI, pure: what you said, laid out as styled runs and wrapped into lines."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Style = Literal["heard", "current", "upcoming", "struck", "corrected"]


@dataclass(frozen=True)
class Run:
    text: str
    style: Style


def layout_words(
    words: list[str],
    current: int | None = None,
    corrections: dict[int, str] | None = None,
) -> list[Run]:
    """Words before `current` are heard, `current` is being heard, the rest are upcoming.

    `current=None` means everything was heard. A correction at index i shows the word as heard
    and struck, followed by its replacement.
    """
    corrections = corrections or {}
    runs: list[Run] = []
    for i, word in enumerate(words):
        if not word:
            continue
        if i in corrections:
            runs.append(Run(word, "struck"))
            runs.append(Run(corrections[i], "corrected"))
            continue
        if current is None or i < current:
            style: Style = "heard"
        elif i == current:
            style = "current"
        else:
            style = "upcoming"
        runs.append(Run(word, style))
    return runs


def run_width(run: Run, char_width: float, pad: float = 0.0) -> float:
    """Width of one run; the current word gets pill padding on both sides."""
    extra = 2 * pad if run.style == "current" else 0.0
    return len(run.text) * char_width + extra


def wrap(runs: list[Run], max_width: float, char_width: float, pad: float = 0.0) -> list[list[Run]]:
    """Greedy wrap at word boundaries; one space (a char width) between runs.

    A run wider than the line sits on a line of its own.
    """
    lines: list[list[Run]] = []
    line: list[Run] = []
    width = 0.0
    for run in runs:
        w = run_width(run, char_width, pad)
        needed = w if not line else width + char_width + w
        if line and needed > max_width:
            lines.append(line)
            line, width = [run], w
        else:
            line.append(run)
            width = needed
    if line:
        lines.append(line)
    return lines


def line_width(line: list[Run], char_width: float, pad: float = 0.0) -> float:
    if not line:
        return 0.0
    return sum(run_width(r, char_width, pad) for r in line) + char_width * (len(line) - 1)


def tail(lines: list[list[Run]], keep: int = 3) -> list[list[Run]]:
    """Long speech keeps the last lines, so the current word stays in view."""
    return lines[-keep:] if len(lines) > keep else lines
