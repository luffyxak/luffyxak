# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools"]
# ///
"""Regenerate the live stats cards from public GitHub data.

Run by .github/workflows/stats.yml every day, or locally:
    uv run scripts/build_stats.py
Reads the public contribution calendar and the public repo list. A token in
GITHUB_TOKEN is used for the API calls when present (higher rate limit).
If anything fails to parse, it exits non-zero and the old SVGs stay.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

from textpath import ANTON, MONO, MONO_B, cap_height, glyphs, text, width
from theme import BG, DIM, INK, LINE, PANEL, RED, RED_D, SOFT, p, svg

USER = os.environ.get("PROFILE_USER", "luffyxak")
OUT = Path(__file__).resolve().parent.parent / "assets" / "generated"
LEVELS = ["#18181B", "#5C1215", "#9E1A1F", "#E3262B", "#FF6B5E"]


def get(url, api=False):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-stats"})
    token = os.environ.get("GITHUB_TOKEN")
    if api:
        req.add_header("Accept", "application/vnd.github+json")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def calendar():
    html = get(f"https://github.com/users/{USER}/contributions")
    cells = {}
    for m in re.finditer(r'data-date="(\d{4}-\d\d-\d\d)"\s+id="([^"]+)"\s+data-level="(\d)"', html):
        cells[m.group(2)] = [m.group(1), int(m.group(3)), 0]
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        if m.group(1) in cells:
            n = re.match(r"\s*([\d,]+) contributions?", m.group(2))
            cells[m.group(1)][2] = int(n.group(1).replace(",", "")) if n else 0
    days = sorted((dt.date.fromisoformat(d), lvl, n) for d, lvl, n in cells.values())
    if len(days) < 300:
        raise RuntimeError(f"calendar parse failed: {len(days)} days")
    return days


def repos():
    data = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner", api=True))
    own = [r for r in data if not r["fork"]]
    langs = Counter()
    for r in own:
        for k, v in json.loads(get(r["languages_url"], api=True)).items():
            langs[k] += v
    return own, langs


def streaks(days):
    longest = run = 0
    for _, _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    seq = list(days)
    if seq and seq[-1][2] == 0:  # today may not have activity yet
        seq = seq[:-1]
    for _, _, n in reversed(seq):
        if not n:
            break
        current += 1
    return current, longest


# ------------------------------------------------------------ slot-machine digits
def rolling_number(value, x, y_base, size, col_delay, uid, fill=INK):
    """Digits roll like a slot reel and land on the value."""
    s = f"{value:,}"
    cap = cap_height(ANTON, size)
    step = size * 1.05
    out, css, cx = [], [], x
    digit_w = max(width(str(d), ANTON, size) for d in range(10))
    for i, ch in enumerate(s):
        if not ch.isdigit():
            g = glyphs(ch, ANTON, size, cx, y_base)
            out.append("".join(f'<path d="{d}" fill="{fill}"/>' for _, d, _, _ in g))
            cx += width(ch, ANTON, size) + 2
            continue
        target = int(ch)
        reel = list(range(10)) + list(range(target + 1))
        strip = ""
        for k, dgt in enumerate(reel):
            dw = width(str(dgt), ANTON, size)
            strip += text(str(dgt), ANTON, size, cx + (digit_w - dw) / 2, y_base + k * step)
        final = -(len(reel) - 1) * step
        name = f"r{uid}{i}"
        css.append(f"@keyframes {name}{{from{{transform:translateY(0)}}to{{transform:translateY({final:.1f}px)}}}}"
                   f".{name}{{transform:translateY({final:.1f}px);animation:{name} {1.4+i*0.25:.2f}s cubic-bezier(.15,.85,.25,1) {col_delay:.2f}s both}}")
        out.append(f'<g clip-path="url(#clip{uid})"><path class="{name}" d="{strip}" fill="{fill}"/></g>')
        cx += digit_w + 2
    clip = f'<clipPath id="clip{uid}"><rect x="{x-4}" y="{y_base-cap-8:.1f}" width="{cx-x+8:.0f}" height="{cap+16:.1f}"/></clipPath>'
    return "".join(out), "".join(css), clip, cx - x


def stats_svg(days, own, langs, now):
    W, H = 1200, 330
    total = sum(n for _, _, n in days)
    month = sum(n for d, _, n in days if d.year == now.year and d.month == now.month)
    active = sum(1 for _, _, n in days if n)
    _, longest = streaks(days)
    stars = sum(r["stargazers_count"] for r in own)
    tiles = [("CONTRIBUTIONS", "LAST 365 DAYS", total), (now.strftime("%B").upper(), "THIS MONTH", month),
             ("ACTIVE DAYS", "SHOWED UP", active), ("LONGEST STREAK", "DAYS IN A ROW", longest),
             ("STARS EARNED", f"ACROSS {len(own)} REPOS", stars)]
    body = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{BG}" stroke="{LINE}" stroke-width="2"/>']
    css, defs = [], []
    tw = (W - 48) / len(tiles)
    for i, (label, sub, val) in enumerate(tiles):
        x = 24 + i * tw
        if i:
            body.append(f'<path d="M{x:.0f} 34V196" stroke="{LINE}" stroke-width="2"/>')
        body.append(p(text(label, MONO_B, 12, x + 20, 50, 2.2), RED if i == 0 else DIM))
        num, c, clip, nw = rolling_number(val, x + 20, 150, 84, 0.2 + i * 0.12, i, INK)
        body.append(num)
        css.append(c)
        defs.append(clip)
        body.append(p(text(sub, MONO, 11, x + 20, 182, 2), DIM))
    # language bar
    body.append(p(text("LANGUAGES", MONO_B, 12, 44, 240, 2.2), DIM))
    tot = sum(langs.values()) or 1
    top = langs.most_common(5)
    other = tot - sum(v for _, v in top)
    if other > 0:
        top.append(("Other", other))
    palette = [RED, INK, "#9E1A1F", "#7D7A74", "#4A4A50", "#2E2E33"]
    bx, by, bw, bh = 44, 252, W - 88, 14
    x = bx
    body.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="3" fill="{PANEL}"/>')
    for i, (name, v) in enumerate(top):
        w = bw * v / tot
        body.append(f'<rect class="bar" style="animation-delay:{0.6+i*0.12:.2f}s" x="{x:.1f}" y="{by}" width="{max(w-2, 1):.1f}" height="{bh}" fill="{palette[i]}"/>')
        x += w
    lx = bx
    for i, (name, v) in enumerate(top):
        label = f"{name.upper()} {v/tot*100:.1f}%"
        body.append(f'<rect x="{lx}" y="{by+32}" width="10" height="10" fill="{palette[i]}"/>')
        body.append(p(text(label, MONO_B, 12, lx + 18, by + 42, 1.5), SOFT))
        lx += width(label, MONO_B, 12, 1.5) + 46
    body.append(p(text(f"SYNCED {now:%Y-%m-%d}", MONO, 10, W - 44, 240, 2, "end"), DIM))
    css.append("@keyframes bar{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
               ".bar{transform-box:fill-box;transform-origin:0 50%;animation:bar .7s cubic-bezier(.7,0,.2,1) both}")
    title = (f"Power level: {total} contributions in the last year, {month} this month, {active} active days, "
             f"longest streak {longest} days, {stars} stars across {len(own)} repos. Top languages: "
             + ", ".join(f"{n} {v/tot*100:.0f}%" for n, v in top))
    return svg(W, H, "".join(body), title, "".join(css), "".join(defs))


def grid_svg(days, now):
    W, H = 1200, 270
    first = days[0][0]
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)  # Sunday-start weeks
    cell, gap = 16, 4
    weeks = (days[-1][0] - start).days // 7 + 1
    gx0 = W - 44 - weeks * (cell + gap) + gap
    gy0 = 74
    total = sum(n for _, _, n in days)
    best = max(days, key=lambda d: d[2])
    body = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{BG}" stroke="{LINE}" stroke-width="2"/>']
    head = f"{total:,} CONTRIBUTIONS IN THE LAST YEAR"
    body.append(p(text(head, MONO_B, 13, 44, 44, 2.4), INK))
    body.append(p(text(f"PEAK: {best[2]} ON {best[0]:%b %d}".upper(), MONO_B, 13, 44 + width(head, MONO_B, 13, 2.4) + 28, 44, 2.4), RED))
    for i, lbl in ((1, "MON"), (3, "WED"), (5, "FRI")):
        body.append(p(text(lbl, MONO, 10, gx0 - 12, gy0 + i * (cell + gap) + 12, 1, "end"), DIM))
    last_month = None
    rects = []
    for d, lvl, n in days:
        w = (d - start).days // 7
        r = (d.weekday() + 1) % 7
        x, y = gx0 + w * (cell + gap), gy0 + r * (cell + gap)
        if d.day <= 7 and r == 0:
            if d.month != last_month:
                body.append(p(text(d.strftime("%b").upper(), MONO, 10, x, gy0 - 10, 1), DIM))
                last_month = d.month
        diag = w + r
        cls = "c" if lvl == 0 else "c on"
        rects.append(f'<rect class="{cls}" style="animation-delay:{diag*0.018:.3f}s{"," + format(1.6+diag*0.05, ".2f") + "s" if lvl else ""}" '
                     f'x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{LEVELS[lvl]}"/>')
    body.extend(rects)
    # legend
    lx = W - 44 - 5 * (12 + 4) + 4
    ly = gy0 + 7 * (cell + gap) + 18
    body.append(p(text("LESS", MONO, 10, lx - 10, ly + 10, 1, "end"), DIM))
    for i, c in enumerate(LEVELS):
        body.append(f'<rect x="{lx + i*16}" y="{ly}" width="12" height="12" rx="2" fill="{c}"/>')
    body.append(p(text("MORE", MONO, 10, lx + 5 * 16 + 6, ly + 10, 1), DIM))
    body.append(p(text("FIGHTING SINCE 2025", MONO, 10, 44, ly + 10, 2), DIM))
    # the slash
    sy0, sy1 = gy0 - 20, gy0 + 7 * (cell + gap) + 10
    body.append(f'<g class="slash"><path d="M40 {sy1}L64 {sy0}H72L48 {sy1}Z" fill="{RED}" opacity=".5" filter="url(#blur)"/>'
                f'<path d="M44 {sy1}L66 {sy0}H69L47 {sy1}Z" fill="#fff"/></g>')
    css = """
