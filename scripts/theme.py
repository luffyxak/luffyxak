"""Shared palette and SVG building blocks for every asset on the profile."""
from html import escape

BG = "#0A0A0B"
PANEL = "#111113"
INK = "#F4F1EA"
SOFT = "#B9B5AD"
DIM = "#6E6C68"
LINE = "#26262A"
RED = "#FF2A2A"
RED_D = "#8E1216"

# Shared CSS: every animated element's base style is its final state, so a
# renderer without CSS animation still shows the finished frame.
BASE_CSS = """
.tb{transform-box:fill-box}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
.blink{animation:blink 1.1s steps(1) infinite}
@keyframes sweep{0%{transform:translateX(-400px)}60%,100%{transform:translateX(1700px)}}
@keyframes scan{from{transform:translateY(-120px)}to{transform:translateY(560px)}}
"""


def svg(w, h, body, title, css="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" fill="none" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>"
        f"<defs>{defs}<style>{BASE_CSS}{css}</style></defs>{body}</svg>\n"
    )


def grain_defs(fid="gr"):
    return (
        f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
        '<feColorMatrix type="saturate" values="0"/></filter>'
        '<pattern id="sc" width="4" height="4" patternUnits="userSpaceOnUse">'
        '<rect width="4" height="1" fill="#fff" opacity=".035"/></pattern>'
    )


def grain(w, h, fid="gr", op=0.07):
    return (
        f'<rect width="{w}" height="{h}" filter="url(#{fid})" opacity="{op}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#sc)"/>'
    )


def corners(x0, y0, x1, y1, n=22, color=INK, op=0.45, sw=2):
    d = (
        f"M{x0} {y0+n}V{y0}H{x0+n}M{x1-n} {y0}H{x1}V{y0+n}"
        f"M{x1} {y1-n}V{y1}H{x1-n}M{x0+n} {y1}H{x0}V{y1-n}"
    )
    return f'<path d="{d}" stroke="{color}" stroke-width="{sw}" opacity="{op}"/>'


def p(d, fill=INK, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'
