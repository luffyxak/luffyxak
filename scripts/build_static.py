# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools"]
# ///
"""Build the hand-made SVGs (hero, character file, episodes, buttons, footer).

Run once locally:  uv run scripts/build_static.py
The katakana needs Dela Gothic One (OFL). Point DELA_FONT at the .ttf.
"""
import math
import os
import random
from pathlib import Path

from textpath import ANTON, MONO, MONO_B, cap_height, glyphs, text, width
from theme import (BG, DIM, INK, LINE, PANEL, RED, RED_D, SOFT, corners, grain,
                   grain_defs, p, svg)

OUT = Path(__file__).resolve().parent.parent / "assets"
DELA = os.environ.get("DELA_FONT", "DelaGothicOne-Regular.ttf")


def tri(x, y, s, fill=RED):
    return f'<path d="M{x} {y-s}L{x+s*1.6} {y}L{x} {y+s}Z" fill="{fill}"/>'


def arrow_ne(x, y, s, color=INK, sw=2.4):
    return (f'<path d="M{x} {y+s}L{x+s} {y}M{x+s*0.25} {y}H{x+s}V{y+s*0.75}" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="square"/>')


def kana_column(chars, cx, top, size, step, fill, cls=""):
    out = []
    small = set("ャュョッァィゥェォ")
    for i, ch in enumerate(chars):
        if ch == "・":
            out.append(f'<rect x="{cx-4}" y="{top+step*i+size*0.42}" width="8" height="8" fill="{fill}"/>')
            continue
        adv = width(ch, DELA, size)
        dx = size * 0.14 if ch in small else 0
        dy = -size * 0.14 if ch in small else 0
        base = top + step * i + size * 0.88 + dy
        d = text(ch, DELA, size, cx - adv / 2 + dx, base)
        out.append(f'<path class="{cls}" style="animation-delay:{1.1+i*0.08:.2f}s" d="{d}" fill="{fill}"/>')
    return "".join(out)


