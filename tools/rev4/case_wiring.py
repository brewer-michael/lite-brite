#!/usr/bin/env python3
"""Revision 4 case wiring, to scale: docs/rev4/case-wiring-rev4.svg, drawn only from model.py.

    python tools/rev4/case_wiring.py

Runs check.py first (nets, board layout and the case-route geometry) and refuses to draw on failure.
View: the shell lying open-face up with the sign's top edge toward you, so the sign's bottom edge is
at the top of the sheet and the switch end on the left.  1 mm = 10 px.  The sheet is divided into 24
compartments (A1-C8) for reference.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check as C  # noqa: E402
import model as M  # noqa: E402
import render as R  # noqa: E402

OUT = HERE.parent.parent / "docs" / "rev4" / "case-wiring-rev4.svg"
S = 10.0                                   # px per mm
SX0, SY0, SW, SH = M.SHELL                 # shell outline, world
MX, MY = 70.0, 250.0                       # sheet margins (px)
W_PX = int(MX * 2 + SW * S)
INK, MUTED, CARD, WARN = R.INK, R.MUTED, R.CARD, R.WARN
NETC = R.NETC
CASE_FILL, CASE_EDGE, BAY_FILL = "#e3dccd", "#8b8374", "#faf7f0"
RIB_FILL = "#cdc3ae"


def X(x):
    return MX + (x - SX0) * S


def Y(y):
    return MY + y * S


def P(pt):
    return X(pt[0]), Y(pt[1])


def rect_w(r, fill, stroke, sw=1.0, dash=None, rx=0.0, opacity=None):
    x0, y0, x1, y1 = r
    R.rect(X(x0), Y(y0), (x1 - x0) * S, (y1 - y0) * S, fill, stroke, sw, rx, dash=dash, opacity=opacity)


LATE: list = []


def label(pt, s, size=10.0, anchor="middle", fill=INK, weight=700, rotate=None, halo=CARD):
    """Queue a label; flush_labels() draws them all after the wires, so no wire covers one."""
    x, y = P(pt)
    LATE.append((x, y + size * 0.35, s, size, anchor, fill, weight, halo, rotate))


def pill(pt, s, col, size=7.5, anchor="middle", rotate=None):
    """A wire tag: the text on a solid label with the wire's colour as its border."""
    x, y = P(pt)
    LATE.append(("pill", x, y, s, size, anchor, col, rotate))


def flush_labels():
    for item in LATE:
        if item[0] == "pill":
            _, x, y, s, size, anchor, col, rotate = item
            w = len(s) * size * 0.6 + 10
            h = size + 3.5
            x0 = {"middle": -w / 2, "start": 0.0, "end": -w}[anchor]
            tr = f' transform="rotate({rotate} {x:.2f} {y:.2f})"' if rotate is not None else ""
            R.out.append(f'<g{tr}>')
            R.rect(x + x0, y - h / 2, w, h, CARD, col, 1.2, 3)
            R.text(x + x0 + w / 2, y + size * 0.35, s, size, "middle", col, 800)
            R.out.append("</g>")
        else:
            x, y, s, size, anchor, fill, weight, halo, rotate = item
            R.text(x, y, s, size, anchor, fill, weight, halo=halo, rotate=rotate)
    LATE.clear()


