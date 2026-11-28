#!/usr/bin/env python3
"""Revision 4 drawing: docs/rev4/backplate-rev4.svg, drawn only from model.py.

    python tools/rev4/render.py

Runs check.py first and refuses to draw if any check fails.
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check as C  # noqa: E402
import model as M  # noqa: E402

ROOT = HERE.parent.parent
OUT = ROOT / "docs" / "rev4" / "backplate-rev4.svg"

PAPER, CARD, INK, MUTED, LINE = "#f4f1e9", "#fffdf8", "#1b1b1b", "#5d5a52", "#cfc8b8"
BOARD, BOARD_EDGE, PAD, PAD_EDGE, HOLE = "#1f5fae", "#123d73", "#d8b45c", "#8a6b28", "#1a1a18"
WARN = "#b3261e"
NETC = {"BAT+": "#c0392b", "GND": "#222222", "LED+": "#e07b12", "DIN": "#1d7a42", "VBUS": "#3d6fb6", "XIAO+": "#8e1b3f",
        "DIV": "#9b59e8", "SIG": "#00c8cf", "3V3": "#e0379c", "D0": "#86d630", "BOOST": "#8e1b3f", "EN": "#7a4fc9",
        "CELL-": "#555555"}
FONT = "system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,Consolas,'Liberation Mono',monospace"
RES_COL = {"black": "#111111", "brown": "#6b3a1f", "red": "#c62828", "orange": "#ef7d16",
           "yellow": "#f2d22e", "green": "#2e9b46", "blue": "#2f62c9", "violet": "#7d3fbf",
           "grey": "#8d8d8d", "white": "#f4f4f4", "gold": "#c9a227"}

out: list[str] = []


def esc(s):
    return html.escape(str(s))


def text(x, y, s, size=9, anchor="start", fill=INK, weight=None, mono=False, halo=None, rotate=None):
    st = f"font-family:{MONO if mono else FONT};font-size:{size}px;fill:{fill}"
    if weight:
        st += f";font-weight:{weight}"
    if halo:
        st += f";stroke:{halo};stroke-width:{max(2.2, size * 0.32):.2f}px;paint-order:stroke;stroke-linejoin:round"
    tr = f' transform="rotate({rotate} {x:.2f} {y:.2f})"' if rotate is not None else ""
    out.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" style="{st}"{tr}>{esc(s)}</text>')


def rect(x, y, w, h, fill="none", stroke="none", sw=1.0, rx=0.0, dash=None, opacity=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{opacity}"' if opacity is not None else ""
    out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{o}/>')


def circle(x, y, r, fill="none", stroke="none", sw=1.0):
    out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def line(x1, y1, x2, y2, stroke=INK, sw=1.0, dash=None, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" '
               f'stroke-width="{sw}" stroke-linecap="{cap}"{d}/>')


def poly(pts, stroke=INK, sw=1.0, fill="none", close=False, dash=None):
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + (" Z" if close else "")
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
               f'stroke-linejoin="round" stroke-linecap="round"{da}/>')


def wire(pts, color, sw):
    """Insulated wire: pale casing under a coloured core."""
    poly(pts, CARD, sw + 2.2)
    poly(pts, color, sw)


def panel(x, y, w, h, tag, title, sub=""):
    rect(x, y, w, h, CARD, LINE, 1.1, 8)
    circle(x + 24, y + 24, 13, INK)
    text(x + 24, y + 29, tag, 11, "middle", "#ffffff", 700)
    text(x + 46, y + 29, title, 14, "start", INK, 700)
    if sub:
        text(x + 46, y + 46, sub, 8.6, "start", MUTED)


class V:
    """Board-local mm to sheet units. mirror flips left-right (solder side)."""

    def __init__(self, ox, oy, k, mirror=False):
        self.ox, self.oy, self.k, self.mirror = ox, oy, k, mirror

    def x(self, mm):
        return self.ox + ((M.BOARD_W - mm) if self.mirror else mm) * self.k

    def y(self, mm):
        return self.oy + mm * self.k

    def p(self, xy):
        return self.x(xy[0]), self.y(xy[1])

    def hole(self, h):
        return self.x(M.hx(h[1])), self.y(M.hy(h[0]))


# ------------------------------------------------------------------ the board
def draw_board(v: V, labels=True, solder=False):
    k = v.k
    x0, x1 = sorted((v.x(0), v.x(M.BOARD_W)))
    rect(x0, v.y(0), x1 - x0, M.BOARD_H * k, BOARD, BOARD_EDGE, 1.4, 2.2 * k)
    # outer rails wrap round both ends to a pair of holes with a gap (parts.md, from the photo)
    for end in (0, 1):
        ex = 1.6 if end == 0 else M.BOARD_W - 1.6
        cxh = M.BOARD_H / 2
        top = [(M.hx(1) - 1.2 if end == 0 else M.hx(M.N_COLS_DRAWN) + 1.2, M.hy("T+")),
               (ex, M.hy("T+")), (ex, cxh - 2.2)]
        bot = [(M.hx(1) - 1.2 if end == 0 else M.hx(M.N_COLS_DRAWN) + 1.2, M.hy("B+")),
               (ex, M.hy("B+")), (ex, cxh + 2.2)]
        for pts in (top, bot):
            poly([v.p(p) for p in pts], "#e2c374", max(1.0, 0.5 * k))
        for yy in (cxh - 2.2, cxh + 2.2):
            circle(v.x(ex), v.y(yy), 0.75 * k, PAD, PAD_EDGE, 0.6)
            circle(v.x(ex), v.y(yy), 0.38 * k, HOLE)
    # strips and rails
    for col in range(1, M.N_COLS_DRAWN + 1):
        xx = v.x(M.hx(col))
        for rows in (M.UPPER, M.LOWER):
            ya, yb = v.y(M.hy(rows[0])), v.y(M.hy(rows[-1]))
            line(xx, ya, xx, yb, "#e2c374", 0.9 * k)
    for rail in M.RAILS:
        yy = v.y(M.hy(rail))
        line(v.x(M.hx(1)), yy, v.x(M.hx(M.N_COLS_DRAWN)), yy, "#e2c374", 0.9 * k)
    for col in range(1, M.N_COLS_DRAWN + 1):
        for row in M.UPPER + M.LOWER + M.RAILS:
            hx_, hy_ = v.hole((row, col))
            circle(hx_, hy_, 0.8 * k, PAD, PAD_EDGE, 0.6)
            circle(hx_, hy_, 0.4 * k, HOLE)


def draw_board_labels(v: V):
    k = v.k
    lk = dict(fill="#eaf1fb", weight=600, mono=True, halo=BOARD)
    for col in range(1, M.N_COLS_DRAWN + 1):
        xx = v.x(M.hx(col))
        text(xx, v.y(M.hy("T+") - 1.6), col, 0.62 * k * 1.6, "middle", **lk)
        text(xx, v.y(M.hy("B+") + 2.6), col, 0.62 * k * 1.6, "middle", **lk)
    for row in M.UPPER + M.LOWER:
        yy = v.y(M.hy(row)) + 0.35 * k
        sides = [M.hx(M.N_COLS_DRAWN) + 3.2]
        if row not in ("F", "E", "D", "C", "B"):
            sides.append(M.hx(1) - 3.2)
        for xmm in sides:
            text(v.x(xmm), yy, row, 0.95 * k, "middle", **lk)
    for rail, name, col in (("T+", "T+ BAT+", "#c0392b"), ("T-", "T- GND", INK),
                            ("B-", "B- empty", MUTED), ("B+", "B+ empty", MUTED)):
        edge = M.BOARD_W + 0.8
        text(v.x(edge), v.y(M.hy(rail)) + 0.35 * k, name, 0.78 * k,
             "end" if v.mirror else "start", col, 800, halo=CARD)


def draw_xiao(v: V, pin_labels=True):
    x0, y0, x1, y1 = M.body("X1")
    X0, X1 = sorted((v.x(x0), v.x(x1)))
    rect(X0, v.y(y0), X1 - X0, (y1 - y0) * v.k, "#16181b", "#4a4d52", 1.0, 1.0 * v.k)
    ux0, ux1 = sorted((v.x(x0 - 1.6), v.x(x0 + 6.0)))
    rect(ux0, v.y((y0 + y1) / 2 - 4.5), ux1 - ux0, 9 * v.k, "#b9c0c8", "#70767d", 0.8, 0.6 * v.k)
    sx0, sx1 = sorted((v.x(x0 + 6.6), v.x(x0 + 17.6)))
    rect(sx0, v.y(y0 + 3.4), sx1 - sx0, (y1 - y0 - 6.8) * v.k, "#a9b1b9", "#70767d", 0.7, 0.4 * v.k)
    cxm = (sx0 + sx1) / 2
    text(cxm, v.y((y0 + y1) / 2) - 0.2 * v.k, "XIAO ESP32-S3", 1.15 * v.k, "middle", "#26292c", 700)
    text(cxm, v.y((y0 + y1) / 2) + 1.5 * v.k, "face up · USB-C at col 1", 0.8 * v.k, "middle", "#3b3f44", 600)
    for name, h in M.PARTS["X1"]["pins"].items():
        px, py = v.hole(h)
        used = f"X1.{name}" not in M.UNUSED
        circle(px, py, 0.72 * v.k, PAD if used else "#7c7a72", PAD_EDGE, 0.6)
        circle(px, py, 0.33 * v.k, HOLE)
        if pin_labels:
            dy = -1.25 if h[0] == "F" else 1.25
            fill = "#ffe9a8" if used else "#8e9196"
            text(px, py + (dy * v.k) + (0.35 * v.k if dy > 0 else 0.1 * v.k), name, 0.72 * v.k, "middle",
                 fill, 700, halo="#16181b")


def draw_part(v: V, ref: str, labels=True):
    p = M.PARTS[ref]
    k = v.k
    pins = p["pins"]
    kind = p["kind"]
    if kind == "res":
        a, b = (v.hole(h) for h in pins.values())
        line(*a, *b, "#9a9a96", 0.28 * k)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ang = 0 if abs(b[1] - a[1]) < 1e-6 else 90
        L, W = 6.3 * k, 2.3 * k
        out.append(f'<g transform="translate({mx:.2f} {my:.2f}) rotate({ang})">')
        rect(-L / 2, -W / 2, L, W, "#9cc3e6", "#4f7fa8", 0.6, W / 2.4)
        for i, c in enumerate(p["bands"]):
            bx = -L / 2 + (0.75 + i * 0.95) * k if i < 4 else L / 2 - 1.2 * k
            rect(bx, -W / 2 + 0.1 * k, 0.5 * k, W - 0.2 * k, RES_COL[c])
        out.append("</g>")
        if labels:
            ref_label(v, ref, mx, my)
    elif kind == "cer":
        a, b = (v.hole(h) for h in pins.values())
        line(*a, *b, "#9a9a96", 0.28 * k)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        rect(mx - 2.6 * k, my - 1.35 * k, 5.2 * k, 2.7 * k, "#f2c230", "#b38a12", 0.6, 1.3 * k)
        text(mx, my + 0.35 * k, "104", 0.8 * k, "middle", "#5a4300", 700)
        if labels:
            ref_label(v, ref, mx, my)
    elif kind == "to92":
        xs = [v.hole(pins[n])[0] for n in ("S", "G", "D")]
        yy = v.hole(pins["S"])[1]
        x0, x1 = min(xs) - 1.0 * k, max(xs) + 1.0 * k
        # flat face toward the channel (down the page on the component side)
        body = [(x0, yy + 1.0 * k), (x1, yy + 1.0 * k), (x1, yy - 0.6 * k), (x1 - 1.0 * k, yy - 1.9 * k),
                (x0 + 1.0 * k, yy - 1.9 * k), (x0, yy - 0.6 * k)]
        poly(body, "#4a4a4a", 0.6, fill="#1b1b1b", close=True)
        for n in ("S", "G", "D"):
            hx_, hy_ = v.hole(pins[n])
            circle(hx_, hy_, 0.42 * k, "#c9c9c4")
            text(hx_, yy - 0.75 * k, n, 0.85 * k, "middle", "#f2dca6", 700)
        if labels:
            text((x0 + x1) / 2, yy + 2.6 * k, "Q1 flat face", 0.85 * k, "middle", INK, 800, halo=CARD)
    elif kind == "sot":
        bx0, by0, bx1, by1 = M.body(ref)
        X0, X1 = sorted((v.x(bx0), v.x(bx1)))
        rect(X0, v.y(by0), X1 - X0, (by1 - by0) * k, "#2e8b3e", "#14531f", 0.8, 0.5 * k)
        cxm = (X0 + X1) / 2
        rect(cxm - 1.45 * k, v.y(by0 + 4.0), 2.9 * k, 1.4 * k, "#141414", "#3a3a3a", 0.4)
        text(cxm, v.y(by0 + 6.9), "AO3401A", 0.8 * k, "middle", "#eafbee", 700)
        for n in ("G", "S", "D"):
            hx_, hy_ = v.hole(pins[n])
            circle(hx_, hy_, 0.55 * k, PAD, PAD_EDGE, 0.5)
            text(hx_, hy_ + 2.0 * k, n, 0.95 * k, "middle", "#ffffff", 700)
        if labels:
            text(cxm, v.y(by1) + 1.4 * k, "Q2 adapter", 0.85 * k, "middle", INK, 700, halo=CARD)
    elif kind == "boost":
        bx0, by0, bx1, by1 = M.body(ref)
        X0, X1 = sorted((v.x(bx0), v.x(bx1)))
        rect(X0, v.y(by0), X1 - X0, (by1 - by0) * k, "#24272b", "#111316", 0.8, 0.8 * k)
        cxm = (X0 + X1) / 2
        rect(cxm - 3.0 * k, v.y(by0 + 3.0), 6.0 * k, 5.0 * k, "#6f747a", "#9aa0a6", 0.5, 0.3 * k)   # inductor
        text(cxm, v.y(by0 + 10.4), "TPS61023", 0.75 * k, "middle", "#e8eaec", 700)
        for n, h in pins.items():
            hx_, hy_ = v.hole(h)
            circle(hx_, hy_, 0.55 * k, PAD, PAD_EDGE, 0.5)
            text(hx_, hy_ - 1.1 * k, n, 0.7 * k, "middle", "#ffffff", 700)
        if labels:
            text(cxm, v.y(by0) - 0.6 * k, "U1 MiniBoost", 0.85 * k, "middle", INK, 800, halo=CARD)
    elif kind == "elco":
        bx0, by0, bx1, by1 = M.body(ref)
        X0, X1 = sorted((v.x(bx0 + 1.2), v.x(bx1)))
        pa, pm = v.hole(pins["+"]), v.hole(pins["-"])
        line(*pa, X0 if not v.mirror else X1, pa[1], "#9a9a96", 0.3 * k)
        line(*pm, X0 if not v.mirror else X1, pm[1], "#9a9a96", 0.3 * k)
        rect(X0, v.y(by0), X1 - X0, (by1 - by0) * k, "#1d1d1d", "#4b4b4b", 0.7, 1.2 * k)
        sy = v.y(by0 + 0.3)
        rect(X0, sy, X1 - X0, 1.1 * k, "#c8c8c0")
        circle(*pa, 0.45 * k, "#c9c9c4")
        circle(*pm, 0.45 * k, "#c9c9c4")
        if labels:
            text((X0 + X1) / 2, sy + 0.85 * k, "−  stripe  −", 0.75 * k, "middle", "#333", 800)
            text((X0 + X1) / 2, v.y((by0 + by1) / 2) + 1.0 * k, "C3 1000 µF", 0.95 * k, "middle", "#f0ead8", 700)
            text(pa[0] - 1.25 * k, pa[1] + 0.4 * k, "+", 1.1 * k, "middle", NETC["LED+"], 800, halo=CARD)


# where each refdes sits, as (dx, dy) in mm from the body centre, and its anchor
REF_AT = {"R1": (0.0, -1.75, "middle"), "R2": (0.0, -1.75, "middle"), "R4": (0.0, -1.75, "middle"),
          "R6": (0.0, -1.75, "middle"), "R3": (-4.6, 0.35, "end"), "R5": (4.6, 1.6, "start"),
          "C1": (0.0, -1.85, "middle"), "C2": (0.0, -1.85, "middle")}


def ref_label(v, ref, mx, my):
    dx, dy, an = REF_AT[ref]
    if v.mirror and an != "middle":
        an = "start" if an == "end" else "end"
        dx = -dx
    text(mx + dx * v.k, my + dy * v.k, ref, 0.95 * v.k, an, INK, 800, halo=CARD)


def draw_links(v: V, labels=True):
    for ln in M.LINKS:
        pts = [v.p(pt) for pt in C.link_points(ln)]
        wire(pts, NETC[ln["color"]], 0.5 * v.k)
        for pt in (pts[0], pts[-1]):
            circle(*pt, 0.42 * v.k, NETC[ln["color"]], CARD, 0.6)
        if labels:
            lx, ly = label_spot(ln, pts)
            text(lx, ly, ln["id"], 0.85 * v.k, "middle", NETC[ln["color"]], 800, halo=CARD)


LINK_LABEL = {"L1": (0.0, -1.5), "L3": (0.0, -1.5), "L6": (0.0, -1.5), "L7": (0.0, -1.5),
              "L8": (0.0, -1.5), "L9": (0.0, -1.5)}


def label_spot(ln, pts):
    if ln["id"] in ("L1", "L3", "L6", "L7", "L8", "L9", "L12"):
        (ax, ay), (bx, by) = pts[0], pts[-1]
        return (ax + bx) / 2 + 1.6 * VK[0], (ay + by) / 2 + 0.4 * VK[0]
    if ln["id"] == "L10":
        (ax, ay), (bx, by) = pts[0], pts[-1]
        return (ax + bx) / 2, ay - 0.55 * VK[0]
    if ln["id"] == "L4":
        return (pts[3][0] + pts[4][0]) / 2, pts[3][1] - 0.7 * VK[0]
    if ln["id"] == "L5":
        return pts[2][0] + 1.6 * VK[0], (pts[2][1] + pts[3][1]) / 2 - 2.0 * VK[0]
    if ln["id"] == "L11":
        return (pts[1][0] + pts[2][0]) / 2, pts[1][1] + 2.6 * VK[0]
    return pts[len(pts) // 2]


VK = [1.0]


def wire_end_world(e):
    kind, val = e
    if kind == "hole":
        return M.world(val)
    if kind == "part":
        return M.part_pin_world(*val.split("."))
    mod, pin = val.split(".")
    return M.MODULES[mod]["pins"][pin]





def draw_landings(v: V):
    """Where each case wire lands on the board, as a dot and a tag (component side)."""
    spots = {"W1": (0.0, -3.0, "middle"), "W2": (0.0, -3.0, "middle"), "W3": (0.0, -1.0, "middle"),
             "W4": (-1.1, 0.35, "end"), "W14": (0.0, -3.0, "middle"), "W15": (1.1, -1.0, "start"),
             "W6": (-1.0, 0.35, "end"), "W16": (-1.0, 0.35, "end"), "W7": (0.0, -1.0, "middle"),
             "W8": (1.1, 0.35, "start"), "W9": (0.0, -1.0, "middle"), "W10": (1.0, 0.35, "start"),
             "W11": (0.0, 2.6, "middle"), "W12": (0.0, -1.0, "middle")}
    for w in M.WIRES:
        ends = [e[1] for e in (w["a"], w["b"]) if e[0] == "hole"]
        if not ends:
            continue
        hx_, hy_ = v.hole(ends[0])
        c = NETC[w["color"]]
        circle(hx_, hy_, 0.62 * v.k, c, "#ffffff", 0.9)
        dx, dy, an = spots[w["id"]]
        text(hx_ + dx * v.k, hy_ + dy * v.k, w["id"], 0.82 * v.k, an, c, 800, halo=CARD)


def draw_power(x, y, w, h):  # noqa: C901
    """How the charger fills the cell and how the cell's power reaches every part."""
    panel(x, y, w, h, "H", "Power — how the cell is charged, and where its current goes",
          "Wire and link IDs match panel B and the case sheet. Red BAT+ (the cell), maroon boost 5 V, purple En, "
          "black GND, orange LED+, pink 3V3, blue USB 5 V.")
    R, G, O, P, B, X, E = (NETC["BAT+"], NETC["GND"], NETC["LED+"], NETC["3V3"], NETC["VBUS"], NETC["BOOST"],
                           NETC["EN"])

    def box(bx, by, bw, bh, title, lines, edge=LINE, fill="#fbf8f1"):
        rect(bx, by, bw, bh, fill, edge, 1.3, 6)
        text(bx + 10, by + 17, title, 9.6, "start", INK, 800)
        for i, s in enumerate(lines):
            text(bx + 10, by + 31 + i * 11.5, s, 7.8, "start", INK)

    def lab(lx, ly, s, col, anchor="middle"):
        text(lx, ly, s, 7.6, anchor, col, 800, halo=CARD)

    def arrow(ax, ay, d, col):
        s = 5.0
        pts = {"r": [(ax, ay), (ax - s, ay - s * 0.7), (ax - s, ay + s * 0.7)],
               "l": [(ax, ay), (ax + s, ay - s * 0.7), (ax + s, ay + s * 0.7)],
               "d": [(ax, ay), (ax - s * 0.7, ay - s), (ax + s * 0.7, ay - s)],
               "u": [(ax, ay), (ax - s * 0.7, ay + s), (ax + s * 0.7, ay + s)]}[d]
        poly(pts, col, 0.8, fill=col, close=True)

    ox, oy = x, y
    gnd_y = oy + 396
    box(ox + 28, oy + 96, 150, 74, "USB-C charge port", ["the sign's bottom edge", "5 V USB-A charger,",
                                                         "USB-A to USB-C cable"], edge=B)
    box(ox + 236, oy + 78, 236, 160, "Charger · TP4056 + DW01A board", [
        "HiLetgo 3-pack (Amazon B07PKND8KG)",
        "1 A: R_PROG 1.2 kΩ, marked 122 (TP4056 p.2)",
        "float 4.137–4.263 V · ends at 1/10 of 1 A",
        "DW01A + FS8205A protect B− → OUT−",
        "no power path: the sign runs from the cell,",
        "plugged in or not (like rev 3's 4410)",
        "IN+ / IN−: leave unconnected"], edge=B)
    box(ox + 236, oy + 304, 236, 74, "Cell · PKCELL LP785060 (Adafruit 328)", [
        "1S Li-ion 2500 mAh, 3.0–4.2 V",
        "1.5 A max charge and continuous discharge",
        "lead: JST-PH plug → socket pigtail on B+ / B−"], edge=R)
    line(ox + 178, oy + 127, ox + 231, oy + 127, B, 3.0)
    arrow(ox + 236, oy + 127, "r", B)
    lab(ox + 207, oy + 119, "5 V", B)
    for lx, col in ((ox + 330, R), (ox + 352, G)):
        line(lx, oy + 238, lx, oy + 304, col, 2.6)
    lab(ox + 362, oy + 268, "B+ / B− · JST-PH (2 A)", INK, "start")
    lab(ox + 362, oy + 280, "red +, black −", MUTED, "start")
    lab(ox + 318, oy + 262, "charge ↓", B, "end")
    lab(ox + 318, oy + 276, "run ↑", R, "end")
    text(ox + 466, oy + 196, "OUT+", 7.4, "end", R, 800)
    text(ox + 466, oy + 222, "OUT−", 7.4, "end", G, 800)
    bus = ox + 560
    line(ox + 472, oy + 193, bus, oy + 193, R, 3.0)
    lab(ox + 516, oy + 185, "W1 → T+ col 21", R)
    line(bus, oy + 100, bus, oy + 330, R, 5.0)
    text(bus - 9, oy + 316, "T+ rail · BAT+ (the cell)", 8.6, "middle", R, 800, rotate=-90, halo=CARD)
    # boost branch: T+ col 29 -> W14 -> MiniBoost -> W5 -> 1N5817 -> W4 -> XIAO 5V
    line(bus, oy + 121, ox + 600, oy + 121, R, 1.8)
    arrow(ox + 605, oy + 121, "r", R)
    lab(ox + 582, oy + 113, "W14", R)
    box(ox + 605, oy + 90, 124, 74, "U1 MiniBoost 5 V", ["TPS61023 · a26–a29", "Vin ← W14 · GND ← W15",
                                                         "En ← W13 (SW1)"], edge=X)
    line(ox + 729, oy + 121, ox + 801, oy + 121, X, 1.8)
    arrow(ox + 806, oy + 121, "r", X)
    lab(ox + 765, oy + 113, "W5 · 1N5817 · W4", X)
    # switch: SW1 OFF -> W13 -> En, COM -> W2 -> T-
    box(ox + 605, oy + 186, 124, 50, "SW1 · enable only", ["OFF grounds En: boost off", "COM ← W2 (GND)"],
        edge=E)
    line(ox + 667, oy + 186, ox + 667, oy + 169, E, 1.8)
    arrow(ox + 667, oy + 164, "u", E)
    lab(ox + 676, oy + 178, "W13", E, "start")
    # divider and panel branches
    line(bus, oy + 258, ox + 801, oy + 258, R, 1.8)
    arrow(ox + 806, oy + 258, "r", R)
    lab(ox + 683, oy + 250, "T+ col 9 → L12 → R1 (strip 9)", R)
    line(bus, oy + 300, ox + 801, oy + 300, R, 3.0)
    arrow(ox + 806, oy + 300, "r", R)
    lab(ox + 683, oy + 292, "T+ col 23 → L8 (Q2 source), col 25 → L9 (R5)", R)
    poly([(ox + 472, oy + 219), (ox + 508, oy + 219), (ox + 508, gnd_y), (ox + 1392, gnd_y)], G, 3.0)
    lab(ox + 516, oy + 330, "W3", G, "start")
    text(ox + 950, gnd_y + 16, "T- rail · GND (charger OUT−). Returns: L1 XIAO, L3 divider, L6 Q1, L7, W15 MiniBoost, "
         "W2 SW1, W7 panel, W9 panel input, W12 PIR; then W3 (T- col 24) to OUT−", 7.8, "middle", G, 700)
    box(ox + 806, oy + 84, 292, 70, "XIAO ESP32-S3 (soldered, stays)", [
        "5V pin (f1, via j1) → its own regulator → 3V3",
        "no battery pads: the 5V pin is the only input",
        "D1 battery · D4 LED power · D3 data · D0 PIR"])
    box(ox + 806, oy + 172, 292, 62, "Battery sense (rev 3)", [
        "R1 470 kΩ → DIV → R2 470 kΩ → GND; C1 100 nF",
        "XIAO D1 reads half the cell voltage (L4)"])
    box(ox + 806, oy + 252, 292, 86, "LED power switch · Q2 AO3401A (rev 3)", [
        "source on T+; drain → L10 → LED+ strip, col 27",
        "R5 100 kΩ to T+ holds it off (gate = source)",
        "XIAO D4 → Q1 2N7000 pulls its gate low → on",
        "AO3401A ≤ 85 mΩ at VGS −2.5 V (AOS p.2)"])
    line(ox + 1098, oy + 112, ox + 1155, oy + 112, P, 2.4)
    arrow(ox + 1160, oy + 112, "r", P)
    lab(ox + 1129, oy + 104, "3V3", P)
    box(ox + 1160, oy + 84, 210, 70, "PIR (AM312) + C4", [
        "+ from 3V3 (j3, W10)", "O → D0 (W11): wakes the XIAO", "− to GND (W12)"])
    line(ox + 1000, oy + 172, ox + 1000, oy + 159, NETC["DIV"], 1.6)
    arrow(ox + 1000, oy + 154, "u", NETC["DIV"])
    lab(ox + 1010, oy + 167, "D1", NETC["DIV"], "start")
    poly([(ox + 1098, oy + 140), (ox + 1118, oy + 140), (ox + 1118, oy + 284), (ox + 1103, oy + 284)],
         NETC["SIG"], 1.6)
    arrow(ox + 1098, oy + 284, "l", NETC["SIG"])
    lab(ox + 1126, oy + 214, "D4", NETC["SIG"], "start")
    line(ox + 1098, oy + 316, ox + 1155, oy + 316, O, 3.0)
    arrow(ox + 1160, oy + 316, "r", O)
    lab(ox + 1129, oy + 308, "W6", O)
    box(ox + 1160, oy + 252, 210, 86, "LED panel · 8 × 32 WS2812B", [
        "+ in: middle lead (W6, f27) and plug red (W16, g27)", "− out through the middle lead (W7)",
        "≤ 1.0 A: firmware LED cap (default)", "C3 1000 µF across LED+ and GND"], edge=O)
    line(ox + 1392, oy + 119, ox + 1392, gnd_y, G, 2.0)
    line(ox + 1370, oy + 119, ox + 1392, oy + 119, G, 2.0)
    line(ox + 1370, oy + 295, ox + 1392, oy + 295, G, 2.0)
    lab(ox + 1400, oy + 123, "W12", G, "start")
    lab(ox + 1400, oy + 299, "W7", G, "start")
    line(ox + 900, oy + 338, ox + 900, gnd_y, G, 2.0)
    lab(ox + 908, oy + 372, "board parts → T-", G, "start")
    yy = oy + 438
    text(ox + 28, yy, "HOW IT BEHAVES", 9.5, "start", INK, 800)
    rows = [
        ("Switch OFF", "SW1 grounds En: MiniBoost and XIAO off, R5 holds Q2 off. The cell still feeds the "
                       "charger, divider, Q2 and the En pull-up."),
        ("Switch OFF, USB-C in", "The cell charges at up to 1 A; the sign stays off."),
        ("Switch ON, USB-C in", "The sign runs from the cell; the charger's 1 A covers it and charges with the rest."),
        ("XIAO's own USB-C", "Flashing only, with SW1 OFF (the 1N5817 keeps USB out of the MiniBoost)."),
        ("Battery in HA", "D1 reads the cell through R1/R2 (rev 3 divider, on BAT+ via L12)."),
    ]
    for i, (a_, b_) in enumerate(rows):
        text(ox + 28, yy + 18 + i * 14, a_, 8.0, "start", INK, 800)
        text(ox + 170, yy + 18 + i * 14, b_, 8.0, "start", INK)
    rx = ox + 880
    text(rx, yy, "RATINGS ON THE CELL'S PATH (panel 1.0 A cap + MiniBoost input at Wi-Fi peaks)", 9.5, "start",
         INK, 800)
    rat = [
        ("JST-PH plug + socket", "2 A per contact"),
        ("DW01A trip (protection)", "120–180 mV across 2 × FS8205A (21–35 mΩ each): ≥ 1.7 A"),
        ("W1, W3, W6, W7", "20 AWG silicone"),
        ("Cell", "1.5 A continuous (PKCELL p.2)"),
        ("SW1 (0.5 A)", "carries only the En pull-up: 100 kΩ from Vin"),
    ]
    for i, (a_, b_) in enumerate(rat):
        text(rx, yy + 18 + i * 14, a_, 8.0, "start", INK, 800)
        text(rx + 150, yy + 18 + i * 14, b_, 8.0, "start", INK)


