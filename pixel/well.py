"""The stepwell: one floor per project, going down."""
import math

import numpy as np

import font
from engine import BAYER, rgb
from top import AK, AK_KEY, DAY_SKY, NIGHT_SKY, gradient, kite, lantern

# top edge of every band, in world pixels
Y = dict(head=216, auteur=250, merged=402, daddy=496, genius=612, tools1=734, tools2=830, doki=926, lamps=1002,
         shelf=1088, kites=1170, pool=1228, end=1356)


def depth(y):
    """Daylight fades on the way down."""
    return max(0.0, min((y - 216) / 1000, 1.0))


def wall(c, x, y, w, h, seed=0):
    """The recessed back wall, laid in courses of stone."""
    d = depth(y)
    base = .27 - .07 * d
    c.rect(x, y, w, h, "deep", base)
    rng = np.random.default_rng(seed + y)
    for j in range(y, y + h, 8):
        c.rect(x, j, w, 1, "deep", base - .09)
        off = 0 if (j // 8) % 2 else 9
        for i in range(x + off, x + w, 18):
            c.rect(i, j, 1, min(8, y + h - j), "deep", base - .09)
            if rng.random() < .3:
                c.rect(i + 2, j + 2, int(rng.integers(3, 9)), 1, "deep", base + .08)


def lintel(c, x, y, w, tag=None, note=None):
    """A carved beam between floors, 14 px high, with the floor's name set into it."""
    d = depth(y)
    s = .66 - .16 * d
    c.rect(x, y, w, 14, "stone", s)
    c.rect(x, y, w, 1, "stone", s + .2)
    c.rect(x, y + 1, w, 1, "stone", s + .1)
    c.rect(x, y + 3, w, 1, "stone", s - .2)
    c.rect(x, y + 10, w, 1, "stone", s - .2)
    for i in range(x - x % 10, x + w, 10):                       # lotus frieze
        for dx, dy in ((4, 5), (3, 6), (5, 6), (2, 7), (4, 7), (6, 7), (3, 8), (5, 8)):
            if x <= i + dx < x + w:
                c.px(i + dx, y + dy, "stone", s - .26 if dy != 7 or dx != 4 else s + .2)
        if x <= i + 9 < x + w:
            c.rect(i + 9, y + 4, 1, 6, "stone", s - .12)
    c.rect(x, y + 11, w, 1, "stone", s + .06)
    c.rect(x, y + 12, w, 2, "stone", s - .32)
    c.shade(x, y + 14, w, 3, -.12)
    if tag:
        tw = font.text_width(tag)
        px = x + 16
        c.rect(px - 5, y + 1, tw + 10, 12, "ink!")
        c.rect(px - 4, y + 1, tw + 8, 1, "gold", .7)
        c.rect(px - 4, y + 12, tw + 8, 1, "gold", .45)
        c.text(px, y + 3, tag, "gold!")
    if note:
        tw = font.text_width(note)
        px = x + w - 16 - tw
        c.rect(px - 5, y + 1, tw + 10, 12, "ink!")
        c.text(px, y + 3, note, "cream")


def pillar(c, x, y, h, w=12, face=1):
    """Carved column: bracket, rings, shaft, base."""
    d = depth(y)
    s = .6 - .16 * d
    for i in range(w):
        u = i / (w - 1)
        t = s + .16 * (1 - abs(u - .35) * 2.2)
        c.rect(x + i, y, 1, h, "stone", t)
    for j, e, t in ((0, 3, .2), (3, 2, .05), (5, 1, -.12)):      # bracket
        c.rect(x - e, y + j, w + 2 * e, 3 if j == 0 else 2, "stone", s + t)
    c.rect(x - 2, y + 7, w + 4, 1, "stone", s - .25)
    for j in (int(h * .32), int(h * .62)):
        c.rect(x - 1, y + j, w + 2, 1, "stone", s + .2)
        c.rect(x - 1, y + j + 1, w + 2, 2, "stone", s)
        c.rect(x - 1, y + j + 3, w + 2, 1, "stone", s - .26)
        for i in range(x + 1, x + w - 1, 3):
            c.px(i, y + j + 6, "stone", s - .22)
            c.px(i + 1, y + j + 7, "stone", s - .22)
    c.rect(x - 2, y + h - 7, w + 4, 2, "stone", s + .16)
    c.rect(x - 2, y + h - 5, w + 4, 5, "stone", s - .02)
    c.rect(x - 2, y + h - 1, w + 4, 1, "stone", s - .25)


def diya(c, x, y, f, k=0, r=34, i=.42):
    """A hanging oil lamp."""
    st = (f + k * 3) % 8
    lift = st in (2, 3, 6)
    c.rect(x, y - 8, 1, 8, "gold", .35)
    c.rect(x - 3, y + 4, 7, 1, "gold", .75)
    c.rect(x - 2, y + 5, 5, 1, "gold", .55)
    c.px(x, y + 6, "gold", .4)
    c.rect(x - 1, y + 1, 3, 3, "fire2")
    c.rect(x, y - (1 if lift else 0), 1, 4, "fire1")
    c.px(x - 1 if st % 2 else x + 1, y + 3, "fire3")
    c.light(x, y + 2, r, i + (.05 if lift else 0), .3)


def plate(c, x, y, w, h):
    """A quiet dark panel for words. Nothing is drawn over it."""
    c.rect(x, y, w, h, "shade")
    c.rect(x, y, w, 1, "ink!")
    c.rect(x, y, 1, h, "ink!")
    c.rect(x, y + h - 1, w, 1, "gold", .3, lit=.4)
    for i, j in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
        c.px(i, j, "deep", .2)


def title(c, x, y, s, w=8, h=11, t=2, track=2, col=("cream", "gold!")):
    m = font.block_mask(s, w, h, t, track)
    c.mask(m, x + 1, y + 1, "ink!")
    top = m.copy()
    top[h // 2 + 1:] = False
    c.mask(m, x, y, col[1])
    c.mask(top, x, y, col[0])
    return m.shape[1]


def para(c, x, y, w, s, mat="cream", lh=10):
    for i, line in enumerate(font.wrap(s, w)):
        c.text(x, y + i * lh, line, mat)
    return y + (i + 1) * lh


def chip(c, x, y, s, mat="cream", edge=("gold", .5)):
    w = font.text_width(s) + 8
    c.rect(x + 1, y, w - 2, 11, "ink!")
    c.rect(x, y + 1, w, 9, "ink!")
    c.rect(x + 1, y, w - 2, 1, *edge, lit=-1)
    c.rect(x + 1, y + 10, w - 2, 1, *edge, lit=-1)
    c.rect(x, y + 1, 1, 9, *edge, lit=-1)
    c.rect(x + w - 1, y + 1, 1, 9, *edge, lit=-1)
    c.text(x + 4, y + 2, s, mat)
    return x + w + 3


def button(c, x, y, s, f=0):
    """Says that the floor can be opened."""
    w = font.text_width(s) + 18
    c.rect(x + 1, y, w - 2, 13, "amber!")
    c.rect(x, y + 1, w, 11, "amber!")
    c.rect(x + 1, y, w - 2, 1, "fire1")
    c.rect(x, y + 1, w, 3, "gold!")
    c.rect(x + 1, y + 12, w - 2, 1, "fire3")
    c.text(x + 5, y + 3, s, "ink!")
    a = x + w - 9 + (f % 4 > 1)
    for i in range(3):
        c.rect(a + i, y + 3 + i, 1, 7 - 2 * i, "ink!")
    return w


def merged_badge(c, x, y, s):
    w = font.text_width(s) + 19
    c.rect(x + 1, y, w - 2, 11, "merge2")
    c.rect(x, y + 1, w, 9, "merge2")
    c.rect(x + 1, y, w - 2, 1, "merge")
    ic = ["##...", "##...", ".#...", ".##..", ".#.##", ".#.##", "##...", "##..."]
    for j, r in enumerate(ic):
        for i, ch in enumerate(r):
            if ch == "#":
                c.px(x + 4 + i, y + 1 + j, "star")
    c.text(x + 13, y + 2, s, "star")
    return w


# ================================================================ the way in
def head(c, f, day):
    y = Y["head"]
    c.rect(0, y, 320, 34, "stone", .56)
    rng = np.random.default_rng(1)
    for j in range(y, y + 34, 7):
        c.rect(0, j, 320, 1, "stone", .4)
        for i in range((j % 2) * 11, 320, 22):
            c.rect(i, j, 1, 7, "stone", .44)
        for _ in range(8):
            c.rect(int(rng.integers(0, 310)), j + 3, int(rng.integers(2, 6)), 1, "stone", .66)
    for k in range(4):                                             # steps cut down on both sides
        x0 = 28 - k * 7
        yy = y + 6 + k * 7
        c.rect(x0, yy, 320 - 2 * x0, 34 - 6 - k * 7, "deep", .2 - k * .03)
        c.rect(x0, yy, 9, 2, "stone", .84)
        c.rect(320 - x0 - 9, yy, 9, 2, "stone", .74)
        c.rect(x0 + 7, yy + 2, 1, 6, "deep", .1)
        c.rect(320 - x0 - 8, yy + 2, 1, 6, "deep", .1)
    c.rect(38, y + 6, 244, 28, "shade")
    c.rect(36, y + 5, 248, 1, "gold", .6)
    c.text(160, y + 10, "Down the stepwell. Every floor is something I built.", "cream", "c")
    c.text(160, y + 21, "Tap a lit sign to open it.", "gold!", "c")
    a = [0, 1, 2, 1][f // 2 % 4]
    for sx in (60, 260):
        for i in range(4):
            c.rect(sx - 3 + i, y + 21 + a + i, 7 - 2 * i, 1, "gold!")
    diya(c, 18, y + 16, f, 1)
    diya(c, 302, y + 16, f, 4)


def frame_floor(c, y, h, tag=None, note=None, mid=False, seed=0):
    wall(c, 0, y, 320, h, seed)
    pillar(c, 1, y + 14, h - 14)
    pillar(c, 307, y + 14, h - 14)
    if mid:
        pillar(c, 154, y + 14, h - 14)
    lintel(c, 0, y, 320, tag, note)
    for x in ((7, 160, 313) if mid else (7, 313)):                 # an oil lamp in a niche on every column
        c.rect(x - 3, y + 24, 7, 9, "ink!")
        c.px(x - 3, y + 24, "stone", .4)
        c.px(x + 3, y + 24, "stone", .4)
        c.rect(x - 2, y + 31, 5, 1, "gold", .7)
        lift = (FR[0] + x + y) % 8 in (2, 3, 6)
        c.rect(x - 1, y + 28, 3, 3, "fire2")
        c.rect(x, y + 27 - lift, 1, 3, "fire1")
        c.light(x, y + 28, 58, .5 + .04 * lift, .1)


FR = [0]


# ================================================================ floor 1: Auteur
def picture(c, x, y, w, h, scene, day_scene=True):
    """The program monitor: a dawn, a sea, a city."""
    if scene == 0:
        g = gradient(w, h, ["#4a2d5c", "#a3566a", "#e8925c", "#ffd27a"], 9)
        c.paint_rgb(x, y, g, g)
        c.disc(x + w * 5 // 8, y + h // 2, 4, "fire1")
        for k, (m, amp, b) in enumerate((("merge2", 5, .56), ("plum", 6, .7), ("ink", 5, .84))):
            for i in range(w):
                t = math.sin(i * .19 + k * 2) * amp * .5 + math.sin(i * .43 + k) * amp * .4
                yy = int(h * b + t)
                c.rect(x + i, y + yy, 1, h - yy, "ink" if k == 2 else "plum", .2 if k == 2 else .12 + .14 * (1 - k), lit=0)
    elif scene == 1:
        g = gradient(w, h, ["#77c4e8", "#c4ecf2", "#2f94b8", "#125a8a"], 9)
        c.paint_rgb(x, y, g, g)
        for j in range(h // 2, h, 4):
            for i in range((j * 7) % 11, w - 5, 11):
                c.rect(x + i, y + j, 4, 1, "star")
        c.poly([(x + w // 2, y + 8), (x + w // 2 + 9, y + h // 2 + 2), (x + w // 2, y + h // 2 + 2)], "white", .9, lit=0)
        c.rect(x + w // 2 - 6, y + h // 2 + 3, 18, 3, "fire3")
    else:
        g = gradient(w, h, ["#0d1038", "#2a2462", "#6d3a78"], 8)
        c.paint_rgb(x, y, g, g)
        for i, hh in enumerate((18, 26, 14, 32, 22, 28, 16, 24)):
            bw = w // 8
            c.rect(x + i * bw, y + h - hh, bw - 1, hh, "scr0")
            for a in range(2, hh - 2, 4):
                for b in range(2, bw - 3, 3):
                    if (a * 7 + b * 5 + i) % 4:
                        c.px(x + i * bw + b, y + h - hh + a, "gold!")


def auteur(c, f, day, p):
    y = Y["auteur"]
    frame_floor(c, y, 152, "FLOOR 1", None, seed=1)
    # the big screen
    sx, sy, sw, sh = 22, y + 21, 168, 104
    c.rect(sx - 4, sy - 4, sw + 8, sh + 8, "metal", .3)
    c.rect(sx - 4, sy - 4, sw + 8, 1, "metal", .75)
    c.rect(sx - 4, sy + sh + 3, sw + 8, 1, "metal", .1)
    c.rect(sx - 1, sy - 1, sw + 2, sh + 2, "ink!")
    c.rect(sx, sy, sw, sh, "scr0")
    c.rect(sx, sy, sw, 9, "scr2")
    for i, m in enumerate(("pink!", "gold!", "scrgreen")):
        c.rect(sx + 4 + i * 5, sy + 3, 3, 3, m)
    c.text(sx + sw // 2, sy + 1, "auteur tui", "star", "c")
    # program monitor
    c.rect(sx + 3, sy + 12, 108, 54, "scr2")
    phase = f % 8
    scene = 0 if phase < 3 else 1 if phase < 6 else 2
    picture(c, sx + 4, sy + 13, 106, 52, scene)
    word = ("dawn", "ocean", "city")[scene]
    ww = font.text_width(word)
    c.rect(sx + 57 - ww // 2 - 4, sy + 52, ww + 8, 11, "scr0")
    c.text(sx + 57, sy + 54, word, "star", "c")
    # inspector: what Claude has done so far
    c.rect(sx + 114, sy + 12, 51, 54, "scr2")
    c.rect(sx + 115, sy + 13, 49, 52, "scr1")
    for i, s in enumerate(("cut", "grade", "title", "captions", "music")):
        on = phase >= i
        c.rect(sx + 118, sy + 17 + i * 10, 3, 3, "scrpurple" if on else "scr2")
        c.text(sx + 124, sy + 15 + i * 10, s, "star" if on else "scr2")
    # timeline
    ty = sy + 70
    c.rect(sx + 3, ty, 162, 27, "scr1")
    for i in range(0, 148, 6):
        c.rect(sx + 15 + i, ty + 1, 1, 3 if i % 24 == 0 else 1, "scr3" if i % 24 == 0 else "scr2")
    c.text(sx + 5, ty + 6, "V", "scr3")
    c.text(sx + 5, ty + 17, "A", "scr3")
    for a, b, m in ((14, 53, "scrblue"), (68, 53, "scrblue2"), (122, 38, "scrblue")):
        c.rect(sx + a, ty + 6, b, 8, m)
        c.rect(sx + a, ty + 6, b, 1, "star" if m == "scrblue2" else "scrblue2")
    c.rect(sx + 14, ty + 16, 146, 8, "scrgreen")
    rng = np.random.default_rng(5)
    for i in range(sx + 15, sx + 159, 2):
        hgt = int(rng.integers(1, 6))
        c.rect(i, ty + 20 - hgt // 2, 1, hgt, "scr0")
    hx = sx + 18 + phase * 18
    c.rect(hx, ty, 1, 26, "pink!")
    c.rect(hx - 2, ty, 5, 2, "pink!")
    # command line
    c.text(sx + 5, sy + 96, ">", "gold!")
    c.text(sx + 12, sy + 96, "make a reel"[: min(phase * 2, 11)], "star")
    c.light(sx + sw // 2, sy + 50, 120, .3, .12)
    c.light(sx + sw // 2, sy + sh + 14, 60, .22, .1)
    # desk and AK from behind
    dy = y + 134
    c.rect(18, dy, 176, 3, "wood", .7)
    c.rect(18, dy + 3, 176, 5, "wood", .45)
    c.rect(18, dy + 8, 176, 10, "wood", .22)
    for i in range(24, 190, 14):
        c.rect(i, dy + 4, 10, 1, "wood", .3)
    back = ["....lllll....", "..lBBBBBBBl..", ".lBBBBBBBBBl.", ".BBBBBBBBBBB.", ".bbbbbbbbbbb.", ".HHHHHHHHHHH.",
            ".HhHHhHHhHHH.", ".hHHHHHHHHHh.", "..hHHhHHhHh..", "....ssss.....", "..wWWWWWWWw..", ".wWWWWWWWWWw.",
            "wWWWWWDWWWWWw", "wWWWWWDWWWWWw", "WWwWWWWWWWwWW", "WWwWWWWWWWwWW", "WWwWWWWWWWwWW", "WWwwwwwwwwwWW"]
    o = np.pad(np.array([[ch != "." for ch in r] for r in back]), 1)
    ax = 100
    c.mask(o | np.roll(o, 1, 1) | np.roll(o, -1, 1) | np.roll(o, -1, 0), ax - 1, dy - 13, "ink!")
    c.sprite(ax, dy - 12, back, AK_KEY)
    c.rect(ax - 3, dy + 4, 19, 14, "red", .45)                     # chair
    c.rect(ax - 3, dy + 4, 19, 1, "red", .8)
    c.rect(ax - 3, dy + 15, 19, 1, "red", .3)
    for mx, m in ((36, "red"), (166, "teal!")):                     # mug, film can
        if m == "red":
            c.rect(mx, dy - 6, 7, 6, "red", .6)
            c.rect(mx + 7, dy - 5, 2, 3, "red", .45)
            st = [0, 1, 1, 0][f // 2 % 4]
            c.px(mx + 2 + st, dy - 8, "cream2")
            c.px(mx + 3 - st, dy - 10, "cream2")
        else:
            c.rect(mx - 4, dy - 4, 16, 4, "metal", .55)
            c.rect(mx - 4, dy - 4, 16, 1, "metal", .8)
            c.rect(mx - 2, dy - 7, 12, 3, "metal", .45)
    # words
    x = 200
    plate(c, x, y + 20, 102, 124)
    title(c, x + 7, y + 27, "AUTEUR", 12, 16, 3, 3)
    yy = para(c, x + 7, y + 50, 92, "A video editor that runs in the terminal. Tell Claude what you want and it cuts, grades and captions.")
    n = chip(c, x + 7, y + 114, "Rust")
    chip(c, n, y + 114, "102 tools")
    status(c, x + 7, y + 128, p, f)


def status(c, x, y, p, f):
    """Private work gets a plain label, open work gets a button."""
    if p.get("url"):
        button(c, x, y, p.get("button", "OPEN"), f)
    else:
        c.rect(x, y + 3, 5, 5, "amber!")
        c.rect(x + 1, y + 1, 3, 2, "amber!")
        c.px(x + 2, y + 2, "ink!")
        c.px(x + 2, y + 5, "ink!")
        c.text(x + 9, y + 1, "Private for now", "gold!")


def locked(c, y, h, tag):
    """The other way to show unreleased work: a shut door and no details."""
    frame_floor(c, y, h, tag, None, seed=9)
    m = y + 14
    c.rect(110, m + 10, 100, h - 24, "wood", .35)
    for i in range(110, 210, 10):
        c.rect(i, m + 10, 1, h - 24, "wood", .15)
        for j in range(m + 18, y + h - 8, 14):
            c.rect(i + 4, j, 2, 2, "gold", .6)
    c.light(160, m + 40, 90, .4, 0)
    c.rect(159, m + 10, 2, h - 24, "ink!")
    c.rect(108, m + 8, 104, 3, "stone", .8)
    cy = m + (h - 14) // 2
    c.rect(150, cy - 4, 20, 16, "gold", .6, lit=-1)
    c.rect(150, cy - 4, 20, 2, "gold", .85, lit=-1)
    c.rect(154, cy - 11, 12, 7, "metal", .7, lit=-1)
    c.rect(156, cy - 9, 8, 5, "ink!")
    c.rect(158, cy + 1, 4, 6, "ink!")
    c.text(58, cy, "LOCKED FLOOR", "cream", "c")
    c.text(262, cy, "Still building", "cream2", "c")


# ================================================================ floor 2: merged work
def merged(c, f, day):
    y = Y["merged"]
    frame_floor(c, y, 94, "FLOOR 2", "My merged pull requests", mid=True, seed=2)
    # tox: a signpost that finally points somewhere
    g = y + 88
    c.rect(14, g, 140, 6, "stone", .36)
    c.rect(14, g, 140, 1, "stone", .6)
    c.rect(34, y + 28, 4, 60, "wood", .5)
    c.rect(34, y + 28, 1, 60, "wood", .7)
    c.poly([(20, y + 32), (50, y + 32), (56, y + 38), (50, y + 44), (20, y + 44)], "gold", .62)
    c.rect(20, y + 32, 30, 1, "gold", .85)
    for i, w in enumerate((18, 12)):
        c.rect(24, y + 36 + i * 4, w, 1, "ink!")
    c.poly([(18, y + 54), (23, y + 49), (50, y + 49), (50, y + 59), (23, y + 59)], "green", .5)
    c.rect(23, y + 49, 27, 1, "green", .75)
    c.rect(27, y + 52, 18, 1, "ink!")
    c.rect(27, y + 55, 12, 1, "ink!")
    c.disc(36, y + 25, 2, "gold", .75)
    diya(c, 50, y + 68, f, 0, 40, .46)
    for dx in (24, 44):
        c.disc(dx, g - 2, 3, "leaf", .5, .6)
    button(c, 16, y + 79, "PR", f)
    plate(c, 60, y + 19, 92, 73)
    title(c, 65, y + 23, "TOX")
    merged_badge(c, 97, y + 23, "4614")
    para(c, 65, y + 39, 82, "A missing extra now gets an error that names the table and the file to fix.")
    # black: a press that folds long lines
    c.rect(166, g, 142, 6, "stone", .36)
    c.rect(166, g, 142, 1, "stone", .6)
    c.rect(172, y + 50, 38, 38, "metal", .32)
    c.rect(172, y + 50, 38, 2, "metal", .65)
    c.rect(172, y + 52, 2, 36, "metal", .5)
    c.rect(176, y + 58, 30, 24, "ink!")
    k = f % 8
    drop = [0, 1, 3, 5, 5, 3, 1, 0][k]
    c.rect(188, y + 22, 6, 24 + drop, "metal", .6)
    c.rect(188, y + 22, 2, 24 + drop, "metal", .85)
    c.rect(174, y + 24, 34, 6, "red", .55)
    c.rect(174, y + 24, 34, 1, "red", .85)
    c.rect(178, y + 44 + drop, 26, 5, "metal", .45)
    c.rect(178, y + 44 + drop, 26, 1, "metal", .8)
    cols = ("scrblue2", "gold!", "scrgreen", "pink!")
    if k in (0, 1, 2, 7):                                           # one long line, then a tidy block
        for i in range(7):
            c.rect(166 + i * 7, y + 42, 5, 2, cols[i % 4])
    for j, (a, b) in enumerate(((0, 8), (3, 12), (6, 10), (6, 14), (3, 9), (0, 5))):
        c.rect(180 + a, y + 61 + j * 3, b, 2, cols[j % 4])
    c.light(191, y + 68, 34, .3, .1)
    button(c, 172, y + 79, "PR", f)
    plate(c, 216, y + 19, 90, 73)
    title(c, 221, y + 23, "BLACK", 7, 11, 2, 1)
    merged_badge(c, 262, y + 23, "5859")
    para(c, 221, y + 39, 81, "Long nested code now formats in about 11% less time. The output is the same.")


# ================================================================ floor 3: Daddy Claude
TOOL = [  # small tool shapes, 6 x 8
    ["..##..", ".#..#.", "..##..", "..##..", "..##..", "..##..", "..##.."],
    ["######", "######", "..##..", "..##..", "..##..", "..##..", "..##.."],
    ["#....#", "#....#", ".####.", "..##..", "..##..", "..##..", "..##.."],
    [".####.", "#....#", "#....#", ".####.", "...##.", "....##", "....##"],
    ["..##..", "..##..", "..##..", ".####.", ".####.", ".####.", ".####."],
    ["#..#..", ".##.##", "..##..", ".##.#.", "##..##", "#...##", "......"],
    ["###...", "####..", "..###.", "...##.", "...###", "....##", "......"],
]


def robot(c, x, y, mat, f, k, tool=0):
    """One of the five helpers."""
    up = (f + k) % 8 in (1, 2, 5)
    y0 = y - (1 if up else 0)
    c.rect(x + 4, y0 - 3, 1, 2, "metal", .6)
    c.px(x + 4, y0 - 4, "amber!" if up else "gold!")
    c.rect(x, y0 - 1, 9, 7, mat, .62)
    c.rect(x, y0 - 1, 9, 1, mat, .85)
    c.rect(x + 1, y0 + 1, 7, 3, "ink!")
    blink = (f + k * 3) % 8 == 7
    if not blink:
        c.rect(x + 2, y0 + 2, 1, 1, "teal!")
        c.rect(x + 6, y0 + 2, 1, 1, "teal!")
    c.rect(x + 1, y0 + 6, 7, 6, mat, .45)
    c.rect(x + 3, y0 + 8, 3, 2, "metal", .8)
    c.rect(x - 1, y0 + 7, 2, 4, mat, .35)
    c.rect(x + 8, y0 + 7 - (2 if up else 0), 2, 4, mat, .35)
    c.rect(x + 1, y + 12, 2, 2, "metal", .3)
    c.rect(x + 6, y + 12, 2, 2, "metal", .3)


def daddy(c, f, day, p):
    y = Y["daddy"]
    frame_floor(c, y, 116, "FLOOR 3", None, seed=3)
    x = 172
    c.rect(x, y + 20, 128, 60, "wood", .34)                          # pegboard with 37 tools
    c.rect(x, y + 20, 128, 1, "wood", .62)
    c.rect(x, y + 79, 128, 2, "wood", .18)
    n = 0
    mats = [("metal", .72), ("gold", .66), ("red", .62), ("teal!", 0), ("blue", .6), ("green", .55)]
    for r in range(4):
        cols = 10 if r < 3 else 7
        for i in range(cols):
            tx = x + 5 + i * 12 + (18 if r == 3 else 0)
            ty = y + 24 + r * 14
            m, s = mats[(n * 5 + r) % 6]
            c.px(tx + 2, ty - 1, "wood", .1)
            for j, row in enumerate(TOOL[(n * 3 + r) % 7]):
                for q, ch in enumerate(row):
                    if ch == "#":
                        c.px(tx + q, ty + j, "wood" if j > 3 and (n * 3 + r) % 7 in (0, 1, 2) else m, .62 if j > 3 else s)
            n += 1
    assert n == 37, n
    by = y + 100
    c.rect(x - 2, by, 132, 3, "wood", .72)
    c.rect(x - 2, by + 3, 132, 13, "wood", .3)
    c.rect(x - 2, by + 3, 132, 1, "wood", .5)
    for i, m in enumerate(("red", "gold", "green", "blue", "plum")):
        robot(c, x + 6 + i * 25, by - 14, m, f, i)
    for i in range(4):
        gx = x + 22 + i * 25
        c.rect(gx, by - 3, 5, 3, "metal", .5)
        c.rect(gx + 1, by - 5, 3, 2, ("gold", "metal", "red", "green")[i], .6)
    diya(c, x - 6, y + 26, f, 3, 40, .4)
    c.light(x + 64, y + 60, 90, .3, .06)
    c.light(x + 30, y + 92, 50, .34, 0)
    c.light(x + 98, y + 92, 50, .34, 0)
    plate(c, 18, y + 20, 140, 90)
    title(c, 25, y + 27, "DADDY CLAUDE", 8, 11, 2, 2)
    para(c, 25, y + 44, 128, "One Claude Code plugin for the whole coding job: plan, test, debug, secure and ship.")
    a = chip(c, 25, y + 77, "37 skills")
    a = chip(c, a, y + 77, "5 agents")
    chip(c, a, y + 77, "MIT")
    button(c, 25, y + 92, "OPEN ON GITHUB", f)


# ================================================================ floor 4: Edit Genius
def genius(c, f, day, p):
    y = Y["genius"]
    frame_floor(c, y, 122, "FLOOR 4", None, seed=4)
    gx, gy, w, h, gap = 20, y + 21, 31, 21, 4
    hot = (f // 1) % 8
    for n in range(11):                                               # eleven screens, one per style
        col, row = n % 4, n // 4
        x = gx + col * (w + gap) + (18 if row == 2 else 0)
        yy = gy + row * (h + gap)
        c.rect(x - 1, yy - 1, w + 2, h + 2, "metal", .5 if n != hot else .85)
        c.rect(x, yy, w, h, "ink!")
        mini(c, x, yy, w, h, n, f)
    c.light(gx + 70, gy + 36, 100, .34, .1)
    by = y + 104
    c.rect(18, by, 142, 3, "wood", .7)
    c.rect(18, by + 3, 142, 15, "wood", .3)
    c.rect(18, by + 3, 142, 1, "wood", .5)
    for i, m in enumerate(("red", "gold", "teal", "blue", "plum", "red", "green")):  # film cans
        mm = "water" if m == "teal" else m
        c.rect(24 + i * 19, by + 7, 15, 3, mm, .55)
        c.rect(24 + i * 19, by + 7, 15, 1, mm, .8)
        c.rect(24 + i * 19, by + 11, 15, 3, "metal", .5)
    x = 168
    plate(c, x, y + 20, 136, 96)
    title(c, x + 7, y + 27, "EDIT GENIUS", 8, 11, 2, 2)
    para(c, x + 7, y + 44, 124, "My Claude Code plugin that edits video. Hand it footage or a topic and it plans, cuts, animates and adds sound.")
    a = chip(c, x + 7, y + 87, "11 styles")
    chip(c, a, y + 87, "9 skills")
    status(c, x + 7, y + 101, p, f)


def mini(c, x, y, w, h, n, f):
    """A thumbnail for each of the plugin's eleven styles."""
    R = lambda a, b, ww, hh, m, s=.6: c.rect(x + a, y + b, ww, hh, m, s, lit=-1)
    if n == 0:                                                        # kinetic review: word cards
        R(0, 0, w, h, "cream"); R(5, 6, 13, 3, "ink!"); R(5, 11, 20, 3, "red", .6)
    elif n == 1:                                                      # meme screen tour
        R(0, 0, w, h, "gold", .6); c.disc(x + 15, y + 9, 6, "gold", .85, lit=-1)
        R(12, 7, 2, 2, "ink!"); R(17, 7, 2, 2, "ink!"); R(12, 12, 7, 1, "ink!"); R(6, 17, 19, 2, "star")
    elif n == 2:                                                      # motion tutorial: word by word
        R(0, 0, w, h, "blue", .35); R(5, 4, 21, 10, "scr1"); R(5, 4, 21, 2, "scr3")
        for i in range(4):
            R(5 + i * 6, 16, 4, 2, "gold!" if i == f // 2 % 4 else "star")
    elif n == 3:                                                      # news collage
        R(0, 0, w, h, "cream2"); R(3, 2, 14, 2, "ink!"); R(3, 6, 10, 1, "scr3"); R(3, 9, 9, 1, "scr3")
        R(19, 4, 8, 8, "metal", .55); R(17, 12, 12, 9, "metal", .3); R(3, 15, 13, 4, "gold!")
    elif n == 4:                                                      # tactile short: vertical
        R(0, 0, w, h, "scr0"); R(10, 0, 11, h, "red", .7); R(12, 5, 7, 3, "star"); R(12, 10, 5, 3, "star")
    elif n == 5:                                                      # animated action: ink flash
        inv = f % 8 == 4
        R(0, 0, w, h, "ink!" if inv else "star")
        for a in range(8):
            t = a / 8 * 6.28 + .3
            c.line(x + 15 + math.cos(t) * 6, y + 10 + math.sin(t) * 5, x + 15 + math.cos(t) * 14, y + 10 + math.sin(t) * 9, "star" if inv else "ink!")
        c.disc(x + 15, y + 10, 3, "red", .6, lit=-1)
    elif n == 6:                                                      # epic history: a map
        R(0, 0, w, h, "gold", .75); c.poly([(x + 3, y + 5), (x + 13, y + 2), (x + 22, y + 8), (x + 17, y + 17), (x + 6, y + 16)], "leaf", .6, lit=-1)
        c.curve((x + 5, y + 14), (x + 14, y + 2), (x + 26, y + 12), "red", .5, -1, 3); R(25, 11, 3, 3, "red", .5)
    elif n == 7:                                                      # pixel documentary: aurora
        R(0, 0, w, h, "blue", .1)
        for i in range(w):
            t = int(6 + 2.5 * math.sin(i * .4 + f * .785))
            R(i, t - 3, 1, 3, "green", .75); R(i, t, 1, 3, "green", .45)
        R(0, 16, w, 5, "ink!"); R(12, 12, 7, 5, "ink!"); R(14, 14, 2, 2, "gold!")
    elif n == 8:                                                      # cartoon explainer
        R(0, 0, w, h, "sky2", .75); R(0, 16, w, 5, "leaf", .6); c.disc(x + 9, y + 11, 4, "gold", .8, lit=-1); R(8, 10, 1, 2, "ink!"); R(11, 10, 1, 2, "ink!")
        R(16, 3, 12, 6, "star"); R(16, 9, 2, 2, "star"); R(18, 5, 8, 1, "scr3")
    elif n == 9:                                                      # documentary: cable map
        R(0, 0, w, h, "water", .35); c.poly([(x, y + 3), (x + 8, y + 5), (x + 6, y + 16), (x, y + 18)], "wood", .7, lit=-1)
        c.poly([(x + 24, y + 2), (x + 31, y + 4), (x + 31, y + 18), (x + 26, y + 14)], "wood", .7, lit=-1); c.curve((x + 7, y + 10), (x + 15, y + 15), (x + 26, y + 9), "gold!")
    else:                                                             # ultimate: bold hook
        R(0, 0, w, h, "plum", .35); R(4, 4, 23, 4, "star"); R(4, 10, 16, 4, "gold!"); R(4, 16, 10, 2, "pink!")


# ================================================================ floors 5 and 6: four smaller rooms
def room(c, x0, y, name, text, f, btn="OPEN", lh=10, tw=7):
    plate(c, x0 + 62, y + 19, 90, 75 if x0 == 0 else 75)
    title(c, x0 + 67, y + 24, name, tw, 11, 2, 1 if tw < 8 else 2)
    para(c, x0 + 67, y + 40, 80, text, lh=lh)
    button(c, x0 + 17, y + 79, btn, f)


def tools1(c, f, day):
    y = Y["tools1"]
    frame_floor(c, y, 96, "FLOOR 5", None, mid=True, seed=5)
    # freefall-rs: a little agent under a parachute, listening
    b = [0, 0, 1, 1, 2, 2, 1, 1][f % 8]
    cx, cy = 36, y + 34 + b
    c.disc(cx, cy, 14, "red", .62, ry=11, lit=.7)
    c.rect(cx - 15, cy + 1, 31, 12, "deep", .23)
    wall_patch(c, cx - 15, cy + 1, 31, 13)
    for i, (a, w, m) in enumerate(((-14, 6, "white"), (-2, 5, "white"), (9, 6, "white"))):
        for j in range(-10, 1):
            for q in range(w):
                if ((a + q) / 14.4) ** 2 + (j / 11.4) ** 2 <= 1:
                    c.px(cx + a + q, cy + j, m, .8 + j * .01, .7)
    for i in range(-14, 15, 7):
        c.line(cx + i, cy + 1, cx + (2 if i > 0 else -2 if i < 0 else 0), cy + 16, "cream2")
    robot(c, cx - 4, cy + 20, "gold", 0, 0)
    for i in range(3):
        if (f // 2) % 4 > i:
            h = 3 + i * 2
            c.rect(cx + 9 + i * 3, cy + 23 - i, 1, h, "teal!")
            c.rect(cx - 9 - i * 3, cy + 23 - i, 1, h, "teal!")
    c.light(cx, cy + 12, 40, .3, .1)
    room(c, 0, y, "FREEFALL-RS", "A Rust port of the brain in Freefall, Walid Boulanouar's voice and screen agent.", f, tw=6)
    # DeskLink: a Mac and the phone that drives it
    x = 166
    c.rect(x + 2, y + 30, 40, 27, "metal", .62)
    c.rect(x + 2, y + 30, 40, 1, "metal", .85)
    g = gradient(36, 21, ["#3a55b0", "#8a6fd0", "#f09a8a"], 7)
    c.paint_rgb(x + 4, y + 32, g, g)
    c.rect(x + 15, y + 57, 12, 5, "metal", .42)
    c.rect(x + 9, y + 62, 22, 2, "metal", .72)
    t = f % 8
    px, py = [(3, 3), (6, 4), (10, 6), (14, 8), (18, 9), (18, 9), (13, 7), (7, 5)][t]
    c.rect(x + 8, y + 49, 20, 3, "scr2")
    for i in range(5):
        c.rect(x + 9 + i * 4, y + 50, 2, 1, ("pink!", "gold!", "scrgreen", "teal!", "scrblue2")[i])
    for j in range(4):
        c.rect(x + 4 + px, y + 33 + py + j, j + 1, 1, "star")
    c.rect(x + 30, y + 44, 14, 26, "ink!")                            # the phone
    c.rect(x + 31, y + 45, 12, 24, "metal", .3)
    c.rect(x + 32, y + 47, 10, 20, "scr1")
    g2 = gradient(10, 7, ["#3a55b0", "#8a6fd0", "#f09a8a"], 5)
    c.paint_rgb(x + 32, y + 49, g2, g2)
    c.rect(x + 32 + px // 3, y + 50 + py // 3, 2, 2, "star")
    for r in range(2):
        for i in range(3):
            c.rect(x + 33 + i * 3, y + 59 + r * 3, 2, 2, "scr3" if (t + i + r) % 5 else "star")
    for i in range(3):                                                # link waves
        if t % 4 >= i:
            r = 3 + i * 3
            for a in range(-r, r + 1):
                yy = -int(math.sqrt(max(r * r - a * a, 0)))
                if yy < -r * .55:
                    c.px(x + 37 + a, y + 28 + yy + 2, "teal!")
    c.light(x + 20, y + 46, 44, .4, .1)
    room(c, 154, y, "DESKLINK", "See and control your Mac from your iPhone. The Mac locks when you walk away.", f, tw=8)


def wall_patch(c, x, y, w, h):
    """Put the wall back under something."""
    d = .27 - .07 * depth(y)
    for j in range(y, y + h):
        c.rect(x, j, w, 1, "deep", d)


def tools2(c, f, day):
    y = Y["tools2"]
    frame_floor(c, y, 96, "FLOOR 6", None, mid=True, seed=6)
    # zix: a folder goes in, one page comes out
    k = f % 8
    c.rect(16, y + 32, 9, 3, "gold", .55)
    c.rect(16, y + 35, 22, 17, "gold", .5)
    dx = [0, 0, 1, 2, 3, 3, 2, 0][k]
    for i, m in enumerate(("cream", "teal!", "pink!")):
        c.rect(18 + i * 6 + dx, y + 30 + i, 6, 9, m)
    c.rect(16, y + 39, 22, 13, "gold", .7)
    c.rect(16, y + 39, 22, 1, "gold", .9)
    for i in range(3):
        if k % 4 >= i:
            c.rect(40 + i * 2, y + 44, 1, 3, "cream")
    c.rect(36, y + 48, 21, 27, "ink!")
    c.rect(37, y + 49, 19, 25, "cream")
    c.rect(37, y + 49, 19, 4, "scr2")
    c.rect(39, y + 50, 2, 2, "pink!")
    c.rect(42, y + 50, 2, 2, "gold!")
    for i, w in enumerate((13, 9, 12)):
        c.rect(39, y + 56 + i * 3, w, 1, "cream2")
    c.rect(43, y + 67, 7, 5, "amber!")
    c.rect(44, y + 65, 5, 2, "metal", .5)
    c.rect(45, y + 66, 3, 1, "cream")
    c.px(46, y + 69, "ink!")
    c.light(40, y + 50, 40, .32, .1)
    room(c, 0, y, "ZIX", "Packs a whole folder into one HTML file you can send. A password is optional.", f, tw=8)
    # anixation: AK mid-run in front of his own initials
    x = 168
    c.rect(x, y + 20, 45, 54, "ink!")
    c.rect(x + 1, y + 21, 43, 52, "star")
    m = font.block_mask("AK", 19, 40, 6, 2)
    c.mask(m[:, :41], x + 2, y + 25, "scrblue")
    kk = f % 4
    for i in range(3):
        c.rect(x + 1, y + 34 + i * 11, 6 + (kk + i) % 3 * 4, 1, "teal!")
    run = [
        ["...bBBBb....", "..bBBBBBb...", "..HHHHHHh...", "..HSSoSSh...", "...SSSSs....", "..wWWWWw....", "SWWWWDWWWS..", "..WWWDWWw...", "..wWWWWw....", "..LLLLLL....", ".LLL.LLLL...", "SS.....SSK..", "K........KK."],
        ["...bBBBb....", "..bBBBBBb...", "..HHHHHHh...", "..HSSoSSh...", "...SSSSs....", "..wWWWWw....", "..WWWDWWWS..", ".SWWWDWWw...", "..wWWWWw....", "..LLLLLL....", "..LLLLLL....", "...SSSS.....", "..KKKK......"],
    ][kk // 2]
    oy = y + 42 - (kk % 2)
    o = np.pad(np.array([[ch != "." for ch in r] for r in run]), 1)
    c.mask(o | np.roll(o, 1, 0) | np.roll(o, -1, 0) | np.roll(o, 1, 1) | np.roll(o, -1, 1), x + 16, oy - 1, "ink!")
    c.sprite(x + 17, oy, run, AK_KEY, lit=-1)
    beat = [6, 3, 5, 2, 7, 4, 6, 3]
    for i in range(8):
        h = beat[(i + f * 3) % 8]
        c.rect(x + 4 + i * 5, y + 71 - h, 3, h, "pink!" if i % 2 else "scrblue")
    c.light(x + 22, y + 46, 44, .34, .1)
    room(c, 154, y, "ANIXATION", "A 17-second anime trailer drawn entirely in code and cut to the beat.", f, tw=7)


# ================================================================ floor 7: Dokidoki
def doki(c, f, day):
    y = Y["doki"]
    frame_floor(c, y, 76, "FLOOR 7", None, seed=7)
    cx, cy = 60, y + 42
    c.rect(18, y + 70, 100, 6, "wood", .3)
    c.rect(18, y + 70, 100, 1, "wood", .66)
    g = gradient(47, 47, ["#101a4e", "#2a3a86", "#6d6fc0"], 7)
    yy, xx = np.mgrid[0:47, 0:47]
    d = np.hypot(xx - 23, yy - 23)
    c.paint_rgb(cx - 23, cy - 23, g, g, d < 22)
    # a tiny street inside
    for x0, h, m in ((-17, 13, "red"), (-7, 18, "plum"), (3, 12, "gold"), (11, 15, "red")):
        c.rect(cx + x0, cy + 12 - h, 8, h, m, .45, lit=-1)
        c.rect(cx + x0 - 1, cy + 11 - h, 10, 2, "star")
        for a in range(3, h - 2, 5):
            c.rect(cx + x0 + 1, cy + 12 - h + a, 2, 2, "gold!")
            c.rect(cx + x0 + 5, cy + 12 - h + a, 2, 2, "gold!")
    for i in range(-17, 18, 5):
        c.rect(cx + i, cy + 3 + abs(i) // 9, 2, 2, "pink!" if (i // 5 + f // 4) % 2 else "fire2")
    for j in range(12, 22):
        hw = int(math.sqrt(max(21.5 ** 2 - j * j, 0)))
        c.rect(cx - hw, cy + j, 2 * hw + 1, 1, "star" if j < 15 else "sky2", .8, lit=-1)
    rng = np.random.default_rng(4)
    for i in range(26):
        a, b = int(rng.integers(-18, 19)), int(rng.integers(0, 32))
        b = (b + f * 4) % 32 - 19
        if a * a + b * b < 19 * 19:
            c.px(cx + a, cy + b, "star")
    for t in range(360):                                             # glass
        a = math.radians(t)
        q = (int(round(cx + 22 * math.cos(a))), int(round(cy + 22 * math.sin(a))))
        c.px(*q, "sky2", .85 if 190 < t < 290 else .6, lit=-1)
    c.rect(cx - 14, cy - 12, 2, 6, "star")
    c.rect(cx - 12, cy - 15, 3, 2, "star")
    c.rect(cx - 17, cy + 20, 35, 3, "gold", .7)
    c.rect(cx - 19, cy + 23, 39, 5, "red", .5)
    c.rect(cx - 19, cy + 23, 39, 1, "red", .8)
    c.light(cx, cy, 58, .4, 0)
    plate(c, 122, y + 20, 182, 50)
    title(c, 129, y + 25, "DOKIDOKI", 8, 11, 2, 2)
    button(c, 230, y + 24, "PLAY IT", f)
    para(c, 129, y + 42, 172, "Snow globes, fortunes and other little Christmas things to send by link.")


# ================================================================ floor 8: a lamp for every day
def lamps(c, f, day, data):
    """84 oil lamps, one for each day of the last twelve weeks, read left to right."""
    y = Y["lamps"]
    frame_floor(c, y, 86, "FLOOR 8", "One lamp for each day of the last 12 weeks", seed=8)
    c.rect(0, y + 14, 320, 72, "deep", .22)
    for r in range(3):
        c.rect(0, y + 30 + r * 16, 320, 2, "stone", .5)
        c.rect(0, y + 32 + r * 16, 320, 1, "stone", .22)
    for i, v in enumerate(data["levels"]):
        x, yy = 7 + (i % 28) * 11, y + 18 + (i // 28) * 16
        c.rect(x, yy + 1, 9, 11, "ink!")
        c.rect(x + 2, yy, 5, 1, "ink!")
        for q in (x - 1, x + 9):
            c.rect(q, yy + 1, 1, 11, "stone", .36, lit=.6)
        c.rect(x + 1, yy, 1, 1, "stone", .36, lit=.6)
        c.rect(x + 7, yy, 1, 1, "stone", .36, lit=.6)
        c.rect(x + 1, yy + 10, 7, 1, "gold", .55 if v else .3, lit=.4)
        c.rect(x + 2, yy + 11, 5, 1, "gold", .4 if v else .2, lit=.4)
        if v:
            st = (f + i * 5) % 8
            up = st in (2, 3, 6)
            h = 2 + v
            c.rect(x + 3, yy + 10 - min(h, 4), 3, min(h, 4), "fire3" if v < 3 else "fire2")
            c.rect(x + 4, yy + 10 - h - up * (v > 1), 1, h + up * (v > 1), "fire2" if v < 3 else "fire1")
            if v == 4:
                c.px(x + 4 + (1 if st % 2 else -1), yy + 5, "fire2")
            c.light(x + 4, yy + 7, 10 + v * 5, .12 + v * .09, .3)
    c.rect(0, y + 65, 320, 21, "shade")
    c.text(16, y + 71, f"{data['total']:,} contributions in 12 weeks", "cream")
    c.text(304, y + 71, f"Updated daily, last {data['date']}", "cream2", "r")


# ================================================================ floor 9: the shelf
def shelf(c, f, day):
    y = Y["shelf"]
    frame_floor(c, y, 82, "FLOOR 9", "What I work with", seed=9)
    items = ["Claude Code", "MCP", "Rust", "Python", "Swift", "JavaScript", "FFmpeg", "n8n", "Clay", "Instantly"]
    for k, name in enumerate(items):
        r, i = divmod(k, 5)
        cx, by = 45 + i * 57, y + 35 + r * 32
        if i == 0:
            c.rect(16, by, 288, 2, "wood", .72)
            c.rect(16, by + 2, 288, 10, "shade")
            c.rect(16, by + 12, 288, 1, "wood", .3)
        icon(c, cx, by, k, f)
        c.text(cx + 1, by + 3, name, "cream", "c")
    c.light(100, y + 40, 90, .3, .1)
    c.light(230, y + 50, 90, .3, .1)


def icon(c, x, b, k, f):
    """Our own little objects, not anyone's logo."""
    R = lambda a, t, w, h, m, s=.6: c.rect(x + a, b - t, w, h, m, s)
    if k == 0:                                                        # a terminal
        R(-9, 14, 18, 14, "metal", .5); R(-9, 14, 18, 1, "metal", .8); R(-7, 12, 14, 9, "scr0")
        R(-5, 10, 1, 1, "amber!"); R(-4, 9, 1, 1, "amber!"); R(-5, 8, 1, 1, "amber!")
        if f % 4 < 2: R(-2, 8, 4, 1, "cream")
    elif k == 1:                                                      # a plug
        R(-4, 12, 9, 7, "plum", .6); R(-4, 12, 9, 1, "plum", .85); R(-3, 16, 2, 4, "metal", .8); R(2, 16, 2, 4, "metal", .8); R(-1, 5, 3, 3, "plum", .4); R(0, 2, 7, 1, "plum", .5)
    elif k == 2:                                                      # a crab
        R(-6, 8, 13, 6, "red", .62); R(-5, 9, 11, 1, "red", .8); R(-10, 11, 3, 4, "red", .55); R(8, 11, 3, 4, "red", .55); R(-8, 7, 2, 1, "red", .45); R(7, 7, 2, 1, "red", .45)
        R(-3, 11, 2, 3, "star"); R(2, 11, 2, 3, "star"); R(-2, 10, 1, 1, "ink!"); R(3, 10, 1, 1, "ink!")
        for a in (-5, -2, 2, 5): R(a, 2, 1, 2, "red", .4)
    elif k == 3:                                                      # a snake in a basket
        R(-8, 6, 17, 6, "gold", .5); R(-8, 6, 17, 1, "gold", .75)
        for a in range(-7, 9, 3): R(a, 4, 1, 3, "gold", .3)
        s = [0, 0, 1, 1][f // 2 % 4]
        R(-1, 10, 3, 4, "green", .5); R(-2 + s, 14, 3, 4, "green", .55); R(-3 + s, 17, 7, 4, "green", .65); R(2 + s, 16, 1, 1, "ink!")
    elif k == 4:                                                      # a bird on a perch
        R(-1, 4, 2, 4, "wood", .5); R(-6, 5, 13, 1, "wood", .65); c.poly([(x - 6, b - 12), (x + 3, b - 13), (x + 6, b - 9), (x + 1, b - 5), (x - 3, b - 6)], "blue", .6)
        R(3, 13, 5, 4, "blue", .7); R(8, 11, 2, 1, "gold!"); R(5, 12, 1, 1, "ink!"); R(-1, 9, 4, 3, "white", .85); R(-10, 13, 5, 2, "blue", .45)
    elif k == 5:                                                      # a jar of lightning
        R(-6, 13, 13, 13, "sky2", .5); R(-6, 13, 1, 13, "sky2", .8); R(-7, 15, 15, 3, "wood", .6); R(-5, 11, 11, 10, "ink", .3)
        for a, t in ((1, 10), (0, 9), (-1, 8), (-2, 7), (-1, 6), (0, 6), (1, 6), (0, 5), (-1, 4), (-2, 3)): R(a, t, 2, 1, "fire1" if f % 8 in (3, 5) else "gold!")
    elif k == 6:                                                      # a reel of film
        c.disc(x, b - 8, 7, "metal", .6)
        for a, t in ((0, -4), (4, 0), (0, 4), (-4, 0)): c.disc(x + a, b - 8 + t, 1, "ink!")
        c.px(x, b - 8, "ink!"); R(4, 3, 11, 3, "wood", .75); R(6, 2, 1, 1, "ink!"); R(9, 2, 1, 1, "ink!"); R(12, 2, 1, 1, "ink!")
    elif k == 7:                                                      # beads on a wire
        c.line(x - 8, b - 5, x, b - 11, "metal", .7); c.line(x, b - 11, x + 8, b - 5, "metal", .7); c.line(x, b - 11, x, b - 3, "metal", .7)
        for i, (a, t, m) in enumerate(((-8, 5, "red"), (0, 11, "gold"), (8, 5, "green"), (0, 3, "plum"))):
            c.disc(x + a, b - t, 2, m, .75 if f // 2 % 4 != i else .95)
    elif k == 8:                                                      # a clay pot
        c.disc(x, b - 6, 7, "red", .5, ry=5); R(-4, 13, 9, 2, "red", .65); R(-3, 11, 7, 2, "red", .4); R(-6, 7, 13, 1, "cream")
        for a in range(-6, 7, 3): R(a, 5, 1, 1, "cream")
    else:                                                             # a letter with wings
        up = f % 4 < 2
        R(-6, 11, 13, 9, "cream"); c.line(x - 6, b - 11, x, b - 6, "cream2"); c.line(x + 6, b - 11, x, b - 6, "cream2"); R(-1, 7, 3, 2, "red", .6)
        for s in (-1, 1):
            for i in range(4): c.rect(x + (7 + i if s > 0 else -7 - i), b - 9 - (i if up else -i // 2), 1, 4 - i // 2, "white", .85)


# ================================================================ the water
KITES = ["red", "blue", "gold", "green"]
SECOND = {"red": "gold", "blue": "white", "gold": "red", "green": "gold"}


def kites_row(c, f, day):
    y = Y["kites"]
    wall(c, 0, y, 320, 58, 3)
    lintel(c, 0, y, 320, None, None)
    s = "Pick a kite. It flies in the water below with your username."
    w = font.text_width(s)
    c.rect(160 - w // 2 - 6, y + 1, w + 12, 12, "ink!")
    c.text(160, y + 3, s, "gold!", "c")
    for k, a in enumerate(KITES):
        x = 40 + k * 80
        b = [0, 0, 1, 1, 1, 0, 0, 0][(f + k * 2) % 8]
        c.rect(x - 34, y + 50, 68, 8, "stone", .5)
        c.rect(x - 34, y + 50, 68, 2, "stone", .74)
        c.rect(x - 35, y + 18, 70, 32, "shade")
        c.rect(x - 35, y + 18, 70, 1, "gold", .5)
        kite(c, x - 17, y + 31 + b, 10, a, SECOND[a], (0, 1, 4, 3)[k], lit=-1)
        c.text(x - 1, y + 27, a.capitalize(), "cream")
        c.text(x - 1, y + 37, "Fly it", "gold!")
        px = x + 28 + (f % 4 > 1)
        for i in range(3):
            c.rect(px + i, y + 38 + i, 1, 5 - 2 * i, "gold!")
    for x in (0, 79, 159, 239, 317):
        c.rect(x, y + 14, 3 if x else 2, 36, "stone", .44)
        c.rect(x, y + 14, 1, 36, "stone", .62)


def pool(c, f, day, flown):
    y = Y["pool"]
    H = Y["end"] - y
    g1 = gradient(320, H, ["#ffe3b4", "#d9ebe6", "#a5d3ef", "#69aee0", "#3a86c4", "#1f5c9a"], 24)
    g2 = gradient(320, H, ["#6e3a78", "#432c74", "#232060", "#14163f", "#0b0e2c", "#070920"], 24)
    # ripples shift whole rows sideways
    c.paint_rgb(0, y, g1, g2)
    rng = np.random.default_rng(11)
    if day:
        for cx, cy, w in ((70, 40, 60), (250, 30, 70), (170, 92, 90)):
            for j in range(-4, 5):
                ww = int(w * (1 - (j / 5) ** 2) ** .5 / 2) + int(3 * math.sin(j * 2 + f * .785))
                a = np.full((1, max(2 * ww, 1), 3), (236, 246, 250), np.uint8)
                x = cx - ww
                if x >= 0 and x + 2 * ww <= 320 and j % 2 == 0:
                    c.paint_rgb(x, y + cy + j * 2, a, a)
    else:
        for i in range(70):
            x, yy = int(rng.integers(2, 316)), int(rng.integers(12, H - 16))
            if (i + f) % 8 != 0:
                a = np.array([[(255, 244, 214) if i % 6 == 0 else (120, 118, 190)]], np.uint8)
                c.paint_rgb(x, y + yy, a, a)
        for j in range(-7, 8):                                       # the moon, broken by ripples
            hw = int(math.sqrt(max(56 - j * j, 0))) + int(1.5 * math.sin(j * 1.7 + f * .785))
            if hw > 0 and (j + 8) % 4:
                a = np.full((1, 2 * hw, 3), (255, 243, 208), np.uint8)
                c.paint_rgb(286 - hw, y + 26 + j, a, a)
    for j in range(8, H - 14, 7):                                     # glints
        for i in range(6):
            x = int((i * 57 + j * 23 + (f if j % 2 else -f) * 2) % 330) - 8
            c.rect(x, y + j, 7 + (i + j) % 6, 1, "sky2" if day else "blue", .9 if day else .5, lit=0)
    # kites flown by visitors
    slots = [(120, 48), (200, 16), (40, 18), (280, 50), (200, 82), (120, 84), (40, 50), (120, 14), (200, 49), (40, 83)]
    for i, kt in enumerate(flown[-10:]):
        x, yy = slots[i]
        b = [0, 1, 1, 0, 0, -1, -1, 0][(f + i * 3) % 8]
        a = kt["kite"]
        kite(c, x, y + yy + b, 8, a, SECOND[a], i % 5, lit=-1)
        name = "@" + kt["user"]
        name = name if font.text_width(name) <= 64 else name[:11] + ".."
        w = font.text_width(name)
        nx = min(max(x - w // 2, 4), 316 - w)
        c.rect(nx - 2, y + yy + 13, w + 4, 11, "ink!")
        c.text(nx, y + yy + 15, name, "cream")
    if not flown:
        kite(c, 160, y + 40 + [0, 0, 1, 1, 0, 0, -1, -1][f % 8], 16, "red", "gold", 4, lit=-1)
        c.curve((160, y + 62), (164, y + 72), (160, y + 80), "cream")
    # lotus and stone edge
    c.rect(0, y, 320, 3, "stone", .3)
    c.rect(0, y + 3, 320, 2, "ink", .3)
    for k, (x, yy) in enumerate(((18, H - 14), (300, H - 28), (272, H - 34))):
        b = (f + k * 3) % 8 in (2, 3, 4)
        c.disc(x, y + yy + 3, 8, "leaf", .45, .5, ry=2)
        c.disc(x, y + yy + 2, 7, "leaf", .58, ry=1)
        for dx, h, s in ((-3, 3, .6), (3, 3, .55), (-1, 5, .8), (1, 5, .7), (0, 6, .9)):
            c.rect(x + dx, y + yy - h + b, 2, h, "plum", s, lit=-1)
        c.px(x, y + yy - 1 + b, "gold!")
    c.rect(38, y + H - 18, 244, 14, "ink!")
    c.rect(40, y + H - 18, 240, 1, "gold", .6)
    msg = "You reached the water. Say hello before you go." if flown else "One kite so far. Yours could be next."
    c.text(160, y + H - 14, msg, "cream", "c")


def draw_well(c, f, day, cfg, data, flown):
    FR[0] = f
    head(c, f, day)
    for name, fn in (("auteur", auteur), ("daddy", daddy), ("genius", genius)):
        p = cfg[name]
        if p.get("reveal", True):
            fn(c, f, day, p)
        else:
            nxt = {"auteur": 152, "genius": 122}[name]
            locked(c, Y[name], nxt, {"auteur": "FLOOR 1", "genius": "FLOOR 4"}[name])
    merged(c, f, day)
    tools1(c, f, day)
    tools2(c, f, day)
    doki(c, f, day)
    lamps(c, f, day, data)
    shelf(c, f, day)
    kites_row(c, f, day)
    pool(c, f, day, flown)