# ------------------------------------------------------------------ the case
def draw_case():
    rect_w((SX0, SY0, SX0 + SW, SY0 + SH), CASE_FILL, CASE_EDGE, 1.6, rx=60)
    bx, by, bw, bh = M.BAY
    rect_w((bx, by, bx + bw, by + bh), BAY_FILL, CASE_EDGE, 1.2)
    label((0, 2.6), "BOTTOM RAIL (6 mm) · the sign's bottom edge", 11, fill=MUTED, halo=None)
    label((0, 96.4), "TOP RAIL (6 mm) · the sign's top edge", 11, fill=MUTED, halo=None)
    label((-182.7, 30.0), "LEFT END WALL", 9, fill=MUTED, rotate=-90, halo=None)
    label((182.7, 30.0), "RIGHT END WALL", 9, fill=MUTED, rotate=90, halo=None)
    for r in M.RIBS:
        rect_w(r, RIB_FILL, CASE_EDGE, 1.0)
        cx = (r[0] + r[2]) / 2
        label((cx, 49.5), f"RIB x {cx:.0f} · pass only below y 16 or above y 83", 9, fill="#5b5141",
              rotate=-90, halo=RIB_FILL)
    for r in M.POSTS:
        rect_w(r, RIB_FILL, CASE_EDGE, 1.0)
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        R.circle(X(cx), Y(cy), 1.7 * S, BAY_FILL, CASE_EDGE, 1.0)
        label((cx, cy - 2.6), "screw post", 7.5, fill="#5b5141", halo=RIB_FILL)
    for r in M.KEYHOLES:
        cx = (r[0] + r[2]) / 2
        R.poly([P((cx - 2.25, 84.0)), P((cx - 2.25, 92.0)), P((cx + 2.25, 92.0)), P((cx + 2.25, 84.0))],
               CASE_EDGE, 1.0, fill="#efe9dc")
        R.circle(X(cx), Y(84.0), 4.0 * S, "#efe9dc", CASE_EDGE, 1.0)
        label((cx, 84.0), "KEYHOLE", 9, fill=WARN, halo="#efe9dc")
        label((cx, 86.6), "keep wires clear", 8, fill=WARN, halo="#efe9dc", weight=600)
    # wall slots and openings
    rect_w(M.SWITCH_SLOT, "#ffffff", CASE_EDGE, 1.0)
    rect_w(M.USB_SLOT, "#ffffff", CASE_EDGE, 1.0)
    label((-183.0, 49.5), "XIAO USB-C slot (flashing)", 8, fill=MUTED, rotate=-90, halo="#ffffff")
    ux = M.CHG_XC
    rect_w((ux - 6.0, 0.0, ux + 6.0, 6.0), "#ffffff", NETC["VBUS"], 1.4, dash="6 4")
    label((ux, 3.0), "TP4056 USB-C · proposed opening", 8.5, fill=NETC["VBUS"], halo="#ffffff")
    r = M.NOTCHES[1]
    rect_w(r, "none", MUTED, 1.0, dash="5 4")
    label((156.0, 41.0), "backplate notch: panel input pigtail", 8, fill=MUTED)


def draw_grid_lines():
    cw, ch = SW / 8, SH / 3
    for i in range(1, 8):
        x = SX0 + i * cw
        R.line(X(x), Y(SY0), X(x), Y(SY0 + SH), "#9d93ff", 0.8, dash="2 6")
    for j in range(1, 3):
        y = SY0 + j * ch
        R.line(X(SX0), Y(y), X(SX0 + SW), Y(y), "#9d93ff", 0.8, dash="2 6")


def draw_grid_labels():
    cw, ch = SW / 8, SH / 3
    for j, row in enumerate("ABC"):
        for i in range(8):
            R.text(X(SX0 + i * cw) + 6, Y(SY0 + j * ch) + 16, f"{row}{i + 1}", 13, "start", "#6a5fd6", 800,
                   halo=CASE_FILL)


# ------------------------------------------------------------------ modules
def draw_cell():
    x, y, w, h = M.MODULES["BT1"]["rect"]
    rect_w((x, y, x + w, y + h), "#2f6fb5", "#1d4a7c", 1.2, rx=13)
    cx, cy = x + w / 2, y + h / 2
    label((cx, cy - 6), "CELL · PKCELL LP785060", 15, fill="#ffffff", halo=None)
    label((cx, cy - 2), "Adafruit 328 · 1S, 3.7 V nominal · 2500 mAh", 10, fill="#ffffff", halo=None)
    label((cx, cy + 1.5), "62.5 × 50.5 × 8.1 mm max · PKCELL drawing p. 8", 9, fill="#dce8f7", halo=None)
    label((cx, cy + 5), "Lead exits short end · JST-PH plug → socket pigtail on B+ / B−", 9, fill="#dce8f7",
          halo=None)
    label((cx, cy + 9), "Dry-fit the pack, lead bend and clearance before mounting.", 9, fill="#dce8f7", halo=None)
    for pin, col, txt, an, dx in (("+", NETC["BAT+"], "red +", "end", -1.0), ("-", NETC["GND"], "black −", "start", 1.0)):
        px, py = M.MODULES["BT1"]["pins"][pin]
        R.circle(X(px), Y(py), 5, col, "#ffffff", 1.2)
        label((px + dx, py + 2.2), txt, 8.5, anchor=an, fill="#ffffff", halo=None)


