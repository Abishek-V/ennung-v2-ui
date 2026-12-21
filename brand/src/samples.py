"""Render the brand sample sheets into brand/samples/. Run after build.py."""
from __future__ import annotations
import pathlib, sys, base64
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import geom, icons_src, shot, build  # noqa: E402

B = build.B
S = B / "samples"
CSS = ("<style>body{margin:0;background:#000;color:rgb(235 235 245/.6);font:13px ui-monospace,'SF Mono',Menlo,monospace}"
       ".wrap{padding:48px}.lab{margin:10px 0 0}.row{display:flex;gap:40px;align-items:center}"
       "svg,img{display:block}</style>")


def inline(rel, w=None, h=None, color=None):
    s = (B / rel).read_text()
    attrs = ""
    if w: attrs += f' width="{w}"'
    if h: attrs += f' height="{h}"'
    style = f' style="color:{color}"' if color else ""
    return s.replace("<svg ", f"<svg{attrs}{style} ", 1)


def img(rel, w, h=None, extra=""):
    data = base64.b64encode((B / rel).read_bytes()).decode()
    hh = f' height="{h}"' if h else ""
    return f'<img src="data:image/png;base64,{data}" width="{w}"{hh} {extra}>'


def html(body):
    return f"<!doctype html><html><head>{CSS}</head><body>{body}</body></html>"


def s1():
    cells = ""
    for v, label in (("linked", "A1 linked (primary)"), ("spaced", "A2 spaced"), ("speed", "A3 speed line")):
        cells += (f'<div style="padding:28px 0;border-bottom:1px solid rgb(255 255 255/.08)">'
                  f'{inline(f"logo/variants/ennung-wordmark-{v}.svg", h=92, color="rgb(255 196 64)")}'
                  f'<div class=lab>{label}</div></div>')
    yellow = (f'<div style="background:rgb(255 196 64);padding:40px 48px;display:flex;gap:56px;align-items:center">'
              f'{inline("logo/variants/ennung-wordmark-linked.svg", h=72, color="rgb(26 18 0)")}'
              f'{inline("logo/variants/ennung-wordmark-spaced.svg", h=72, color="rgb(26 18 0)")}</div>')
    shot.shot(html(f'<div class=wrap>{cells}</div>{yellow}'), S / "brand-01-logo-variants.png", 1000, 760, 1)


def s2():
    body = (f'<div class=wrap><div class=row style="gap:64px">'
            f'{inline("logo/ennung-lockup-horizontal.svg", h=72, color="rgb(255 196 64)")}'
            f'{inline("logo/ennung-lockup-stacked.svg", h=150, color="rgb(255 196 64)")}</div>'
            f'<div class=row style="margin-top:36px;gap:28px">'
            f'{inline("logo/ennung-glyph.svg", h=48, color="rgb(255 196 64)")}'
            f'{inline("logo/ennung-glyph.svg", h=24, color="rgb(255 196 64)")}'
            f'{inline("logo/ennung-glyph.svg", h=14, color="rgb(255 196 64)")}'
            f'{inline("logo/ennung-wordmark.svg", h=24, color="rgb(255 255 255/.92)")}'
            f'{inline("logo/ennung-wordmark.svg", h=14, color="rgb(255 196 64)")}</div></div>'
            f'<div style="background:rgb(255 196 64);padding:40px 48px" class=row>'
            f'{inline("logo/ennung-lockup-horizontal.svg", h=72, color="rgb(26 18 0)")}'
            f'{inline("logo/ennung-lockup-stacked.svg", h=120, color="rgb(26 18 0)")}</div>'
            f'<div style="background:rgb(245 243 238);padding:32px 48px" class=row>'
            f'{inline("logo/ennung-lockup-horizontal.svg", h=48, color="rgb(0 0 0)")}'
            f'<span style="color:rgb(0 0 0/.5)">single colour on light paper</span></div>')
    shot.shot(html(body), S / "brand-02-lockups.png", 1000, 720, 1)


def dock_icon(color):
    return (f'<svg width="72" height="72" viewBox="0 0 1024 1024"><path d="{build.squircle(512,512,824)}" '
            f'fill="{color}"/></svg>')


