"""Revision 4: the single data model for the lite-brite perfboard and case wiring.

Revision 4 = Revision 3 plus the parts of the first Revision 4 attempt (history: docs/rev4/README.md) that fixed
real problems, with everything it over-complicated rolled back to Revision 3:

  kept from the first try    MiniBoost (U1) on its header at a26-a29, 1N5817 (SD1) into the XIAO's 5V
                             pin at j1 (the XIAO has no battery pads); SW1 grounds the MiniBoost En
                             (SW1 carries no load); the PKCELL cell's real size; Codex's case routes.
  rolled back to rev3        battery sense: R1/R2 470 kOhm + C1 on D1, not the first try's Q3/Q4 sense stage.
                             Strip 9 now takes BAT+ through the short jumper L12.
  replaced                   the 6091 charger (not owned) by a HiLetgo TP4056 + DW01A board in the same
                             place, wired like rev3's 4410: cell on B+/B-, the sign on OUT+/OUT-.

Every pin position comes from docs/rev4/parts.md.  check.py proves the connections against the
schematic; render.py and case_wiring.py draw only what is in this file.

Board coordinates
-----------------
Component side up.  Column 1 is the strip under the XIAO pin nearest the USB-C.
Rows J..F are the upper 5-hole strips, E..A the lower ones.  Rails, top to bottom:
T+ (outer, BAT+: the cell through the charger's OUT+), T- (inner, GND = OUT-), [field], B- and B+
(both left EMPTY).  LED+ is the upper strip of column 27.  Every link is on the component side.
"""
from __future__ import annotations

# ------------------------------------------------------------------ board model
UPPER = ["J", "I", "H", "G", "F"]
LOWER = ["E", "D", "C", "B", "A"]
RAILS = ["T+", "T-", "B-", "B+"]
RAIL_NET = {"T+": "BAT+", "T-": "GND"}            # B- and B+ are not used
MAX_COL = 30

# EPLZON board, per the listing (2.05 x 3.5 in) and the photo's hole pattern.
BOARD_W, BOARD_H = 88.9, 52.1
PITCH = 2.54
ROW_INDEX = {"T+": 0, "T-": 1, "J": 3, "I": 4, "H": 5, "G": 6, "F": 7,
             "E": 10, "D": 11, "C": 12, "B": 13, "A": 14, "B-": 16, "B+": 17}
MARGIN_X = (BOARD_W - 29 * PITCH) / 2
MARGIN_Y = (BOARD_H - 17 * PITCH) / 2
N_COLS_DRAWN = 30


def hx(col: float) -> float:
    return MARGIN_X + (col - 1) * PITCH


def hy(row: str) -> float:
    return MARGIN_Y + ROW_INDEX[row] * PITCH


def node(hole: tuple[str, int]) -> str:
    """Copper node a hole belongs to: a 5-hole strip or a rail."""
    row, col = hole
    if row in RAILS:
        return "rail " + row
    return ("U" if row in UPPER else "L") + str(col)


def hname(hole: tuple[str, int]) -> str:
    row, col = hole
    if row in RAILS:
        return f"{row} col {col}"
    return f"{row.lower()}{col}"


# ------------------------------------------------------------------ XIAO (X1)
# parts.md, XIAO section: face-up, USB-C at column 1.
XIAO_F = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]     # row f, cols 1-7
XIAO_B = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]       # row b, cols 1-7
GPIO = {"D0": 1, "D1": 2, "D2": 3, "D3": 4, "D4": 5, "D5": 6, "D6": 43,
        "D7": 44, "D8": 7, "D9": 8, "D10": 9}
XIAO_COVERS = [(r, c) for r in ["F", "E", "D", "C", "B"] for c in range(1, 9)]

