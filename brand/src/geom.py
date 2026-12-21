"""EnNunG wordmark geometry: centre lines built from straight runs and filleted turns.

Every letter is a polyline whose corners are rounded with circular fillets (cubic
approximations). The stroke is drawn later with round caps and joins, like the glyph.
"""
from __future__ import annotations

import math

K = 4 / 3


def _unit(ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def fillet_poly(pts, radii):
    """pts: [(x,y)...]; radii: per point (ends ignored). Returns segments M/L/C."""
    segs = [("M", *pts[0])]
    for i in range(1, len(pts) - 1):
        vx, vy = pts[i]
        r = radii[i] if i < len(radii) else 0
        d1 = _unit(*pts[i - 1], vx, vy)
        d2 = _unit(vx, vy, *pts[i + 1])
        cos = max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1]))
        theta = math.acos(cos)  # turn angle
        if r <= 0 or theta < 1e-6:
            segs.append(("L", vx, vy))
            continue
        t = r * math.tan(theta / 2)
        h = r * K * math.tan(theta / 4)
        p1 = (vx - d1[0] * t, vy - d1[1] * t)
        p2 = (vx + d2[0] * t, vy + d2[1] * t)
        c1 = (p1[0] + d1[0] * h, p1[1] + d1[1] * h)
        c2 = (p2[0] - d2[0] * h, p2[1] - d2[1] * h)
        segs.append(("L", *p1))
        segs.append(("C", *c1, *c2, *p2))
    segs.append(("L", *pts[-1]))
    # drop zero-length lines
    out = [segs[0]]
    for s in segs[1:]:
        last = out[-1]
        lx, ly = last[-2], last[-1]
        if s[0] == "L" and abs(s[1] - lx) < 1e-6 and abs(s[2] - ly) < 1e-6:
            continue
        out.append(s)
    return out


def shift(segs, dx, dy=0.0, s=1.0):
    out = []
    for seg in segs:
        v = seg[1:]
        nv = []
        for j in range(0, len(v), 2):
            nv += [v[j] * s + dx, v[j + 1] * s + dy]
        out.append((seg[0], *nv))
    return out


def to_d(paths, nd=2):
    f = lambda v: (f"{v:.{nd}f}").rstrip("0").rstrip(".") if "." in f"{v:.{nd}f}" else f"{v:.{nd}f}"
    parts = []
    for segs in paths:
        for s in segs:
            parts.append(s[0] + " ".join(f(v) for v in s[1:]))
    return "".join(parts)


def outline(paths, width):
    """Expand strokes (round caps/joins) into one filled, overlap-free outline d string."""
    import pathops

    acc = pathops.Path()
    for segs in paths:
        p = pathops.Path()
        for s in segs:
            if s[0] == "M":
                p.moveTo(*s[1:])
            elif s[0] == "L":
                p.lineTo(*s[1:])
            else:
                p.cubicTo(*s[1:])
        p.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        p.convertConicsToQuads()
        acc = pathops.op(acc, p, pathops.PathOp.UNION)
    acc.simplify()
    from fontTools.pens.svgPathPen import SVGPathPen

    pen = SVGPathPen(None, ntos=lambda v: (f"{v:.2f}").rstrip("0").rstrip("."))
    acc.draw(pen)
    return pen.getCommands()


# ---------------------------------------------------------------- the letters
# Units: cap height 40 (y 0 top, 40 baseline), x-height 28 (top at y 12). Stroke 6.
CAP, XH_TOP, BASE = 0.0, 12.0, 40.0
R = 10.0  # the one corner radius for every turn (lowercase width 24)
W = 6.0   # stroke


def letter_E(x, joined_to=None):
    top = [(x + 22, CAP), (x, CAP), (x, BASE)]
    if joined_to is None:
        main = fillet_poly(top + [(x + 22, BASE)], [0, R, R, 0])
    else:  # bottom bar runs into the next stem and turns up it
        main = fillet_poly(top + [(joined_to, BASE), (joined_to, BASE - R - 0.01)],
                           [0, R, R, R, 0])
    bar = fillet_poly([(x, 20), (x + 18, 20)], [0, 0])
    return [main, bar]


def letter_n(x, w=24.0, start_y=BASE):
    return [fillet_poly([(x, start_y), (x, XH_TOP), (x + w, XH_TOP), (x + w, BASE)],
                        [0, R, R, 0])]


def letter_u(x, w=24.0):
    return [fillet_poly([(x, XH_TOP), (x, BASE), (x + w, BASE), (x + w, XH_TOP)],
                        [0, R, R, 0])]


def letter_un_wave(x, w=24.0):
    """u and n as one stroke: the u's right stem is the n's left stem."""
    return [fillet_poly([(x, XH_TOP), (x, BASE), (x + w, BASE), (x + w, XH_TOP),
                         (x + 2 * w, XH_TOP), (x + 2 * w, BASE)],
                        [0, R, R, R, R, 0])]


def letter_N(x, w=28.0, rd=2.5):
    return [fillet_poly([(x, BASE), (x, CAP), (x + w, BASE), (x + w, CAP)], [0, rd, rd, 0])]


def letter_G(x, w=30.0):
    return [fillet_poly([(x + w - 1, CAP), (x, CAP), (x, BASE), (x + w, BASE), (x + w, 22),
                         (x + 17, 22)], [0, R, R, R, 0, 0])]


def speed_line(x0, x1, y=26.0):
    return [fillet_poly([(x0, y), (x1, y)], [0, 0])]


def wordmark(variant="spaced"):
    """Returns (paths, width). Advances tuned by eye for even optical gaps."""
    if variant == "spaced":
        xs = dict(E=0, n=29, N=67, u=109, n2=147, G=185)
        paths = (letter_E(xs["E"]) + letter_n(xs["n"]) + letter_N(xs["N"]) +
                 letter_u(xs["u"]) + letter_n(xs["n2"]) + letter_G(xs["G"]))
        return paths, xs["G"] + 30
    if variant == "linked":
        xs = dict(E=0, n=30, N=68, u=110, G=172)
        paths = (letter_E(xs["E"], joined_to=xs["n"]) + letter_n(xs["n"], start_y=BASE - R) +
                 letter_N(xs["N"]) + letter_un_wave(xs["u"]) + letter_G(xs["G"]))
        return paths, xs["G"] + 30
    if variant == "speed":
        paths, w = wordmark("spaced")
        return paths + speed_line(-12, w + 12, y=29.0), w
    raise ValueError(variant)


def glyph_paths(stroke=1.4):
    """The glyph: capsule + N, viewBox 20x12. Returns (rect params, n path d)."""
    i = stroke / 2
    return dict(x=i, y=i, w=20 - stroke, h=12 - stroke, rx=(12 - stroke) / 2), "M7.4 8.4V3.6l5.2 4.8V3.6"