# ------------------------------------------------------------------ panels
def draw_case_pointer(x, y, w, h):
    panel(x, y, w, h, "A", "Case wiring — on its own sheet, to scale: docs/rev4/case-wiring-rev4.svg",
          "Every terminal of the charger, cell, switch, panel leads, panel input plug and PIR, every wire end to end, "
          "routed around the case's ribs, posts and keyholes (tools/rev4/case_wiring.py, checked by check.py).")


def draw_component_side(x, y, w, h):  # noqa: C901
    panel(x, y, w, h, "B", "Component side — parts, jumpers and wire landings",
          "Every link is an insulated jumper on THIS side. Column numbers = the board's printed row numbers.")
    k = 7.4
    v = V(x + 52, y + 74, k)
    VK[0] = k
    draw_board(v)
    for ref in M.PARTS:
        if ref != "X1":
            draw_part(v, ref)
    draw_links(v)
    draw_xiao(v)
    draw_landings(v)
    draw_board_labels(v)


def draw_solder_side(x, y, w, h):
    panel(x, y, w, h, "C", "Solder side — mirrored, what to solder",
          "Flip the board left to right. Gold dots = a joint goes here. No wires run on this side.")
    k = 7.4
    v = V(x + 52, y + 74, k, mirror=True)
    VK[0] = k
    draw_board(v)
    used = {}
    for ref, p in M.PARTS.items():
        for pin, hle in p["pins"].items():
            used[hle] = ref
    for ln in M.LINKS:
        used[ln["a"]] = ln["id"]
        used[ln["b"]] = ln["id"]
    for wr in M.WIRES:
        for e in (wr["a"], wr["b"]):
            if e[0] == "hole":
                used[e[1]] = wr["id"]
    for hle, who in used.items():
        px, py = v.hole(hle)
        circle(px, py, 0.95 * k, "#ffcf3a", "#7a5a00", 1.0)
        circle(px, py, 0.35 * k, HOLE)
    draw_board_labels(v)
    # warning at the outer-rail gaps
    for xmm in (1.6, M.BOARD_W - 1.6):
        X = v.x(xmm)
        text(X + (2.2 * k if xmm > 40 else -2.2 * k) * (-1 if v.mirror else 1), v.y(M.BOARD_H / 2) + 0.4 * k,
             "never bridge", 0.85 * k, "start" if (xmm > 40) == v.mirror else "end", WARN, 800, halo=CARD)


