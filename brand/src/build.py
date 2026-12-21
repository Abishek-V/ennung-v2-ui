"""Build every EnNunG brand asset. Run from brand/:
uv run --with skia-pathops --with fonttools python src/build.py
"""
from __future__ import annotations

import json, math, pathlib, shutil, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import geom, icons_src, shot  # noqa: E402

B = pathlib.Path(__file__).resolve().parent.parent
EMBER, SOFT, INK, BLACK = "rgb(255,196,64)", "rgb(255,222,150)", "rgb(26,18,0)", "rgb(0,0,0)"
SW = geom.W
PRIMARY = "linked"
NS = 'xmlns="http://www.w3.org/2000/svg"'


def write(rel, text):
    p = B / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


# ------------------------------------------------------------------ geometry blocks
def wm(variant=PRIMARY, dx=0.0, dy=0.0):
    paths, w = geom.wordmark(variant)
    return [geom.shift(q, dx, dy) for q in paths], w


def glyph_segs(x, y, s):
    """Glyph centre lines at scale s (glyph units 20x12): capsule + N, as segments."""
    rx, ry, rw, rh, r = x + 0.7 * s, y + 0.7 * s, 18.6 * s, 10.6 * s, 5.3 * s
    cap = geom.fillet_poly([(rx + r, ry), (rx + rw, ry), (rx + rw, ry + rh), (rx, ry + rh),
                            (rx, ry), (rx + r + 0.001, ry)], [0, r, r, r, r, 0])
    n = geom.fillet_poly([(x + 7.4 * s, y + 8.4 * s), (x + 7.4 * s, y + 3.6 * s),
                          (x + 12.6 * s, y + 8.4 * s), (x + 12.6 * s, y + 3.6 * s)], [0, 0, 0, 0])
    return [cap, n]


