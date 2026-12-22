"""A tiny pixel-art engine: materials, lights and an SVG writer.

The painting stores two things per pixel: which material it is and how light it is.
Turning that into colour happens last, so the same painting can be lit as day or night.
"""
import numpy as np

import font

# ---------------------------------------------------------------- materials: (day ramp, night ramp), dark to light
def _h(s):
    return s.split()


MAT = {
    "stone": (_h("#33203a #4c2d44 #6f4149 #96594d #bb7a57 #d79c6a #ebbf88 #f8ddae #fff3d4"),
              _h("#0d0b20 #181336 #271c48 #402650 #683b52 #9c5549 #d3874c #f5bf6b #ffe9a8")),
    "deep": (_h("#1f1830 #2b2140 #3a2c50 #4d3a5e #64496a #7f5d74 #9c7680 #bb9690 #dbbda8"),
             _h("#0a0a18 #121228 #1c193a #2d2247 #472d50 #6b3d54 #985452 #c97a50 #f2b767")),
    "wood": (_h("#2c1826 #45242c #633431 #844835 #a5613b #c37f48 #dca05e #efc283 #fbe2b0"),
             _h("#0e0a1a #1a1128 #2b1934 #45243a #6b363b #995038 #cc7a3d #efae58 #ffe09a")),
    "leaf": (_h("#17302e #1e4636 #2a5f3c #3d7c41 #5c9a47 #86b552 #b3cd66 #dce58c #f5f7c0"),
             _h("#08111f #0c1c2b #102b37 #184040 #2a5946 #4d7547 #85944c #c6b95d #f4e08e")),
    "water": (_h("#12314f #17476a #1d6385 #2b83a0 #45a5b6 #6cc4c6 #9bdcd2 #cdf0e0 #f3fff6"),
              _h("#070d22 #0b1735 #10264d #173c66 #22597c #357c8d #5aa49a #97cbaa #e6f0c4")),
    "red": (_h("#4a1531 #761f38 #a82c3c #d2443f #ec6a4c #f79a6b #ffc79b"),
            _h("#1c0c28 #351335 #5b1a3c #8b2a3f #c04a40 #ec8350 #ffc684")),
    "blue": (_h("#172457 #1f3a86 #2a59b5 #3f80d8 #69a9ec #a0cff7 #d6edff"),
             _h("#0b0f30 #11194b #1a2b6e #274593 #4069b4 #6f98cc #b9d2dc")),
    "sky2": (_h("#28508a #3a6fae #5392cc #78b4e2 #a2d0f0 #cbe6f8 #eef8ff"),
             _h("#101a42 #182a60 #234181 #375f9f #5a86ba #90b2d0 #d3e2e2")),
    "gold": (_h("#5a2b22 #8a4a23 #bb7225 #e39c2e #f8c44c #ffe07e #fff4bd"),
             _h("#22122a #45212f #7a3c2e #b9672d #eb9d3b #ffcf66 #fff0ae")),
    "green": (_h("#123a3c #17584a #207a53 #389c58 #69bd62 #a5d97d #dff2b0"),
              _h("#081a2a #0c2b38 #124342 #1f614a #3f8455 #7fae69 #cfd893")),
    "plum": (_h("#2f1748 #4c226c #6f3595 #9450b8 #b978d3 #d9a6e6 #f3d6f7"),
             _h("#130c2e #231347 #3b1f66 #5a3387 #8353a5 #b482bd #e6c0d6")),
    "white": (_h("#5b5f86 #8288ab #a9b0ca #cdd4e4 #e6ebf3 #f7f9fc #ffffff"),
              _h("#1b1c44 #2c3063 #474f84 #6e79a4 #9ca6c1 #cfd1d3 #fff5dc")),
    "skin": (_h("#7a3a3a #a55847 #cc7f5c #e8a67b #f7c79e #ffe2c2"),
             _h("#2c1536 #50263f #84434a #bb6d53 #e39d6d #ffcf96")),
    "metal": (_h("#1f2138 #31354f #4a5069 #6b7387 #929bab #bcc4cd #e4e9eb"),
              _h("#0a0c20 #131732 #212747 #373f5f #5a627c #8a8f9c #d6cdb6")),
    "ink": (_h("#1a1226 #251a33 #322442"), _h("#07060f #0b0a18 #120f22")),
}
# flat colours ignore the light: (day, night)
FLAT = {
    "cream": ("#fff4d9", "#ffeebf"), "cream2": ("#e8c9a4", "#c9a585"), "gold!": ("#ffd35c", "#ffcb5e"),
    "amber!": ("#ff9f3d", "#ff9a3c"), "fire1": ("#fff2b0", "#fff6c4"), "fire2": ("#ffc23d", "#ffc445"),
    "fire3": ("#f2762e", "#f27a30"), "teal!": ("#7be0cf", "#6fdccb"), "pink!": ("#ff8fa3", "#ff8ba0"),
    "scr0": ("#0f1020", "#0b0c1a"), "scr1": ("#1b1d33", "#15172b"), "scr2": ("#3a3e5c", "#33375a"),
    "scr3": ("#7f86a8", "#7a81a6"), "scrblue": ("#4f7be0", "#4f7be0"), "scrblue2": ("#7ba1f2", "#7ba1f2"),
    "scrgreen": ("#4bb06b", "#46a866"), "scrpurple": ("#b583ef", "#b583ef"), "merge": ("#a672f0", "#a672f0"),
    "merge2": ("#6d3fc0", "#6636b8"), "merge3": ("#d8bcff", "#d8bcff"), "star": ("#ffffff", "#fff8dc"),
    "skytext": ("#1b2657", "#ffeebf"), "skytext2": ("#3a4a86", "#b9b2dc"), "ink!": ("#1a1226", "#07060f"), "shade": ("#241a30", "#0a0918"),
}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32