# ------------------------------------------------------------------ parts on the board
PARTS = {
    "X1": dict(kind="xiao", value="XIAO ESP32-S3",
               pins={**{n: ("F", i + 1) for i, n in enumerate(XIAO_F)},
                     **{n: ("B", i + 1) for i, n in enumerate(XIAO_B)}},
               note="Face up, USB-C at the column-1 end. Already soldered: stays in place."),
    "R1": dict(kind="res", value="470 kΩ", bands=["yellow", "violet", "black", "orange", "brown"],
               pins={"1": ("H", 9), "2": ("H", 12)}, note="As rev 3. Strip 9 takes BAT+ through L12."),
    "R2": dict(kind="res", value="470 kΩ", bands=["yellow", "violet", "black", "orange", "brown"],
               pins={"1": ("I", 12), "2": ("I", 15)}, note="As rev 3."),
    "C1": dict(kind="cer", value="100 nF (104)", pins={"1": ("G", 12), "2": ("G", 15)}, note="As rev 3."),
    "R3": dict(kind="res", value="100 kΩ", bands=["brown", "black", "black", "orange", "brown"],
               pins={"1": ("G", 18), "2": ("G", 21)}, note="As rev 3."),
    "R4": dict(kind="res", value="10 kΩ", bands=["brown", "black", "black", "red", "brown"],
               pins={"1": ("H", 19), "2": ("H", 22)}, note="As rev 3."),
    "R5": dict(kind="res", value="100 kΩ", bands=["brown", "black", "black", "orange", "brown"],
               pins={"1": ("G", 22), "2": ("G", 25)}, note="As rev 3."),
    "C2": dict(kind="cer", value="100 nF (104)", pins={"1": ("I", 22), "2": ("I", 25)}, note="As rev 3."),
    "Q1": dict(kind="to92", value="2N7000", pins={"S": ("F", 17), "G": ("F", 18), "D": ("F", 19)},
               note="As rev 3. Flat face toward the channel (rows E-A): S G D read left to right."),
    "Q2": dict(kind="sot", value="AO3401A on adapter", pins={"G": ("F", 22), "S": ("F", 23), "D": ("F", 24)},
               note="As rev 3. Adapter header G, S (middle), D: verified on the part."),
    "R6": dict(kind="res", value="470 Ω", bands=["yellow", "violet", "black", "black", "brown"],
               pins={"1": ("C", 10), "2": ("C", 14)}, note="As rev 3."),
    "C3": dict(kind="elco", value="1000 µF", pins={"+": ("J", 27), "-": ("T-", 27)},
               note="As rev 3. Long lead (+) in j27, stripe (-) in T- col 27, laid flat over strips 28-30."),
    # Adafruit 4654 MiniBoost (TPS61023), from the first rev 4 attempt: header in a26-a29, body over the lower
    # strips toward the channel.  Eagle MiniBoost.brd JP1: pin 4 VIN, 3 GND, 2 VOUT, 1 EN, read left to
    # right with the header at the bottom and the component side up.  R1 100 kOhm pulls EN up to VIN.
    "U1": dict(kind="boost", value="MiniBoost 5 V (4654)",
               pins={"VIN": ("A", 26), "GND": ("A", 27), "5V": ("A", 28), "EN": ("A", 29)},
               note="From rev 4: header in a26-a29, body toward the channel. Case wires solder to its pads."),
}

