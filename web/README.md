# EnNunG v2 "Ember" UI elements

`index.html` is the spec sheet (open it in a browser; `?only=glyph|capsule|panel|menu|tokens` shows one
group). Colours live only in `../tokens/tokens.css`; names below are its variables. Sizes are in points
(1 CSS px = 1 pt). Renders: `../samples/ui-01-glyph.png` … `ui-05-tokens.png`.

## Glyph
- viewBox 0 0 20 12; rect x .7 y .7 w 18.6 h 10.6 rx 5.3; path `M7.4 8.4V3.6l5.2 4.8V3.6`; stroke 1.4,
  round caps and joins, no fill. Scales with the viewBox (stroke 1.4 units).
- Ember (`--ember`) on the capsule and site; white template image in the menu bar at 20 × 12.
- Menu-bar states: idle (outline), listening (filled pill, N knocked out), working (+ 4 pt dot, gap 3),
  waiting (+ two 1.6 × 7 bars, gap 1.5), blocked (35% alpha), off (1.6 pt slash at −32°),
  menu open (22 pt high highlight, r 5, white 18%).

## Notch and capsule
- Notch 185 × 32, r 10. Capsule is `--ink`, flat top, top edge on the screen edge.
- Rest: 313 × 32, bottom r 14 (`--cap-r-rest`); glyph 20 × 12 at 14 pt in; "Hold ⌥" SF Pro 12 medium, `--text-2`.
- Open: bottom r 34 (`--cap-r`); wings row 32 high, 18 pt side padding; left glyph, right state word
  (SF Pro Text 12 medium, `--text-2`): Listening, Heard, Understanding, Acting, Done, Cancelled, Blocked.
- Body padding: top 32 + 14, sides 32, bottom 26. Shadow 0 18 50 black 55%.
- Words UI (600 wide): SF Mono 22, line-height 1.45, centred. Heard `--text`; current word on
  `--ember-soft`, text `--ember-ink`, r 6, padding 0 6, glow 0 0 22 ember 35%; upcoming white 28%.
- Waveform: 25 bars, 3 wide, gap 3, r 2, max 26 high, `--ember`, 16 pt under the words; at rest 4 high, 50%.
- Correction: misheard words `--text-3` struck with a 1.5 pt `--l4` 80% line, "→" `--text-3`, fix in `--ember`.
- Understanding (560): words SF Mono 18 `--text-2`; dot 9 `--ember`, rings 5 pt (16%) and 11 pt (6%).
- Acting (460): "Step 2 of 3 · Move 14 files" SF Pro 15 medium (step count `--text-2`); step bars 44 × 3, gap 4.
- Done: checkmark `--l1` 16 + result. Cancelled: xmark `--text-2`. Blocked (540): nosign `--text-2`,
  glyph at 45%, "Present mode. I'll only look while you present."

## Approval panel (560 wide, bottom r 34)
- Padding: top 32 + 18, sides 28, bottom 24; gap 14.
- Question SF Pro Display 20 semibold, −1.2%. Mode chip: SF Pro 11 medium, 1 pt `--line-2`, pill, 6 pt ember dot.
- Step rows: number SF Mono 11 `--text-3` | level symbol 16 in level colour | SF Pro 14 | level "2 Edit" SF Mono 11
  in level colour; rows 30 high with 1 pt `--line` between.
- Preview card: `--ink-2`, 1 pt `--line`, r 10, padding 12 × 14, SF Mono 12 `--text-2` (key part `--text`).
- Why line SF Pro 12 `--text-3`. Buttons 32 high, r 9, SF Pro 13 medium: Cancel `--ink-3` + "esc";
  Approve `--approve` + "⏎". Timer hairline 2 pt at the bottom edge, inset 34, ember 70% on `--line`.
- Level 4: "Critical" row (triangle.fill 18 + SF Pro 13 semibold, `--l4`), "This can't be undone by EnNunG."
  `--text-2`, button "Approve · hold ⏎" with a 16 pt ring (2 pt, white 30% track, white fill clockwise over 1 s),
  left note "Voice can't approve this one." `--text-3`.
- Which one?: options 40 high, r 10, `--ink-2`, SF Mono 13; number key 22, r 6; focused option ember border 60%
  + 3 pt ember 15% ring, key filled `--ember` with `--ember-ink`. Hint "Press or say a number, or click one".

## Symbols
eye `--l0`, plus.circle `--l1`, pencil `--l2`, paperplane `--l3`, exclamationmark.triangle.fill `--l4`;
checkmark `--l1`, xmark and nosign `--text-2`, wifi.slash `--ember`. Use SF Symbols in the app.

## Menu and controls
- Menu: 250 wide, `--ink-3` at 92% + blur 30, 1 pt `--line-2`, r 10, padding 5; rows 24, SF Pro 13,
  text inset 24 (checkmarks at 8, `--ember`); highlight white 12%, r 5; separators 1 pt `--line-2`, inset 10.
  Items: EnNunG · Ready / Mode ▸ (Easy, Balanced ✓, Deep work, Present) / Listen for the wake phrase (switch
  26 × 15, `--ember` when on) / Talk back / On screen… / Recent ▸ / Undo last move / Open logs / Quit EnNunG ⌘Q.
- Mode control: track `--ink-2`, 1 pt `--line`, r 9, padding 2; segments 26 high, r 7, SF Pro 12 medium;
  chosen `--ink-3` + 1 pt `--line-2` + 5 pt ember dot.
- Key hint: 28 high, r 8, `--ink-2`, 1 pt `--line-2` (2 pt bottom); key 18, r 5, SF Mono 12.
  Held: ember 60% border, key filled `--ember`, label "Listening".

## Type
SF Pro Display 20 semibold; SF Mono 22 (words); SF Pro Text 15 medium, 14, 13, 12 medium; SF Mono 12, 11.