def draw_charger():
    c = M.chg
    x0, y0 = M.CHG_X0, M.CHG_Y0
    rect_w((x0, y0, x0 + M.CHG_W, y0 + M.CHG_L), "#2b63b8", "#163d7a", 1.2, rx=8)
    # USB-C receptacle on the near short end, overhanging toward the bottom rail
    ux, uy = P((M.CHG_XC - 4.47, y0 - 1.0))
    R.rect(ux, uy, 8.94 * S, 7.35 * S, "#b9c0c8", "#70767d", 1.0, 0.8 * S)
    label((M.CHG_XC, y0 + 2.6), "USB-C", 9, fill="#333", halo="#b9c0c8")
    for name, (bx, by) in M.CHG_PADS.items():
        px, py = c(bx, by)
        used = f"CHG.{name}" not in M.UNUSED
        R.rect(X(px) - 0.9 * S, Y(py) - 0.9 * S, 1.8 * S, 1.8 * S, R.PAD if used else "#7c7a72", R.PAD_EDGE, 0.8)
        R.circle(X(px), Y(py), 0.45 * S, R.HOLE)
        dy = -1.9 if bx > 20 else 2.4
        label((px, py + dy), name.replace("-", "−"), 7.5, fill="#ffffff" if used else "#b8c4d6", halo="#2b63b8")
    label((M.CHG_XC, y0 + 12.0), "TP4056", 10, fill="#ffffff", halo="#2b63b8")
    label((M.CHG_XC, y0 + 14.4), "+ DW01A / FS8205A", 8, fill="#dce8f7", halo="#2b63b8")
    label((M.CHG_XC, y0 + 17.2), "29 × 17.3 mm", 7.5, fill="#dce8f7", halo="#2b63b8")
    label((M.CHG_XC, y0 + 19.4), "check R_PROG = 122", 7.5, fill="#ffd2cc", halo="#2b63b8")
    label((x0 - 6.5, 2.2), "TP4056 + DW01A USB-C board (HiLetgo) · 1 A · cell on B+ / B−, sign on OUT+ / OUT−",
          9, anchor="end", fill=WARN, halo=CASE_FILL)
    label((x0 - 6.5, 4.0), "Pad order from the module's datasheet photo: wire by the printed labels. "
          "Charge from a USB-A charger with an A-to-C cable.", 8.5, anchor="end", fill=MUTED, weight=600,
          halo=CASE_FILL)


def draw_sd1():
    x0, y0, x1, y1 = M.SD1_RECT
    rect_w((x0, y0, x1, y1), "#1d1d1d", "#4b4b4b", 0.8, rx=6)
    rect_w((x0 + 0.3, y0, x0 + 1.1, y1), "#c8c8c0", "#c8c8c0", 0.4)
    label(((x0 + x1) / 2 + 0.4, (y0 + y1) / 2), "1N5817", 7, fill="#f0ead8", halo=None)
    label(((x0 + x1) / 2, y0 - 1.4), "band toward the XIAO (W4)", 7.5, fill=NETC["BOOST"])