def draw_pinouts(x, y, w, h):
    panel(x, y, w, h, "D", "Pinouts used on this sheet — each from its source",
          "Every part, its pinout and its source: docs/rev4/parts.md.")
    cy = y + 76
    # XIAO as mounted
    text(x + 24, cy, "XIAO ESP32-S3, face up, USB-C toward column 1", 10, "start", INK, 700)
    k = 9.0
    bx, by = x + 60, cy + 34
    rect(bx, by, 21 * k, 17.8 * k, "#16181b", "#4a4d52", 1.0, 6)
    rect(bx - 1.6 * k, by + 4.4 * k, 7.6 * k, 9 * k, "#b9c0c8", "#70767d", 0.8, 3)
    for i in range(7):
        px = bx + (2.88 + i * 2.54) * k
        for row, names, yy, ny, ly in (("f", M.XIAO_F, by + 1.27 * k, by - 6, by - 17),
                                       ("b", M.XIAO_B, by + 16.53 * k, by + 17.8 * k + 13, by + 17.8 * k + 24)):
            name = names[i]
            used = f"X1.{name}" not in M.UNUSED
            circle(px, yy, 0.8 * k, PAD if used else "#7c7a72", PAD_EDGE, 0.7)
            circle(px, yy, 0.35 * k, HOLE)
            text(px, ny, name, 8.4, "middle", INK if used else "#9a968c", 700)
            text(px, ly, f"{row}{i + 1}", 6.6, "middle", MUTED, 600, mono=True)
    text(bx - 2.4 * k, by - 6, "row f", 7.2, "end", MUTED, 700)
    text(bx - 2.4 * k, by + 17.8 * k + 13, "row b", 7.2, "end", MUTED, 700)
    text(bx + 10.5 * k, by + 9.3 * k, "USB-C ←", 8.4, "middle", "#c9ced4", 700)
    sy = by + 17.8 * k + 46
    text(x + 24, sy, "Source: Seeed front pinout (USB-C up: D0–D6 left, 5V GND 3V3 D10–D7 right), turned so", 7.6,
         "start", MUTED)
    text(x + 24, sy + 11, "USB-C points to column 1. Grey = not connected. Firmware: D0 PIR, D1 battery, D3 data, "
         "D4 LED power.", 7.6, "start", MUTED)
    # Q1, Q2, PIR
    qx = x + 24
    qy = sy + 40
    text(qx, qy, "Q1 2N7000 (TO-92)", 10, "start", INK, 700)
    text(qx, qy + 14, "Flat face toward you, legs down: S  G  D (left to right).", 8, "start", INK)
    text(qx, qy + 26, "Verified with your meter. On the board: flat face toward the channel.", 7.6, "start", MUTED)
    text(qx, qy + 52, "Q2 AO3401A on the SOT-23 adapter", 10, "start", INK, 700)
    text(qx, qy + 66, "Chip: pin 1 G (dot), 2 S, 3 D (single leg). AOS datasheet Rev 3.1, p.1.", 8, "start", INK)
    text(qx, qy + 78, "Adapter header, verified on your part: G (f22) · S (middle, f23) · D (f24).", 8, "start",
         INK)
    text(qx, qy + 104, "PIR (AM312 type)", 10, "start", INK, 700)
    text(qx, qy + 118, "Wire by the marks printed beside its pins: + to W10 (3V3), O to W11 (D0), − to W12 (GND).",
         8, "start", INK)
    text(qx, qy + 130, "Two AM312 modules on sale have opposite pin orders; the marks are the truth.", 7.6, "start",
         WARN, 600)
    mx = qx + 425
    text(mx, qy, "U1 MiniBoost 5 V (Adafruit 4654, TPS61023)", 10, "start", INK, 700)
    text(mx, qy + 14, "Header, component side up, left to right: Vin GND 5V En (a26–a29).", 8, "start", INK)
    text(mx, qy + 26, "Adafruit MiniBoost.brd JP1 4-3-2-1. En: 100 kΩ pull-up to Vin.", 7.6, "start", MUTED)
    text(mx, qy + 52, "Charger: TP4056 + DW01A USB-C board", 10, "start", INK, 700)
    text(mx, qy + 66, "USB-C end: IN+ / IN− (unused). Far end: OUT+ B+ B− OUT−.", 8, "start", INK)
    text(mx, qy + 78, "Wire by the printed labels. Ground the sign from OUT−, never B−.", 7.6, "start", WARN, 600)
    text(mx, qy + 104, "1N5817 (DO-41)", 10, "start", INK, 700)
    text(mx, qy + 118, "Band = cathode, toward j1 (the XIAO). 0.32 V max at 0.1 A (onsemi).", 8, "start", INK)