def stroke_path(paths, color="currentColor", w=SW):
    return (f'<path d="{geom.to_d(paths)}" fill="none" stroke="{color}" stroke-width="{w}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def fill_path(paths, color, w=SW):
    return f'<path d="{geom.outline(paths, w)}" fill="{color}"/>'


def doc(vb, body, w=None, h=None, title="EnNunG"):
    x, y, vw, vh = vb
    size = f' width="{w}" height="{h}"' if w else ""
    return (f'<svg {NS} viewBox="{x:g} {y:g} {vw:g} {vh:g}"{size} role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')


# ------------------------------------------------------------------ logo layouts
GS = SW / 1.4  # glyph scale so its stroke equals the wordmark stroke


def layout(kind):
    """Returns (paths, viewBox) in wordmark units for wordmark / glyph / lockups."""
    m = SW / 2
    if kind == "wordmark":
        p, w = wm()
        return p, (-m, -m, w + SW, 40 + SW)
    if kind == "glyph":
        p = glyph_segs(0, 0, GS)
        return p, (0, 0, 20 * GS, 12 * GS)
    if kind == "horizontal":
        gw, gh = 20 * GS, 12 * GS
        gy = 20 - gh / 2
        g = glyph_segs(0, gy, GS)
        p, w = wm(dx=gw + 22)
        return g + p, (0, gy, gw + 22 + w + m, gh)
    if kind == "stacked":
        s = 5.0
        gw, gh = 20 * s, 12 * s
        p, w = wm(dy=gh + 26)
        g = glyph_segs((w - gw) / 2, 0, s)
        # keep the glyph's stroke equal to the wordmark's
        return g + p, (-m, 0, w + SW, gh + 26 + 40 + m)
    raise ValueError(kind)


def bg_doc(kind, paths, vb, bg, fg, pad):
    x, y, w, h = vb
    nvb = (x - pad, y - pad, w + 2 * pad, h + 2 * pad)
    r = min(nvb[2], nvb[3]) * 0.0
    body = (f'<rect x="{nvb[0]:g}" y="{nvb[1]:g}" width="{nvb[2]:g}" height="{nvb[3]:g}" '
            f'rx="{r:g}" fill="{bg}"/>' + fill_path(paths, fg))
    return doc(nvb, body)


def build_logo():
    out = {}
    names = {"wordmark": "ennung-wordmark", "glyph": "ennung-glyph",
             "horizontal": "ennung-lockup-horizontal", "stacked": "ennung-lockup-stacked"}
    for kind, name in names.items():
        p, vb = layout(kind)
        write(f"logo/{name}.svg", doc(vb, stroke_path(p)))
        write(f"logo/{name}-outlined.svg", doc(vb, fill_path(p, "currentColor")))
        pad = 40 if kind != "glyph" else 24
        write(f"logo/{name}-on-black.svg", bg_doc(kind, p, vb, BLACK, EMBER, pad))
        write(f"logo/{name}-on-yellow.svg", bg_doc(kind, p, vb, EMBER, INK, pad))
        write(f"logo/{name}-ember.svg", doc(vb, fill_path(p, EMBER)))
        out[kind] = vb
    # the 20x12 source glyph, exactly as in the app
    write("logo/ennung-glyph-20x12.svg", doc((0, 0, 20, 12),
          '<rect x=".7" y=".7" width="18.6" height="10.6" rx="5.3" fill="none" stroke="currentColor" '
          'stroke-width="1.4"/><path d="M7.4 8.4V3.6l5.2 4.8V3.6" fill="none" stroke="currentColor" '
          'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'))
    # variants for the record
    for v in ("linked", "spaced", "speed"):
        p, w = geom.wordmark(v)
        m = SW / 2
        vb = (-m - (14 if v == "speed" else 0), -m, w + SW + (28 if v == "speed" else 0), 40 + SW)
        write(f"logo/variants/ennung-wordmark-{v}.svg", doc(vb, stroke_path(p)))
    return out


def page(svg_inner, bg="transparent"):
    return ("<!doctype html><html><body style='margin:0;background:%s'>"
            "<style>img,svg{display:block}</style>%s</body></html>" % (bg, svg_inner))


def png_exports(vbs):
    for kind, name, base_h in (("horizontal", "ennung-lockup-horizontal", 64),
                               ("stacked", "ennung-lockup-stacked", 160),
                               ("glyph", "ennung-glyph", 72)):
        for style in ("ember", "on-black", "on-yellow"):
            src = (B / f"logo/{name}-{style}.svg").read_text()
            # size from the viewBox
            import re
            vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', src).group(1).split()]
            h = base_h if style == "ember" else round(base_h * 1.5)
            w = round(h * vb[2] / vb[3])
            src_sized = src.replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)
            for sc in (1, 2, 3):
                suffix = "" if sc == 1 else f"@{sc}x"
                shot.shot(page(src_sized), B / f"png/{name}-{style}{suffix}.png", w, h, sc,
                          transparent=True)


# ------------------------------------------------------------------ app icon
def squircle(cx, cy, size, n=5.0, steps=160):
    a = size / 2
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s = math.cos(t), math.sin(t)
        x = cx + a * math.copysign(abs(c) ** (2 / n), c)
        y = cy + a * math.copysign(abs(s) ** (2 / n), s)
        pts.append(f"{x:.2f} {y:.2f}")
    return "M" + "L".join(pts) + "Z"


def app_icon_svg(small=False):
    body = squircle(512, 512, 824)
    s = 30 if not small else 38
    sw = (1.5 if not small else 2.1) * s
    gw, gh = 20 * s, 12 * s
    gx, gy = 512 - gw / 2, 512 - gh / 2
    g = glyph_segs(gx, gy, s)
    d = geom.to_d(g)
    defs = f'''<defs>
<linearGradient id="body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="rgb(30,29,33)"/><stop offset=".55" stop-color="rgb(10,10,12)"/><stop offset="1" stop-color="rgb(0,0,0)"/></linearGradient>
<radialGradient id="glow" cx="512" cy="560" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="rgb(255,170,60)" stop-opacity=".30"/><stop offset=".45" stop-color="rgb(120,50,20)" stop-opacity=".16"/><stop offset="1" stop-color="rgb(40,22,60)" stop-opacity="0"/></radialGradient>
<linearGradient id="ember" x1="0" y1="{gy}" x2="0" y2="{gy+gh}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{SOFT}"/><stop offset=".45" stop-color="{EMBER}"/><stop offset="1" stop-color="rgb(236,150,36)"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="rgb(255,255,255)" stop-opacity=".22"/><stop offset=".3" stop-color="rgb(255,255,255)" stop-opacity=".04"/><stop offset="1" stop-color="rgb(255,255,255)" stop-opacity=".06"/></linearGradient>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .05 0"/></filter>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{22 if not small else 10}"/></filter>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="rgb(0,0,0)" flood-opacity=".35"/></filter>
<clipPath id="clip"><path d="{body}"/></clipPath>
</defs>'''
    art = f'''<g filter="url(#shadow)"><path d="{body}" fill="url(#body)"/></g>
<g clip-path="url(#clip)"><rect width="1024" height="1024" fill="url(#glow)"/><rect width="1024" height="1024" filter="url(#grain)"/></g>
<path d="{body}" fill="none" stroke="url(#rim)" stroke-width="4"/>
<path d="{d}" fill="none" stroke="rgb(255,170,60)" stroke-opacity=".55" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" filter="url(#blur)"/>
<path d="{d}" fill="none" stroke="url(#ember)" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'''
    return f'<svg {NS} width="1024" height="1024" viewBox="0 0 1024 1024">{defs}{art}</svg>\n'


