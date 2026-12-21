"""Live demo: the capsule under the notch cycles every state; the menu-bar glyph follows."""

from __future__ import annotations

import AppKit

from . import glyph
from .capsule import CapsuleState, EmberCapsulePanel
from .samples import SAID, states

GLYPH_FOR = {
    "listening": "listening",
    "heard": "listening",
    "understanding": "working",
    "acting": "working",
    "panel": "waiting",
    "panel-critical": "waiting",
    "blocked": "blocked",
}


def script() -> list[tuple[str, CapsuleState, float]]:
    """(name, state, seconds): words arrive one by one, then the rest of the story."""
    s = states()
    steps: list[tuple[str, CapsuleState, float]] = [("rest", s["rest"], 1.2)]
    for i in range(len(SAID)):
        steps.append(
            ("listening", CapsuleState("listening", SAID, current=i, wave_seed=i * 0.37), 0.32)
        )
    for name in (
        "understanding",
        "acting",
        "done",
        "rest",
        "heard",
        "panel",
        "panel-critical",
        "blocked",
        "rest",
    ):
        steps.append((name, s[name], 2.4 if name.startswith("panel") else 1.6))
    return steps


def run(seconds: float | None = None, loop: bool = True) -> None:
    app = AppKit.NSApplication.sharedApplication()
    app.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)
    panel = EmberCapsulePanel()
    item = AppKit.NSStatusBar.systemStatusBar().statusItemWithLength_(
        AppKit.NSVariableStatusItemLength
    )
    item.button().setImage_(glyph.template_image("idle"))
    seq = script()
    pos = {"i": 0, "left": seq[0][2], "elapsed": 0.0}
    panel.show(seq[0][1], animate=False)
    tick = 0.05

    def step(_timer: object) -> None:
        pos["elapsed"] += tick
        if seconds is not None and pos["elapsed"] >= seconds:
            app.terminate_(None)
            return
        pos["left"] -= tick
        if pos["left"] > 0:
            return
        pos["i"] += 1
        if pos["i"] >= len(seq):
            if not loop:
                app.terminate_(None)
                return
            pos["i"] = 0
        name, model, secs = seq[pos["i"]]
        pos["left"] = secs
        panel.show(model)
        item.button().setImage_(glyph.template_image(GLYPH_FOR.get(name, "idle")))

    AppKit.NSTimer.scheduledTimerWithTimeInterval_repeats_block_(tick, True, step)
    print("EnNunG Ember demo: the capsule is under your notch. Ctrl-C to stop.", flush=True)
    try:
        app.run()
    except KeyboardInterrupt:
        pass