# ---------------------------------------------------------------- hero
def hero():
    W, H, TOP, BOT = 1200, 420, 34, 386
    rng = random.Random(42)
    fx, fy = 470, 212
    groups = ["", "", ""]
    for i in range(132):
        a = i / 132 * math.tau + rng.uniform(-0.012, 0.012)
        r0, r1, w = rng.uniform(180, 330), 1500, rng.uniform(0.003, 0.013)
        pts = [(fx + r0 * math.cos(a), fy + r0 * math.sin(a) * 0.7),
               (fx + r1 * math.cos(a - w), fy + r1 * math.sin(a - w) * 0.7),
               (fx + r1 * math.cos(a + w), fy + r1 * math.sin(a + w) * 0.7)]
        groups[i % 3] += "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"
    lines = "".join(f'<path class="sl s{k}" d="{d}" fill="{INK}"/>' for k, d in enumerate(groups))

    dots = ""
    for gx in range(860, 1200, 13):
        for gy in range(TOP + 6, BOT, 13):
            dist = math.hypot(1200 - gx, BOT - gy)
            r = 3.6 * (1 - dist / 360)
            if r > 0.4:
                dots += f'<circle cx="{gx}" cy="{gy}" r="{r:.1f}"/>'

    word = "LUFFYXAK"
    size = 100 * 830 / width(word, ANTON, 100, 0)
    spacing = size * 0.012
    size = 100 * 830 / width(word, ANTON, 100, spacing * 100 / size)
    cap = cap_height(ANTON, size)
    base = 212 + cap / 2
    letters, full = "", ""
    for i, (ch, d, gx, adv) in enumerate(glyphs(word, ANTON, size, 62, base, spacing)):
        full += d
        letters += (f'<g class="ltr tb" style="animation-delay:{0.35+i*0.07:.2f}s">'
                    f'<path d="{d}" fill="#000" transform="translate(9 9)"/>'
                    f'<path d="{d}" fill="{INK}"/></g>')
    top_cap = base - cap
    glitch = (f'<g class="g1"><path d="{full}" fill="{RED}" clip-path="url(#c1)"/></g>'
              f'<g class="g2"><path d="{full}" fill="{INK}" clip-path="url(#c2)"/></g>')

    band_l, band_r, ht = base - cap * 0.42 + 26, base - cap * 0.42 - 26, 33
    band = (f'<path class="band" d="M-40 {band_l-ht}L1240 {band_r-ht}L1240 {band_r+ht}L-40 {band_l+ht}Z" fill="{RED}"/>'
            f'<path class="band" style="animation-delay:.28s" d="M-40 {band_l+ht+10}L1240 {band_r+ht+10}L1240 {band_r+ht+16}L-40 {band_l+ht+16}Z" fill="{RED}" opacity=".55"/>')

    ep = text("EPISODE 01 — THE ONE WHO AUTOMATES EVERYTHING", MONO_B, 15, 64, top_cap - 22, 2.6)
    tag = text("OUTBOUND ENGINES · AI AGENTS · PURE-CODE MOTION", MONO_B, 19, 64, base + 50, 3.2)

    t_now = text("NOW SHOWING", MONO_B, 12, 50, 22, 3)
    t_url = text("AKSHAYMENPARA.IN", MONO_B, 12, 1180, 22, 3, "end")
    sub = "AKSHAY MENPARA  //  GTM ENGINEER  //  AHMEDABAD, IN"
    sub_w = width(sub, MONO_B, 12, 3)
    t_sub = text(sub, MONO_B, 12, 30, 408, 3)
    t_open = text("OPEN TO REMOTE ROLES", MONO_B, 12, 1180, 408, 3, "end")
    open_x = 1180 - width("OPEN TO REMOTE ROLES", MONO_B, 12, 3) - 16

    kana = (kana_column("アクシャイ", 1132, 58, 40, 46, RED, "kn")
            + kana_column("メンパラ", 1078, 58, 40, 46, INK, "kn"))

    css = f"""
@keyframes fl{{0%,100%{{opacity:.05}}50%{{opacity:.13}}}}
.sl{{animation:fl 1.8s ease-in-out infinite}}.s1{{animation-delay:-.6s}}.s2{{animation-delay:-1.2s}}
@keyframes slam{{0%{{opacity:0;transform:translateY(-60px) scale(1.5)}}60%{{opacity:1;transform:translateY(6px) scale(.97)}}100%{{opacity:1;transform:none}}}}
.ltr{{transform-origin:50% 100%;animation:slam .55s cubic-bezier(.2,.9,.25,1.2) both}}
@keyframes band{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.band{{transform-box:fill-box;transform-origin:0 50%;animation:band .45s cubic-bezier(.7,0,.2,1) .15s both}}
@keyframes gl{{0%,86%,100%{{opacity:0;transform:none}}87%{{opacity:1;transform:translateX(-22px)}}89%{{opacity:1;transform:translateX(14px)}}91%{{opacity:1;transform:translateX(-6px)}}92%{{opacity:0}}}}
.g1{{animation:gl 5.5s steps(1) 2.4s infinite;opacity:0}}.g2{{animation:gl 5.5s steps(1) 2.47s infinite;opacity:0}}
@keyframes type{{from{{transform:translateX(0)}}to{{transform:translateX({sub_w+6:.0f}px)}}}}
.typer{{animation:type 2.2s steps({len(sub)}) 1.3s both}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.up{{animation:up .6s ease-out both}}
.kn{{animation:up .5s ease-out both}}
.scan{{animation:scan 7s linear infinite}}
"""
    defs = (grain_defs()
            + f'<clipPath id="mid"><rect y="{TOP}" width="{W}" height="{BOT-TOP}"/></clipPath>'
            + f'<clipPath id="c1"><rect y="{top_cap+cap*0.18:.0f}" width="{W}" height="{cap*0.16:.0f}"/></clipPath>'
            + f'<clipPath id="c2"><rect y="{top_cap+cap*0.62:.0f}" width="{W}" height="{cap*0.1:.0f}"/></clipPath>'
            + '<linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
              '<stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            + f'<radialGradient id="vg" cx="{fx/W:.2f}" cy=".5" r=".8"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient>')
    body = (
        f'<rect width="{W}" height="{H}" rx="16" fill="#000"/>'
        f'<g clip-path="url(#mid)"><rect y="{TOP}" width="{W}" height="{BOT-TOP}" fill="{BG}"/>'
        f'{lines}<g fill="{RED}" opacity=".5">{dots}</g>'
        f'<rect y="{TOP}" width="{W}" height="{BOT-TOP}" fill="url(#vg)"/>'
        f'{band}{letters}{glitch}'
        f'<g class="up" style="animation-delay:.9s">{p(ep, RED)}</g>'
        f'<g class="up" style="animation-delay:1.05s">{p(tag, INK)}</g>'
        f'{kana}'
        f'{corners(22, TOP+14, W-22, BOT-14)}'
        f'<rect class="scan" y="{TOP}" width="{W}" height="110" fill="url(#sg)"/>'
        f'{grain(W, H)}</g>'
        f'{tri(30, 18, 6)}{p(t_now, INK)}{p(t_url, DIM)}'
        f'{p(t_sub, DIM)}<rect class="typer" x="28" y="394" width="{sub_w+12:.0f}" height="20" fill="#000"/>'
        f'<rect class="typer blink" x="28" y="396" width="9" height="15" fill="{RED}" style="animation:type 2.2s steps({len(sub)}) 1.3s both,blink 1s steps(1) infinite"/>'
        f'<circle class="blink" cx="{open_x:.0f}" cy="404" r="5" fill="{RED}"/>{p(t_open, INK)}'
    )
    return svg(W, H, body, "LUFFYXAK — Akshay Menpara, GTM engineer building outbound engines, AI agents and pure-code motion graphics. Ahmedabad, India. Open to remote roles.", css, defs)


# ---------------------------------------------------------------- character file
def character_file():
    W, H = 1200, 480
    rng = random.Random(9)
    body = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{BG}" stroke="{LINE}" stroke-width="2"/>']
    body.append(f'<rect x="1" y="1" width="8" height="64" rx="2" fill="{RED}"/>')
    body.append(p(text("AKSHAY MENPARA", ANTON, 30, 36, 46, 1.5), INK))
    cw = width("AKSHAY MENPARA", ANTON, 30, 1.5)
    body.append(p(text("// AK-0001", MONO_B, 15, 52 + cw, 45, 2), RED))
    body.append(p(text("CLEARANCE: PUBLIC", MONO_B, 13, W - 36, 44, 3, "end"), DIM))
    body.append(f'<path d="M24 66H{W-24}" stroke="{LINE}" stroke-width="2"/>')

    # portrait box with AK monogram
    bx, by, bw, bh = 36, 92, 320, 330
    lines = ""
    cx, cy = bx + bw / 2, by + bh / 2
    for i in range(64):
        a = i / 64 * math.tau + rng.uniform(-.03, .03)
        w = rng.uniform(.01, .03)
        r0 = rng.uniform(70, 120)
        pts = [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
               (cx + 400 * math.cos(a - w), cy + 400 * math.sin(a - w)),
               (cx + 400 * math.cos(a + w), cy + 400 * math.sin(a + w))]
        lines += "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"
    ak_size = 250
    ak_cap = cap_height(ANTON, ak_size)
    ak = text("AK", ANTON, ak_size, cx, cy + ak_cap / 2, 4, "middle")
    body.append(
        f'<g clip-path="url(#pb)"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{PANEL}"/>'
        f'<path class="spin" d="{lines}" fill="{INK}" opacity=".07"/>'
        f'<path d="M{bx} {cy+30}L{bx+bw} {cy-40}V{cy-4}L{bx} {cy+66}Z" fill="{RED}"/>'
        f'<path d="{ak}" fill="#000" transform="translate(7 7)"/>{p(ak, INK)}</g>'
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" stroke="{LINE}" stroke-width="2"/>'
        + corners(bx - 8, by - 8, bx + bw + 8, by + bh + 8, 16, RED, 1, 2)
    )
    body.append(p(text("PLAYER 01", MONO_B, 13, bx, by + bh + 32, 3), DIM))
    body.append(p(text("LV. 99", MONO_B, 13, bx + bw, by + bh + 32, 3, "end"), RED))

    fields = [
        ("CLASS", "GTM ENGINEER"),
        ("SPECIALTY", "OUTBOUND + AI AGENTS"),
        ("BASE", "AHMEDABAD, INDIA"),
        ("STATUS", "OPEN TO REMOTE ROLES"),
        ("SIDE QUEST", "CODE-ONLY MOTION GRAPHICS"),
        ("ALIGNMENT", "CHAOTIC PRODUCTIVE"),
    ]
    fx0, fy0, row = 396, 104, 56
    for i, (k, v) in enumerate(fields):
        y = fy0 + i * row
        g = (p(text(k, MONO, 12, fx0, y + 12, 3), DIM)
             + f'<path d="M{fx0} {y+48}H{fx0+390}" stroke="{LINE}" stroke-dasharray="2 5"/>')
        vx = fx0
        if k == "STATUS":
            g += f'<circle class="blink" cx="{fx0+6}" cy="{y+32}" r="5" fill="{RED}"/>'
            vx += 20
        g += p(text(v, MONO_B, 19, vx, y + 39, 0.6), RED if k == "STATUS" else INK)
        body.append(f'<g class="up" style="animation-delay:{0.15+i*0.09:.2f}s">{g}</g>')

    # special moves
    mx, my, mw = 836, 92, 328
    body.append(p(text("SPECIAL MOVES", ANTON, 24, mx, my + 22, 1.2), INK))
    body.append(f'<path d="M{mx} {my+36}H{mx+mw}" stroke="{RED}" stroke-width="2"/>')
    moves = ["CLAUDE CODE", "N8N", "CLAY", "INSTANTLY", "AI AGENTS", "LEAD ENRICHMENT",
             "COLD OUTBOUND", "PYTHON", "JAVASCRIPT", "GLSL", "CANVAS2D", "FFMPEG",
             "PLAYWRIGHT", "HYPERFRAMES"]
    signature = {"CLAUDE CODE", "N8N", "CLAY"}
    x, y = mx, my + 54
    for i, m in enumerate(moves):
        tw = width(m, MONO_B, 13, 1.2)
        cw_ = tw + 22
        if x + cw_ > mx + mw:
            x, y = mx, y + 40
        sig = m in signature
        fill = RED if sig else "none"
        stroke = RED if sig else "#3A3A40"
        body.append(
            f'<g class="pop tb" style="animation-delay:{0.4+i*0.05:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{cw_:.0f}" height="30" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            + p(text(m, MONO_B, 13, x + 11, y + 20, 1.2), "#000" if sig else INK) + "</g>")
        x += cw_ + 8
    qy = 392
    body.append(f'<rect x="{mx}" y="{qy}" width="{mw}" height="64" rx="4" fill="{PANEL}" stroke="{LINE}"/>')
    body.append(p(text("ULTIMATE", MONO, 11, mx + 16, qy + 22, 3), DIM))
    body.append(p(text("IF IT REPEATS, I AUTOMATE IT.", MONO_B, 15, mx + 16, qy + 46, 0.4), RED))

    css = """
@keyframes up{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
.up{animation:up .5s ease-out both}
@keyframes pop{0%{opacity:0;transform:scale(.6)}70%{transform:scale(1.08)}100%{opacity:1;transform:none}}
.pop{transform-origin:center;animation:pop .35s ease-out both}
@keyframes spin{to{transform:rotate(360deg)}}
.spin{transform-box:view-box;transform-origin:196px 257px;animation:spin 60s linear infinite}
"""
    defs = f'<clipPath id="pb"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}"/></clipPath>'
    return svg(W, H, "".join(body),
               "Character file: Akshay Menpara (AK). Class GTM engineer. Specialty outbound and AI agents. Base Ahmedabad, India. "
               "Open to remote roles. Side quest: code-only motion graphics. Special moves: Claude Code, n8n, Clay, Instantly, "
               "AI agents, lead enrichment, cold outbound, Python, JavaScript, GLSL, Canvas2D, FFmpeg, Playwright, HyperFrames.",
               css, defs)


# ---------------------------------------------------------------- episodes
EPISODES = [
    ("01", "ZIX", "JAVASCRIPT",
     ["Any folder becomes one self-contained,", "shareable HTML file. Optional AES-GCM", "password lock. No server. No tracking."],
     ["NODE CLI", "WEBCRYPTO", "ZERO DEPS"]),
    ("02", "SUPER ADS STUDIO", "PYTHON",
     ["Local-first ad production: brief, story-", "board, hook tests, then 9:16 / 1:1 / 16:9", "MP4s. Agents optional."],
     ["PYTHON", "HYPERFRAMES", "FFMPEG"]),
    ("03", "ANIXATION", "JAVASCRIPT",
     ["A 17-second, 13-cut anime trailer drawn", "entirely in code and locked to the beat.", "No images. No video files."],
     ["CANVAS2D", "GLSL", "BEAT SYNC"]),
    ("04", "EDIT-GENIUS", "PYTHON",
     ["A Claude Code plugin that learns a", "creator's editing style from references", "and cuts the video for you."],
     ["CLAUDE CODE", "PLUGIN", "FFMPEG"]),
]


def episode(num, title, lang, desc, tags):
    W, H = 600, 300
    body = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>']
    big = text(num, ANTON, 250, W - 18, H + 30, 0, "end")
    body.append(f'<g clip-path="url(#cc)"><path d="{big}" stroke="#25252A" stroke-width="2.5"/>'
                f'<rect class="sw" x="-200" y="0" width="90" height="{H}" fill="url(#shine)" transform="skewX(-18)"/></g>')
    body.append(f'<rect x="1" y="26" width="5" height="30" fill="{RED}"/>')
    body.append(p(text(f"EP.{num}", MONO_B, 14, 30, 47, 3), RED))
    lw = width(lang, MONO_B, 12, 2)
    body.append(f'<circle cx="{W-34-lw-14:.0f}" cy="42" r="4.5" fill="{RED}"/>')
    body.append(p(text(lang, MONO_B, 12, W - 32, 46, 2, "end"), DIM))
    tsize = 56 if width(title, ANTON, 56, 1) < 520 else 520 / width(title, ANTON, 1, 1 / 56)
    body.append(p(text(title, ANTON, tsize, 28, 122, 1), INK))
    tw = width(title, ANTON, tsize, 1)
    body.append(f'<rect class="ul" x="30" y="136" width="{min(tw, 200):.0f}" height="4" fill="{RED}"/>')
    for i, line in enumerate(desc):
        body.append(p(text(line, MONO, 16.5, 30, 176 + i * 25), SOFT))
    x = 30
    for t in tags:
        w = width(t, MONO_B, 12, 1.5) + 20
        body.append(f'<rect x="{x}" y="242" width="{w:.0f}" height="28" rx="3" stroke="#3A3A40" stroke-width="1.5"/>'
                    + p(text(t, MONO_B, 12, x + 10, 260, 1.5), INK))
        x += w + 8
    body.append(arrow_ne(W - 50, 244, 22, RED, 3))
    css = """
@keyframes ul{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}
.ul{transform-box:fill-box;transform-origin:0 50%;animation:ul .6s cubic-bezier(.7,0,.2,1) .2s both}
@keyframes sw2{0%,70%{transform:skewX(-18deg) translateX(0)}100%{transform:skewX(-18deg) translateX(1100px)}}
.sw{animation:sw2 6s ease-in infinite}
"""
    defs = (f'<clipPath id="cc"><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="13"/></clipPath>'
            '<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    return svg(W, H, "".join(body), f"Episode {num}: {title}. {' '.join(desc)}", css, defs)


# ---------------------------------------------------------------- section headers
def section(num, title, note, light=False):
    W, H = 1200, 86
    ink, line = ("#1F2328", "#D0D7DE") if light else (INK, LINE)
    n = text(num, ANTON, 46, 4, 62, 1)
    nw = width(num, ANTON, 46, 1)
    t = text(title, ANTON, 38, nw + 26, 60, 2.5)
    tw = width(title, ANTON, 38, 2.5)
    lx = nw + 26 + tw + 24
    nt = text(note, MONO_B, 13, W - 4, 58, 3, "end")
    ntw = width(note, MONO_B, 13, 3)
    body = (p(n, RED) + f'<path d="M{nw+10} 20L{nw+2} 66" stroke="{DIM}" stroke-width="2"/>' + p(t, ink)
            + f'<path class="ln" d="M{lx:.0f} 46H{W-ntw-22:.0f}" stroke="{line}" stroke-width="2"/>'
            + f'<rect x="{lx:.0f}" y="43" width="40" height="6" fill="{RED}" class="dash"/>' + p(nt, DIM))
    css = f"""
@keyframes ln{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.ln{{transform-box:fill-box;transform-origin:0 50%;animation:ln .8s cubic-bezier(.7,0,.2,1) both}}
@keyframes dash{{0%,15%{{transform:translateX(0)}}55%,100%{{transform:translateX({W-ntw-22-lx-40:.0f}px)}}}}
.dash{{animation:dash 4s cubic-bezier(.7,0,.2,1) infinite alternate}}
"""
    return svg(W, H, body, f"{num} {title}", css)


# ---------------------------------------------------------------- buttons
def button(label, primary=False):
    W, H = 290, 64
    fill = RED if primary else BG
    ink = "#000" if primary else INK
    stroke = RED if primary else "#34343A"
    tw = width(label, MONO_B, 17, 2.5)
    body = (f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            + ("" if primary else f'<rect x="1.5" y="18" width="5" height="28" fill="{RED}"/>')
            + p(text(label, MONO_B, 17, (W - 30) / 2 - 2, 39, 2.5, "middle"), ink)
            + arrow_ne(W - 44, 25, 14, ink, 2.6))
    return svg(W, H, body, label)


# ---------------------------------------------------------------- footer
def footer(light=False):
    W, H = 1200, 190
    ink, line, shadow = ("#1F2328", "#D0D7DE", "#1F2328") if light else (INK, LINE, "#000")
    tsu = "つづく"
    k = text(tsu, DELA, 74, W / 2, 96, 6, "middle")
    msg = text("TO BE CONTINUED", ANTON, 30, W / 2 - 20, 146, 6, "middle")
    mw = width("TO BE CONTINUED", ANTON, 30, 6)
    ax = W / 2 - 20 + mw / 2 + 18
    arrow = f'<path class="arr" d="M{ax} 124H{ax+40}L{ax+40} 114L{ax+64} 135L{ax+40} 156V146H{ax}Z" fill="{RED}"/>'
    small = text("EVERY PIXEL ON THIS PAGE IS DRAWN IN CODE", MONO_B, 11, W / 2, 180, 3.5, "middle")
    body = (f'<path d="M0 30H{W/2-150}M{W/2+150} 30H{W}" stroke="{line}" stroke-width="2"/>'
            f'<path d="{k}" fill="{shadow}" transform="translate(6 6)"/><g class="up">{p(k, RED)}</g>'
            f'<g class="up" style="animation-delay:.25s">{p(msg, ink)}</g>{arrow}{p(small, DIM)}')
    css = """
@keyframes up{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
.up{animation:up .6s ease-out both}
@keyframes arr{0%,100%{transform:translateX(0)}50%{transform:translateX(10px)}}
.arr{animation:arr 1.2s ease-in-out infinite}
"""
    return svg(W, H, body, "To be continued.", css)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "hero.svg": hero(),
        "character-file.svg": character_file(),
        "footer.svg": footer(),
        "footer-light.svg": footer(light=True),
        "section-episodes.svg": section("02", "SELECTED EPISODES", "// THINGS I SHIPPED"),
        "section-power.svg": section("03", "POWER LEVEL", "// AUTO-UPDATED DAILY"),
        "section-log.svg": section("04", "BATTLE LOG", "// LAST 365 DAYS"),
        "section-file.svg": section("01", "CHARACTER FILE", "// WHO IS THIS"),
        **{k.replace(".svg", "-light.svg"): v for k, v in {
            "section-episodes.svg": section("02", "SELECTED EPISODES", "// THINGS I SHIPPED", True),
            "section-power.svg": section("03", "POWER LEVEL", "// AUTO-UPDATED DAILY", True),
            "section-log.svg": section("04", "BATTLE LOG", "// LAST 365 DAYS", True),
            "section-file.svg": section("01", "CHARACTER FILE", "// WHO IS THIS", True),
        }.items()},
        "btn-website.svg": button("WEBSITE"),
        "btn-linkedin.svg": button("LINKEDIN"),
        "btn-call.svg": button("BOOK A CALL", primary=True),
        "btn-resume.svg": button("RESUME"),
    }
    for num, title, lang, desc, tags in EPISODES:
        slug = title.lower().replace(" ", "-")
        files[f"ep-{num}-{slug}.svg"] = episode(num, title, lang, desc, tags)
    for name, content in files.items():
        (OUT / name).write_text(content)
        print(f"{name:32s} {len(content)/1024:7.1f} KB")


if __name__ == "__main__":
    main()