def draw_switch():
    rect_w(M.SW1_BODY, "#2b2b2b", "#111", 1.0)
    for pin, (px, py) in M.MODULES["SW1"]["pins"].items():
        R.line(X(-178.0), Y(py), X(px), Y(py), "#b8b8b0", 0.64 * S, cap="butt")
        R.circle(X(px), Y(py), 3.2, R.PAD, R.PAD_EDGE, 0.8)
    for pin, (px, py) in M.MODULES["SW1"]["pins"].items():
        label((-179.75, py), pin, 6.5, fill="#ffffff", halo="#2b2b2b")
    label((-165.0, 81.6), "SW1 · Adafruit 805 · MiniBoost enable · COM → T- (W2) · OFF → En (W13) · ON unused", 9,
          anchor="start")
    label((-165.0, 83.4), "slider toward OFF: COM joins OFF, En grounded, the sign is off", 8, anchor="start",
          fill=MUTED, weight=600)


def draw_mid():
    for pin, col, txt in (("+", NETC["LED+"], "+ red"), ("-", NETC["GND"], "− black")):
        px, py = M.MODULES["MID"]["pins"][pin]
        R.circle(X(px), Y(py), 6, col, "#ffffff", 1.4)
        label((px, py + 2.2), txt, 9, fill=INK)
    label((0, 55.6), "PANEL'S MIDDLE POWER LEADS", 10)
    label((0, 57.4), "drill the backplate here to bring them through", 8.5, fill=MUTED, weight=600)


def draw_pnl():
    x, y, w, h = M.MODULES["PNL"]["rect"]
    rect_w((x, y, x + w, y + h), "#efe8d4", "#7b7466", 1.0, rx=8)
    for yy, col in ((47.0, "#f4f4f4"), (49.5, "#1d7a42"), (52.0, "#c0392b")):
        R.line(X(x + w), Y(yy), X(156.0), Y(yy), "#7b7466", 3.4)
        R.line(X(x + w), Y(yy), X(156.0), Y(yy), col, 2.2)
    for pin, txt in (("GND", "white · GND"), ("DIN", "green · DIN"), ("+5V", "red · +5 V")):
        px, py = M.MODULES["PNL"]["pins"][pin]
        R.circle(X(px), Y(py), 3.2, R.PAD, R.PAD_EDGE, 0.8)
        label((px + 1.0, py), txt, 7.5, anchor="start", fill=INK, halo="#efe8d4")
    label((x + 0.4, y + h + 1.6), "PANEL INPUT PLUG (JST-SM)", 9, anchor="start")
    label((x + 0.4, y + h + 3.2), "red +5 V → W16 → g27 (LED+), with the middle lead", 8, anchor="start", fill=NETC["LED+"])
    # reserved, not fitted: a DIN level shifter at the plug, powered by the panel's own red lead
    rect_w((141.0, 60.0, 163.0, 71.0), "none", NETC["DIN"], 1.2, dash="6 4", rx=10)
    label((152.0, 62.2), "RESERVED · DIN level shifter, only if needed", 8, fill=NETC["DIN"])
    label((152.0, 64.4), "SN74LV1T34 (SOT-23-5): VCC ← red (W16), GND ← white,", 7.5, fill=INK, weight=600)
    label((152.0, 66.2), "A ← W8, Y → panel DIN. 1.6–5.5 V supply;", 7.5, fill=INK, weight=600)
    label((152.0, 68.0), "3.3 V input reads high (TI SCLS743E §6).", 7.5, fill=INK, weight=600)


def draw_pir():
    x, y, w, h = M.MODULES["PIR"]["rect"]
    rect_w((x, y, x + w, y + h), "none", "#1f6b3a", 1.2, dash="4 3")
    label((171.8, 58.0), "PIR (AM312) board", 9, fill="#1f6b3a")
    label((171.8, 59.6), "in the front bezel;", 7.5, fill="#1f6b3a", weight=600)
    label((171.8, 61.0), "pins point back", 7.5, fill="#1f6b3a", weight=600)
    for pin, mark, dx in (("VCC", "+", -1.2), ("OUT", "O", 0.0), ("GND", "−", 1.2)):
        px, py = M.MODULES["PIR"]["pins"][pin]
        R.circle(X(px), Y(py), 4.0, R.PAD, R.PAD_EDGE, 0.9)
        label((px + dx, py - 1.9), mark, 11, fill="#1f6b3a")
    # C4 across + and -: a small cap below the pins, leaders to them
    cx, cy = 172.5, 45.5
    R.line(X(cx - 0.45), Y(cy - 0.9), X(cx - 0.45), Y(cy + 0.9), INK, 1.6)
    R.line(X(cx + 0.45), Y(cy - 0.9), X(cx + 0.45), Y(cy + 0.9), INK, 1.6)
    R.poly([P((169.96 + 0.5, 49.5 - 0.5)), P((cx - 0.45, cy))], INK, 0.8, dash="2 2")
    R.poly([P((175.04 - 0.5, 49.5 - 0.5)), P((cx + 0.45, cy))], INK, 0.8, dash="2 2")
    label((172.5, 40.8), "C4 100 nF across + and −", 8, fill=NETC["3V3"])
    label((172.5, 39.2), "pin order varies: wire by the + O − marks", 7.5, fill=WARN)