# ------------------------------------------------------------------ links on the board
GAP_A = lambda k: hy("A") + 1.0 + 1.0 * k        # lanes in the hole-free strip below row A
CHAN = (hy("F") + hy("E")) / 2                  # the centre channel (no holes)
LINKS = [
    dict(id="L1", a=("J", 2), b=("T-", 2), awg=22, color="GND",
         what="XIAO GND (upper strip 2) to the GND rail", path=None),
    dict(id="L3", a=("J", 15), b=("T-", 15), awg=22, color="GND",
         what="divider bottom (R2, C1) to GND", path=None),
    dict(id="L4", a=("A", 2), b=("F", 12), awg=22, color="DIV",
         what="XIAO D1 (lower strip 2) to the divider midpoint: below row A, up column 9, along the channel",
         path=lambda: [(hx(2), GAP_A(0)), (hx(9), GAP_A(0)), (hx(9), CHAN), (hx(12), CHAN)]),
    dict(id="L5", a=("A", 5), b=("H", 18), awg=22, color="SIG",
         what="XIAO D4 (lower strip 5) to Q1 gate: below row A, up column 16, along row H",
         path=lambda: [(hx(5), GAP_A(2)), (hx(16), GAP_A(2)), (hx(16), hy("H"))]),
    dict(id="L6", a=("J", 17), b=("T-", 17), awg=22, color="GND",
         what="Q1 source to GND", path=None),
    dict(id="L7", a=("J", 21), b=("T-", 21), awg=22, color="GND",
         what="R3 (gate pull-down) to GND", path=None),
    dict(id="L8", a=("J", 23), b=("T+", 23), awg=22, color="BAT+",
         what="Q2 source to BAT+; hops over the GND rail", path=None),
    dict(id="L9", a=("J", 25), b=("T+", 25), awg=22, color="BAT+",
         what="R5 / C2 top to BAT+; hops over the GND rail", path=None),
    dict(id="L10", a=("H", 24), b=("H", 27), awg=22, color="LED+",
         what="Q2 drain to the LED+ strip (upper 27), along row H past C2 and R5", path=None),
    dict(id="L11", a=("A", 4), b=("A", 10), awg=22, color="DIN",
         what="XIAO D3 (lower strip 4) to R6 (lower strip 10), below row A",
         path=lambda: [(hx(4), GAP_A(1)), (hx(10), GAP_A(1))]),
    dict(id="L12", a=("J", 9), b=("T+", 9), awg=22, color="BAT+",
         what="divider top (R1, strip 9) to BAT+; hops over the GND rail. Replaces rev 3's switched feed",
         path=None),
]


# ------------------------------------------------------------------ part bodies (board-local mm)
def body(ref: str) -> tuple[float, float, float, float]:
    """x0, y0, x1, y1 of the space a part's body occupies on the component side."""
    p = PARTS[ref]
    pts = [(hx(c), hy(r)) for r, c in p["pins"].values()]
    xs, ys = [a for a, _ in pts], [b for _, b in pts]
    k = p["kind"]
    if k == "xiao":
        return hx(1) - 2.9, hy("F") - 1.3, hx(7) + 2.9, hy("B") + 1.3
    if k == "to92":
        return min(xs) - 1.0, hy("F") - 1.9, max(xs) + 1.0, hy("F") + 1.9
    if k == "sot":        # adapter board on its header, reaching over the channel
        return hx(21.5), hy("F") - 1.2, hx(24.5), hy("F") + 9.0
    if k == "elco":       # laid flat over the empty strips 27-30
        return hx(27.6), hy("J") - 1.4, BOARD_W - 0.6, hy("G") + 0.6
    if k == "boost":      # 11.43 x 17.78 mm board; header 2.54 mm in from its short edge
        return min(xs) - 1.905, hy("A") - 15.24, max(xs) + 1.905, hy("A") + 2.54
    w = 1.3 if k == "res" else 1.7
    if ys[0] == ys[1]:
        return min(xs) + 0.9, ys[0] - w, max(xs) - 0.9, ys[0] + w
    return min(xs), min(ys), max(xs), max(ys)


# ------------------------------------------------------------------ case parts (world mm)
# World: shell top-left = (0, 0) at x = -183.9; same frame as enclosure/lite_brite_enclosure.scad.
SHELL = (-183.9, 0.0, 367.8, 99.0)
BAY = (-181.5, 6.0, 363.0, 87.0)
BOARD_X0, BOARD_Y0 = -179.9, (99.0 - BOARD_H) / 2


def wx(col: float) -> float:
    """World x of a column."""
    return BOARD_X0 + hx(col)


def world(hole: tuple[str, int]) -> tuple[float, float]:
    row, col = hole
    return BOARD_X0 + hx(col), BOARD_Y0 + hy(row)