@keyframes cin{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:none}}
@keyframes glow{0%,100%{opacity:1}50%{opacity:.45}}
.c{transform-box:fill-box;transform-origin:center;animation:cin .35s ease-out both}
.on{animation-name:cin,glow;animation-duration:.35s,3.2s;animation-iteration-count:1,infinite;animation-timing-function:ease-out,ease-in-out}
@keyframes slash{0%,62%{transform:translateX(-80px);opacity:0}63%{opacity:1}78%{transform:translateX(1180px);opacity:1}79%,100%{opacity:0;transform:translateX(1180px)}}
.slash{animation:slash 6s cubic-bezier(.6,0,.3,1) 1.5s infinite;opacity:0}
"""
    defs = '<filter id="blur" x="-50%" y="-10%" width="200%" height="120%"><feGaussianBlur stdDeviation="4"/></filter>'
    return svg(W, H, "".join(body), f"Contribution calendar: {total} contributions in the last year. Peak day {best[0]:%B %d} with {best[2]}.", css, defs)


def main():
    now = dt.date.today()
    days = calendar()
    own, langs = repos()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stats.svg").write_text(stats_svg(days, own, langs, now))
    (OUT / "grid.svg").write_text(grid_svg(days, now))
    print(f"ok: {sum(n for *_, n in days)} contributions, {len(own)} repos, langs={dict(langs.most_common(5))}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # keep the last good SVGs
        print(f"stats build failed: {e}", file=sys.stderr)
        sys.exit(1)