def build_app_icon():
    big, small = app_icon_svg(), app_icon_svg(small=True)
    write("app-icon/ennung-app-icon.svg", big)
    write("app-icon/ennung-app-icon-small.svg", small)
    iconset = B / "app-icon/EnNunG.iconset"
    if iconset.exists():
        shutil.rmtree(iconset)
    iconset.mkdir(parents=True)
    shot.shot(page(big.replace('width="1024" height="1024"', 'width="1024" height="1024"')),
              B / "app-icon/ennung-app-icon-1024.png", 1024, 1024, 1, transparent=True)
    sizes = [(16, 1), (16, 2), (32, 1), (32, 2), (128, 1), (128, 2), (256, 1), (256, 2), (512, 1), (512, 2)]
    for pt, sc in sizes:
        px = pt * sc
        src = small if px <= 32 else big
        src = src.replace('width="1024" height="1024"', f'width="{px}" height="{px}"', 1)
        name = f"icon_{pt}x{pt}{'@2x' if sc == 2 else ''}.png"
        shot.shot(page(src), iconset / name, px, px, 1, transparent=True)
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(B / "app-icon/EnNunG.icns")],
                   check=True)


# ------------------------------------------------------------------ menu bar templates
MB_SW = 1.7


def mb_state(state):
    r = MB_SW / 2
    cap = (f'<rect x="{r}" y="{r}" width="{20 - MB_SW}" height="{12 - MB_SW}" rx="{(12 - MB_SW) / 2}" '
           f'fill="none" stroke="#000" stroke-width="{MB_SW}"/>')
    st = f'fill="none" stroke="#000" stroke-width="{MB_SW}" stroke-linecap="round" stroke-linejoin="round"'
    N = "M7.4 8.4V3.6l5.2 4.8V3.6"
    if state == "idle":
        return cap + f'<path d="{N}" {st}/>'
    if state == "listening":
        return cap + f'<path d="M6.8 5.4v1.2M10 3.6v4.8M13.2 4.8v2.4" {st}/>'
    if state == "working":
        return cap + (f'<path d="M6.6 6h.01M10 6h.01M13.4 6h.01" fill="none" stroke="#000" '
                      'stroke-width="2.3" stroke-linecap="round"/>')
    if state == "waiting":
        return (f'<defs><mask id="m"><rect width="20" height="12" fill="#fff"/><path d="{N}" fill="none" '
                f'stroke="#000" stroke-width="{MB_SW}" stroke-linecap="round" stroke-linejoin="round"/></mask></defs>'
                f'<rect x="0.15" y="0.15" width="19.7" height="11.7" rx="5.85" fill="#000" mask="url(#m)"/>')
    if state == "blocked":
        return cap + f'<path d="M6.6 6h6.8" {st}/>'
    if state == "off":
        return cap + f'<path d="M7.2 8.6l5.6-5.2" {st}/>'
    raise ValueError(state)


STATES = ["idle", "listening", "working", "waiting", "blocked", "off"]