# ------------------------------------------------------------------ the case's fixed features
RIBS = [(x - 1.0, 16.0, x + 1.0, 83.0) for x in (-70.0, -38.0, 35.0, 115.0)]
POSTS = [(cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5) for cx in (-170.0, 170.0) for cy in (10.0, 89.0)]
KEYHOLES = [(cx - 4.0, 80.0, cx + 4.0, 92.0) for cx in (-100.0, 100.0)]
STANDOFFS = [(-174.8, 31.7), (-174.8, 67.3), (-96.1, 31.7), (-96.1, 67.3)]
SWITCH_SLOT = (-183.9, 75.5, -181.5, 84.5)
USB_SLOT = (-183.9, 44.0, -181.5, 55.0)
NOTCHES = [(-163.0, 43.5, -149.0, 55.5), (149.0, 43.5, 163.0, 55.5)]
PIR_POCKET = (166.0, 43.0, 179.0, 56.0)

# ------------------------------------------------------------------ charger (CHG): TP4056 + DW01A board
# HiLetgo 3-pack (Amazon B07PKND8KG), the common USB-C TP4056 module with protection.  Module datasheet
# (datasheets/TP4056-TypeC.pdf): 29 x 17.3 x 4.3 mm.  Its photo: USB-C on one short end with IN+ / IN-
# at that end's corners; OUT+, B+, B-, OUT- along the far end.  Pad positions along that end are
# measured off the photo (+-1 mm): confirm on your board.  It sits where the first rev 4 attempt put the 6091,
# component side up, USB-C against the bottom rail, so the USB-C opening is unchanged.
# Board frame: bx along USB -> far end, by across from the photo's top edge.  Turning the photo a
# quarter clockwise (USB up the sheet) maps it to world: x = CHG_X1 - by, y = CHG_Y0 + bx.
CHG_W, CHG_L = 17.3, 29.0
CHG_XC = 137.88                       # the 6091's USB-C centre line
CHG_X0, CHG_Y0 = CHG_XC - CHG_W / 2, 7.0
CHG_X1 = CHG_X0 + CHG_W


def chg(bx: float, by: float) -> tuple[float, float]:
    return CHG_X1 - by, CHG_Y0 + bx


CHG_PADS = {"OUT+": (27.4, 1.8), "B+": (27.4, 6.3), "B-": (27.4, 11.0), "OUT-": (27.4, 15.5),
            "IN+": (2.2, 1.6), "IN-": (2.2, 15.7)}

# ------------------------------------------------------------------ module terminals (world mm)
SW1_BODY = (-181.5, 75.5, -178.0, 84.5)
# 1N5817 in line between W5 and W4, where the first rev 4 attempt put it (DO-41: 5.2 mm body, band = cathode).
SD1_RECT = (-138.9, 21.85, -133.7, 24.55)
MODULES = {
    # PKCELL LP785060 (Adafruit 328) at its maximum outline 62.5 x 50.5 x 8.1 mm (PKCELL drawing p. 8),
    # where the first rev 4 attempt put it; the lead leaves its short end.
    "BT1": dict(name="Cell, PKCELL LP785060 (Adafruit 328)", rect=(38.5, 18.0, 50.5, 62.5),
                pins={"+": (62.9, 18.0), "-": (64.6, 18.0)}),
    "CHG": dict(name="Charger, TP4056 + DW01A board (USB-C, 1 A)",
                rect=(CHG_X0, CHG_Y0, CHG_W, CHG_L),
                pins={n: chg(*p) for n, p in CHG_PADS.items()}),
    "SW1": dict(name="SW1, Adafruit 805 slide switch (0.5 A)", rect=(-181.5, 75.5, 3.5, 9.0),
                pins={"OFF": (-175.0, 77.46), "COM": (-175.0, 80.0), "ON": (-175.0, 82.54)}),
    "SD1": dict(name="1N5817 Schottky, band toward the XIAO", rect=(-138.9, 21.85, 5.2, 2.7),
                pins={"A": (-133.7, 23.2), "K": (-138.9, 23.2)}),
    "PNL": dict(name="LED panel input plug (JST-SM)", rect=(140.0, 45.5, 8.0, 8.0),
                pins={"GND": (140.0, 47.0), "DIN": (140.0, 49.5), "+5V": (140.0, 52.0)}),
    "MID": dict(name="LED panel power leads (middle of its back)", rect=(-5.0, 47.5, 10.0, 4.0),
                pins={"+": (-2.5, 49.5), "-": (2.5, 49.5)}),
    "PIR": dict(name="PIR (AM312 type)", rect=(167.5, 44.5, 10.0, 10.0),
                pins={"VCC": (169.96, 49.5), "OUT": (172.5, 49.5), "GND": (175.04, 49.5)}),
}


