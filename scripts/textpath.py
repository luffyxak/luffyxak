"""Turn text into SVG path data so every viewer sees the same type, no web fonts needed."""
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).parent / "fonts"


@lru_cache(maxsize=None)
def _font(path: str):
    f = TTFont(path)
    return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm, f["hmtx"]


def font_path(name: str) -> str:
    p = Path(name)
    return str(p if p.is_absolute() else FONT_DIR / name)


def glyphs(text, font, size, x=0.0, y=0.0, spacing=0.0):
    """Return [(char, d, x_offset, advance)] for each character, baseline at y."""
    f, gs, cmap, upem, hmtx = _font(font_path(font))
    s = size / upem
    out, cx = [], x
    for ch in text:
        gname = cmap.get(ord(ch))
        if gname is None:
            raise ValueError(f"{font} has no glyph for {ch!r}")
        adv = hmtx[gname][0] * s
        if ch != " ":
            pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            gs[gname].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
            out.append((ch, pen.getCommands(), cx, adv))
        cx += adv + spacing
    return out


def width(text, font, size, spacing=0.0):
    f, gs, cmap, upem, hmtx = _font(font_path(font))
    s = size / upem
    w = sum(hmtx[cmap.get(ord(c)) or ".notdef"][0] * s for c in text)
    return w + spacing * max(len(text) - 1, 0)


def cap_height(font, size):
    f, gs, cmap, upem, hmtx = _font(font_path(font))
    return f["OS/2"].sCapHeight * size / upem


def text(t, font, size, x=0.0, y=0.0, spacing=0.0, anchor="start"):
    """One path d string for the whole run. anchor: start | middle | end."""
    w = width(t, font, size, spacing)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    return "".join(g[1] for g in glyphs(t, font, size, x, y, spacing))


ANTON = "Anton-Regular.ttf"
MONO = "SpaceMono-Regular.ttf"
MONO_B = "SpaceMono-Bold.ttf"