def table(x, y, cols, rows, size=7.6, lh=13.0, head=True):
    if head:
        for cx_, name, _ in cols:
            text(x + cx_, y, name, size - 0.4, "start", MUTED, 700)
        y += lh
    for r in rows:
        for (cx_, _, mono), val in zip(cols, r):
            text(x + cx_, y, val, size, "start", INK, None, mono=mono)
        y += lh
    return y


def draw_tables(x, y, w):
    """Draws the tables, then slips the panel behind them sized to fit."""
    start = len(out)
    yy = y + 76
    text(x + 24, yy, "PARTS", 9.5, "start", INK, 800)
    rows = []
    for ref, p in M.PARTS.items():
        if ref == "X1":
            holes = "f1–f7, b1–b7"
        else:
            holes = "  ".join(f"{pin}:{M.hname(hh)}" if p['kind'] in ('to92', 'sot', 'elco') else M.hname(hh)
                              for pin, hh in p["pins"].items())
        bands = " ".join(p.get("bands", [])) if p["kind"] == "res" else ""
        rows.append([ref, p["value"], holes, bands])
    yy = table(x + 24, yy + 16, [(0, "REF", True), (34, "VALUE", False), (150, "HOLES", True),
                                 (330, "BANDS (read away from brown tol.)", False)], rows)
    text(x + 24, yy + 10, "JUMPERS — all on the component side, insulated", 9.5, "start", INK, 800)
    rows = [[ln["id"], M.hname(ln["a"]), M.hname(ln["b"]), f"{ln['awg']} AWG", ln["what"]] for ln in M.LINKS]
    yy = table(x + 24, yy + 26, [(0, "ID", True), (34, "FROM", True), (90, "TO", True), (150, "WIRE", False),
                                 (200, "WHAT", False)], rows)
    text(x + 24, yy + 10, "CASE WIRES", 9.5, "start", INK, 800)

    def endname(e):
        kind, val = e
        if kind == "hole":
            return M.hname(val)
        if kind == "part":
            return val.replace("U1.", "MiniBoost ")
        return val.replace("SD1.A", "1N5817 anode").replace("SD1.K", "1N5817 band").replace("BT1.", "battery ").replace("SW1.", "switch ").replace("PNL.", "panel ") \
            .replace("MID.", "panel middle ").replace("PIR.", "PIR ").replace("CHG.", "charger ")
    rows = [[w_["id"], endname(w_["a"]), endname(w_["b"]), f"{w_['awg']} AWG", w_["what"]] for w_ in M.WIRES]
    yy = table(x + 24, yy + 26, [(0, "ID", True), (34, "FROM", False), (150, "TO", True), (230, "WIRE", False),
                                 (280, "WHAT", False)], rows)
    body_ = out[start:]
    del out[start:]
    panel(x, y, w, yy - y + 8, "E", "Parts, jumpers and wires — generated from the same data as the drawing",
          "Holes: row letter + column (j9 = row J, column 9). Rails: T+ / T- + column.")
    out.extend(body_)
    return yy + 8