# ------------------------------------------------------------------ wires
XIAO_BODY = None


def draw_wire(pts, color, awg):
    sw = 6.0 if awg == 20 else 4.6
    sp = [P(p) for p in pts]
    R.poly(sp, CARD, sw + 3.6)
    R.poly(sp, color, sw)


def draw_wires():
    for ld in M.BATTERY_LEAD:
        draw_wire(C.lead_points(ld), NETC[ld["color"]], 22)
    for w in M.WIRES:
        draw_wire(C.wire_points(w), NETC[w["color"]], w["awg"])
        for e in (w["a"], w["b"]):
            if e[0] in ("hole", "part"):
                R.circle(*P(C.end_world(e)), 3.6, NETC[w["color"]], "#ffffff", 1.2)
    # the JST-PH plug and socket, partway along the cell's lead
    rect_w((126.0, 39.4, 129.6, 42.5), "#f1e4c9", "#868073", 0.9, rx=3)
    label((127.8, 44.3), "JST-PH plug ⇄ socket pigtail", 7.5, fill=INK)


NAMES = {"CHG": "TP4056 ", "SW1": "SW1 ", "MID": "panel middle ", "PNL": "panel input ", "PIR": "PIR ",
         "SD1": "1N5817 "}


def _endname(e):
    kind, val = e
    if kind == "hole":
        return M.hname(val)
    if kind == "part":
        return val.replace("U1.", "MiniBoost ")
    mod, pin = val.split(".")
    if mod == "SD1":
        pin = {"A": "anode", "K": "band"}[pin]
    return NAMES[mod] + pin


def draw_tags():
    """An ID pill on each wire's longest run, and 'Wn → end' beside its board end."""
    for w in M.WIRES:
        col = NETC[w["color"]]
        pts = C.wire_points(w)
        segs = list(zip(pts, pts[1:]))
        a, b = max(segs, key=lambda s_: abs(s_[0][0] - s_[1][0]) + abs(s_[0][1] - s_[1][1]))
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        vertical = abs(a[0] - b[0]) < 1e-6
        txt = f"{w['id']} · {_endname(w['a'])} → {_endname(w['b'])}"
        pill(mid, txt if not vertical else w["id"], col, rotate=-90 if vertical else None)


