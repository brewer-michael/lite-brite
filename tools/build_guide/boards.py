"""Hole-accurate breadboard and perfboard diagrams for the build guide (SVG strings)."""
import pathlib, html as H

P = 16  # hole pitch in px

ROW_Y = {"T+": 0, "T-": 1, "a": 3, "b": 4, "c": 5, "d": 6, "e": 7, "f": 10, "g": 11, "h": 12, "i": 13, "j": 14, "B-": 16, "B+": 17}
COL = {"BAT+": "#d7312e", "GND": "#222", "LED+": "#f08a1d", "DATA": "#2e9e4a", "SIG": "#2b6fd6", "3V3": "#c8166b"}


class Board:
    def __init__(self, cols, perf=False, x0=100, y0=56):
        self.cols, self.perf, self.x0, self.y0 = cols, perf, x0, y0
        self.lc = '#eef2ea' if perf else '#1c2230'

    def xy(self, a, b):
        col, row = (b, a) if isinstance(a, str) else (a, b)
        return self.x0 + col * P, self.y0 + ROW_Y[row] * P

    def width(self):
        return self.x0 + (self.cols + 1) * P + 30

    def draw(self):
        w = (self.cols + 1) * P + 16
        h = 18 * P + 10
        x, y = self.x0 - P - 8, self.y0 - 10
        fill = "#2a6b3d" if self.perf else "#f1efe7"
        edge = "#163a21" if self.perf else "#bfb9a8"
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{edge}"/>']
        # channel
        cy = self.y0 + 8.5 * P
        out.append(f'<rect x="{x}" y="{cy - 4}" width="{w}" height="8" fill="{"#1d4a2a" if self.perf else "#e3dfd2"}"/>')
        # rail lines
        for row, c in (("T+", "#d7312e"), ("T-", "#3a4a9a"), ("B-", "#3a4a9a"), ("B+", "#d7312e")):
            yy = self.y0 + ROW_Y[row] * P
            off = -6 if row.endswith("+") and row.startswith("T") or row == "B-" else 6
            out.append(f'<line x1="{self.x0 - 4}" y1="{yy + off}" x2="{self.x0 + self.cols * P + 4}" y2="{yy + off}" stroke="{c}" stroke-width="1.2"/>')
        hole = "#d9c27a" if self.perf else "#8f8a7c"
        for col in range(1, self.cols + 1):
            for row in ROW_Y:
                if row in ("T+", "T-", "B-", "B+") and col % 6 == 0:
                    continue  # rails skip a hole every group of five
                hx, hy = self.xy(col, row)
                out.append(f'<rect x="{hx - 1.8}" y="{hy - 1.8}" width="3.6" height="3.6" fill="{hole}"/>')
            if col == 1 or col % 5 == 0:
                lc = "#dfe" if self.perf else "#555"
                out.append(f'<text x="{self.xy(col, "a")[0]}" y="{self.y0 + 2.4 * P}" text-anchor="middle" font-size="8.7" style="fill:{lc}">{col}</text>')
                out.append(f'<text x="{self.xy(col, "a")[0]}" y="{self.y0 + 15.4 * P}" text-anchor="middle" font-size="8.7" style="fill:{lc}">{col}</text>')
        for row in "abcdefghij":
            lc = "#dfe" if self.perf else "#555"
            out.append(f'<text x="{self.x0 - P - 2}" y="{self.y0 + ROW_Y[row] * P + 2}" text-anchor="end" font-size="8.7" style="fill:{lc}">{row}</text>')
        return "".join(out)


def halo(inner, new):
    return f'<g class="new">{inner}</g>' if new else inner


def wire(b, a, c, color, new=False, bulge=0.35):
    x1, y1 = b.xy(*a); x2, y2 = b.xy(*c)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = max((dx * dx + dy * dy) ** 0.5, 1)
    nx, ny = -dy / L, dx / L
    k = min(bulge * L, 28)
    cx, cy = mx + nx * k, my + ny * k
    s = f'<path d="M{x1} {y1} Q{cx} {cy} {x2} {y2}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>'
    s += f'<circle cx="{x1}" cy="{y1}" r="2.2" fill="{color}"/><circle cx="{x2}" cy="{y2}" r="2.2" fill="{color}"/>'
    return halo(s, new)