def nets_with_holes():
    d, occ, terms = C.build()
    res = []
    for net, members in M.NETS.items():
        holes = sorted({M.hname(h) for h, who in occ.items()
                        if d.find(("hole",) + h) == d.find(members[0])},
                       key=lambda s: (s[0] not in "jihgfedcba", s))
        res.append((net, ", ".join(members), ", ".join(holes)))
    return res


def draw_netlist(x, y, w):
    start = len(out)
    yy = y + 76
    for net, members, holes in nets_with_holes():
        text(x + 24, yy, net, 8.4, "start", INK, 800)
        text(x + 130, yy, members, 7.6, "start", INK)
        text(x + 130, yy + 11, "holes: " + (holes or "— (case wiring only)"), 7.2, "start", MUTED, mono=True)
        yy += 27
    text(x + 24, yy + 2, "Not connected: XIAO D2, D5, D6, D7, D8, D9, D10; switch ON throw; charger IN+, IN−; "
         "bottom rails B- and B+.",
         7.8, "start", WARN, 700)
    yy += 26
    text(x + 24, yy, "CONTINUITY CHECKS — meter on beep, XIAO not fitted, battery unplugged", 9.5, "start", INK, 800)
    checks = [
        ("T+ to T-", "no short: the needle kicks (C3, MiniBoost caps), then reads high"),
        ("T+ to j27", "no short: one way shows Q2's diode, the other way reads high"),
        ("j27 to T-", "no short: the needle kicks as C3 charges, then reads high"),
        ("T+ to h9", "beep: L12, BAT+ to R1"),
        ("MiniBoost En to T-", "switch OFF: beep (W13, SW1, W2). Switch ON: silent"),
        ("T+ col 29 to Vin pad", "beep: W14"),
        ("T- col 30 to GND pad", "beep: W15"),
        ("j1 to MiniBoost 5V", "diode mode: about 0.2–0.3 V one way (1N5817), open the other"),
        ("f12 to a2", "beep: L4, divider to D1"),
        ("a5 to h18", "beep: L5, D4 to Q1 gate"),
        ("a4 to c10", "beep: L11, D3 to R6"),
        ("h24 to h27", "beep: L10, Q2 drain to LED+"),
        ("f23 to T+", "beep: L8, Q2 source to BAT+"),
        ("f17 to T-", "beep: L6, Q1 source to GND"),
        ("c14 to e14", "beep: R6 output strip"),
        ("T+ ends", "the two holes at each board end stay unjoined (outer rails)"),
        ("charger OUT− to T-", "beep: W3"),
        ("charger OUT+ to T+", "beep: W1, whatever the switch"),
        ("charger B+ to OUT+", "beep: one copper net on the board"),
        ("charger B− to OUT−", "no beep: the protection MOSFETs sit between them"),
    ]
    yy = table(x + 24, yy + 16, [(0, "BETWEEN", True), (110, "EXPECT", False)], checks)
    text(x + 24, yy + 12, "SOLDER ORDER", 9.5, "start", INK, 800)
    yy += 28
    for i, s in enumerate(M.SOLDER_ORDER, 1):
        text(x + 24, yy, f"{i}.", 7.8, "start", MUTED, 700)
        text(x + 40, yy, s, 7.8, "start", INK)
        yy += 13
    body_ = out[start:]
    del out[start:]
    panel(x, y, w, yy - y + 6, "F", "Netlist and checks — proved by tools/rev4/check.py before drawing",
          "Every net joined, no two nets touching, unused XIAO pins open, one lead per hole, no jumper over a lead "
          "or a part.")
    out.extend(body_)
    return yy + 6


