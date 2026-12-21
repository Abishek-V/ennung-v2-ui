"""The sample states the renderer and the live demo show."""

from __future__ import annotations

from .capsule import CapsuleState, Step

SAID = "open the pdf Adnan sent yesterday and put it on the left half".split()
SEND = "send the notes to Anand about the launch".split()


def states() -> dict[str, CapsuleState]:
    return {
        "rest": CapsuleState("rest"),
        "listening": CapsuleState("listening", SAID, current=5, wave_seed=0.3),
        "heard": CapsuleState("heard", SEND, corrections={4: "Adnan"}, wave_seed=0.7),
        "understanding": CapsuleState(
            "understanding", SAID, note="finder.open  ·  window.tile left  ·  412 ms"
        ),
        "acting": CapsuleState(
            "acting",
            SAID,
            steps=[
                Step(0, "Find “Launch notes.pdf” from Adnan", done=True),
                Step(1, "Open it in Preview", done=True),
                Step(1, "Tile Preview on the left half"),
            ],
        ),
        "done": CapsuleState("done", SAID, note="Opened Launch notes.pdf on the left half."),
        "blocked": CapsuleState(
            "blocked",
            SEND,
            corrections={4: "Adnan"},
            note="Present mode is on, so I won't send anything.",
        ),
        "panel": CapsuleState(
            "panel",
            "send the notes to Adnan about the launch".split(),
            question="Send this email to Adnan?",
            steps=[Step(1, "Draft an email in Mail"), Step(3, "Send it to adnan@example.com")],
            preview=[
                "To       Adnan Rahman <adnan@example.com>",
                "Subject  Launch notes",
                "",
                "Hi Adnan, here are the notes from today's launch review.",
            ],
        ),
        "panel-critical": CapsuleState(
            "panel",
            "empty the trash".split(),
            question="Empty the Trash?",
            steps=[
                Step(0, "Look in the Trash: 214 items, 3.1 GB"),
                Step(4, "Empty the Trash. This can't be undone."),
            ],
            preview=["# finder.empty_trash", "214 items  ·  3.1 GB  ·  oldest 12 Oct"],
            hold=0.62,
        ),
    }