def resistor(b, a, c, label, bands, new=False):
    x1, y1 = b.xy(*a); x2, y2 = b.xy(*c)
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#999" stroke-width="1.6"/>'
    mx = (x1 + x2) / 2
    s += f'<rect x="{mx - 11}" y="{y1 - 3.5}" width="22" height="7" rx="3" fill="#e9d9b4" stroke="#a08f63" stroke-width="0.8"/>'
    for i, col in enumerate(bands):
        s += f'<rect x="{mx - 8 + i * 4}" y="{y1 - 3.5}" width="2" height="7" fill="{col}"/>'
    ly = y1 + 14 if a[0] in "fghij" else y1 - 6
    s += f'<text x="{mx}" y="{ly}" text-anchor="middle" font-size="9.4" fill="{b.lc}">{label}</text>'
    return halo(s, new)


def ceramic(b, a, c, label, new=False):
    x1, y1 = b.xy(*a); x2, y2 = b.xy(*c)
    mx = (x1 + x2) / 2
    d = 1 if a[0] in "fghij" else -1          # bottom half: body hangs below the row
    s = f'<path d="M{x1} {y1} V{y1 + 8 * d} H{x2} V{y2}" fill="none" stroke="#999" stroke-width="1.4"/>'
    s += f'<ellipse cx="{mx}" cy="{y1 + 9 * d}" rx="6" ry="4.5" fill="#3a7bd5" stroke="#1f4e8f" stroke-width="0.8"/>'
    s += f'<text x="{x2 + 5}" y="{y1 + (12 if d > 0 else -6)}" font-size="9.4" fill="{b.lc}">{label}</text>'
    return halo(s, new)

def elco(b, a, c, new=False):
    x1, y1 = b.xy(*a); x2, y2 = b.xy(*c)
    mx = (x1 + x2) / 2
    s = f'<line x1="{x1}" y1="{y1}" x2="{x1}" y2="{y1 + 12}" stroke="#999" stroke-width="1.4"/><line x1="{x2}" y1="{y2}" x2="{x2}" y2="{y2 + 12}" stroke="#999" stroke-width="1.4"/>'
    s += f'<circle cx="{mx}" cy="{y1 + 14}" r="9" fill="#1d1d1d" stroke="#555"/><rect x="{mx + 4}" y="{y1 + 6}" width="4" height="16" fill="#bbb"/>'
    s += f'<text x="{mx - 7}" y="{y1 + 17}" text-anchor="middle" font-size="10.2" fill="#fff">+</text>'
    s += f'<text x="{mx}" y="{y1 + 31}" text-anchor="middle" font-size="9.4" fill="{b.lc}">1000 µF</text>'
    return halo(s, new)


def to92(b, col, row, label, pins, new=False):
    x1, y = b.xy(col, row); x3, _ = b.xy(col + 2, row)
    mx = (x1 + x3) / 2
    s = f'<path d="M{mx - 12} {y - 2} V{y - 14} A12 12 0 0 1 {mx + 12} {y - 14} V{y - 2} Z" fill="#1a1a1a" stroke="#444"/>'
    s += "".join(f'<line x1="{x1 + i * P}" y1="{y}" x2="{x1 + i * P}" y2="{y - 2}" stroke="#aaa" stroke-width="1.6"/>' for i in range(3))
    s += f'<text x="{mx}" y="{y - 8}" text-anchor="middle" font-size="8.7" fill="#eee">{label}</text>'
    s += "".join(f'<text x="{x1 + i * P}" y="{y + 9}" text-anchor="middle" font-size="8.0" fill="{b.lc}">{p}</text>' for i, p in enumerate(pins))
    return halo(s, new)


