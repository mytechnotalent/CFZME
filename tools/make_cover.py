#!/usr/bin/env python3
# =============================================================
# FILE: make_cover.py
#
# DESCRIPTION:
# Draw the CFZME book cover: an original retro cover in the
# pixel style. A neon first-person 3D maze recedes to a glowing
# exit, under a pixel title, over a pixel HUD. CRT scanlines.
#
# BRIEF:
# python3 tools/make_cover.py   writes CFZME.svg at the repo root.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 29, 2026
# UPDATE DATE: December 29, 2026
# =============================================================

import os

W, H = 2000, 2588

# ---- 5x7 pixel font (rows top->bottom, 1 = lit) ----
FONT = {
    ' ': ["00000"] * 7,
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["11111","00100","00100","00100","00100","00100","11111"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","10001","11001","10101","10011","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
}

CYAN = "#19e3ff"
MAGENTA = "#ff2e8b"
NEON = "#2fff8a"

# neon palette for the maze walls, near -> far
WALL = ["#ff2e8b", "#19e3ff", "#ff9d2f", "#2fff8a", "#b36bff", "#ff5bd0", "#38e0ff", "#ffe14b"]
CEIL = ["#2a0b45", "#140b3a", "#301436", "#0c2a1f", "#1d1140", "#2a0b3a", "#0b2336", "#2a2410"]
FLOOR = ["#1a0f4d", "#140a40", "#180a3a", "#0e1030", "#161042", "#1a0b3a", "#0c1636", "#201a0b"]


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{extra}/>'


def poly(pts, fill, extra=""):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polygon points="{p}" fill="{fill}"{extra}/>'


def pixel_text_width(text, s):
    return len(text) * 6 * s - s


def draw_pixel_text(text, x0, y0, s, color, aberr=True):
    out = []
    off = s * 0.34
    passes = []
    if aberr:
        passes.append((-off, -off, CYAN, 0.9))
        passes.append((off, off, MAGENTA, 0.9))
    passes.append((0, 0, color, 1.0))
    for dx, dy, col, op in passes:
        op_s = "" if op >= 1 else f' opacity="{op}"'
        for ci, ch in enumerate(text.upper()):
            glyph = FONT.get(ch, FONT[' '])
            cx = x0 + ci * 6 * s
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        out.append(rect(cx + c * s + dx, y0 + r * s + dy, s, s, col, op_s))
    return "".join(out)


def draw_sprite(bitmap, x0, y0, s, palette):
    out = []
    for r, row in enumerate(bitmap):
        for c, ch in enumerate(row):
            if ch in palette:
                out.append(rect(x0 + c * s, y0 + r * s, s, s, palette[ch]))
    return "".join(out)


def lerp(a, b, t):
    return a + (b - a) * t


def maze(L, T, R, B, vx, vy):
    """A neon tunnel of nested frames receding to the exit at (vx, vy)."""
    out = ['<g>']
    ts = [0.0, 0.17, 0.32, 0.45, 0.56, 0.65, 0.73, 0.80, 0.86]

    def ring(t):
        tl = (lerp(L, vx, t), lerp(T, vy, t))
        tr = (lerp(R, vx, t), lerp(T, vy, t))
        br = (lerp(R, vx, t), lerp(B, vy, t))
        bl = (lerp(L, vx, t), lerp(B, vy, t))
        return tl, tr, br, bl

    for k in range(len(ts) - 1):
        o = ring(ts[k])
        i = ring(ts[k + 1])
        otl, otr, obr, obl = o
        itl, itr, ibr, ibl = i
        # ceiling, floor, then walls (walls brightest / neon)
        out.append(poly([otl, otr, itr, itl], CEIL[k % len(CEIL)]))
        out.append(poly([obl, obr, ibr, ibl], FLOOR[k % len(FLOOR)]))
        out.append(poly([otl, itl, ibl, obl], WALL[k % len(WALL)]))
        out.append(poly([otr, itr, ibr, obr], WALL[k % len(WALL)], ' opacity="0.78"'))
        # neon seam lines on the inner frame
        out.append(f'<polygon points="{itl[0]:.1f},{itl[1]:.1f} {itr[0]:.1f},{itr[1]:.1f} {ibr[0]:.1f},{ibr[1]:.1f} {ibl[0]:.1f},{ibl[1]:.1f}" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.25"/>')

    # the glowing EXIT at the vanishing point
    out.append(f'<circle cx="{vx}" cy="{vy}" r="150" fill="url(#exitglow)"/>')
    gs = 150
    out.append(rect(vx - gs / 2, vy - gs / 2, gs, gs, "#fff6c2"))
    out.append(rect(vx - gs / 2 + 14, vy - gs / 2 + 14, gs - 28, gs - 28, "#ffd54a"))
    # a pixel key floating in the exit
    key = [
        "..XXX...",
        ".X...X..",
        ".X...X..",
        "..XXX...",
        "...X....",
        "...XX...",
        "...X....",
        "...XX...",
    ]
    out.append(draw_sprite(key, vx - 32, vy - 44, 8, {"X": "#7a4a00"}))
    out.append("</g>")
    return "".join(out)


def hud():
    out = ['<g>']
    px, py, pw, ph = 150, 2150, W - 300, 200
    out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="16" fill="#0b0b16" stroke="{NEON}" stroke-width="6"/>')
    heart = [
        ".XX.XX.",
        "XXXXXXX",
        "XXXXXXX",
        ".XXXXX.",
        "..XXX..",
        "...X...",
    ]
    for i in range(3):
        out.append(draw_sprite(heart, px + 40 + i * 110, py + 56, 13, {"X": "#ff3b5c"}))
    # key icon + label
    key = [
        "..XXX...",
        ".X...X..",
        ".X...X..",
        "..XXX...",
        "...X....",
        "...XX...",
        "...X....",
    ]
    out.append(draw_sprite(key, px + pw - 760, py + 44, 14, {"X": "#ffe14b"}))
    out.append(f'<text x="{px + pw - 620}" y="{py + 128}" font-family="\'Courier New\',monospace" font-size="64" font-weight="bold" fill="{NEON}">REACH THE EXIT</text>')
    out.append("</g>")
    return "".join(out)


def build():
    s = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    s.append('<defs>')
    s.append('<radialGradient id="exitglow" cx="0.5" cy="0.5" r="0.5">'
             '<stop offset="0" stop-color="#ffffff"/>'
             '<stop offset="0.4" stop-color="#ffe14b" stop-opacity="0.8"/>'
             '<stop offset="1" stop-color="#ffe14b" stop-opacity="0"/></radialGradient>')
    s.append('<pattern id="scan" width="6" height="6" patternUnits="userSpaceOnUse">'
             '<rect width="6" height="3" fill="#000000" opacity="0.22"/></pattern>')
    s.append('</defs>')
    s.append(rect(0, 0, W, H, "#06060d"))

    # the neon maze fills the middle
    s.append(maze(140, 700, 1860, 2060, 1000, 1360))

    # title over the top
    t1 = "C FROM ZERO"
    sc = 25
    w1 = pixel_text_width(t1, sc)
    s.append(draw_pixel_text(t1, (W - w1) / 2, 150, sc, "#ffe14b"))
    t2 = "MAC EDITION"
    sc2 = 20
    w2 = pixel_text_width(t2, sc2)
    s.append(draw_pixel_text(t2, (W - w2) / 2, 430, sc2, CYAN))

    # terminal subtitle just under the title
    s.append(f'<text x="{W/2}" y="650" font-family="\'Courier New\',monospace" font-size="48" font-weight="bold" text-anchor="middle" fill="{NEON}">&gt; build your own 3D engine in C_</text>')

    s.append(hud())

    # byline
    bl = "KEVIN THOMAS"
    sc3 = 13
    wbl = pixel_text_width(bl, sc3)
    s.append(draw_pixel_text(bl, (W - wbl) / 2, 2440, sc3, "#ffffff", aberr=False))

    # CRT scanlines over everything
    s.append(rect(0, 0, W, H, "url(#scan)"))
    s.append("</svg>")
    return "".join(s)


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_path = os.path.join(here, "CFZME.svg")
    with open(out_path, "w") as f:
        f.write(build())
    print("wrote", out_path)


if __name__ == "__main__":
    main()