def part_pin_world(ref: str, pin: str) -> tuple[float, float]:
    return world(PARTS[ref]["pins"][pin])


def _ry(row: str) -> float:
    return BOARD_Y0 + hy(row)


# ------------------------------------------------------------------ wires (off-board and taps)
# a / b: ("hole", (row, col)) | ("pin", "MOD.PIN") | ("part", "U1.PIN": a pad on top of a board part)
# Routes are the first rev 4 attempt's, read off its case sheet (1 mm = 10 px), except where the charger changed.
WIRES = [
    dict(id="W1", a=("pin", "CHG.OUT+"), b=("hole", ("T+", 21)), color="BAT+", awg=20,
         what="charger OUT+ to the T+ rail, two columns from Q2: the cell's + for the whole sign",
         route=[(chg(27.4, 1.8)[0], 39.0), (118.2, 39.0), (118.2, 9.8), (-77.4, 9.8), (-77.4, 19.3),
                (-121.48, 19.3)]),
    dict(id="W3", a=("pin", "CHG.OUT-"), b=("hole", ("T-", 24)), color="GND", awg=20,
         what="charger OUT- to the T- rail: the common return (never B-)",
         route=[(chg(27.4, 15.5)[0], 37.6), (117.0, 37.6), (117.0, 12.2), (-75.0, 12.2), (-75.0, 21.5),
                (-113.86, 21.5)]),
    dict(id="W2", a=("pin", "SW1.COM"), b=("hole", ("T-", 10)), color="GND", awg=22,
         what="switch centre pin to GND (rev 3's W2 route, now landing on T- col 10)",
         route=[(-173.0, 80.0), (-173.0, 78.5), (-86.6, 78.5), (-86.6, 18.2), (-149.42, 18.2)]),
    dict(id="W13", a=("pin", "SW1.OFF"), b=("part", "U1.EN"), color="EN", awg=22,
         what="switch OFF throw to MiniBoost En (a29): OFF grounds En; ON leaves it on its pull-up",
         route=[(-101.16, 77.46)]),
    dict(id="W14", a=("hole", ("T+", 29)), b=("part", "U1.VIN"), color="BAT+", awg=22,
         what="T+ col 29 to MiniBoost Vin (a26), round the board's right end. Solder to the pad on top",
         route=[(-101.16, 24.1), (-90.2, 24.1), (-90.2, 70.0), (-108.78, 70.0)]),
    dict(id="W15", a=("hole", ("T-", 30)), b=("part", "U1.GND"), color="GND", awg=22,
         what="T- col 30 to MiniBoost GND (a27), round the board's right end. Solder to the pad on top",
         route=[(-98.62, 25.4), (-89.1, 25.4), (-89.1, 71.6), (-106.24, 71.6)]),
    dict(id="W5", a=("part", "U1.5V"), b=("pin", "SD1.A"), color="BOOST", awg=22,
         what="MiniBoost 5V (a28) to the 1N5817's plain end. Insulate the splice",
         route=[(-103.7, 73.2), (-88.0, 73.2), (-88.0, 17.1), (-111.5, 17.1), (-111.5, 23.2)]),
    dict(id="W4", a=("pin", "SD1.K"), b=("hole", ("J", 1)), color="BOOST", awg=22,
         what="1N5817 band end to j1, the XIAO's 5V strip (f1). Insulate the splice",
         route=[(-172.28, 23.2)]),
    dict(id="W6", a=("pin", "MID.+"), b=("hole", ("F", 27)), color="LED+", awg=20,
         what="panel middle power lead, red, to the LED+ strip (upper 27): in along row F from the board's end",
         route=[(-2.5, 14.6), (-72.6, 14.6), (-72.6, _ry("F"))]),
    dict(id="W7", a=("pin", "MID.-"), b=("hole", ("T-", 26)), color="GND", awg=20,
         what="panel middle power lead, black, to the GND rail",
         route=[(2.5, 13.4), (-73.8, 13.4), (-73.8, 22.6), (-108.78, 22.6)]),
    dict(id="W8", a=("pin", "PNL.DIN"), b=("hole", ("E", 14)), color="DIN", awg=22,
         what="panel input plug green (DIN) to R6's output strip (lower 14), in past the Q2 adapter",
         route=[(138.6, 49.5), (138.6, 91.0), (107.0, 91.0), (107.0, 78.0), (94.0, 78.0), (94.0, 91.0),
                (-85.0, 91.0), (-85.0, 46.95), (-112.2, 46.95), (-112.2, 57.1), (-139.26, 57.1)]),
    dict(id="W16", a=("pin", "PNL.+5V"), b=("hole", ("G", 27)), color="LED+", awg=22,
         what="panel input plug red (+5 V) to g27 on the LED+ strip: powers the panel's input end too, switched "
              "with the middle lead (f27) by Q2",
         route=[(136.2, 52.0), (136.2, 86.0), (111.0, 86.0), (111.0, 74.0), (90.0, 74.0), (90.0, 86.0),
                (-83.5, 86.0), (-83.5, 44.42), (-106.24, 44.42)]),
    dict(id="W9", a=("pin", "PNL.GND"), b=("hole", ("T-", 22)), color="GND", awg=22,
         what="panel input plug white (GND) to the GND rail; twist it with W8 (data reference)",
         route=[(137.4, 47.0), (137.4, 89.6), (108.0, 89.6), (108.0, 77.0), (93.0, 77.0), (93.0, 89.6),
                (20.0, 89.6), (20.0, 11.0), (-76.2, 11.0), (-76.2, 20.4), (-118.94, 20.4)]),
    dict(id="W10", a=("pin", "PIR.VCC"), b=("hole", ("J", 3)), color="3V3", awg=22,
         what="PIR + (VCC) to XIAO 3V3 (upper strip 3)",
         route=[(169.96, 44.0), (133.8, 44.0), (133.8, 87.2), (110.0, 87.2), (110.0, 75.0), (91.0, 75.0),
                (91.0, 87.2), (22.4, 87.2), (22.4, 7.4), (-79.8, 7.4), (-79.8, 14.9), (-167.2, 14.9)]),
    dict(id="W11", a=("pin", "PIR.OUT"), b=("hole", ("A", 1)), color="D0", awg=22,
         what="PIR O (OUT) to XIAO D0 (lower strip 1), over the board's top edge",
         route=[(172.5, 51.3), (177.6, 51.3), (177.6, 83.8), (163.0, 83.8), (163.0, 92.0), (106.0, 92.0),
                (106.0, 79.0), (95.0, 79.0), (95.0, 92.0), (-89.8, 92.0), (-89.8, 76.5), (-172.28, 76.5)]),
    dict(id="W12", a=("pin", "PIR.GND"), b=("hole", ("T-", 6)), color="GND", awg=22,
         what="PIR - (GND) to the GND rail",
         route=[(175.04, 42.5), (135.0, 42.5), (135.0, 88.4), (109.0, 88.4), (109.0, 76.0), (92.0, 76.0),
                (92.0, 88.4), (21.2, 88.4), (21.2, 8.6), (-78.6, 8.6), (-78.6, 16.0), (-159.58, 16.0)]),
]
# The cell's own lead (PKCELL 100 +- 5 mm) ends in a JST-PH plug.  It mates with a JST-PH socket pigtail
# soldered to the charger's B+ / B- pads (the TP4056 board has pads, not a socket).
BATTERY_LEAD = [
    dict(a="BT1.+", b="CHG.B+", color="BAT+",
         route=[(62.9, 13.9), (120.1, 13.9), (120.1, 41.5), (chg(27.4, 6.3)[0], 41.5)]),
    dict(a="BT1.-", b="CHG.B-", color="CELL-",
         route=[(64.6, 15.0), (121.15, 15.0), (121.15, 40.4), (chg(27.4, 11.0)[0], 40.4)]),
]
PIR_CAP = dict(id="C4", value="100 nF (104)", pins=("PIR.VCC", "PIR.GND"))

