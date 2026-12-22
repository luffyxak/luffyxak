# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy==2.2.6"]
# ///
"""Paint the profile and cut it into the tiles the README uses.

    uv run pixel/build.py all     every tile (after changing the art or data/profile.json)
    uv run pixel/build.py live    only what changes by itself: the lamp wall and the water

Each tile is written twice, -day.svg and -night.svg, for GitHub's light and dark themes.
If the contribution calendar can't be read, nothing is written and the last good tiles stay.
"""
import datetime as dt
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

import world  # noqa: E402
from engine import svg  # noqa: E402
from well import Y  # noqa: E402

FRAMES, FPS = 8, 4
OUT = ROOT / "assets"

# name: (x, y, width, height)
TILES = {
    "sky": (0, 0, 320, 172),
    **{f"street-{n}": (i * 80, 172, 80, 44) for i, n in enumerate(("website", "linkedin", "call", "resume"))},
    "auteur": (0, Y["head"], 320, Y["merged"] - Y["head"]),
    "merged-tox": (0, Y["merged"], 160, 94), "merged-black": (160, Y["merged"], 160, 94),
    "daddy-claude": (0, Y["daddy"], 320, 116),
    "edit-genius": (0, Y["genius"], 320, 122),
    "freefall-rs": (0, Y["tools1"], 160, 96), "desklink": (160, Y["tools1"], 160, 96),
    "zix": (0, Y["tools2"], 160, 96), "anixation": (160, Y["tools2"], 160, 96),
    "dokidoki": (0, Y["doki"], 320, 76),
    "lamps": (0, Y["lamps"], 320, 86),
    "shelf": (0, Y["shelf"], 320, 82),
    **{f"kite-{n}": (i * 80, Y["kites"], 80, 58) for i, n in enumerate(("red", "blue", "gold", "green"))},
    "water": (0, Y["pool"], 320, Y["end"] - Y["pool"]),
}
LIVE = ("lamps", "water")
TITLES = {
    "sky": "Akshay Menpara flies a kite from a rooftop in Ahmedabad", "auteur": "Floor 1: Auteur",
    "daddy-claude": "Floor 3: Daddy Claude", "edit-genius": "Floor 4: Edit Genius", "lamps": "Floor 8: a lamp for each day of the last 12 weeks",
    "shelf": "Floor 9: what I work with", "water": "The water at the bottom of the stepwell",
}


def calendar(user, html=None):
    """The public contribution calendar: a level from 0 to 4 for each of the last 84 days, and their total."""
    if html is None:
        req = urllib.request.Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": "profile-art"})
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode()
    cells, ids = {}, {}
    for tag in re.findall(r"<td\b[^>]*data-date=[^>]*>", html):
        date = re.search(r'data-date="(\d{4}-\d\d-\d\d)"', tag).group(1)
        cells[date] = [int(re.search(r'data-level="(\d)"', tag).group(1)), 0]
        ids[re.search(r'\bid="([^"]+)"', tag).group(1)] = date
    for i, s in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        n = re.match(r"\s*([\d,]+) contribution", s)
        if i in ids and n:
            cells[ids[i]][1] = int(n.group(1).replace(",", ""))
    if len(cells) < 300:
        raise RuntimeError(f"could not read the calendar ({len(cells)} days)")
    days = sorted(cells)[-84:]
    last = dt.date.fromisoformat(days[-1])
    return {"levels": [cells[d][0] for d in days], "total": sum(cells[d][1] for d in days), "date": f"{last.day} {last:%b %Y}"}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    cfg = json.loads((ROOT / "data/profile.json").read_text())
    flown = json.loads((ROOT / "data/kites.json").read_text())
    data = calendar(cfg["user"], Path(sys.argv[2]).read_text() if len(sys.argv) > 2 else None)
    names = LIVE if mode == "live" else TILES
    OUT.mkdir(exist_ok=True)
    for theme in ("day", "night"):
        frames = [world.paint(f, theme, cfg, data, flown) for f in range(FRAMES)]
        for name in names:
            x, y, w, h = TILES[name]
            cut = [f[y: y + h, x: x + w].copy() for f in frames]
            if name == "sky":
                round_corners(cut, top=True)
            if name == "water":
                round_corners(cut, top=False)
            (OUT / f"{name}-{theme}.svg").write_text(svg(cut, TITLES.get(name, name.replace("-", " ")), FPS))
    print(f"{len(names) * 2} tiles, {data['total']} contributions in 12 weeks, {len(flown)} kites")


def round_corners(frames, top):
    for a in frames:
        h, w = a.shape
        for j, k in enumerate((4, 2, 1, 1)):
            r = j if top else h - 1 - j
            a[r, :k] = a[r, w - k:] = -1


if __name__ == "__main__":
    main()
