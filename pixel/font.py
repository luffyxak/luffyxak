"""An original proportional pixel font (cap height 7) and a block display face.

Every glyph was drawn for this profile, so there is no font licence to carry.
Rows are separated by "/"; "#" is ink. Letters with descenders use 9 rows.
"""
import numpy as np

_S = {
"A": ".##./#..#/#..#/####/#..#/#..#/#..#", "B": "###./#..#/#..#/###./#..#/#..#/###.",
"C": ".##./#..#/#.../#.../#.../#..#/.##.", "D": "###./#..#/#..#/#..#/#..#/#..#/###.",
"E": "####/#.../#.../###./#.../#.../####", "F": "####/#.../#.../###./#.../#.../#...",
"G": ".##./#..#/#.../#.##/#..#/#..#/.###", "H": "#..#/#..#/#..#/####/#..#/#..#/#..#",
"I": "###/.#./.#./.#./.#./.#./###", "J": "..##/...#/...#/...#/...#/#..#/.##.",
"K": "#..#/#..#/#.#./##../#.#./#..#/#..#", "L": "#.../#.../#.../#.../#.../#.../####",
"M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#", "N": "#...#/##..#/#.#.#/#.#.#/#..##/#...#/#...#",
"O": ".##./#..#/#..#/#..#/#..#/#..#/.##.", "P": "###./#..#/#..#/###./#.../#.../#...",
"Q": ".##./#..#/#..#/#..#/#..#/#.##/.###", "R": "###./#..#/#..#/###./#.#./#..#/#..#",
"S": ".###/#.../#.../.##./...#/...#/###.", "T": "#####/..#../..#../..#../..#../..#../..#..",
"U": "#..#/#..#/#..#/#..#/#..#/#..#/.##.", "V": "#...#/#...#/#...#/#...#/.#.#./.#.#./..#..",
"W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#", "X": "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
"Y": "#...#/#...#/.#.#./..#../..#../..#../..#..", "Z": "####/...#/..#./.#../#.../#.../####",
"a": "..../..../.##./...#/.###/#..#/.###", "b": "#.../#.../###./#..#/#..#/#..#/###.",
"c": ".../.../.##/#../#../#../.##", "d": "...#/...#/.###/#..#/#..#/#..#/.###",
"e": "..../..../.##./#..#/####/#.../.###", "f": ".##/#../###/#../#../#../#..",
"g": "..../..../.###/#..#/#..#/#..#/.###/...#/.##.", "h": "#.../#.../###./#..#/#..#/#..#/#..#",
"i": "#/./#/#/#/#/#", "j": ".#/../.#/.#/.#/.#/.#/.#/#.",
"k": "#.../#.../#..#/#.#./##../#.#./#..#", "l": "#./#./#./#./#./#./.#",
"m": "...../...../####./#.#.#/#.#.#/#.#.#/#.#.#", "n": "..../..../###./#..#/#..#/#..#/#..#",
"o": "..../..../.##./#..#/#..#/#..#/.##.", "p": "..../..../###./#..#/#..#/#..#/###./#.../#...",
"q": "..../..../.###/#..#/#..#/#..#/.###/...#/...#", "r": ".../.../#.#/##./#../#../#..",
"s": "..../..../.###/#.../.##./...#/###.", "t": "#../#../###/#../#../#../.##",
"u": "..../..../#..#/#..#/#..#/#..#/.###", "v": "...../...../#...#/#...#/.#.#./.#.#./..#..",
"w": "...../...../#...#/#.#.#/#.#.#/#.#.#/.#.#.", "x": ".../.../#.#/#.#/.#./#.#/#.#",
"y": "..../..../#..#/#..#/#..#/#..#/.###/...#/.##.", "z": "..../..../####/..#./.#../#.../####",
"0": ".##./#..#/#..#/#..#/#..#/#..#/.##.", "1": ".#./##./.#./.#./.#./.#./###",
"2": ".##./#..#/...#/..#./.#../#.../####", "3": "###./...#/...#/.##./...#/...#/###.",
"4": "#..#/#..#/#..#/####/...#/...#/...#", "5": "####/#.../#.../###./...#/...#/###.",
"6": ".##./#.../#.../###./#..#/#..#/.##.", "7": "####/...#/...#/..#./..#./.#../.#..",
"8": ".##./#..#/#..#/.##./#..#/#..#/.##.", "9": ".##./#..#/#..#/.###/...#/...#/.##.",
".": "././././././#", ",": "../../../../../.#/.#/#.", ":": "././#/././#/.", "'": "#/#/./././.",
"-": ".../.../.../###/.../.../...", "+": "...../..#../..#../#####/..#../..#../.....",
"/": "..#/..#/.#./.#./.#./#../#..", "%": "#...#/#..#./...#./..#../.#.../.#..#/#...#",
"#": ".#.#./.#.#./#####/.#.#./#####/.#.#./.#.#.", "@": ".###./#...#/#.###/#.#.#/#.###/#..../.###.",
"!": "#/#/#/#/#/./#", "?": "##./..#/..#/.#./.#./.../.#.", "&": ".##../#..#./#..#./.##../#.#.#/#..#./.##.#",
"(": ".#/#./#./#./#./#./.#", ")": "#./.#/.#/.#/.#/.#/#.", "_": "..../..../..../..../..../..../####",
">": "#.../.#../..#./...#/..#./.#../#...", "=": ".../.../###/.../###/.../...", "*": ".../#.#/.#./#.#/.../.../...",
" ": "../../../../../../..",
}
GLYPH = {}
for ch, s in _S.items():
    rows = s.split("/")
    w = max(len(r) for r in rows)
    GLYPH[ch] = np.array([[c == "#" for c in r.ljust(w, ".")] for r in rows], bool)


