from __future__ import annotations
import subprocess, pathlib, tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def shot(html: str, out: pathlib.Path, w: int, h: int, scale: float = 1, transparent=False):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp()) / "page.html"
    tmp.write_text(html)
    args = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
            f"--screenshot={out}"]
    if transparent:
        args.append("--default-background-color=00000000")
    args.append(tmp.as_uri())
    subprocess.run(args, check=True, capture_output=True)


def pdf(html: str, out: pathlib.Path):
    tmp = pathlib.Path(tempfile.mkdtemp()) / "page.html"
    tmp.write_text(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", tmp.as_uri()], check=True, capture_output=True)
