"""Make PNG copies of the hand-drawn SVG figures for the Word/PDF report.

  python tools/svg2png.py

Uses headless Chrome or Edge (already on most Windows machines), at 2x scale.
The matplotlib charts write their own PNGs and are skipped.
"""

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
DRAWN = ["fig-documented", "fig-improved", "fig-tree", "fig-flow", "fig-topologies"]
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "chrome", "msedge", "google-chrome", "chromium",
]


def browser():
    for b in BROWSERS:
        if Path(b).exists() or shutil.which(b):
            return b
    raise SystemExit("Chrome or Edge is needed to convert SVG to PNG")


def main():
    exe = browser()
    for name in DRAWN:
        src = FIG / f"{name}.svg"
        w, h = map(float, re.search(r'width="([\d.]+)" height="([\d.]+)"', src.read_text(encoding="utf-8")).groups())
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "p.html"
            page.write_text(f'<html><body style="margin:0"><img src="{src.as_uri()}" width="{w:g}" height="{h:g}"></body></html>')
            out = FIG / f"{name}.png"
            subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--user-data-dir={tmp}/ud", "--force-device-scale-factor=2",
                            f"--window-size={int(w)},{int(h)}", f"--screenshot={out}", page.as_uri()],
                           check=True, capture_output=True, timeout=120)
        print("png", out.name)


if __name__ == "__main__":
    main()