def text_mask(s, track=1):
    parts = [GLYPH.get(c, GLYPH["?"]) for c in s]
    w = sum(p.shape[1] + track for p in parts) - track if parts else 0
    m = np.zeros((9, max(w, 1)), bool)
    x = 0
    for p in parts:
        m[: p.shape[0], x: x + p.shape[1]] |= p
        x += p.shape[1] + track
    return m


def text_width(s, track=1):
    return sum(GLYPH.get(c, GLYPH["?"]).shape[1] + track for c in s) - track


def wrap(s, width, track=1):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if cur and text_width(t, track) > width:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


# ---------------------------------------------------------------- block display face
def _diag(m, x0, y0, x1, y1, t):
    n = abs(y1 - y0)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / max(n, 1)
        y = y0 + (1 if y1 > y0 else -1) * i
        xi = int(round(x))
        m[y, max(xi, 0): xi + t] = True


def block(ch, w, h, t):
    """One capital or digit, w x h pixels with a stroke of t."""
    if ch == " ":
        return np.zeros((h, max(w // 2, 2)), bool)
    if ch in ".-":
        m = np.zeros((h, t if ch == "." else w // 2), bool)
        if ch == ".":
            m[h - t:, :] = True
        else:
            m[(h - t) // 2: (h - t) // 2 + t, :] = True
        return m
    if ch in "MW":
        w += t + (t % 2)
    if ch == "I":
        w = t
    m = np.zeros((h, w), bool)
    mid = (h - t) // 2
    L = lambda a=0, b=h: m.__setitem__((slice(a, b), slice(0, t)), True)
    R = lambda a=0, b=h: m.__setitem__((slice(a, b), slice(w - t, w)), True)
    T = lambda: m.__setitem__((slice(0, t), slice(0, w)), True)
    B = lambda: m.__setitem__((slice(h - t, h), slice(0, w)), True)
    C = lambda a=0, b=w: m.__setitem__((slice(mid, mid + t), slice(a, b)), True)
    cut = max(t // 2, 1)
    chop = []
    if ch == "A": L(); R(); T(); C(); chop = ["tl", "tr"]
    elif ch == "B": L(); R(); T(); B(); C(); m[mid + t // 2, w - cut:] = False; chop = ["tr", "br"]
    elif ch == "C": L(); T(); B(); chop = ["tl", "bl"]
    elif ch == "D": L(); R(); T(); B(); chop = ["tr", "br"]
    elif ch == "E": L(); T(); B(); C(0, w - t // 2 - 1)
    elif ch == "F": L(); T(); C(0, w - t // 2 - 1)
    elif ch == "G": L(); T(); B(); R(mid); C(w // 2, w); chop = ["tl", "bl", "br"]
    elif ch == "H": L(); R(); C()
    elif ch == "I": L()
    elif ch == "J": R(); B(); L(h - t - t, h); chop = ["bl", "br"]
    elif ch == "K":
        L(); _diag(m, w - t, 0, t // 2, mid, t); _diag(m, t // 2, mid + t - 1, w - t, h - 1, t)
        m[mid: mid + t, 0: t + t // 2] = True
    elif ch == "L": L(); B()
    elif ch == "M":
        L(); R(); c = w // 2 - t // 2
        d = h // 2
        for i in range(d):
            x = int(round((c) * i / d)); m[i: i + t, x: x + t] = True; m[i: i + t, w - t - x: w - x] = True
    elif ch == "N": L(); R(); _diag(m, 0, 0, w - t, h - 1, t)
    elif ch == "O": L(); R(); T(); B(); chop = ["tl", "tr", "bl", "br"]
    elif ch == "P": L(); R(0, mid + t); T(); C(); chop = ["tr", "mr"]
    elif ch == "Q": L(); R(); T(); B(); chop = ["tl", "tr", "bl"]; m[h - 2 * t: h - t, w // 2: w // 2 + t] = True
    elif ch == "R": L(); R(0, mid + t); T(); C(); _diag(m, w // 2 - t // 2, mid + t - 1, w - t, h - 1, t); chop = ["tr", "mr"]
    elif ch == "S": T(); B(); C(); L(0, mid + t); R(mid, h); chop = ["tl", "br", "ml", "mr2"]
    elif ch == "T": T(); m[:, (w - t) // 2: (w - t) // 2 + t] = True
    elif ch == "U": L(); R(); B(); chop = ["bl", "br"]
    elif ch == "V": _diag(m, 0, 0, (w - t) // 2, h - 1, t); _diag(m, w - t, 0, (w - t) // 2, h - 1, t)
    elif ch == "W":
        L(); R(); B(); c = (w - t) // 2; m[h // 3:, c: c + t] = True; chop = ["bl", "br"]
    elif ch == "X": _diag(m, 0, 0, w - t, h - 1, t); _diag(m, w - t, 0, 0, h - 1, t)
    elif ch == "Y":
        _diag(m, 0, 0, (w - t) // 2, mid + t // 2, t); _diag(m, w - t, 0, (w - t) // 2, mid + t // 2, t)
        m[mid + t // 2:, (w - t) // 2: (w - t) // 2 + t] = True
    elif ch == "Z": T(); B(); _diag(m, w - t, t, 0, h - t - 1, t)
    elif ch == "0": L(); R(); T(); B(); chop = ["tl", "tr", "bl", "br"]
    elif ch == "1": m[:, (w - t) // 2: (w - t) // 2 + t] = True; B(); m[t: 2 * t, (w - t) // 2 - t: (w - t) // 2] = True
    elif ch == "2": T(); B(); C(); R(0, mid + t); L(mid, h); chop = ["tr", "ml2"]
    elif ch == "3": T(); B(); C(w // 3, w); R(); chop = ["tr", "br"]
    elif ch == "4": L(0, mid + t); R(); C()
    elif ch == "5": T(); B(); C(); L(0, mid + t); R(mid, h); chop = ["br", "mr2"]
    elif ch == "6": T(); B(); C(); L(); R(mid, h); chop = ["tl", "bl", "br", "mr2"]
    elif ch == "7": T(); R(); chop = []
    elif ch == "8": L(); R(); T(); B(); C(); chop = ["tl", "tr", "bl", "br"]
    elif ch == "9": T(); B(); C(); R(); L(0, mid + t); chop = ["tl", "tr", "br", "ml"]
    for c in chop:
        for i in range(cut):
            k = cut - i
            if c == "tl": m[i, :k] = False
            if c == "tr": m[i, w - k:] = False
            if c == "bl": m[h - 1 - i, :k] = False
            if c == "br": m[h - 1 - i, w - k:] = False
            if c == "mr": m[mid + t - 1 - i, w - k:] = False
            if c == "ml": m[mid + t - 1 - i, :k] = False
            if c == "mr2": m[mid + i, w - k:] = False
            if c == "ml2": m[mid + i, :k] = False
    return m


def block_mask(s, w=8, h=11, t=2, track=2):
    parts = [block(c, w, h, t) for c in s]
    out = np.zeros((h, sum(p.shape[1] + track for p in parts) - track), bool)
    x = 0
    for p in parts:
        out[:, x: x + p.shape[1]] = p
        x += p.shape[1] + track
    return out