def build_menubar():
    for state in STATES:
        inner = mb_state(state)
        write(f"menubar/svg/ennung-{state}.svg",
              f'<svg {NS} viewBox="0 0 20 12" width="20" height="12">{inner}</svg>\n')
        for pt in (16, 18):
            # glyph spans the full width, centred vertically in a square canvas
            gw = pt
            gh = pt * 12 / 20
            sq = (f'<svg {NS} width="{pt}" height="{pt}" viewBox="0 0 {pt} {pt}">'
                  f'<g transform="translate(0 {(pt - gh) / 2:.3f}) scale({gw / 20:.4f})">{inner}</g></svg>')
            for sc in (1, 2):
                suf = "" if sc == 1 else "@2x"
                shot.shot(page(sq), B / f"menubar/ennung-{state}-{pt}Template{suf}.png", pt, pt, sc,
                          transparent=True)
        pdf_html = ("<!doctype html><html><head><style>@page{size:18pt 18pt;margin:0}html,body{margin:0}"
                    "svg{display:block;width:18pt;height:18pt}</style></head><body>"
                    f'<svg {NS} viewBox="0 0 20 20"><g transform="translate(0 4)">{inner}</g></svg>'
                    "</body></html>")
        shot.pdf(pdf_html, B / f"menubar/ennung-{state}Template.pdf")


# ------------------------------------------------------------------ favicon
def favicon_svg():
    # 32x32, black rounded square, glyph thickened for 16 px
    s = 1.35
    sw = 2.0
    r = sw / 2
    return (f'<svg {NS} viewBox="0 0 32 32"><rect width="32" height="32" rx="7.5" fill="#000"/>'
            f'<g transform="translate(2.5 7.9) scale({s})" fill="none" stroke="rgb(255,196,64)" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
            f'<rect x="{r}" y="{r}" width="{20 - sw}" height="{12 - sw}" rx="{(12 - sw) / 2}"/>'
            '<path d="M7.3 8.3V3.7l5.4 4.6V3.7"/></g></svg>\n')


def build_favicon():
    f = favicon_svg()
    write("favicon/favicon.svg", f)
    sized = lambda px: f.replace("<svg ", f'<svg width="{px}" height="{px}" ', 1)
    shot.shot(page(sized(32)), B / "favicon/favicon-32.png", 32, 32, 1, transparent=True)
    shot.shot(page(sized(16)), B / "favicon/favicon-16.png", 16, 16, 1, transparent=True)
    touch = (f'<svg {NS} width="180" height="180" viewBox="0 0 180 180"><rect width="180" height="180" fill="#000"/>'
             f'<g transform="translate(30 54) scale(6)" fill="none" stroke="rgb(255,196,64)" stroke-width="1.5" '
             'stroke-linecap="round" stroke-linejoin="round"><rect x=".75" y=".75" width="18.5" height="10.5" '
             'rx="5.25"/><path d="M7.4 8.4V3.6l5.2 4.8V3.6"/></g></svg>')
    write("favicon/apple-touch-icon.svg", touch + "\n")
    shot.shot(page(touch), B / "favicon/apple-touch-icon.png", 180, 180, 1)


# ------------------------------------------------------------------ icons
def build_icons():
    for name in icons_src.ICONS:
        write(f"icons/{name}.svg", icons_src.svg(name))
    ts = ("// EnNunG line icons: inner SVG markup for a 24x24 viewBox.\n"
          "// Wrap in <svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\"\n"
          "// stroke-linecap=\"round\" stroke-linejoin=\"round\">…</svg>.\n"
          "export const ICONS: Record<string, string> = {\n")
    for k, v in icons_src.ICONS.items():
        ts += f"  {json.dumps(k)}: {json.dumps(v)},\n"
    ts += "};\n\nexport type IconName = keyof typeof ICONS;\n"
    write("icons/icons.ts", ts)


if __name__ == "__main__":
    what = sys.argv[1:] or ["logo", "png", "app", "menubar", "favicon", "icons"]
    vbs = build_logo() if "logo" in what or "png" in what else None
    if "png" in what:
        png_exports(vbs)
    if "app" in what:
        build_app_icon()
    if "menubar" in what:
        build_menubar()
    if "favicon" in what:
        build_favicon()
    if "icons" in what:
        build_icons()
    print("built", what)