NAMES = ["", *MAT, *["!" + k for k in FLAT]]
ID = {n: i for i, n in enumerate(NAMES)}


def rgb(h):
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.mat = np.zeros((h, w), np.uint8)
        self.sh = np.zeros((h, w), np.float32)
        self.dith = np.zeros((h, w), np.float32)
        self.lit = np.ones((h, w), np.float32)      # how much lamp light a pixel takes
        self.lights = []
        self.rgb = {}                               # direct RGB areas (skies): theme -> array, mask

    # -- drawing -------------------------------------------------------------
    def _put(self, ys, xs, mat, sh, dith=0.0, lit=1.0):
        name = mat if mat in ID else "!" + mat
        self.mat[ys, xs] = ID[name]
        self.sh[ys, xs] = sh
        self.dith[ys, xs] = dith
        self.lit[ys, xs] = lit

    def rect(self, x, y, w, h, mat, sh=0.5, dith=0.0, lit=1.0):
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, self.w), min(y + h, self.h)
        if x1 > x0 and y1 > y0:
            self._put(slice(y0, y1), slice(x0, x1), mat, sh, dith, lit)

    def px(self, x, y, mat, sh=0.5, lit=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            self._put(y, x, mat, sh, 0, lit)

    def mask(self, m, x, y, mat, sh=0.5, dith=0.0, lit=1.0):
        h, w = m.shape
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, self.w), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        sub = m[y0 - y: y1 - y, x0 - x: x1 - x]
        ys, xs = np.nonzero(sub)
        s = sh[y0 - y: y1 - y, x0 - x: x1 - x][ys, xs] if isinstance(sh, np.ndarray) else sh
        self._put(ys + y0, xs + x0, mat, s, dith, lit)

    def line(self, x0, y0, x1, y1, mat, sh=0.5, lit=1.0):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for i in range(n + 1):
            f = i / max(n, 1)
            self.px(int(round(x0 + (x1 - x0) * f)), int(round(y0 + (y1 - y0) * f)), mat, sh, lit)

    def curve(self, p0, p1, p2, mat, sh=0.5, lit=1.0, dash=0):
        n = int(abs(p2[0] - p0[0]) + abs(p2[1] - p0[1])) * 2 + 2
        last = None
        k = 0
        for i in range(n + 1):
            t = i / n
            q = (int(round((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0])),
                 int(round((1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1])))
            if q != last:
                k += 1
                if not dash or k % dash:
                    self.px(q[0], q[1], mat, sh, lit)
                last = q

    def poly(self, pts, mat, sh=0.5, dith=0.0, lit=1.0):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if y0 != y1 and min(y0, y1) <= y + 0.5 < max(y0, y1):
                    xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self.rect(int(round(a)), y, int(round(b)) - int(round(a)), 1, mat, sh, dith, lit)

    def disc(self, cx, cy, r, mat, sh=0.5, dith=0.0, lit=1.0, ry=None):
        ry = ry or r
        for y in range(int(-ry), int(ry) + 1):
            k = 1 - (y / (ry + 0.35)) ** 2
            if k > 0:
                hw = int(round(r * k ** 0.5))
                self.rect(int(cx) - hw, int(cy) + y, 2 * hw + 1, 1, mat, sh, dith, lit)

    def sprite(self, x, y, rows, key, flip=False, lit=1.0):
        """rows: strings; key: char -> (material, shade)."""
        for j, r in enumerate(rows):
            if flip:
                r = r[::-1]
            for i, ch in enumerate(r):
                if ch in key:
                    self.px(x + i, y + j, *key[ch], lit)

    def text(self, x, y, s, mat="cream", align="l", track=1, shadow=None):
        w = font.text_width(s, track)
        if align == "c":
            x -= w // 2
        elif align == "r":
            x -= w
        m = font.text_mask(s, track)
        if shadow:
            self.mask(m, x, y + 1, shadow)
        self.mask(m, x, y, mat)
        return w

    def shade(self, x, y, w, h, d):
        """Darken or lighten what is already there."""
        self.sh[max(y, 0): y + h, max(x, 0): x + w] += d

    def light(self, x, y, r, i, day=0.25):
        self.lights.append((x, y, r, i, day))

    def paint_rgb(self, x, y, arr_day, arr_night, mask=None):
        """Areas that are not materials, such as the sky."""
        h, w = arr_day.shape[:2]
        for name, a in (("day", arr_day), ("night", arr_night)):
            if name not in self.rgb:
                self.rgb[name] = np.full((self.h, self.w), -1, np.int32)
            v = (a[..., 0].astype(np.int32) << 16) | (a[..., 1].astype(np.int32) << 8) | a[..., 2]
            t = self.rgb[name][y: y + h, x: x + w]
            if mask is None:
                t[:] = v
            else:
                t[mask] = v[mask]
        z = (slice(y, y + h), slice(x, x + w))
        if mask is None:
            self.mat[z] = 0
        else:
            self.mat[z][mask] = 0

    # -- colour --------------------------------------------------------------
    def render(self, theme):
        """-> int32 array, 0xRRGGBB, or -1 where nothing was painted."""
        k = 0 if theme == "day" else 1
        yy, xx = np.mgrid[0: self.h, 0: self.w]
        glow = np.zeros((self.h, self.w), np.float32)
        for x, y, r, i, day in self.lights:
            amt = i * (day if theme == "day" else 1.25)
            if amt <= 0:
                continue
            y0, y1, x0, x1 = max(int(y - r), 0), min(int(y + r) + 1, self.h), max(int(x - r), 0), min(int(x + r) + 1, self.w)
            if y1 <= y0 or x1 <= x0:
                continue
            d = np.hypot(xx[y0:y1, x0:x1] - x, (yy[y0:y1, x0:x1] - y) * 1.1) / r
            glow[y0:y1, x0:x1] += amt * np.clip(1 - d, 0, 1) ** 1.6
        glow = np.minimum(glow, 0.75)
        bay = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[: self.h, : self.w] - 0.5
        out = self.rgb[theme].copy() if theme in self.rgb else np.full((self.h, self.w), -1, np.int32)
        sh = self.sh if theme == "day" else self.sh * 0.66
        for name, i in ID.items():
            sel = self.mat == i
            if not name or not sel.any():
                continue
            if name[0] == "!":
                out[sel] = int(FLAT[name[1:]][k][1:], 16)
                continue
            ramp = np.array([int(c[1:], 16) for c in MAT[name][k]], np.int32)
            n = len(ramp)
            lit = sh[sel] + glow[sel] * np.maximum(self.lit[sel], 0)
            dn = self.dith[sel] + np.clip(glow[sel] * self.lit[sel] * 7, 0, 0.85)
            v = lit * n + bay[sel] * np.minimum(dn, 1.0)
            px = ramp[np.clip(np.floor(v), 0, n - 1).astype(int)]
            own = self.lit[sel] < 0                  # screens and lanterns keep their daytime colours
            if own.any():
                full = np.array([int(c[1:], 16) for c in MAT[name][0]], np.int32)
                px[own] = full[np.clip(np.floor(self.sh[sel][own] * n), 0, n - 1).astype(int)]
            out[sel] = px
        return out