def breakout(b, col, row, label, pins, new=False):
    x1, y = b.xy(col, row); x3, _ = b.xy(col + 2, row)
    mx = (x1 + x3) / 2
    s = f'<rect x="{mx - 14}" y="{y - 26}" width="28" height="24" rx="2" fill="#2a3b8f" stroke="#111"/>'
    s += f'<rect x="{mx - 5}" y="{y - 20}" width="10" height="8" fill="#111"/>'
    s += "".join(f'<line x1="{x1 + i * P}" y1="{y}" x2="{x1 + i * P}" y2="{y - 2}" stroke="#aaa" stroke-width="1.6"/>' for i in range(3))
    s += f'<text x="{mx}" y="{y - 29}" text-anchor="middle" font-size="8.7" fill="{b.lc}">{label}</text>'
    s += "".join(f'<text x="{x1 + i * P}" y="{y + 9}" text-anchor="middle" font-size="8.0" fill="{b.lc}">{p}</text>' for i, p in enumerate(pins))
    return halo(s, new)


def pir(b, col, row, new=False):
    x1, y = b.xy(col, row); x3, _ = b.xy(col + 2, row)
    mx = (x1 + x3) / 2
    s = f'<rect x="{x1 - 7}" y="{y - 9}" width="{x3 - x1 + 14}" height="12" rx="2" fill="#1f6b3a" stroke="#0b2a17"/>'
    s += f'<circle cx="{mx}" cy="{y - 9}" r="8" fill="#f3f3f0" stroke="#aaa"/>'
    s += "".join(f'<circle cx="{x1 + i * P}" cy="{y}" r="2" fill="#d9c27a"/>' for i in range(3))
    s += f'<text x="{mx}" y="{y - 21}" text-anchor="middle" font-size="8" fill="{b.lc}">AM312 PIR (stands upright)</text>'
    s += "".join(f'<text x="{x1 + i * P}" y="{y + 12}" text-anchor="middle" font-size="7" fill="{b.lc}">{p}</text>' for i, p in enumerate(("GND", "OUT", "VCC")))
    return halo(s, new)

TOP_PINS = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
BOT_PINS = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]


def xiao(b, col, new=False):
    xl, yb = b.xy(col, "b"); xr, yf = b.xy(col + 6, "f")
    s = f'<rect x="{xl - 9}" y="{yb - 5}" width="{xr - xl + 18}" height="{yf - yb + 10}" rx="4" fill="#161616" stroke="#444"/>'
    s += f'<rect x="{xl - 6}" y="{yb + 4}" width="{xr - xl + 12}" height="{yf - yb - 8}" rx="2" fill="#9aa3ad" stroke="#666"/>'
    s += f'<rect x="{xl - 22}" y="{(yb + yf) / 2 - 6}" width="14" height="12" rx="3" fill="#b8bec6" stroke="#666"/>'
    s += f'<text x="{(xl + xr) / 2}" y="{(yb + yf) / 2 + 2}" text-anchor="middle" font-size="10.2" fill="#111">XIAO ESP32-S3</text>'
    s += f'<text x="{xl - 15}" y="{(yb + yf) / 2 - 10}" text-anchor="middle" font-size="8.0" fill="{b.lc}">USB-C</text>'
    for i, (t, u) in enumerate(zip(TOP_PINS, BOT_PINS)):
        x = xl + i * P
        s += f'<circle cx="{x}" cy="{yb}" r="2" fill="#d9c27a"/><circle cx="{x}" cy="{yf}" r="2" fill="#d9c27a"/>'
        s += f'<text transform="translate({x + 2.5} {yb - 6}) rotate(-90)" font-size="7" fill="{b.lc}">{t}</text>'
        s += f'<text transform="translate({x + 2.5} {yf + 7}) rotate(90)" font-size="7" fill="{b.lc}">{u}</text>'
    return halo(s, new)


def panel_block(b, x, y, w, new=False):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="3" fill="#0d0d10" stroke="#333"/>'
    s += "".join(f'<rect x="{x + 6 + c * 9}" y="{y + 5 + r * 7}" width="4" height="4" rx="1" fill="{"#ff8c1a" if (r in (1, 2) and c % 3 != 1) else "#2a2a2e"}"/>' for r in range(4) for c in range(int((w - 12) / 9)))
    s += f'<text x="{x + w / 2}" y="{y + 46}" text-anchor="middle" font-size="10.2" fill="var(--fg)">8 × 32 WS2812B panel (input end on the left)</text>'
    return halo(s, new)


