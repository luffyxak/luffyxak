"""Puts the whole painting together: 320 px wide, one continuous picture."""
from engine import Canvas
from top import draw_street, draw_top
from well import Y, draw_well

W, H = 320, Y["end"]


def paint(f, theme, cfg, data, flown):
    day = theme == "day"
    c = Canvas(W, H)
    draw_top(c, f, day)
    draw_street(c, f, day)
    draw_well(c, f, day, cfg, data, flown)
    return c.render(theme)
