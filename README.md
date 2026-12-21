# EnNunG v2 UI: "Ember"

The next look for EnNunG's macOS UI: black glass, one warm yellow, and the words you say as the interface. Reverse-engineered from `ennung-site/docs/v3-samples/a-hero.png`.

- `BRIEF.md`: the design rules every part follows.
- `tokens/tokens.css`: the only colour, type, spacing and motion values. `macos/ennung_ember/tokens.py` mirrors them.
- `web/`: the element library as an HTML spec sheet. Open `web/index.html` in a browser.
- `macos/`: the same elements in PyObjC (capsule, words UI, approval panel, glyph, menu-bar images).
  - `cd macos && uv sync && uv run python -m ennung_ember demo` shows the live capsule under the notch.
  - `uv run python -m ennung_ember render ../samples` writes every state as a PNG.
- `samples/`: rendered PNGs of every element and of the landing page (`ennung-v2-site`).
- `.claude/skills/frontend-design/`: Anthropic's official frontend-design skill, used for this work.

This repo does not change `ennung-dev`. When the look is approved, port `macos/ennung_ember` into `ennung-dev/src/ennung/ui/`.