# ---------------------------------------------------------------- SVG
def _runs(arr, later):
    """Horizontal runs of True in arr; pixels in `later` will be painted over, so a run may cross them."""
    h, w = arr.shape
    for y in range(h):
        xs = np.flatnonzero(arr[y])
        if not len(xs):
            continue
        ok = arr[y] | later[y]
        a = b = xs[0]
        for x in xs[1:]:
            if x == b + 1 or ok[b + 1: x].all():
                b = x
            else:
                yield y, a, b - a + 1
                a = b = x
        yield y, a, b - a + 1


def paths(img, skip=-1):
    """One stroked path per colour. Big colours go first and hide under the rest."""
    cols, counts = np.unique(img[img != skip], return_counts=True)
    order = [int(c) for _, c in sorted(zip(-counts, cols))]
    out = []
    done = np.zeros(img.shape, bool)
    for i, c in enumerate(order):
        sel = img == c
        done |= sel
        later = (img != skip) & ~done
        d, cx, cy = [], 0, 0
        for y, x, n in _runs(sel, later):
            d.append(f"m{x-cx} {y-cy}h{n}")
            cx, cy = x + n, y
        s = "".join(d).replace(" -", "-")
        s = "M" + s[1:]
        out.append(f'<path stroke="{hexc(c)}" d="{s}"/>')
    return "".join(out)


