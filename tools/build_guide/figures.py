"""Small SVG drawing helpers for the build guide's illustrated figures.

Every figure is an inline SVG. Text fill and size go in an inline style so the
page's CSS can't override them (the page styles `svg text` for its schematics).
"""
import html as H

FG = "var(--fg)"
MUTED = "var(--muted)"
ACCENT = "var(--accent)"
LINE = "var(--line)"
PANEL = "var(--panel)"
CODE = "var(--code-bg)"
RED, BLK, GRN, BLU, ORG, PINK, WHT = "#d7312e", "#222", "#2e9e4a", "#2b6fd6", "#f08a1d", "#c8166b", "#ddd"


def t(x, y, s, size=11, anchor="start", color=FG, weight=None, mono=False, rotate=None):
    fam = "var(--mono)" if mono else "var(--body)"
    size = round(size * 1.12, 1)   # body font is narrower than the mono the layout was tuned for
    style = f"fill:{color};font-size:{size}px;font-family:{fam}"
    if weight:
        style += f";font-weight:{weight}"
    tr = f' transform="rotate({rotate} {x} {y})"' if rotate is not None else ""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" style="{style}"{tr}>{H.escape(str(s))}</text>'


def lines(x, y, items, size=11, lh=None, color=FG, anchor="start", mono=False):
    lh = lh or size * 1.35
    return "".join(t(x, y + i * lh, s, size, anchor, color, mono=mono) for i, s in enumerate(items))


def panel(x, y, w, h, n=None, title=None):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{CODE}" stroke="{LINE}"/>'
    if n is not None:
        s += f'<circle cx="{x + 14}" cy="{y + 14}" r="10" fill="{ACCENT}"/>' + t(x + 14, y + 18, n, 11, "middle", "#fff", 700)
    if title:
        s += t(x + 30, y + 18, title, 11, color=FG, weight=600)
    return s


def arrow(x1, y1, x2, y2, color=FG, w=1.6, head=6):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45)
    hx2, hy2 = x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45)
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"/>'
            f'<path d="M{x2} {y2} L{hx1} {hy1} L{hx2} {hy2} Z" fill="{color}"/>')


def callout(x, y, n, color=ACCENT):
    return f'<circle cx="{x}" cy="{y}" r="9" fill="{color}"/>' + t(x, y + 4, n, 10, "middle", "#fff", 700)


def meter(x, y, reading, mode="V⎓", w=120):
    """A multimeter face with a reading on its display."""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="78" rx="8" fill="#2a2d33" stroke="#111"/>'
    s += f'<rect x="{x + 10}" y="{y + 8}" width="{w - 20}" height="30" rx="3" fill="#b9c9a8"/>'
    s += t(x + w - 14, y + 30, reading, 16, "end", "#1b2a14", 700, mono=True)
    s += t(x + 14, y + 30, mode, 9, "start", "#1b2a14", mono=True)
    s += f'<circle cx="{x + w / 2}" cy="{y + 54}" r="11" fill="#444" stroke="#111"/><line x1="{x + w / 2}" y1="{y + 54}" x2="{x + w / 2 + 8}" y2="{y + 46}" stroke="#ddd" stroke-width="2"/>'
    s += f'<circle cx="{x + 22}" cy="{y + 66}" r="4" fill="#111" stroke="#d33"/><circle cx="{x + w - 22}" cy="{y + 66}" r="4" fill="#111" stroke="#999"/>'
    s += t(x + 22, y + 77, "V/Ω", 7, "middle", "#bbb") + t(x + w - 22, y + 77, "COM", 7, "middle", "#bbb")
    return s


def probe(x1, y1, x2, y2, color):
    return f'<path d="M{x1} {y1} Q{(x1 + x2) / 2} {max(y1, y2) + 30} {x2} {y2}" fill="none" stroke="{color}" stroke-width="2.4"/><circle cx="{x2}" cy="{y2}" r="2.6" fill="{color}"/>'


def figure(body, w, h, caption, label, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<figure{c}><svg viewBox="0 0 {w} {h}" role="img" aria-label="{H.escape(label)}">{body}</svg>'
            f'<figcaption>{caption}</figcaption></figure>')


def table(headers, rows, code_cols=()):
    th = "".join(f"<th>{h}</th>" for h in headers)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(f"<td>{('<code>' + c + '</code>') if (i in code_cols and c) else c}</td>" for i, c in enumerate(r)) + "</tr>"
    return f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def check(title, body):
    return f'<div class="check"><b>{title}</b>{body}</div>'


