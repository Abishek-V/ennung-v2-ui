"""`python -m ennung_ember demo [--seconds N]` or `python -m ennung_ember render OUTDIR`."""

from __future__ import annotations

import argparse


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="ennung_ember")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo", help="show the live capsule under the notch")
    d.add_argument("--seconds", type=float, default=None, help="quit after N seconds")
    d.add_argument("--once", action="store_true", help="play the states once, then quit")
    r = sub.add_parser("render", help="write every state as a PNG")
    r.add_argument("outdir")
    args = ap.parse_args(argv)
    if args.cmd == "demo":
        from .demo import run

        run(args.seconds, loop=not args.once)
    else:
        from .render import render_all

        for p in render_all(args.outdir):
            print(p)


if __name__ == "__main__":
    main()
