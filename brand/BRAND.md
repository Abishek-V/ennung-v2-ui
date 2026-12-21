# EnNunG brand

## The mark

The glyph is the capsule that grows out of the MacBook notch when you hold Right Option, with
the N of EnNunG drawn inside it. The wordmark is drawn with the same single rounded stroke: one
corner radius, round ends, and an N with the glyph's straight diagonal. In the middle, the u and
the n share a stem and make one wave, the shape of a voice, and the E's foot runs into the first n.

Primary: **A1 "linked"** (`logo/ennung-wordmark.svg`). A2 "spaced" is the fallback where the
wave would be too small to read (below about 96 px wide). A3 "speed line" was rejected: the line
fights the E's bar and the counters. All three are in `logo/variants/`.

## Construction

- Units: cap height 40, x-height 28, stroke 6, one corner radius 10, round caps and joins.
- Glyph: viewBox 20×12, capsule `rx 5.3`, N `M7.4 8.4V3.6l5.2 4.8V3.6`, stroke 1.4
  (`logo/ennung-glyph-20x12.svg`, the exact app glyph). In lockups the glyph is scaled so its
  stroke equals the wordmark's.
- Source of every file: `src/build.py` (geometry in `src/geom.py`, icons in `src/icons_src.py`).
  Rebuild: `uv run --with skia-pathops --with fonttools python src/build.py`, then
  `python src/samples.py` the same way for the sample sheets.

## Clear space and minimum size

- Clear space on every side: the wordmark's x-height (28 units; about 0.6 of the glyph's height).
- Wordmark at least 72 px wide (A2 spaced below 96 px). Glyph at least 14 px wide.
- Below 32 px use the favicon drawing (thicker stroke), not the scaled logo.

## Colour

| Name | Value | Use |
| --- | --- | --- |
| Ember | rgb(255 196 64) | the mark on black |
| Ember soft | rgb(255 222 150) | highlight, top of the app icon's gradient |
| Ember ink | rgb(26 18 0) | the mark on ember |
| Ink | rgb(0 0 0) | background |

One colour at a time. On light backgrounds use black. Never ember on white (too little contrast).

## Do and don't

- Do: ember on black, ember ink on ember, black on light paper, white at 92% when ember is taken.
- Do: use `*-outlined.svg` where strokes may not render (email, some PDF tools, Figma imports).
- Don't: stretch, outline, add shadows or gradients (the app icon is the one exception), set the
  name in a font next to the mark, rotate, change the casing, or recolour parts of the word.
- Don't: put the glyph in a circle or square other than the app icon and favicon shapes.

## Files

```
logo/  ennung-wordmark.svg            stroke, currentColor
       ennung-wordmark-outlined.svg   filled outlines, currentColor
       ennung-glyph.svg, ennung-lockup-horizontal.svg, ennung-lockup-stacked.svg (+ -outlined)
       *-ember.svg (transparent), *-on-black.svg, *-on-yellow.svg
       ennung-glyph-20x12.svg         the exact in-app glyph
       variants/ennung-wordmark-{linked,spaced,speed}.svg
png/   ennung-{lockup-horizontal,lockup-stacked,glyph}-{ember,on-black,on-yellow}[@2x|@3x].png
app-icon/  ennung-app-icon.svg (1024 master), ennung-app-icon-small.svg (16–32 px drawing),
           ennung-app-icon-1024.png, EnNunG.iconset/, EnNunG.icns
menubar/   ennung-<state>-{16,18}Template[@2x].png, ennung-<state>Template.pdf, svg/
favicon/   favicon.svg, favicon-16.png, favicon-32.png, apple-touch-icon.png (+ .svg)
icons/     16 line icons (24×24, stroke 1.6, currentColor) and icons.ts (ICONS map)
samples/   brand-01 … brand-05 sheets
```

Icons: mic-wave, notch, shield-levels, floppy-disk, terminal, wifi-off, option-key, eye,
hold-ring, menu-bar, lock, trash, undo, code (in place of a GitHub mark), play, check-capsule.

## Menu bar (desktop app)

States: idle (capsule + N), listening (three wave bars), working (three dots), waiting (filled
capsule, N cut out: needs you), blocked (a bar: Present mode blocked the action), off (a slash).

- Load the PDF (`ennung-<state>Template.pdf`, vector, 18 pt) or the PNG pair; the `Template`
  suffix lets AppKit treat it as a template.
- In PyObjC: `img = NSImage.alloc().initWithContentsOfFile_(path)`, `img.setTemplate_(True)`,
  `img.setSize_((18, 18))`, then `status_item.button().setImage_(img)`. macOS tints it for light,
  dark and highlighted menu bars; never colour it ember in the menu bar.
- Swap images on state change; don't animate the menu bar icon. Ember belongs in the capsule.
