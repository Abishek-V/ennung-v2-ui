"""Offscreen rendering of every state to PNG at 2x, over the ember-lit screen. No windows."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import AppKit
import objc

from . import glyph
from . import tokens as T
from .capsule import CapsuleState, EmberCapsuleView
from .samples import states

STAGE_W = 1000.0
SCALE = 2


class EmberStageView(AppKit.NSView):
    """Black screen, an ember glow behind the notch, dusk violet falloff, a fading 48 pt grid."""

    def initWithFrame_(self, frame: Any) -> Any:
        self = objc.super(EmberStageView, self).initWithFrame_(frame)
        if self is None:
            return None
        self.glow_h = 200.0
        return self

    def isFlipped(self) -> bool:
        return True

    def drawRect_(self, rect: Any) -> None:
        b = self.bounds()
        w, h = b.size.width, b.size.height
        T.color(T.INK).set()
        AppKit.NSRectFill(b)
        cx, gy = w / 2, self.glow_h * 0.5
        dusk = AppKit.NSGradient.alloc().initWithColors_(
            [T.color(T.DUSK, 0.9), T.color(T.DUSK, 0.35), T.color(T.DUSK, 0.0)]
        )
        dusk.drawFromCenter_radius_toCenter_radius_options_((cx, gy), 0, (cx, gy), w * 0.62, 0)
        glow = AppKit.NSGradient.alloc().initWithColors_atLocations_colorSpace_(
            [T.color(T.GLOW, 0.55), T.color(T.GLOW_DEEP, 0.5), T.color(T.GLOW_DEEP, 0.0)],
            [0.0, 0.38, 1.0],
            AppKit.NSColorSpace.sRGBColorSpace(),
        )
        glow.drawFromCenter_radius_toCenter_radius_options_(
            (cx, gy), 0, (cx, gy), max(330.0, self.glow_h * 1.6), 0
        )
        # the grid fades out with distance from the notch
        g = T.GRID
        for i in range(int(w // g) + 2):
            x = (w / 2 % g) + i * g
            self._line((x, 0), (x, h), cx, x)
        for j in range(int(h // g) + 2):
            y = j * g
            self._line((0, y), (w, y), cx, None, y)
        # the menu bar strip, so the notch reads as a notch
        T.color(T.INK, 0.55).set()
        AppKit.NSRectFillUsingOperation(
            ((0, 0), (w, T.NOTCH_H)), AppKit.NSCompositingOperationSourceOver
        )

    @objc.python_method
    def _line(
        self, a: Any, b: Any, cx: float, x: float | None = None, y: float | None = None
    ) -> None:
        d = abs(x - cx) / 500 if x is not None else (y or 0) / 400
        alpha = 0.07 * max(0.0, 1 - d)
        if alpha <= 0.004:
            return
        T.color((1, 1, 1, alpha)).set()
        p = AppKit.NSBezierPath.bezierPath()
        p.moveToPoint_(a)
        p.lineToPoint_(b)
        p.setLineWidth_(0.5)
        p.stroke()


def _png(view: Any, path: Path) -> None:
    b = view.bounds()
    rep = AppKit.NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(  # noqa: E501
        None,
        int(b.size.width * SCALE),
        int(b.size.height * SCALE),
        8,
        4,
        True,
        False,
        AppKit.NSDeviceRGBColorSpace,
        0,
        0,
    )
    rep.setSize_(b.size)
    view.cacheDisplayInRect_toBitmapImageRep_(b, rep)
    data = rep.representationUsingType_properties_(AppKit.NSBitmapImageFileTypePNG, {})
    data.writeToFile_atomically_(str(path), True)


def render_state(model: CapsuleState, path: Path) -> None:
    cw, ch = EmberCapsuleView.size_for(model)
    stage_h = max(300.0, ch + 150)
    stage = EmberStageView.alloc().initWithFrame_(((0, 0), (STAGE_W, stage_h)))
    stage.glow_h = ch + 60
    cap = EmberCapsuleView.alloc().initWithFrame_((((STAGE_W - cw) / 2, 0), (cw, ch)))
    cap.setModel_(model)
    stage.addSubview_(cap)
    _png(stage, path)


class EmberGlyphSheetView(AppKit.NSView):
    def isFlipped(self) -> bool:
        return True

    def drawRect_(self, rect: Any) -> None:
        b = self.bounds()
        T.color(T.INK).set()
        AppKit.NSRectFill(b)
        # the big mark, ember
        glyph.draw_mark(60, 60, 200, T.EMBER)
        from .capsule import attr

        attr("EnNunG", T.font(54, "semibold"), T.TEXT, kern=-1.2).drawAtPoint_((290, 78))
        attr("the mark: a capsule with an N, 20 × 12", T.mono(13), T.TEXT_3).drawAtPoint_(
            (292, 150)
        )
        # menu-bar states, as macOS would tint the template images (white on dark)
        y = 240
        for i, st in enumerate(glyph.STATES):
            x = 60 + i * 176
            T.color(T.INK_2).set()
            AppKit.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
                ((x, y), (156, 120)), 16, 16
            ).fill()
            glyph.draw_mark(x + 48, y + 28, 60, (1, 1, 1, 0.92), st)
            # at menu-bar size (12 pt high), as macOS tints the template image
            glyph.draw_mark(x + 78 - 10, y + 72, 20, (1, 1, 1, 0.92), st)
            lab = attr(st.capitalize(), T.font(13, "medium"), T.TEXT_2)
            lab.drawAtPoint_((x + 78 - lab.size().width / 2, y + 94))
        # sizes strip
        y = 400
        for k, size in enumerate((12, 16, 22, 32, 48)):
            glyph.draw_mark(
                60 + sum((12, 16, 22, 32, 48)[:k]) * 1.9 + k * 28, y, size * 1.66, T.EMBER
            )


def render_glyphs(path: Path) -> None:
    view = EmberGlyphSheetView.alloc().initWithFrame_(((0, 0), (980, 500)))
    _png(view, path)


def render_all(outdir: str | Path) -> list[Path]:
    AppKit.NSApplication.sharedApplication()
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, model in states().items():
        p = out / f"mac-{name}.png"
        render_state(model, p)
        written.append(p)
    p = out / "mac-glyphs.png"
    render_glyphs(p)
    written.append(p)
    return written