def warn(title, body):
    return f'<div class="warn"><b>{title}</b>{body}</div>'


def step(sid, num, title, body):
    return (f'<section class="step" id="{sid}">\n        <div class="step-head"><span class="step-num">STEP {num}</span><h2>{title}</h2></div>\n'
            f'{body}\n      </section>\n')


def needs(items):
    """'You need' strip at the top of a step."""
    return '<div class="needs"><b>You need</b>' + "".join(f"<span>{i}</span>" for i in items) + "</div>"


# ---- reusable drawings --------------------------------------------------------
def xiao_top(x, y, scale=1.0, callouts=True):
    """Top view of the XIAO ESP32-S3, USB-C to the left. Roughly 21 x 17.8 mm at 10 px/mm."""
    W, Hh = 210 * scale, 178 * scale
    s = f'<g transform="translate({x} {y}) scale({scale})">'
    s += '<rect x="0" y="0" width="210" height="178" rx="14" fill="#141414" stroke="#444"/>'
    s += '<rect x="-24" y="62" width="40" height="54" rx="8" fill="#b8bec6" stroke="#666"/>'             # USB-C
    s += '<rect x="48" y="30" width="118" height="118" rx="4" fill="#9aa3ad" stroke="#666"/>'            # shield can
    s += '<rect x="24" y="18" width="14" height="10" rx="2" fill="#555" stroke="#888"/>'                 # B button
    s += '<rect x="24" y="150" width="14" height="10" rx="2" fill="#555" stroke="#888"/>'                # R button
    s += '<rect x="44" y="4" width="8" height="5" fill="#f5a623"/>'                                      # charge LED
    s += '<rect x="44" y="169" width="8" height="5" fill="#f58a23"/>'                                    # user LED
    s += '<circle cx="186" cy="26" r="9" fill="#c9a94a" stroke="#7a6420"/>'                              # antenna u.FL
    for i in range(7):
        px = 44 + i * 25.4
        s += f'<circle cx="{px}" cy="12" r="5.5" fill="#d9c27a" stroke="#8a7a3a"/><circle cx="{px}" cy="166" r="5.5" fill="#d9c27a" stroke="#8a7a3a"/>'
    s += "</g>"
    if callouts:
        s += t(x - 30 * scale, y - 8, "USB-C", 10, "middle")
        s += t(x + 31 * scale, y + 14 * scale, "B", 9, "middle", "#fff", 700)
        s += t(x + 31 * scale, y + 163 * scale, "R", 9, "middle", "#fff", 700)
        s += t(x + 48 * scale, y - 4, "charge LED", 9, "start", MUTED)
        s += t(x + 48 * scale, y + 192 * scale, "user LED", 9, "start", MUTED)
        s += t(x + 186 * scale, y + 14 * scale - 20, "antenna", 9, "middle", MUTED)
    return s


def sot23(x, y, scale=2.0, marking="A19T"):
    """SOT-23 package, marking readable, single pin up: 1 = bottom-left, 2 = bottom-right, 3 = top."""
    s = f'<g transform="translate({x} {y}) scale({scale})">'
    s += '<rect x="0" y="0" width="30" height="26" rx="2" fill="#151515" stroke="#444"/>'
    s += '<rect x="4" y="26" width="5" height="9" fill="#aaa"/><rect x="21" y="26" width="5" height="9" fill="#aaa"/><rect x="12.5" y="-9" width="5" height="9" fill="#aaa"/>'
    s += '<circle cx="5" cy="5" r="1.4" fill="#777"/>'
    s += "</g>"
    s += t(x + 15 * scale, y + 16 * scale, marking, 7 * scale, "middle", "#ddd", 600, mono=True)
    return s


def resistor_h(x, y, bands, length=64):
    s = f'<line x1="{x}" y1="{y}" x2="{x + length}" y2="{y}" stroke="#999" stroke-width="2"/>'
    bx = x + length / 2 - 16
    s += f'<rect x="{bx}" y="{y - 6}" width="32" height="12" rx="5" fill="#e9d9b4" stroke="#a08f63"/>'
    for i, c in enumerate(bands):
        s += f'<rect x="{bx + 4 + i * 6}" y="{y - 6}" width="3" height="12" fill="{c}"/>'
    return s


BAND = {"black": "#000", "brown": "#8b4513", "red": "#d00", "orange": "#f80", "yellow": "#ff0", "green": "#0a0", "blue": "#00c", "violet": "#80f", "grey": "#888", "white": "#fff", "gold": "#c9a"}