def battery_block(x, y, new=False):
    s = f'<rect x="{x}" y="{y}" width="70" height="60" rx="6" fill="#2f6fb5" stroke="#1b3f6b"/><rect x="{x + 28}" y="{y - 6}" width="14" height="7" fill="#999"/>'
    s += f'<text x="{x + 35}" y="{y + 26}" text-anchor="middle" font-size="9" fill="#fff">battery</text><text x="{x + 35}" y="{y + 40}" text-anchor="middle" font-size="7.5" fill="#fff">via XIAO pads</text>'
    return halo(s, new)

import re as _re

def _inline_one(m):
    tag = m.group(0)
    styles = []
    fm = _re.search(r' fill="([^"]+)"', tag)
    if fm:
        styles.append("fill:" + fm.group(1)); tag = tag.replace(fm.group(0), "")
    sm = _re.search(r' font-size="([^"]+)"', tag)
    if sm:
        styles.append("font-size:" + sm.group(1) + "px"); tag = tag.replace(sm.group(0), "")
    if styles:
        tag = tag[:-1] + ' style="' + ";".join(styles) + '">'
    return tag

def inline_text_styles(svg_text):
    """Move fill and font-size of every <text> into an inline style so page CSS can't override them."""
    return _re.sub(r"<text[^>]*>", _inline_one, svg_text)


def svg(b, body, extra_w=0, extra_h=0, label="", crop=None):
    w = b.width() + extra_w
    h = b.y0 + 18 * P + 30 + extra_h
    vb = f"0 0 {w} {h}" if crop is None else f"{crop[0]} {crop[1]} {crop[2]} {crop[3]}"
    body = inline_text_styles(body)
    return (f'<svg viewBox="{vb}" role="img" aria-label="{H.escape(label)}">'
            f'<style>.new > * {{ filter: drop-shadow(0 0 3px var(--accent)) drop-shadow(0 0 1.5px var(--accent)); }} .new > text {{ filter: none; }}</style>'
            + inline_text_styles(b.draw()) + body + "</svg>")


# ---------------------------------------------------------------- full-size breadboard layout
FB = Board(63)