def draw_notes(x, y, w, h):
    panel(x, y, w, h, "G", "Read before soldering",
          "Revision 4 = revision 3 plus what the first rev 4 attempt fixed. How it got here: docs/rev4/README.md.")
    notes = [
        ("Kept from rev 4", "MiniBoost on a26–a29 and the 1N5817 into j1: the XIAO has no battery pads. SW1 "
                            "switches only En."),
        ("Back to rev 3", "Battery sense is rev 3's R1/R2 470 kΩ + C1, not the first attempt's Q3/Q4 stage."),
        ("New: L12", "j9 to T+ col 9: strip 9 lost its switched feed, so L12 brings BAT+ to the divider."),
        ("Charger", "TP4056 + DW01A board where the 6091 was (not owned). Cell on B+/B−; the sign on OUT+/OUT−."),
        ("Charging", "1 A from a USB-A charger and an A-to-C cable (no CC resistors on the board, so C-to-C "
                     "won't charge)."),
        ("Ground", "The sign's ground is OUT− (T-). B− is the cell's − before the protection MOSFETs."),
        ("No back wiring", "All jumpers lie on the component side. L4, L5 and L11 run below row A."),
        ("Bottom rails", "B- and B+ are not used. LED+ is the upper strip of column 27 (j27–f27)."),
        ("Outer rails", "The outer rails wrap round both ends to two holes with a gap. Never bridge them."),
        ("Switch", "SW1 COM to GND (W2), OFF throw to MiniBoost En (W13). It carries no load current."),
        ("XIAO USB-C", "Flashing only, with SW1 OFF. Or flash over Wi-Fi (OTA)."),
        ("Firmware", "ESPHome Device Builder, homeassistant/esphome/lite-brite-entryway.yaml (USB first, then OTA). HA shows \"XIAO-ESP32S3-rev4, LED cap 1000 mA\"."),
        ("Middle leads", "The backplate needs a passage for the panel's middle power leads: drill it."),
        ("Panel power", "Both red leads take LED+: middle lead W6 at f27, input plug W16 at g27. Q2 switches both."),
        ("Data level", "If DIN ever glitches, an SN74LV1T34 goes at the panel plug, fed from W16: no board change."),
    ]
    yy = y + 76
    for head, body_ in notes:
        text(x + 24, yy, head, 8.6, "start", WARN if head in ("Outer rails", "Ground") else INK, 800)
        text(x + 132, yy, body_, 7.8, "start", INK)
        yy += 17