def legend(y0):
    x0 = MX
    R.text(x0, y0, "CASE WIRES — every one checked by tools/rev4/check.py: nets, and a route that fits the case", 18,
           "start", INK, 800)
    y = y0 + 34
    cols = [(0, "ID"), (70, "FROM"), (330, "TO"), (520, "WIRE"), (610, "WHAT")]
    for cx, h in cols:
        R.text(x0 + cx, y, h, 12, "start", MUTED, 800)
    y += 24

    endname = _endname
    for w in M.WIRES:
        R.circle(x0 + 8, y - 5, 6, NETC[w["color"]], "#ffffff", 1.0)
        R.text(x0 + 20, y, w["id"], 13, "start", INK, 800)
        R.text(x0 + 70, y, endname(w["a"]), 12.5, "start", INK)
        R.text(x0 + 330, y, endname(w["b"]), 12.5, "start", INK, 700, mono=True)
        R.text(x0 + 520, y, f"{w['awg']} AWG", 12.5, "start", INK)
        R.text(x0 + 610, y, w["what"], 12.5, "start", INK)
        y += 22
    y += 10
    xs = C.case_crossings()
    notes = [
        "Wires lie on the shell's back wall. They pass the ribs only below y 16 (the bottom bundle) or above y 83 "
        "(the top bundle), and dip under the right keyhole.",
        f"Where two wires cross ({len(xs)} places), the one drawn on top lies over the other: both are insulated. "
        "Nothing else touches.",
        "Kept from the first rev 4 attempt: MiniBoost on a26–a29 (W14/W15/W5/W13 solder to its pads), the 1N5817 in line "
        "(W5/W4), the cell size and these routes. Its Q3/Q4 sense stage is gone.",
        "Charger: TP4056 + DW01A board where the 6091 was. Its USB-C opening in the bottom rail is proposed, not yet "
        "in the enclosure. The cell's JST-PH plug mates with a socket pigtail on B+ / B−.",
        "Compartments A1–C8 are for reference only: 46 × 33 mm each.",
    ]
    for s in notes:
        R.text(x0, y, s, 12.5, "start", INK)
        y += 20
    return y


def main() -> int:
    problems = C.check()
    if problems:
        for p in problems:
            print("FAIL:", p)
        print("not drawing: fix the model first")
        return 1
    R.out.clear()
    R.text(MX, 60, "LITE-BRITE · CASE WIRING · REVISION 4 · TO SCALE (1 mm = 10 px)", 30, "start", INK, 800)
    R.text(MX, 92, "Shell lying open-face up, the sign's TOP edge toward you: the sign's bottom edge is at the top of "
           "this sheet, the switch end on the left. Same frame as enclosure/lite_brite_enclosure.scad.", 15, "start",
           MUTED)
    R.text(MX, 116, "Every terminal is drawn where it is and labelled. Wire colours are the nets (red BAT+, maroon "
           "boost 5 V, purple En, black GND, grey cell −, orange LED+, pink 3V3, green DIN / D0). The board is the "
           "component side, as panel B of backplate-rev4.svg.", 15, "start", MUTED)
    R.text(MX, 150, "▲ the sign's BOTTOM edge (it hangs down) ▲", 15, "start", INK, 800)
    draw_case()
    draw_grid_lines()
    # the board, with every label
    k = S
    v = R.V(X(M.BOARD_X0), Y(M.BOARD_Y0), k)
    R.VK[0] = k
    R.draw_board(v)
    for ref in M.PARTS:
        if ref != "X1":
            R.draw_part(v, ref)
    R.draw_links(v)
    R.draw_xiao(v)
    for sx, sy in M.STANDOFFS:
        R.circle(X(sx), Y(sy), 2.3 * S, "#c9c9c4", "#6d6d68", 1.0)
        R.circle(X(sx), Y(sy), 1.0 * S, "#1a1a18")
    draw_cell()
    draw_charger()
    draw_sd1()
    draw_switch()
    draw_mid()
    draw_pnl()
    draw_pir()
    draw_wires()
    R.draw_board_labels(v)
    draw_tags()
    flush_labels()
    for sx, sy in M.STANDOFFS:
        R.text(X(sx), Y(sy) + 3, "M2 nut", 7.5, "middle", "#1a1a18", 800, halo="#c9c9c4")
    draw_grid_labels()
    R.text(MX, Y(SY0 + SH) + 40, "▼ the sign's TOP edge ▼", 15, "start", INK, 800)
    end = legend(Y(SY0 + SH) + 100)
    H = int(end + 40)
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="100%" '
           f'height="100%" viewBox="0 0 {W_PX} {H}" role="img" aria-labelledby="t d">\n'
           f'<title id="t">Lite-Brite case wiring, revision 4, to scale</title>\n'
           f'<desc id="d">Every case wire and terminal, drawn to scale from the checked model.</desc>\n'
           f'<rect width="{W_PX}" height="{H}" fill="{R.PAPER}"/>\n' + "\n".join(R.out) + "\n</svg>\n")
    OUT.write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(svg):,} bytes, {W_PX} x {H})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