def step_elements(step):
    """Return svg body for everything placed up to `step`, with that step's parts highlighted."""
    n = lambda s: s == step
    out = []
    # --- step 5: XIAO, taps, GND bridge
    if step >= 5:
        out.append(xiao(FB, 1, n(5)))
        out.append(wire(FB, ("a", 2), ("T-", 2), COL["GND"], n(5), 0.5))           # XIAO GND -> top GND rail
        out.append(wire(FB, ("T-", 62), ("B-", 62), COL["GND"], n(5), 0.15))        # GND rails bridged at the right end
        out.append(battery_block(20, 236, n(5)))
        out.append(f'<path d="M90 246 Q92 100 {FB.xy(1, "T+")[0] - 3} {FB.xy(1, "T+")[1]}" fill="none" stroke="{COL["BAT+"]}" stroke-width="2.6"/>')
        out.append(f'<path d="M90 256 Q96 120 {FB.xy(1, "T-")[0] - 3} {FB.xy(1, "T-")[1]}" fill="none" stroke="{COL["GND"]}" stroke-width="2.6"/>')
    # --- step 6: PIR
    if step >= 6:
        out.append(pir(FB, 50, "e", n(6)))
        out.append(wire(FB, ("a", 50), ("T-", 50), COL["GND"], n(6), 0.5))          # PIR GND
        out.append(wire(FB, ("d", 51), ("j", 1), COL["SIG"], n(6), 0.12))           # PIR OUT -> D0
        out.append(wire(FB, ("d", 52), ("a", 3), COL["3V3"], n(6), 0.08))           # PIR VCC -> 3V3
        out.append(ceramic(FB, ("b", 50), ("b", 52), "100 nF", n(6)))
    # --- step 7: divider
    if step >= 7:
        out.append(resistor(FB, ("e", 10), ("e", 14), "470 kΩ", ["#ff0", "#80f", "#ff0", "#c9a"], n(7)))
        out.append(resistor(FB, ("d", 14), ("d", 18), "470 kΩ", ["#ff0", "#80f", "#ff0", "#c9a"], n(7)))
        out.append(ceramic(FB, ("b", 14), ("b", 18), "100 nF", n(7)))
        out.append(wire(FB, ("a", 10), ("T+", 10), COL["BAT+"], n(7), 0.5))
        out.append(wire(FB, ("a", 18), ("T-", 18), COL["GND"], n(7), 0.5))
        out.append(wire(FB, ("c", 14), ("j", 2), COL["SIG"], n(7), 0.25))           # midpoint -> D1
    # --- step 8: switch
    if step >= 8:
        out.append(to92(FB, 22, "f", "2N7000", ("S", "G", "D"), n(8)))
        out.append(wire(FB, ("j", 22), ("B-", 22), COL["GND"], n(8), 0.5))         # S -> GND
        out.append(resistor(FB, ("g", 23), ("g", 27), "100 kΩ", ["#8b4513", "#000", "#ff0", "#c9a"], n(8)))
        out.append(wire(FB, ("j", 27), ("B-", 27), COL["GND"], n(8), 0.5))
        out.append(wire(FB, ("h", 23), ("g", 5), COL["SIG"], n(8), 0.18))           # D4 -> gate
        out.append(resistor(FB, ("i", 24), ("i", 28), "10 kΩ", ["#8b4513", "#000", "#f80", "#c9a"], n(8)))
        out.append(breakout(FB, 28, "f", "AO3401A", ("G", "S", "D"), n(8)))
        out.append(resistor(FB, ("g", 28), ("g", 32), "100 kΩ", ["#8b4513", "#000", "#ff0", "#c9a"], n(8)))
        out.append(ceramic(FB, ("h", 28), ("h", 32), "100 nF", n(8)))
        out.append(wire(FB, ("i", 29), ("i", 32), COL["BAT+"], n(8), 0.6))          # S -> BAT+ node
        out.append(wire(FB, ("j", 32), ("T+", 33), COL["BAT+"], n(8), 0.1))         # BAT+ node <- top BAT+ rail
        out.append(wire(FB, ("j", 30), ("B+", 30), COL["LED+"], n(8), 0.5))         # D -> LED+ rail
        out.append(elco(FB, ("B+", 35), ("B-", 36), n(8)))
    # --- step 9: panel
    if step >= 9:
        out.append(resistor(FB, ("j", 4), ("j", 8), "470 Ω", ["#ff0", "#80f", "#8b4513", "#c9a"], n(9)))
        px, py = FB.xy(8, 'a')[0] - 12, FB.y0 + 18 * P + 40
        out.append(panel_block(FB, px, py, 760, n(9)))
        gx, gy = FB.xy(8, "i")
        out.append(halo(f'<path d="M{gx} {gy} Q{gx} {py - 10} {px + 8} {py}" fill="none" stroke="{COL["DATA"]}" stroke-width="2.2"/>', n(9)))
        rx, ry = FB.xy(9, "B+"); bx, by = FB.xy(10, "B-")
        out.append(halo(f'<path d="M{rx} {ry} Q{rx + 40} {py - 6} {px + 16} {py}" fill="none" stroke="{COL["LED+"]}" stroke-width="2.6"/>', n(9)))
        out.append(halo(f'<path d="M{bx} {by} Q{bx + 50} {py - 2} {px + 24} {py}" fill="none" stroke="{COL["GND"]}" stroke-width="2.6"/>', n(9)))
        rx2, ry2 = FB.xy(57, "B+"); bx2, by2 = FB.xy(58, "B-")
        out.append(halo(f'<path d="M{rx2} {ry2} Q{rx2 + 10} {py - 6} {px + 752} {py}" fill="none" stroke="{COL["LED+"]}" stroke-width="2.6"/>', n(9)))
        out.append(halo(f'<path d="M{bx2} {by2} Q{bx2 + 12} {py - 2} {px + 744} {py}" fill="none" stroke="{COL["GND"]}" stroke-width="2.6"/>', n(9)))
        out.append(f'<text x="{px + 20}" y="{py - 4}" font-size="9.4" fill="var(--fg)">green data · red LED+ · white GND</text>')
        out.append(f'<text x="{px + 560}" y="{py - 4}" font-size="9.4" fill="var(--fg)">far end: red LED+ · white GND</text>')
    return "".join(out)


