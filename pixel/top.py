"""The top of the world: sky, kites, rooftops and the street of signs."""
import math

import numpy as np

import font
from engine import BAYER, rgb

DAY_SKY = ["#2f7fc4", "#4b98d6", "#74b5e6", "#a5d3ef", "#d3e8ea", "#fbe6c6", "#ffd19c"]
NIGHT_SKY = ["#080a22", "#0e1236", "#191b50", "#2b2467", "#4a2d75", "#7b3b78", "#b9566c"]


def gradient(w, h, stops, steps=22, bend=1.0, flip=False):
    """A dithered sky with a fixed number of colours."""
    cols = np.array([rgb(s) for s in stops], np.float32)
    lv = np.linspace(0, len(stops) - 1, steps)
    i = np.minimum(lv.astype(int), len(stops) - 2)
    ramp = cols[i] + (cols[i + 1] - cols[i]) * (lv - i)[:, None]
    y = (np.arange(h) + 0.5) / h
    y = (1 - y if flip else y) ** bend * (steps - 1)
    bay = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    k = np.clip(np.floor(y[:, None] + bay), 0, steps - 1).astype(int)
    return ramp[k].round().astype(np.uint8)


KITE_COL = {"red": ("red", .82, .55), "blue": ("blue", .72, .45), "gold": ("gold", .72, .5), "green": ("green", .7, .45),
            "plum": ("plum", .72, .45), "white": ("white", .8, .6), "teal": ("water", .7, .45), "sky": ("sky2", .7, .45)}