def main() -> int:
    problems = C.check()
    if problems:
        for p in problems:
            print("FAIL:", p)
        print("not drawing: fix the model first")
        return 1
    W_, H_ = 1600, 2580
    text(40, 52, "LITE-BRITE  ·  PERFBOARD + CASE WIRING  ·  REVISION 4", 20, "start", INK, 800)
    text(40, 72, "Revision 3 plus what the first rev 4 attempt fixed (MiniBoost, 1N5817, switch on En), with a TP4056 charger. "
         "Checked by tools/rev4/check.py.", 9, "start", MUTED)
    draw_case_pointer(24, 92, 1552, 62)
    yh = 92 + 62 + 16
    draw_power(24, yh, 1552, 530)
    yb = yh + 530 + 16
    draw_component_side(24, yb, 768, 500)
    draw_solder_side(808, yb, 768, 500)
    draw_pinouts(24, yb + 516, 768, 500)
    draw_notes(808, yb + 516, 768, 500)
    end = draw_tables(24, yb + 1032, 1552)
    nl_y = end + 16
    H_ = int(round(draw_netlist(24, nl_y, 1552) + 24))
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="100%" '
           f'height="100%" viewBox="0 0 {W_} {H_}" role="img" aria-labelledby="t d">\n'
           f'<title id="t">Lite-Brite perfboard and case wiring, revision 4</title>\n'
           f'<desc id="d">Every part, jumper and case wire, drawn from one checked model.</desc>\n'
           f'<rect width="{W_}" height="{H_}" fill="{PAPER}"/>\n' + "\n".join(out) + "\n</svg>\n")
    OUT.write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(svg):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