def bb_figure(step, zoom, caption, label):
    extra_h = 110 if step >= 9 else 0
    body = step_elements(step)
    legend = (f'<g font-size="10" fill="var(--fg)">'
              f'<text x="{FB.x0}" y="{FB.y0 - 36}">Rails: top outer = BAT+ (red) · top inner = GND · bottom inner = GND · bottom outer = LED+ (switched)</text>'
              f'<text x="{FB.x0}" y="{FB.y0 - 24}">New in this step: orange glow. Wires: red BAT+, orange LED+, black GND, green data, blue signals, pink 3V3.</text></g>')
    c0, c1 = zoom
    x = FB.x0 + (c0 - 1.5) * P - (72 if c0 == 1 else 0)
    w = (c1 - c0 + 3) * P + (72 if c0 == 1 else 0)
    y = FB.y0 - 30
    h = 18 * P + 50 + extra_h
    zoomed = svg(FB, body, 0, extra_h, "Close-up: " + label, crop=(x, y, w, h))
    return (f'<figure class="bb"><div class="bbwrap">{svg(FB, legend + body, 0, extra_h, label)}</div><figcaption>{caption}</figcaption></figure>'
            f'<figure class="zoom">{zoomed}<figcaption>Close-up of columns {c0} to {c1}.</figcaption></figure>')


def table(rows):
    body = "".join(f"<tr><td>{a}</td><td><code>{b}</code></td><td><code>{c}</code></td><td>{d}</td></tr>" for a, b, c, d in rows)
    return f'<div class="tbl"><table><thead><tr><th>Part</th><th>From</th><th>To</th><th>Note</th></tr></thead><tbody>{body}</tbody></table></div>'


# ---------------------------------------------------------------- perfboard layout (Perma-Proto half, 30 columns)
PB = Board(30, perf=True, x0=170)

def perf_elements():
    out = [xiao(PB, 1)]
    out.append(wire(PB, ("a", 2), ("T-", 2), COL["GND"], False, 0.5))
    out.append(wire(PB, ("T-", 29), ("B-", 29), COL["GND"], False, 0.15))
    # divider, top half
    out.append(resistor(PB, ("e", 9), ("e", 12), "470 kΩ", ["#ff0", "#80f", "#ff0", "#c9a"]))
    out.append(resistor(PB, ("d", 12), ("d", 15), "470 kΩ", ["#ff0", "#80f", "#ff0", "#c9a"]))
    out.append(ceramic(PB, ("b", 12), ("b", 15), "100 nF"))
    out.append(wire(PB, ("a", 9), ("T+", 9), COL["BAT+"], False, 0.5))
    out.append(wire(PB, ("a", 15), ("T-", 15), COL["GND"], False, 0.5))
    out.append(wire(PB, ("c", 12), ("j", 2), COL["SIG"], False, 0.25))
    # switch, bottom half
    out.append(to92(PB, 17, "f", "2N7000", ("S", "G", "D")))
    out.append(wire(PB, ("j", 17), ("B-", 17), COL["GND"], False, 0.5))
    out.append(resistor(PB, ("g", 18), ("g", 21), "100 kΩ", ["#8b4513", "#000", "#ff0", "#c9a"]))
    out.append(wire(PB, ("j", 21), ("B-", 21), COL["GND"], False, 0.5))
    out.append(wire(PB, ("h", 18), ("g", 5), COL["SIG"], False, 0.18))
    out.append(resistor(PB, ("i", 19), ("i", 22), "10 kΩ", ["#8b4513", "#000", "#f80", "#c9a"]))
    out.append(breakout(PB, 22, "f", "AO3401A", ("G", "S", "D")))
    out.append(resistor(PB, ("g", 22), ("g", 25), "100 kΩ", ["#8b4513", "#000", "#ff0", "#c9a"]))
    out.append(ceramic(PB, ("h", 22), ("h", 25), "100 nF"))
    out.append(wire(PB, ("i", 23), ("i", 25), COL["BAT+"], False, 0.6))
    out.append(wire(PB, ("j", 25), ("T+", 26), COL["BAT+"], False, 0.1))
    out.append(wire(PB, ("j", 24), ("B+", 24), COL["LED+"], False, 0.5))
    out.append(elco(PB, ("B+", 28), ("B-", 29)))
    # panel data resistor and terminals
    out.append(resistor(PB, ("j", 4), ("j", 8), "470 Ω", ["#ff0", "#80f", "#8b4513", "#c9a"]))
    # off-board leads
    def lead(col, row, color, dx, dy, txt):
        x, y = PB.xy(col, row)
        anchor = "end" if dx < 0 else "start"
        tx = x + dx - 3 if dx < 0 else x + dx + 3
        return (f'<path d="M{x} {y} Q{x + dx / 2} {y + dy} {x + dx} {y + dy}" fill="none" stroke="{color}" stroke-width="2.4"/>'
                f'<text x="{tx}" y="{y + dy + 3}" text-anchor="{anchor}" font-size="9.4" fill="var(--fg)">{txt}</text>')
    out.append(lead(8, "i", COL["DATA"], 60, 56, "panel DATA (green)"))
    out.append(lead(10, "B+", COL["LED+"], 50, 44, "panel LED+ (red), both ends"))
    out.append(lead(11, "B-", COL["GND"], 40, 30, "panel GND (white), both ends"))
    out.append(lead(1, "j", COL["SIG"], -44, 30, "PIR OUT → j1"))
    out.append(lead(3, "a", COL["3V3"], -76, -26, "PIR VCC → a3"))
    out.append(lead(5, "T-", COL["GND"], -108, -16, "PIR GND → GND rail"))
    out.append(f'<text x="{PB.x0}" y="{PB.y0 - 16}" font-size="9.4" fill="var(--fg)">Perma-Proto half-size, same rails as the breadboard. 100 nF for the PIR sits at the sensor end of its lead.</text>')
    return "".join(out)