def hexc(c):
    s = f"{c:06x}"
    return "#" + (s[0] + s[2] + s[4] if s[0] == s[1] and s[2] == s[3] and s[4] == s[5] else s)


def svg(frames, title, fps=4, sprites=()):
    """frames: list of colour arrays of one tile. The first is drawn whole, the rest as differences.

    sprites: (array, keyframes css, duration css) for pieces that glide by transform.
    """
    base = frames[0]
    h, w = base.shape
    n = len(frames)
    body, css = [paths(base)], []
    groups = {}
    for i, f in enumerate(frames[1:], 1):
        diff = np.where(f != base, f, -1)
        if (diff != -1).any():
            groups.setdefault(diff.tobytes(), (diff, []))[1].append(i)
    if groups:
        css.append(".f{opacity:0;animation-duration:%ss;animation-iteration-count:infinite;animation-timing-function:step-end}" % _n(n / fps))
    for k, (diff, idx) in enumerate(groups.values()):
        stops, on = [], False
        for i in range(n):
            if (i in idx) != on or i == 0:
                on = i in idx
                stops.append(f"{_n(100*i/n)}%{{opacity:{int(on)}}}")
        css.append(f"@keyframes a{k}{{{''.join(stops)}}}.a{k}{{animation-name:a{k}}}")
        body.append(f'<g class="f a{k}">{paths(diff)}</g>')
    for k, (img, kf, anim) in enumerate(sprites):
        css.append(f"@keyframes s{k}{{{kf}}}.s{k}{{animation:s{k} {anim}}}")
        body.append(f'<g class="s{k}">{paths(img)}</g>')
    if css:
        css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    style = f"<style>{''.join(css)}</style>" if css else ""
    t = title.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*3}" height="{h*3}" preserveAspectRatio="none" role="img">'
            f"<title>{t}</title>{style}"
            f'<g fill="none" shape-rendering="crispEdges" transform="translate(0 .5)">{"".join(body)}</g></svg>\n')


def _n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def to_png(arr, path, scale=1, bg=(255, 255, 255)):
    from PIL import Image
    a = np.where(arr < 0, (bg[0] << 16) | (bg[1] << 8) | bg[2], arr)
    im = np.dstack([(a >> 16) & 255, (a >> 8) & 255, a & 255]).astype(np.uint8)
    im = Image.fromarray(im)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path)
