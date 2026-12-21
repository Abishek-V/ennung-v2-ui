"""The EnNunG mark: a rounded capsule outline with an N inside (viewBox 20 x 12, y down)."""

from __future__ import annotations

from typing import Any

import AppKit
import objc

from . import tokens as T

VIEW_W, VIEW_H = 20.0, 12.0
STROKE = 1.5  # in viewBox units
STATES = ("idle", "listening", "working", "waiting", "blocked")


def _xf(x: float, y: float, s: float, ox: float, oy: float, flip_h: float | None) -> Any:
    yy = oy + y * s if flip_h is None else flip_h - (oy + y * s)
    return AppKit.NSMakePoint(ox + x * s, yy)


def outline_path(s: float, ox: float = 0, oy: float = 0, flipped: bool = True, h: float = 0) -> Any:
    """The capsule outline (rect 0.75,0.75 18.5x10.5 rx 5.3) scaled by `s` at (ox, oy)."""
    inset = STROKE / 2
    w, hh = VIEW_W - STROKE, VIEW_H - STROKE
    y = oy + inset * s
    if not flipped:
        y = h - (oy + (inset + hh) * s)
    rect = AppKit.NSMakeRect(ox + inset * s, y, w * s, hh * s)
    p = AppKit.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(rect, 5.3 * s, 5.3 * s)
    p.setLineWidth_(STROKE * s)
    return p


def n_path(s: float, ox: float = 0, oy: float = 0, flipped: bool = True, h: float = 0) -> Any:
    """M7.4 8.4 V3.6 l5.2 4.8 V3.6"""
    fh = None if flipped else h
    p = AppKit.NSBezierPath.bezierPath()
    p.moveToPoint_(_xf(7.4, 8.4, s, ox, oy, fh))
    p.lineToPoint_(_xf(7.4, 3.6, s, ox, oy, fh))
    p.lineToPoint_(_xf(12.6, 8.4, s, ox, oy, fh))
    p.lineToPoint_(_xf(12.6, 3.6, s, ox, oy, fh))
    p.setLineWidth_(STROKE * s)
    p.setLineCapStyle_(AppKit.NSLineCapStyleRound)
    p.setLineJoinStyle_(AppKit.NSLineJoinStyleRound)
    return p


def draw_mark(
    x: float, y: float, width: float, rgba: T.RGBA = T.EMBER, state: str = "idle"
) -> None:
    """Draw the mark in a flipped view with its top-left at (x, y), `width` points wide."""
    s = width / VIEW_W
    col = T.color(rgba)
    col.set()
    outline = outline_path(s, x, y)
    if state == "listening":
        outline.fill()
        AppKit.NSGraphicsContext.currentContext().saveGraphicsState()
        AppKit.NSGraphicsContext.currentContext().setCompositingOperation_(
            AppKit.NSCompositingOperationClear
        )
        n_path(s, x, y).stroke()
        AppKit.NSGraphicsContext.currentContext().restoreGraphicsState()
        return
    outline.stroke()
    if state == "working":
        for cx in (6.6, 10.0, 13.4):
            r = 1.05 * s
            AppKit.NSBezierPath.bezierPathWithOvalInRect_(
                AppKit.NSMakeRect(x + cx * s - r, y + 6 * s - r, 2 * r, 2 * r)
            ).fill()
        return
    n_path(s, x, y).stroke()
    if state == "waiting":
        r = 1.3 * s
        AppKit.NSBezierPath.bezierPathWithOvalInRect_(
            AppKit.NSMakeRect(x + 16.2 * s - r, y + 2.2 * s - r, 2 * r, 2 * r)
        ).fill()
    elif state == "blocked":
        slash = AppKit.NSBezierPath.bezierPath()
        slash.moveToPoint_(AppKit.NSMakePoint(x + 2.2 * s, y + 11.4 * s))
        slash.lineToPoint_(AppKit.NSMakePoint(x + 17.8 * s, y + 0.6 * s))
        slash.setLineWidth_(STROKE * s)
        slash.setLineCapStyle_(AppKit.NSLineCapStyleRound)
        slash.stroke()


def template_image(state: str = "idle", height: float = 12.0) -> Any:
    """Menu-bar template image (monochrome; macOS tints it) for one of STATES."""
    width = height * VIEW_W / VIEW_H
    pad = 1.0

    def handler(rect: Any) -> bool:
        draw_mark(pad, pad, width, T.INK, state)
        return True

    img = AppKit.NSImage.imageWithSize_flipped_drawingHandler_(
        AppKit.NSMakeSize(width + 2 * pad, height + 2 * pad), True, handler
    )
    img.setTemplate_(True)
    img.setAccessibilityDescription_(f"EnNunG, {state}")
    return img


class EmberGlyphView(AppKit.NSView):
    """The mark at any size, ember on clear."""

    def initWithFrame_(self, frame: Any) -> Any:
        self = objc.super(EmberGlyphView, self).initWithFrame_(frame)
        if self is None:
            return None
        self.state = "idle"
        self.rgba = T.EMBER
        return self

    def isFlipped(self) -> bool:
        return True

    def drawRect_(self, rect: Any) -> None:
        b = self.bounds()
        w = min(b.size.width, b.size.height * VIEW_W / VIEW_H)
        x = (b.size.width - w) / 2
        y = (b.size.height - w * VIEW_H / VIEW_W) / 2
        draw_mark(x, y, w, self.rgba, self.state)
