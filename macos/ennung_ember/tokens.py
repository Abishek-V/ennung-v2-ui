"""Ember tokens, mirroring ../tokens/tokens.css. Pure Python: AppKit is imported only on use."""

from __future__ import annotations

from typing import Any

RGBA = tuple[float, float, float, float]


def _c(r: int, g: int, b: int, a: float = 1.0) -> RGBA:
    return (r / 255, g / 255, b / 255, a)


# Ink
INK = _c(0, 0, 0)
INK_1 = _c(10, 10, 12)
INK_2 = _c(20, 20, 24)
INK_3 = _c(34, 34, 38)
LINE = _c(255, 255, 255, 0.08)
LINE_2 = _c(255, 255, 255, 0.16)

# Words
TEXT = _c(255, 255, 255, 0.92)
TEXT_2 = _c(235, 235, 245, 0.6)
TEXT_3 = _c(235, 235, 245, 0.32)
TEXT_4 = _c(235, 235, 245, 0.16)
HEARD = _c(255, 255, 255, 0.96)
UPCOMING = _c(255, 255, 255, 0.28)
STATE_WORD = _c(255, 255, 255, 0.6)

# Ember
EMBER = _c(255, 196, 64)
EMBER_SOFT = _c(255, 222, 150)
EMBER_INK = _c(26, 18, 0)
GLOW = _c(255, 170, 60)
GLOW_DEEP = _c(120, 50, 20)
DUSK = _c(40, 22, 60)

# Levels: risk, never decoration
LEVELS: dict[int, RGBA] = {
    0: _c(235, 235, 245, 0.6),
    1: _c(48, 209, 88),
    2: _c(255, 214, 10),
    3: _c(255, 159, 10),
    4: _c(255, 69, 58),
}
LEVEL_NAMES = {0: "Look", 1: "Create", 2: "Edit", 3: "Outward", 4: "Critical"}
LEVEL_SYMBOLS = {
    0: "eye",
    1: "plus.circle.fill",
    2: "pencil.circle.fill",
    3: "arrow.up.right.circle.fill",
    4: "exclamationmark.octagon.fill",
}
APPROVE = _c(10, 132, 255)
MODES = ("Easy", "Balanced", "Deep work", "Present")

# Geometry (points)
NOTCH_W = 185.0
NOTCH_H = 32.0
CAP_R = 34.0
CAP_R_REST = 14.0
WING = 22.0  # side padding of the wings
REST_W = NOTCH_W + 2 * 46
REST_H = NOTCH_H + 6
OPEN_W = 640.0
PANEL_W = 600.0
GRID = 48.0

# Type
WORDS_PT = 22.0
STATE_PT = 13.0
QUESTION_PT = 17.0
BODY_PT = 13.0
MONO_PT = 12.0

# Motion: CASpringAnimation stiffness 300, damping 26
SPRING_STIFFNESS = 300.0
SPRING_DAMPING = 26.0
SPRING_TIME = 0.42


def color(rgba: RGBA, alpha: float | None = None) -> Any:
    import AppKit

    r, g, b, a = rgba
    return AppKit.NSColor.colorWithSRGBRed_green_blue_alpha_(r, g, b, a if alpha is None else alpha)


def font(size: float, weight: str = "regular") -> Any:
    import AppKit

    return AppKit.NSFont.systemFontOfSize_weight_(size, _weight(weight))


def mono(size: float, weight: str = "regular") -> Any:
    import AppKit

    return AppKit.NSFont.monospacedSystemFontOfSize_weight_(size, _weight(weight))


def _weight(name: str) -> float:
    import AppKit

    return {
        "regular": AppKit.NSFontWeightRegular,
        "medium": AppKit.NSFontWeightMedium,
        "semibold": AppKit.NSFontWeightSemibold,
        "bold": AppKit.NSFontWeightBold,
    }[name]