def s3():
    dock = "".join(dock_icon(c) for c in ("rgb(70 130 230)", "rgb(240 240 240)", "rgb(60 60 66)"))
    dock += img("app-icon/EnNunG.iconset/icon_128x128@2x.png", 72, 72)
    dock += "".join(dock_icon(c) for c in ("rgb(250 90 70)", "rgb(90 200 120)"))
    body = (f'<div class=wrap><div class=row style="align-items:flex-end">'
            f'{img("app-icon/ennung-app-icon-1024.png", 420)}'
            f'<div>{img("app-icon/EnNunG.iconset/icon_256x256.png", 256)}<div class=lab>256</div></div>'
            f'<div>{img("app-icon/EnNunG.iconset/icon_32x32.png", 32)}<div class=lab>32</div></div>'
            f'<div>{img("app-icon/EnNunG.iconset/icon_16x16.png", 16)}<div class=lab>16</div></div></div>'
            f'<div style="margin:40px auto 0;width:max-content;padding:10px 14px;border-radius:24px;'
            f'background:rgb(60 50 70/.55);border:1px solid rgb(255 255 255/.18);display:flex;gap:10px;'
            f'backdrop-filter:blur(20px)">{dock}</div><div class=lab style="text-align:center">in a Dock row</div></div>')
    page = body.replace("<div class=wrap>", "<div class=wrap style=\"background:radial-gradient(ellipse at 50% 120%,rgb(120 50 20/.6),rgb(40 22 60/.4) 40%,#000 75%)\">")
    shot.shot(html(page), S / "brand-03-app-icon.png", 1000, 720, 1)


def s4():
    tab = lambda px, dark: (
        f'<div style="display:flex;align-items:center;gap:8px;padding:8px 14px;border-radius:10px 10px 0 0;'
        f'background:{"rgb(53 53 58)" if dark else "rgb(255 255 255)"};color:{"#eee" if dark else "#222"};'
        f'font:13px -apple-system,system-ui;width:220px">'
        f'{img(f"favicon/favicon-{px}.png", 16, 16)}<span>EnNunG, a voice for your Mac</span></div>')
    bar = lambda dark: (
        f'<div style="display:flex;gap:4px;padding:2px 10px;background:{"rgb(30 30 34)" if dark else "rgb(236 236 236)"};'
        f'border-radius:8px;align-items:center;width:max-content">'
        + "".join(
            f'<div style="text-align:center;padding:4px 10px">{img(f"menubar/ennung-{st}-18Template@2x.png", 18, 18, extra=("style=filter:invert(1)" if dark else ""))}'
            f'<div style="font:10px Menlo,monospace;color:{"rgb(235 235 245/.6)" if dark else "rgb(0 0 0/.55)"};margin-top:3px">{st}</div></div>'
            for st in build.STATES) + "</div>")
    big = "".join(f'<div style="text-align:center">{img(f"menubar/ennung-{st}-18Template@2x.png", 72, 72, extra="style=filter:invert(1)")}'
                  f'<div class=lab>{st}</div></div>' for st in build.STATES)
    body = (f'<div class=wrap><div class=row>{tab(16, True)}{tab(16, False)}'
            f'<div>{img("favicon/favicon-32.png", 32)}<div class=lab>32</div></div>'
            f'<div>{img("favicon/favicon-16.png", 16)}<div class=lab>16</div></div>'
            f'<div>{img("favicon/apple-touch-icon.png", 60)}<div class=lab>180</div></div></div>'
            f'<div style="margin-top:36px">{bar(True)}</div><div style="margin-top:14px">{bar(False)}</div>'
            f'<div class=row style="margin-top:30px;gap:36px">{big}</div></div>')
    shot.shot(html(body), S / "brand-04-favicon-menubar.png", 1000, 560, 1)


def s5():
    cells = "".join(
        f'<div style="display:flex;flex-direction:column;align-items:center;gap:12px;padding:22px 0;'
        f'border:1px solid rgb(255 255 255/.08);border-radius:16px">'
        f'<span style="color:rgb(255 196 64)">{icons_src.svg(n, 40)}</span>'
        f'<span style="color:rgb(255 255 255/.92)">{icons_src.svg(n, 24)}</span>'
        f'<span>{n}</span></div>' for n in icons_src.ICONS)
    body = f'<div class=wrap><div style="display:grid;grid-template-columns:repeat(8,1fr);gap:14px">{cells}</div></div>'
    shot.shot(html(body), S / "brand-05-icons.png", 1100, 460, 1)


if __name__ == "__main__":
    for f in (sys.argv[1:] or ["s1", "s2", "s3", "s4", "s5"]):
        globals()[f]()
    print("samples ok")