# ------------------------------------------------------------------ schematic
NETS = {
    # the cell's + : straight through the charger board (B+ and OUT+ are one copper net on it)
    "BAT+": ["BT1.+", "CHG.B+", "CHG.OUT+", "Q2.S", "R5.2", "C2.2", "R1.1", "U1.VIN"],
    # the cell's - : the protection MOSFETs sit between B- and OUT-, so this is NOT ground
    "CELL-": ["BT1.-", "CHG.B-"],
    "GND": ["CHG.OUT-", "SW1.COM", "X1.GND", "R2.2", "C1.2", "Q1.S", "R3.2", "C3.-",
            "MID.-", "PNL.GND", "PIR.GND", "C4.2", "U1.GND"],
    "EN": ["U1.EN", "SW1.OFF"],
    "BOOST 5V": ["U1.5V", "SD1.A"],
    "XIAO 5V": ["SD1.K", "X1.5V"],
    "LED+": ["Q2.D", "C3.+", "MID.+", "PNL.+5V"],
    "DIV (D1)": ["R1.2", "R2.1", "C1.1", "X1.D1"],
    "Q1 gate (D4)": ["X1.D4", "Q1.G", "R3.1"],
    "Q1 drain": ["Q1.D", "R4.1"],
    "P-gate": ["R4.2", "R5.1", "C2.1", "Q2.G"],
    "DIN raw (D3)": ["X1.D3", "R6.1"],
    "DIN": ["R6.2", "PNL.DIN"],
    "3V3": ["X1.3V3", "PIR.VCC", "C4.1"],
    "PIR (D0)": ["X1.D0", "PIR.OUT"],
}
UNUSED = ["X1.D2", "X1.D5", "X1.D6", "X1.D7", "X1.D8", "X1.D9", "X1.D10", "SW1.ON",
          # the charger's input pads: power comes in through its own USB-C
          "CHG.IN+", "CHG.IN-"]
