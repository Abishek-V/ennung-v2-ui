"""The capsule: black glass that grows out of the notch, shows your words, then asks or acts.

`EmberCapsuleView` draws one `CapsuleState`; `EmberCapsulePanel` hosts it in a non-activating
panel under the notch and springs between sizes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import AppKit
import objc

from . import glyph
from . import tokens as T
from .words import Run, layout_words, line_width, tail, wrap

FLARE = 10.0  # concave shoulders where the capsule meets the menu bar
PAD = 28.0
LINE_H = 36.0
PILL_PAD = 7.0

STATE_WORDS = {
    "rest": "",
    "listening": "Listening",
    "heard": "Heard",
    "understanding": "Understanding",
    "acting": "Acting",
    "done": "Done",
    "blocked": "Blocked",
    "panel": "Waiting for you",
}


@dataclass
class Step:
    level: int
    text: str
    done: bool = False


@dataclass
class CapsuleState:
    kind: str = "rest"
    words: list[str] = field(default_factory=list)
    current: int | None = None
    corrections: dict[int, str] = field(default_factory=dict)
    note: str = ""  # one line under the words (result, reason, plan)
    question: str = ""
    steps: list[Step] = field(default_factory=list)
    preview: list[str] = field(default_factory=list)
    hold: float = 0.0  # level-4 hold ring, 0..1
    wave_seed: float = 0.0

    @property
    def level(self) -> int:
        return max((s.level for s in self.steps), default=0)


# ---------------------------------------------------------------- drawing helpers


def capsule_path(x: float, w: float, h: float, r: float, flare: float = FLARE) -> Any:
    """Flat top that joins the notch, bottom corners of radius r, concave top shoulders."""
    r = min(r, h / 2, w / 2)
    p = AppKit.NSBezierPath.bezierPath()
    p.moveToPoint_((x - flare, 0))
    p.appendBezierPathWithArcFromPoint_toPoint_radius_((x, 0), (x, flare), flare)
    p.lineToPoint_((x, h - r))
    p.appendBezierPathWithArcFromPoint_toPoint_radius_((x, h), (x + r, h), r)
    p.lineToPoint_((x + w - r, h))
    p.appendBezierPathWithArcFromPoint_toPoint_radius_((x + w, h), (x + w, h - r), r)
    p.lineToPoint_((x + w, flare))
    p.appendBezierPathWithArcFromPoint_toPoint_radius_((x + w, 0), (x + w + flare, 0), flare)
    p.closePath()
    return p


def attr(text: str, fnt: Any, rgba: T.RGBA, **extra: Any) -> Any:
    d = {AppKit.NSFontAttributeName: fnt, AppKit.NSForegroundColorAttributeName: T.color(rgba)}
    if extra.get("strike"):
        d[AppKit.NSStrikethroughStyleAttributeName] = AppKit.NSUnderlineStyleSingle
        d[AppKit.NSStrikethroughColorAttributeName] = T.color(rgba)
    if extra.get("kern") is not None:
        d[AppKit.NSKernAttributeName] = extra["kern"]
    return AppKit.NSAttributedString.alloc().initWithString_attributes_(text, d)


def symbol(name: str, size: float, rgba: T.RGBA, weight: str = "semibold") -> Any:
    img = AppKit.NSImage.imageWithSystemSymbolName_accessibilityDescription_(name, None)
    if img is None:
        return None
    cfg = AppKit.NSImageSymbolConfiguration.configurationWithPointSize_weight_(
        size, T._weight(weight)
    )
    try:
        tint = AppKit.NSImageSymbolConfiguration.configurationWithHierarchicalColor_(T.color(rgba))
        cfg = cfg.configurationByApplyingConfiguration_(tint)
    except AttributeError:
        pass
    return img.imageWithSymbolConfiguration_(cfg)


def draw_symbol(name: str, cx: float, cy: float, size: float, rgba: T.RGBA) -> None:
    img = symbol(name, size, rgba)
    if img is None:
        T.color(rgba).set()
        r = size / 2
        AppKit.NSBezierPath.bezierPathWithOvalInRect_(((cx - r, cy - r), (2 * r, 2 * r))).fill()
        return
    s = img.size()
    rect = ((cx - s.width / 2, cy - s.height / 2), (s.width, s.height))
    img.drawInRect_fromRect_operation_fraction_respectFlipped_hints_(
        rect, AppKit.NSZeroRect, AppKit.NSCompositingOperationSourceOver, 1.0, True, None
    )


def rounded(rect: Any, r: float) -> Any:
    return AppKit.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(rect, r, r)


def wave_heights(n: int, seed: float, amp: float = 1.0) -> list[float]:
    """Deterministic 'voice' bar heights 0..1, loud in the middle."""
    out = []
    for i in range(n):
        env = math.sin(math.pi * (i + 0.5) / n) ** 0.8
        v = 0.5 + 0.5 * math.sin(i * 1.7 + seed * 6.1) * math.cos(i * 0.63 + seed * 2.3)
        out.append(max(0.12, min(1.0, amp * env * (0.25 + 0.85 * v))))
    return out


# ---------------------------------------------------------------- the view


class EmberCapsuleView(AppKit.NSView):
    def initWithFrame_(self, frame: Any) -> Any:
        self = objc.super(EmberCapsuleView, self).initWithFrame_(frame)
        if self is None:
            return None
        self.model = CapsuleState()
        self._draw = True
        return self

    def isFlipped(self) -> bool:
        return True

    def setModel_(self, model: CapsuleState) -> None:
        self.model = model
        self.setNeedsDisplay_(True)

    # sizes ----------------------------------------------------------
    @objc.python_method
    @classmethod
    def size_for(cls, model: CapsuleState) -> tuple[float, float]:
        """Outer size of the view (including the shoulders) for a state."""
        if model.kind == "rest":
            return T.REST_W + 2 * FLARE, T.REST_H
        w = T.PANEL_W if model.kind == "panel" else T.OPEN_W
        probe = cls.alloc().initWithFrame_(((0, 0), (w + 2 * FLARE, 400)))
        probe.model = model
        probe._draw = False
        h = probe._body(FLARE, w)
        return w + 2 * FLARE, h

    # drawing --------------------------------------------------------
    def drawRect_(self, rect: Any) -> None:
        m = self.model
        b = self.bounds()
        w = b.size.width - 2 * FLARE
        h = b.size.height
        r = T.CAP_R_REST if m.kind == "rest" else T.CAP_R
        T.color(T.INK).set()
        capsule_path(FLARE, w, h, r).fill()
        # a hairline of light on the lower rim, like glass
        AppKit.NSGraphicsContext.currentContext().saveGraphicsState()
        capsule_path(FLARE, w, h, r).addClip()
        T.color(T.LINE, 0.10).set()
        rim = capsule_path(FLARE + 0.5, w - 1, h - 0.5, r - 0.5, 0)
        rim.setLineWidth_(1.0)
        rim.stroke()
        AppKit.NSGraphicsContext.currentContext().restoreGraphicsState()
        self._draw = True
        self._wings(FLARE, w)
        if m.kind != "rest":
            self._body(FLARE, w)

    @objc.python_method
    def _wings(self, x: float, w: float) -> None:
        m = self.model
        band = T.NOTCH_H
        gw = 22.0 if m.kind != "rest" else 18.0
        gstate = {
            "listening": "listening",
            "understanding": "working",
            "acting": "working",
            "panel": "waiting",
            "blocked": "blocked",
        }.get(m.kind, "idle")
        glyph.draw_mark(x + T.WING, (band - gw * 0.6) / 2 + 1, gw, T.EMBER, gstate)
        word = STATE_WORDS.get(m.kind, "")
        if m.kind == "rest":
            # a resting dot on the right wing: ready, mic off
            T.color(T.TEXT_3).set()
            AppKit.NSBezierPath.bezierPathWithOvalInRect_(
                ((x + w - T.WING - 6, band / 2 - 2), (6, 6))
            ).fill()
            return
        s = attr(word, T.font(T.STATE_PT, "medium"), T.STATE_WORD)
        sz = s.size()
        s.drawAtPoint_((x + w - T.WING - sz.width, (band - sz.height) / 2 + 1))

    @objc.python_method
    def _body(self, x: float, w: float) -> float:
        m = self.model
        y = T.NOTCH_H + 14
        if m.kind == "panel":
            return self._panel(x, w, y)
        dim = m.kind in ("understanding", "acting", "done", "blocked")
        current = m.current if m.kind == "listening" else None
        y = self._words(x, w, y, layout_words(m.words, current, m.corrections), dim)
        if m.kind in ("listening", "heard"):
            y = self._wave(x, w, y + 10, 1.0 if m.kind == "listening" else 0.35)
        elif m.kind == "understanding":
            y = self._thinking(x, w, y + 14)
        elif m.kind == "acting":
            y = self._steps(x + PAD + 8, w - 2 * PAD - 16, y + 12, m.steps, progress=True)
        elif m.kind == "done":
            y = self._note(x, w, y + 14, "checkmark.circle.fill", T.LEVELS[1], m.note)
        elif m.kind == "blocked":
            y = self._note(x, w, y + 14, "nosign", T.LEVELS[4], m.note)
        return y + 26

    # words UI -------------------------------------------------------
    @objc.python_method
    def _words(self, x: float, w: float, y: float, runs: list[Run], dim: bool) -> float:
        fnt = T.mono(T.WORDS_PT, "medium")
        cw = attr("M", fnt, T.TEXT).size().width
        lines = tail(wrap(runs, w - 2 * PAD - 2 * PILL_PAD, cw, PILL_PAD), 3)
        for line in lines:
            if self._draw:
                lx = x + (w - line_width(line, cw, PILL_PAD)) / 2
                for run in line:
                    lx = self._run(run, lx, y, fnt, cw, dim) + cw
            y += LINE_H
        return y

    @objc.python_method
    def _run(self, run: Run, lx: float, y: float, fnt: Any, cw: float, dim: bool) -> float:
        heard = T.TEXT_2 if dim else T.HEARD
        if run.style == "current":
            tw = len(run.text) * cw
            T.color(T.EMBER_SOFT).set()
            rounded(((lx, y + 1), (tw + 2 * PILL_PAD, LINE_H - 6)), 8).fill()
            s = attr(run.text, fnt, T.EMBER_INK)
            s.drawAtPoint_((lx + PILL_PAD, y + (LINE_H - 6 - s.size().height) / 2 + 1))
            return lx + tw + 2 * PILL_PAD
        rgba = {"heard": heard, "upcoming": T.UPCOMING, "struck": T.UPCOMING, "corrected": T.EMBER}[
            run.style
        ]
        s = attr(run.text, fnt, rgba, strike=run.style == "struck")
        s.drawAtPoint_((lx, y + (LINE_H - 6 - s.size().height) / 2 + 1))
        return lx + len(run.text) * cw

    @objc.python_method
    def _wave(self, x: float, w: float, y: float, amp: float) -> float:
        n, bw, gap, hmax = 27, 3.0, 3.5, 24.0
        if self._draw:
            total = n * bw + (n - 1) * gap
            bx = x + (w - total) / 2
            for i, v in enumerate(wave_heights(n, self.model.wave_seed, amp)):
                bh = max(bw, v * hmax)
                T.color(T.EMBER, 0.55 + 0.45 * v).set()
                rounded(((bx + i * (bw + gap), y + (hmax - bh) / 2), (bw, bh)), bw / 2).fill()
        return y + hmax

    @objc.python_method
    def _thinking(self, x: float, w: float, y: float) -> float:
        if self._draw:
            lw = 180.0
            lx = x + (w - lw) / 2
            T.color(T.LINE_2).set()
            rounded(((lx, y), (lw, 3)), 1.5).fill()
            g = AppKit.NSGradient.alloc().initWithColors_(
                [T.color(T.EMBER, 0.0), T.color(T.EMBER), T.color(T.EMBER, 0.0)]
            )
            g.drawInBezierPath_angle_(rounded(((lx + 30, y), (90, 3)), 1.5), 0)
            s = attr(self.model.note, T.mono(T.MONO_PT), T.TEXT_3)
            s.drawAtPoint_((x + (w - s.size().width) / 2, y + 14))
        return y + 30

    @objc.python_method
    def _note(self, x: float, w: float, y: float, sym: str, rgba: T.RGBA, text: str) -> float:
        if self._draw:
            s = attr(text, T.font(15, "medium"), T.TEXT)
            tw = s.size().width + 26
            lx = x + (w - tw) / 2
            draw_symbol(sym, lx + 8, y + 11, 15, rgba)
            s.drawAtPoint_((lx + 26, y + 11 - s.size().height / 2))
        return y + 22

    # approval panel -------------------------------------------------
    @objc.python_method
    def _steps(
        self, x: float, w: float, y: float, steps: list[Step], progress: bool = False
    ) -> float:
        for i, st in enumerate(steps):
            if self._draw:
                rgba = T.LEVELS[st.level]
                sym = (
                    "checkmark.circle.fill" if (progress and st.done) else T.LEVEL_SYMBOLS[st.level]
                )
                draw_symbol(sym, x + 9, y + 11, 14, T.LEVELS[1] if progress and st.done else rgba)
                col = T.TEXT_2 if progress and st.done else T.TEXT
                s = attr(st.text, T.font(T.BODY_PT + 1), col)
                s.drawAtPoint_((x + 28, y + 11 - s.size().height / 2))
                lab = (
                    "running"
                    if progress and not st.done and (i == 0 or steps[i - 1].done)
                    else T.LEVEL_NAMES[st.level]
                )
                if progress and st.done:
                    lab = "done"
                ls = attr(lab, T.mono(11), rgba if not progress else T.TEXT_3)
                ls.drawAtPoint_((x + w - ls.size().width, y + 11 - ls.size().height / 2))
            y += 28
        return y

    @objc.python_method
    def _panel(self, x: float, w: float, y: float) -> float:
        m = self.model
        inner_x, inner_w = x + PAD, w - 2 * PAD
        # what you said, small, so the panel reads as the same capsule grown
        said = " ".join(m.words)
        if self._draw:
            s = attr(said, T.mono(14), T.TEXT_2)
            s.drawAtPoint_((inner_x, y))
        y += 30
        if self._draw:
            q = attr(m.question, T.font(T.QUESTION_PT + 3, "semibold"), T.TEXT, kern=-0.3)
            q.drawAtPoint_((inner_x, y))
        y += 36
        y = self._steps(inner_x, inner_w, y, m.steps)
        y += 8
        if m.preview:
            ch = 18 + 18 * len(m.preview)
            if self._draw:
                T.color(T.INK_2).set()
                card = rounded(((inner_x, y), (inner_w, ch)), 12)
                card.fill()
                T.color(T.LINE).set()
                card.setLineWidth_(1)
                card.stroke()
                for i, line in enumerate(m.preview):
                    col = T.TEXT_3 if line.startswith(("$", "#")) else T.TEXT_2
                    attr(line, T.mono(T.MONO_PT), col).drawAtPoint_((inner_x + 14, y + 9 + 18 * i))
            y += ch + 18
        if m.level >= 4 and self._draw:
            n = attr(
                "Level 4, critical. Voice can't approve this.", T.font(12, "medium"), T.LEVELS[4]
            )
            n.drawAtPoint_((inner_x, y + 10))
        y = self._buttons(inner_x, inner_w, y)
        return y + 22

    @objc.python_method
    def _buttons(self, x: float, w: float, y: float) -> float:
        m = self.model
        bh = 34.0
        critical = m.level >= 4
        approve = "Approve · hold ⏎" if critical else "Approve  ⏎"
        if self._draw:
            a = attr(approve, T.font(14, "semibold"), (1, 1, 1, 1))
            aw = a.size().width + 32 + (26 if critical else 0)
            ax = x + w - aw
            T.color(T.APPROVE).set()
            rounded(((ax, y), (aw, bh)), bh / 2).fill()
            tx = ax + 16
            if critical:
                cx, cy, r = ax + 24, y + bh / 2, 7.5
                T.color((1, 1, 1, 0.28)).set()
                ring = AppKit.NSBezierPath.bezierPathWithOvalInRect_(
                    ((cx - r, cy - r), (2 * r, 2 * r))
                )
                ring.setLineWidth_(2.5)
                ring.stroke()
                arc = AppKit.NSBezierPath.bezierPath()
                arc.appendBezierPathWithArcWithCenter_radius_startAngle_endAngle_clockwise_(
                    (cx, cy), r, -90, -90 + 360 * m.hold, False
                )
                arc.setLineWidth_(2.5)
                arc.setLineCapStyle_(AppKit.NSLineCapStyleRound)
                T.color((1, 1, 1, 1)).set()
                arc.stroke()
                tx += 26
            a.drawAtPoint_((tx, y + (bh - a.size().height) / 2))
            c = attr("Cancel", T.font(14, "medium"), T.TEXT)
            k = attr("esc", T.mono(11), T.TEXT_3)
            cwid = c.size().width + k.size().width + 40
            cx0 = ax - 10 - cwid
            T.color(T.INK_3).set()
            rounded(((cx0, y), (cwid, bh)), bh / 2).fill()
            c.drawAtPoint_((cx0 + 16, y + (bh - c.size().height) / 2))
            k.drawAtPoint_((cx0 + 24 + c.size().width, y + (bh - k.size().height) / 2 + 1))
        return y + bh


# ---------------------------------------------------------------- the panel window


def notch_size(screen: Any) -> tuple[float, float]:
    """(width, height) of the notch on `screen`; (0, 0) when there is none."""
    top = float(screen.safeAreaInsets().top) if hasattr(screen, "safeAreaInsets") else 0.0
    if top <= 0 or not hasattr(screen, "auxiliaryTopLeftArea"):
        return 0.0, 0.0
    left, right = screen.auxiliaryTopLeftArea(), screen.auxiliaryTopRightArea()
    width = screen.frame().size.width - left.size.width - right.size.width
    return float(width), top


class EmberCapsulePanel:
    """A non-activating borderless panel pinned under the notch, holding an EmberCapsuleView."""

    @objc.python_method
    def __init__(self) -> None:
        style = AppKit.NSWindowStyleMaskBorderless | AppKit.NSWindowStyleMaskNonactivatingPanel
        self.win = AppKit.NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            ((0, 0), (T.REST_W, T.REST_H)), style, AppKit.NSBackingStoreBuffered, False
        )
        self.win.setOpaque_(False)
        self.win.setBackgroundColor_(AppKit.NSColor.clearColor())
        self.win.setHasShadow_(False)
        self.win.setLevel_(AppKit.NSMainMenuWindowLevel + 1)
        self.win.setFloatingPanel_(True)
        self.win.setHidesOnDeactivate_(False)
        self.win.setCollectionBehavior_(
            AppKit.NSWindowCollectionBehaviorCanJoinAllSpaces
            | AppKit.NSWindowCollectionBehaviorStationary
            | AppKit.NSWindowCollectionBehaviorFullScreenAuxiliary
        )
        self.view = EmberCapsuleView.alloc().initWithFrame_(((0, 0), (T.REST_W, T.REST_H)))
        self.view.setAutoresizingMask_(AppKit.NSViewWidthSizable | AppKit.NSViewHeightSizable)
        self.view.setWantsLayer_(True)
        self.view.setLayerContentsRedrawPolicy_(AppKit.NSViewLayerContentsRedrawDuringViewResize)
        self.win.setContentView_(self.view)

    @objc.python_method
    def _frame(self, w: float, h: float) -> Any:
        screen = AppKit.NSScreen.mainScreen()
        f = screen.frame()
        nw, nh = notch_size(screen)
        if not nh:  # no notch: hang just under the menu bar
            top = f.origin.y + screen.visibleFrame().origin.y + screen.visibleFrame().size.height
            top = min(top, f.origin.y + f.size.height)
        else:
            top = f.origin.y + f.size.height
        x = f.origin.x + (f.size.width - w) / 2
        return ((x, top - h), (w, h))

    def show(self, model: CapsuleState, animate: bool = True) -> None:
        w, h = EmberCapsuleView.size_for(model)
        frame = self._frame(w, h)
        self.view.setModel_(model)
        if not self.win.isVisible() or not animate:
            self.win.setFrame_display_(frame, True)
            self.win.orderFrontRegardless()
            return
        import Quartz

        def group(ctx: Any) -> None:
            ctx.setDuration_(T.SPRING_TIME)
            # a gentle overshoot, close to stiffness 300 / damping 26
            ctx.setTimingFunction_(
                Quartz.CAMediaTimingFunction.functionWithControlPoints____(0.32, 1.28, 0.5, 1.0)
            )
            ctx.setAllowsImplicitAnimation_(True)
            self.win.animator().setFrame_display_(frame, True)

        AppKit.NSAnimationContext.runAnimationGroup_completionHandler_(group, None)

    def hide(self) -> None:
        self.win.orderOut_(None)