def kite(c, x, y, s, a, b, style=0, lit=1.0):
    """A patang, the diamond fighter kite of Uttarayan. s is half its height."""
    ma, mb = KITE_COL[a], KITE_COL[b]
    for dy in range(-s, s + 1):
        w = s - abs(dy)
        for dx in range(-w, w + 1):
            edge = abs(dx) + abs(dy) == s
            if style == 0:
                m = ma if dy < 0 else mb
            elif style == 1:
                m = ma if (dx < 0) == (dy < 0) else mb
            elif style == 2:
                m = mb if abs(dx) + abs(dy) <= s // 2 else ma
            elif style == 3:
                m = mb if abs(dy + s // 4) <= max(s // 6, 1) else ma
            else:
                m = mb if dx * dx + dy * dy <= (s * .42) ** 2 else ma
            sh = m[1] if dx <= 0 else m[1] - .12
            if edge:
                sh = m[2] - .1 if dy > 0 or dx > 0 else m[1] + .08
            c.px(x + dx, y + dy, m[0], sh, lit)
    if s >= 5:                                   # spine and bow
        for dy in range(-s + 1, s):
            c.px(x, y + dy, "wood", .3, lit)
        for dx in range(-s + 1, s):
            c.px(x + dx, y + int((dx / s) ** 2 * s * .42) - int(s * .42), "wood", .3, lit)
    t = max(s // 3, 1)                           # paper tail
    for j in range(t + 1):
        c.rect(x - j, y + s + 1 + j, 2 * j + 1, 1, mb[0], mb[2], lit=lit)


def lantern(c, x, y, r=3, day=False):
    """A tukkal, the paper lantern sent up the kite line after dark."""
    if day:
        return
    c.rect(x - r + 1, y - r, 2 * r - 1, 1, "fire3")
    c.rect(x - r, y - r + 1, 2 * r + 1, 2 * r - 1, "fire2")
    c.rect(x - r + 1, y - r + 2, 2 * r - 1, 2 * r - 3, "fire1")
    c.rect(x - r + 1, y + r, 2 * r - 1, 1, "fire3")
    c.light(x, y, r * 7, .5, 0)


def cloud(c, x, y, puffs, day):
    m = np.zeros((40, 120), bool)
    for dx, dy, r in puffs:
        yy, xx = np.mgrid[0:40, 0:120]
        m |= (xx - dx) ** 2 + ((yy - dy) * 1.25) ** 2 <= r * r
    base = max(np.nonzero(m)[0]) if m.any() else 0
    m[int(base) - 2:, :] = False
    up = np.zeros_like(m)
    up[2:, :] = m[:-2, :]
    lit = m & ~up
    d = [(255, 255, 255), (236, 246, 250), (205, 226, 240)] if day else [(74, 66, 128), (52, 50, 108), (38, 38, 90)]
    a = np.zeros((40, 120, 3), np.uint8)
    a[m] = d[1]
    a[lit] = d[0]
    low = np.zeros_like(m)
    low[int(base) - 5:, :] = True
    a[m & low] = d[2]
    h, w = m.shape
    w2 = min(w, c.w - x)
    c.paint_rgb(x, y, a[:, :w2], a[:, :w2], m[:, :w2])


AK = [
    "........lllll.........",
    "......llBBBBBll.......",
    ".....lBBBBBBBBBl......",
    ".....BBBBBBBBBBB......",
    ".....bbbbbbbbbbb......",
    ".....HhHHHHhHHHHh.....",
    ".....HSSHSSSHSHHh.....",
    ".....hSSSSSSSSHHh.....",
    ".....SSoSSSoSSsHh.....",
    "......SSSSSSSSsh......",
    "......SSSssSSs........",
    "S......sSSSSs.........",
    "SS...wWWsssWWWw.......",
    "SWw.wWWWDWDWWWWw......",
    ".WWwWWWWDWDWWWWWw.....",
    "..WWWWWWDWDWWWWWWw....",
    "...wWWWWWWWWWWwWWw....",
    "....wwWWWWWWWWwwWW....",
    ".....wWWWWWWWWw.WWw...",
    ".....wWWWWWWWWw.wWw...",
    ".....wWWWWWWWWwRRWw...",
    ".....wWWWWWWWWwRYSS...",
    ".....wwWWWWWWwwRYSs...",
    "......wwwwwwwwwRRR....",
    "......LLLLLLLLL.......",
    "......LLLLLLLLl.......",
    "......LLLllLLLl.......",
    "......LLLl.LLLl.......",
    ".......SSs.SSs........",
    ".......SSs.SSs........",
    ".......SSs.SSs........",
    "......WWWK.WWWK.......",
    ".....WWKKK.WKKKK......",
    ".....wwwww.wwwwww.....",
]
AK_KEY = {"l": ("sky2", .95), "B": ("sky2", .78), "b": ("sky2", .55), "H": ("blue", .5), "h": ("blue", .3),
          "S": ("skin", .82), "s": ("skin", .58), "o": ("ink!", 0), "W": ("white", .9), "w": ("white", .55),
          "D": ("blue", .6), "R": ("red", .6), "Y": ("gold", .75), "L": ("sky2", .75), "K": ("blue", .6)}


def window(c, x, y, w, h, on, arch=True, frame=("wood", .35)):
    c.rect(x - 1, y - 1, w + 2, h + 2, *frame)
    if arch:
        c.px(x - 1, y - 1, *frame)
    c.rect(x, y, w, h, "ink", .2)
    if on:
        c.rect(x, y, w, h, "fire2")
        c.rect(x, y + h // 2, w, h - h // 2, "fire3")
        c.light(x + w / 2, y + h / 2, 16, .34, 0)
    else:
        c.rect(x, y, w, h, "blue", .25)
        c.px(x, y, "sky2", .8)
        c.px(x + 1, y, "sky2", .8)
    if w >= 5:
        c.rect(x + w // 2, y, 1, h, *frame)


def balcony(c, x, y, w, tone=.5):
    """A carved wooden jharokha rail with brackets."""
    c.rect(x, y, w, 2, "wood", tone + .2)
    for i in range(x + 1, x + w - 1, 3):
        c.rect(i, y + 2, 1, 5, "wood", tone + .05)
        c.px(i + 1, y + 4, "wood", tone - .1)
    c.rect(x, y + 7, w, 2, "wood", tone + .08)
    c.rect(x, y + 9, w, 1, "wood", tone - .25)
    for i in range(x + 4, x + w - 5, 12):
        c.poly([(i, y + 10), (i + 5, y + 10), (i + 1, y + 15), (i, y + 15)], "wood", tone - .08)


def chhatri(c, x, y, w, mat="stone", sh=.62):
    """A small domed rooftop pavilion."""
    r = w // 2
    c.disc(x + r, y, r - 1, mat, sh, .6)
    c.rect(x, y + 1, w + 1, 14, mat, 0)
    c.rect(x + 2, y + 1, w - 3, 14, "deep", .16)
    for i in (x + 2, x + r, x + w - 3):
        c.rect(i, y + 1, 2, 13, mat, sh)
        c.px(i + 1, y + 2, mat, sh - .2)
    c.rect(x - 1, y, w + 3, 2, mat, sh + .16)
    c.rect(x - 1, y + 2, w + 3, 1, mat, sh - .22)
    c.rect(x - 1, y + 14, w + 3, 2, mat, sh + .08)
    for i, r2 in enumerate((1, 2, 1, 1)):
        c.rect(x + r - r2 // 2, y - r - i - 1, r2, 1, "gold", .75)


def skyline(c, y0, day):
    """Far rooftops, painted in haze."""
    rng = np.random.default_rng(7)
    tones = [((236, 205, 178), (62, 42, 104)), ((206, 170, 158), (42, 32, 84)), ((168, 134, 142), (27, 23, 62))]
    for k, (d, n) in enumerate(tones):
        top = np.full(320, y0 + k * 7 + 4)
        x = -4
        while x < 320:
            w = int(rng.integers(10, 26))
            h = int(rng.integers(2, 13))
            kind = rng.integers(0, 5)
            for i in range(max(x, 0), min(x + w, 320)):
                f = i - x
                t = h
                if kind == 0:                                    # dome
                    u = (f - w / 2) / (w / 2)
                    t = h + int(max(0, 1 - u * u) ** .5 * w * .38)
                    if abs(f - w // 2) < 1:
                        t += 4
                elif kind == 1 and w > 14 and f in (2, 3, 4, w - 5, w - 4, w - 3):  # twin minarets
                    t = h + 13 - (f in (2, 4, w - 5, w - 3)) * 2
                elif kind == 2 and f > w - 6:
                    t = h + 4
                top[i] = min(top[i], y0 + k * 7 + 4 - t)
            x += w
        m = np.zeros((60, 320), bool)
        for i in range(320):
            m[max(int(top[i]) - y0 + 30, 0):, i] = True
        a = np.zeros((60, 320, 3), np.uint8)
        a[:] = d if day else n
        lights = rng.random((60, 320)) < .012
        lights &= m
        lights[:-1] &= m[:-1]
        if not day:
            a[lights] = (255, 190, 96)
        else:
            a[lights] = tuple(int(v * .86) for v in d)
        c.paint_rgb(0, y0 - 30, a, a, m)


def tree(c, x, y, s, seed=0):
    rng = np.random.default_rng(seed)
    c.rect(x - 1, y, 3, s, "wood", .3)
    for _ in range(14):
        a, r = rng.random() * 6.28, rng.random() * s * .8
        c.disc(x + math.cos(a) * r, y - s * .2 + math.sin(a) * r * .6, s * .38, "leaf", .3 + .12 * rng.random(), .7)
    for _ in range(9):
        a, r = rng.random() * 6.28, rng.random() * s * .6
        c.disc(x - 1 + math.cos(a) * r, y - s * .45 + math.sin(a) * r * .5, s * .22, "leaf", .55 + .12 * rng.random(), .7)


def facade(c, x, w, roof, base, mat, tone, seed, night):
    """The upper wall of one pol house: plaster, timber beams, carved balcony, windows."""
    rng = np.random.default_rng(seed)
    c.rect(x, roof, w, base - roof, mat, tone)
    for _ in range(w * (base - roof) // 60):       # worn plaster
        i, j = int(rng.integers(x + 1, x + w - 4)), int(rng.integers(roof + 5, base - 2))
        c.rect(i, j, int(rng.integers(1, 4)), 1, mat, tone - .1)
    c.rect(x - 1, roof - 2, w + 2, 2, mat, tone + .22)           # parapet
    c.rect(x - 1, roof, w + 2, 1, mat, tone - .28)
    for i in range(x + 1, x + w - 2, 5):
        c.rect(i, roof - 5, 3, 3, mat, tone + .1)
        c.px(i + 2, roof - 4, mat, tone - .1)
    c.rect(x, roof, 1, base - roof, mat, tone + .12)
    c.rect(x + w - 2, roof, 2, base - roof, mat, tone - .18)


def draw_top(c, f, day, n=8):
    """y 0..214. f is the frame number."""
    night = not day
    H = 150
    c.paint_rgb(0, 0, gradient(320, 170, DAY_SKY), gradient(320, 170, NIGHT_SKY))
    if day:                                                       # sun
        yy, xx = np.mgrid[0:70, 0:70]
        d = np.hypot(xx - 35, yy - 35)
        a = np.zeros((70, 70, 3), np.uint8)
        bay = np.tile(BAYER, (18, 18))[:70, :70]
        halo = (d < 33) & (((33 - d) / 22) > bay)
        a[halo] = (255, 236, 196)
        a[d < 13] = (255, 247, 214)
        a[(d < 13) & (xx + yy > 78)] = (255, 226, 160)
        c.paint_rgb(166, 78, a, a, halo | (d < 13))
    else:
        rng = np.random.default_rng(3)
        for i in range(120):
            x, y = int(rng.integers(0, 320)), int(rng.integers(0, 96))
            tw = rng.integers(0, 24)
            if y < 13 and x < 230 or 82 < y < 104 and x < 150 or tw < 8 and tw == f:
                continue
            v = (255, 246, 220) if i % 5 == 0 else (142, 140, 204) if i % 2 else (96, 92, 164)
            a = np.array([[v]], np.uint8)
            c.paint_rgb(x, y, a, a)
            if i % 23 == 0 and x > 1 and x < 318 and y > 1:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a2 = np.array([[(120, 116, 184)]], np.uint8)
                    c.paint_rgb(x + dx, y + dy, a2, a2)
        yy, xx = np.mgrid[0:50, 0:50]                             # moon
        d = np.hypot(xx - 25, yy - 25)
        a = np.zeros((50, 50, 3), np.uint8)
        bay = np.tile(BAYER, (13, 13))[:50, :50]
        halo = (d < 24) & (((24 - d) / 26) > bay)
        a[halo] = (64, 56, 124)
        a[d < 11] = (255, 243, 208)
        for cx, cy, r in ((21, 22, 3), (28, 29, 4), (30, 20, 2)):
            a[np.hypot(xx - cx, yy - cy) < r] = (232, 212, 176)
        c.paint_rgb(172, 82, a, a, halo | (d < 11))
    cloud(c, 196, 60, [(14, 18, 9), (26, 14, 12), (40, 18, 9), (52, 20, 6)], day)
    cloud(c, 262, 84, [(10, 18, 7), (22, 15, 10), (36, 18, 8)], day)
    skyline(c, 118, day)

    # far kites
    for i, (x, y, s, a, b, st) in enumerate(((301, 40, 9, "blue", "white", 1), (178, 24, 7, "green", "gold", 0),
                                             (204, 66, 5, "plum", "white", 2), (274, 13, 4, "teal", "white", 1))):
        g = [0, 0, 1, 1, 0, 0, -1, -1][(f + i * 3) % 8]
        h = [0, 1, 1, 0, 0, -1, -1, 0][(f + i * 2) % 8]
        if s > 4:
            c.curve((x + g, y + h + s), (x + 14 - i * 5, y + s + 22), (x + (12, -14, 6)[i % 3], 140), "cream2", dash=3)
        kite(c, x + g, y + h, s, a, b, st)
        if night and s > 5:
            lantern(c, x + g + 3 - i, y + h + s + 8, 1)

    # houses, left to right: (x, w, roof, material, tone)
    tree(c, 6, 126, 15, 2)
    tree(c, 158, 128, 17, 5)
    base = 176
    facade(c, 0, 80, 137, base, "stone", .62, 1, night)
    facade(c, 80, 80, 128, base, "sky2", .6, 2, night)
    facade(c, 160, 80, 141, base, "leaf", .66, 3, night)
    facade(c, 240, 80, 120, base, "red", .66, 4, night)

    # house 1: washing line and water tank
    c.rect(6, 119, 16, 13, "ink", .5)
    c.rect(6, 119, 16, 2, "metal", .5)
    c.rect(8, 121, 2, 10, "metal", .35)
    c.rect(34, 116, 1, 17, "wood", .4)
    c.rect(72, 116, 1, 17, "wood", .4)
    c.curve((34, 117), (53, 122), (72, 117), "ink", .6)
    sway = [0, 0, 1, 1, 0, 0, -1, -1][f % 8]
    for i, (m, s) in enumerate((("red", .7), ("white", .8), ("gold", .7), ("blue", .6))):
        x0 = 38 + i * 8
        c.rect(x0, 119, 6, 5, m, s)
        c.rect(x0 + (sway if i % 2 else 0), 124, 6, 4, m, s - .1)
    # house 2: chhatri
    chhatri(c, 112, 110, 22)
    c.rect(90, 113, 1, 11, "metal", .4)
    for i in range(3):
        c.rect(86 + i, 113 + i * 2, 9 - 2 * i, 1, "metal", .55)
    # house 3: potted plants and a cat
    for x0, s in ((166, 3), (175, 2), (228, 3)):
        c.rect(x0, 132, 5, 4, "red", .45)
        c.rect(x0 - 1, 131, 7, 1, "red", .6)
        c.disc(x0 + 2, 128, s, "leaf", .5, .8)
    cat = [".o...o", ".ooooo", ".ooooo", "..ooo.", ".oooo.", "oooooo", "oooooo"]
    c.sprite(204, 129, cat, {"o": ("ink", .2)})
    c.px(206, 130, "gold!" if night else "leaf", .8)
    c.px(208, 130, "gold!" if night else "leaf", .8)
    tail = [0, 0, 0, 1, 2, 2, 1, 0][f % 8]
    for i, dx in enumerate((0, 1, 1, 0)):
        c.px(210 + dx, 135 - i - (tail > 0 and i > 1), "ink", .2)

    # upper storeys
    for x0, y0, w0 in ((8, 143, 64), (88, 136, 64), (168, 147, 64), (248, 128, 64)):
        k = x0 // 80
        room = 176 - y0
        if room > 34:
            for i in range(4):
                window(c, x0 + 6 + i * 15, y0 + 1, 7, 10, (i + k) % 3 != 1 and night)
            balcony(c, x0, y0 + 14, w0)
        else:
            for i in range(4):
                window(c, x0 + 6 + i * 15, y0, 7, 9, (i + k) % 3 != 0 and night)
            balcony(c, x0, y0 + 12, w0)

    # AK on the tall roof, with a laptop, a reel and the big kite
    bob = [0, 0, 1, 1, 1, 1, 0, 0][f % 8]
    o = np.array([[ch != "." for ch in r] for r in AK])
    o = np.pad(o, 1)
    c.mask(o | np.roll(o, 1, 0) | np.roll(o, -1, 0) | np.roll(o, 1, 1) | np.roll(o, -1, 1), 269, 83, "ink!")
    c.sprite(270, 84, AK, AK_KEY)
    kx, ky = 236, 34 + bob
    kite_line = ((270, 95), (252, 78), (kx, ky + 5))
    c.curve(*kite_line, "cream" if day else "cream2")
    kite(c, kx, ky, 17, "red", "gold", 4)
    if night:
        for i, t in enumerate((.18, .36, .54, .72)):
            p0, p1, p2 = kite_line
            lx = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0]
            ly = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]
            lantern(c, int(lx), int(ly) + 3, 2)
    # laptop on a crate
    c.rect(297, 108, 16, 9, "wood", .45)
    c.rect(297, 108, 16, 1, "wood", .7)
    c.rect(303, 109, 1, 8, "wood", .3)
    c.rect(299, 99, 12, 8, "metal", .3)
    c.rect(300, 100, 10, 6, "scr1")
    c.rect(301, 101, 4, 1, "scrgreen")
    c.rect(301, 103, 7 if f % 4 < 2 else 5, 1, "scr3")
    c.rect(298, 107, 14, 1, "metal", .75)
    c.light(305, 103, 26, .34, 0)
    c.light(276, 100, 26, .3, 0)

    # the name
    for j, word in enumerate(("AKSHAY", "MENPARA")):
        m = font.block_mask(word, 18, 26, 5, 3)
        x, y = 13, 18 + j * 31
        for e in range(4, 0, -1):
            c.mask(m, x + e, y + e, "red" if e < 4 else "ink", .22 if e < 4 else .1, lit=0)
        o = np.pad(m, 1)
        o = o | np.roll(o, 1, 0) | np.roll(o, -1, 0) | np.roll(o, 1, 1) | np.roll(o, -1, 1)
        c.mask(o, x - 1, y - 1, "ink!")
        hh = m.shape[0]
        for a0, a1, col in ((0, 9, "cream"), (9, 18, "gold!"), (18, 26, "amber!")):
            band = np.zeros_like(m)
            band[a0:a1] = m[a0:a1]
            c.mask(band, x, y, col)
        for yy2, col in ((9, "cream"), (18, "gold!")):            # dithered seams
            row = np.zeros_like(m)
            row[yy2, ::2] = m[yy2, ::2]
            c.mask(row, x, y, col)
        top = m & ~np.vstack([np.zeros((1, m.shape[1]), bool), m[:-1]])
        c.mask(top, x, y, "star")
    c.text(14, 5, "AI agents and developer tools. Ahmedabad, India.", "cream")
    c.text(14, 85, "I build agents, creative software", "skytext")
    c.text(14, 95, "and small, fast systems.", "skytext")
    return c


SIGNS = ["WEBSITE", "LINKEDIN", "BOOK A CALL", "RESUME"]


def draw_street(c, f, day):
    night = not day
    y0 = 172
    hues = [("red", .5), ("blue", .45), ("green", .42), ("plum", .45)]
    for k, label in enumerate(SIGNS):
        x = k * 80
        m, s = hues[k]
        c.rect(x, y0, 80, 38, "wood", .3)                          # shop front
        c.rect(x + 1, y0 + 14, 78, 24, "wood", .38)
        c.rect(x, y0, 2, 38, "wood", .55)
        c.rect(x + 78, y0, 2, 38, "wood", .2)
        # doorway
        c.rect(x + 8, y0 + 18, 64, 20, "ink", .4)
        c.rect(x + 9, y0 + 19, 62, 19, "wood" if day else "gold", .22 if day else .42, .7)
        c.light(x + 40, y0 + 26, 34, .32, .12)
        c.rect(x + 8, y0 + 35, 64, 3, "wood", .5)
        for i in range(x + 10, x + 70, 6):
            c.px(i, y0 + 36, "wood", .3)
        # awning
        for i in range(80):
            stripe = (i // 8) % 2 == 0
            mm, ss = (m, s + .2) if stripe else ("white", .82)
            c.rect(x + i, y0 + 14, 1, 4, mm, ss)
            if i % 8 not in (0, 7):
                c.rect(x + i, y0 + 18, 1, 2, mm, ss - .14)
        # sign board
        c.rect(x + 3, y0, 74, 14, "ink!")
        c.rect(x + 4, y0 + 1, 72, 12, m, s - .1, lit=.35)
        c.rect(x + 4, y0 + 1, 72, 1, m, s + .22, lit=.35)
        c.rect(x + 4, y0 + 12, 72, 1, m, s - .25, lit=.35)
        c.text(x + 41, y0 + 4, label, "cream", "c", shadow="ink!")
        for lx in (x + 1, x + 77):                                  # lamp by each sign
            on = "fire2" if (f + k) % 4 else "fire1"
            c.rect(lx, y0 + 4, 2, 3, on if night else "gold", .8)
        c.light(x + 1, y0 + 5, 20, .4, 0)
        c.light(x + 78, y0 + 5, 20, .4, 0)
    # what each shop sells
    yb = y0 + 34
    # 1: a globe on a stand
    gx = 40
    c.disc(gx, yb - 7, 6, "water", .62, .4)
    land = [(0, -4), (1, -4), (2, -3), (-3, -2), (-2, -2), (-2, -1), (-3, -1), (1, 0), (2, 0), (3, 0), (1, 1), (2, 1), (-1, 3), (0, 3), (-2, 2)]
    shift = [0, 0, 1, 1, 2, 2, 1, 1][f % 8]
    for dx, dy in land:
        if abs(dx + shift) + abs(dy) < 8:
            c.px(gx + dx + shift, yb - 7 + dy, "leaf", .62)
    c.curve((gx - 8, yb - 8), (gx - 6, yb + 2), (gx + 5, yb), "gold", .7)
    c.rect(gx - 4, yb, 9, 1, "gold", .6)
    for bx, hh, mm in ((14, 9, "red"), (18, 11, "blue"), (22, 8, "gold"), (58, 10, "green"), (62, 8, "plum"), (66, 11, "red")):
        c.rect(bx, yb + 1 - hh, 3, hh, mm, .5)
        c.rect(bx, yb + 3 - hh, 3, 1, "gold", .8)
    # 2: two people talking
    for px, hair, cloth, flip in ((108, ("ink", .3), ("gold", .65), 0), (128, ("wood", .2), ("red", .6), 1)):
        c.rect(px, yb - 11, 6, 6, "skin", .72)
        c.rect(px - 1, yb - 13, 8, 3, *hair)
        c.rect(px - 1 if not flip else px + 5, yb - 11, 2, 4, *hair)
        c.rect(px - 2, yb - 5, 10, 7, *cloth)
        c.px(px + (4 if not flip else 1), yb - 9, "ink!")
    dots = f % 4
    c.rect(115, yb - 15, 12, 6, "cream")
    c.rect(116, yb - 9, 2, 1, "cream")
    for i in range(3):
        c.px(118 + i * 3, yb - 12, "ink!" if i < dots else "cream2")
    c.rect(116, yb - 3, 10, 5, "wood", .55)
    # 3: a telephone that rings
    ring = f % 8 in (1, 3)
    c.rect(192, yb - 4, 17, 6, "red", .55)
    c.rect(194, yb - 7, 13, 3, "red", .62)
    c.disc(200, yb - 2, 2, "cream")
    c.px(200, yb - 2, "ink!")
    hy = yb - 11 - (1 if ring else 0)
    c.rect(191, hy, 19, 2, "red", .78)
    c.rect(191, hy + 2, 5, 2, "red", .62)
    c.rect(205, hy + 2, 5, 2, "red", .62)
    if f % 8 in (1, 2, 3, 4):
        for s in (-1, 1):
            c.px(200 + s * 13, yb - 12, "gold!")
            c.px(200 + s * 14, yb - 10, "gold!")
            c.px(200 + s * 13, yb - 8, "gold!")
    c.rect(218, yb - 12, 12, 11, "cream")
    c.rect(218, yb - 12, 12, 3, "red", .55)
    for i in range(3):
        for j in range(2):
            c.rect(220 + i * 3, yb - 7 + j * 3, 2, 2, "cream2" if (i, j) != (1, 1) else "amber!")
    # 4: a page with a seal
    c.rect(270, yb - 14, 14, 16, "cream")
    c.rect(270, yb - 14, 14, 1, "star")
    c.rect(283, yb - 13, 1, 15, "cream2")
    c.rect(272, yb - 12, 5, 4, "blue", .5)
    for j, w in enumerate((5, 4)):
        c.rect(278, yb - 12 + j * 2, w, 1, "cream2")
    for j, w in enumerate((10, 8, 10, 6)):
        c.rect(272, yb - 6 + j * 2, w, 1, "cream2")
    c.disc(292, yb - 3, 3, "gold", .7)
    c.px(292, yb - 3, "gold", .95)
    c.rect(290, yb, 2, 3, "red", .5)
    c.rect(293, yb, 2, 3, "red", .5)
    # paving
    c.rect(0, y0 + 38, 320, 6, "stone", .5, .4)
    for x in range(0, 320, 16):
        c.rect(x, y0 + 38, 15, 2, "stone", .66)
        c.rect(x + 8, y0 + 41, 15, 2, "stone", .48)