perf_fig = f'<figure class="perf">{svg(PB, perf_elements(), 40, 95, "Perfboard layout: the breadboard circuit compressed to 30 columns")}<figcaption>Every part in the same role as on the breadboard, compressed to the Perma-Proto\'s 30 columns and in the same orientation: XIAO at the left, USB-C facing left. The PIR, panel and battery connect through soldered leads.</figcaption></figure>'



PERF_TABLE = table([
    ("XIAO, soldered flat on its own pins", "b1-b7 and f1-f7", "same columns as on the breadboard", "USB-C over the left edge of the board; goes on last"),
    ("Jumper", "a2", "top inner rail (GND)", "XIAO GND"),
    ("470 kΩ", "e9", "e12", "BAT+ side to midpoint (column 12)"),
    ("470 kΩ", "d12", "d15", "midpoint to GND side"),
    ("100 nF", "b12", "b15", ""),
    ("Jumper", "a9", "top outer rail (BAT+)", ""),
    ("Jumper", "a15", "top inner rail (GND)", ""),
    ("Wire", "c12", "j2", "midpoint → D1"),
    ("2N7000", "f17 · f18 · f19", "S · G · D", ""),
    ("Jumper", "j17", "bottom inner rail (GND)", ""),
    ("100 kΩ", "g18", "g21", "gate pull-down"),
    ("Jumper", "j21", "bottom inner rail (GND)", ""),
    ("Wire", "h18", "g5", "gate ← D4"),
    ("10 kΩ", "i19", "i22", ""),
    ("AO3401A breakout", "f22 · f23 · f24", "G · S · D", ""),
    ("100 kΩ", "g22", "g25", "pull-up to BAT+ node (column 25)"),
    ("100 nF", "h22", "h25", ""),
    ("Jumper", "i23", "i25", "source → BAT+ node"),
    ("Jumper", "j25", "top outer rail (BAT+), column 26", ""),
    ("Jumper", "j24", "bottom outer rail (LED+)", "drain → LED+"),
    ("1000 µF", "bottom outer rail, column 28 (+)", "bottom inner rail, column 29 (−)", ""),
    ("Jumper", "top inner rail, column 29", "bottom inner rail, column 29", "joins the GND rails"),
    ("470 Ω", "j4", "j8", "D3 → data"),
    ("Panel data lead", "i8", "JST-SM green", ""),
    ("Panel power leads", "bottom rails, columns 10-11", "red to LED+, white to GND", "both ends of the panel"),
    ("PIR leads", "j1 (OUT) · a3 (VCC) · top inner rail (GND)", "at the sensor", "100 nF across VCC/GND at the sensor"),
    ("Battery taps", "top rails, column 1 end", "from the XIAO's pads", ""),
])