INTERNAL = [("CHG.B+", "CHG.OUT+"),
            ("PNL.+5V", "MID.+"), ("PNL.GND", "MID.-")]
INSULATE = {}

SOLDER_ORDER = [
    "Rev 3 board as built: keep every part and jumper. The XIAO stays soldered in place.",
    "Leave out Codex's sense stage (Q3, Q4, R7-R10, L12-L17, W16, W17). R1 and R2 stay 470 kΩ.",
    "L12: j9 to T+ col 9, insulated, hopping over the GND rail. It feeds the divider top.",
    "MiniBoost: header pins in a26-a29 (Vin, GND, 5V, En), body over the lower strips toward the channel.",
    "W14 (T+ col 29) and W15 (T- col 30) round the board's right end to the MiniBoost Vin and GND pads.",
    "W5 from the MiniBoost 5V pad to the 1N5817's plain end; W4 from its band end to j1. Heat-shrink both.",
    "Continuity checks (panel F) with the cell and both USB cables unplugged.",
    "Charger: W1 to OUT+, W3 to OUT-. JST-PH socket pigtail to B+ (red) and B- (black).",
    "Case wires W2 and W6-W16. W16 takes the panel input's red wire to g27. C4 across the PIR's + and - pins.",
    "Switch OFF, then plug the cell into the pigtail. USB-C into the charger to charge.",
]
