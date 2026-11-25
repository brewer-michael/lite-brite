#!/usr/bin/env python3
"""Revision 4 checker: proves the layout in model.py against the schematic.

    python tools/rev4/check.py

Exits non-zero on any problem.  render.py runs this first and refuses to draw on failure.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model as M  # noqa: E402


class DSU:
    def __init__(self):
        self.p = {}

    def find(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def build():
    d = DSU()
    occupancy = defaultdict(list)          # hole -> what sits in it
    terminals = []                          # every part / module pin name

    def hole_term(h):
        return ("hole",) + h

    # holes join their strip or rail
    def put(h, who):
        occupancy[h].append(who)
        d.union(hole_term(h), M.node(h))

    for ref, p in M.PARTS.items():
        for pin, h in p["pins"].items():
            t = f"{ref}.{pin}"
            terminals.append(t)
            put(h, t)
            d.union(t, hole_term(h))
    for ln in M.LINKS:
        for end in ("a", "b"):
            put(ln[end], ln["id"])
        d.union(hole_term(ln["a"]), hole_term(ln["b"]))
    for mod, m in M.MODULES.items():
        for pin in m["pins"]:
            terminals.append(f"{mod}.{pin}")
    terminals += ["C4.1", "C4.2"]
    d.union("C4.1", M.PIR_CAP["pins"][0])
    d.union("C4.2", M.PIR_CAP["pins"][1])
    for a, b in M.INTERNAL:
        d.union(a, b)
    for lead in M.BATTERY_LEAD:          # the battery's plug in the charger's socket
        d.union(lead["a"], lead["b"])

    def end_term(e, wid):
        kind, val = e
        if kind == "hole":
            put(val, wid)
            return hole_term(val)
        return val                     # a module pin or a pad on top of a board part

    for w in M.WIRES:
        d.union(end_term(w["a"], w["id"]), end_term(w["b"], w["id"]))
    # rails are fixed nets: a rail joins nothing by itself, but the two GND rails are
    # separate copper until L11 joins them.
    return d, occupancy, terminals


def check() -> list[str]:
    d, occ, terms = build()
    problems = []

    # 1. every net's members are joined
    for net, members in M.NETS.items():
        roots = {d.find(m) for m in members}
        if len(roots) != 1:
            groups = defaultdict(list)
            for m in members:
                groups[d.find(m)].append(m)
            problems.append(f"net {net} is split: " + " | ".join(", ".join(g) for g in groups.values()))
    # 2. no two nets are joined
    net_root = {net: d.find(ms[0]) for net, ms in M.NETS.items()}
    seen = defaultdict(list)
    for net, r in net_root.items():
        seen[r].append(net)
    for r, nets in seen.items():
        if len(nets) > 1:
            problems.append("nets shorted together: " + ", ".join(nets))
    # 3. unused pins touch nothing else
    for u in M.UNUSED:
        r = d.find(u)
        others = [t for t in terms if t != u and d.find(t) == r]
        if others:
            problems.append(f"{u} must be unconnected but joins {', '.join(others)}")
    # 4. every terminal belongs to exactly the net the schematic says
    listed = {m for ms in M.NETS.values() for m in ms} | set(M.UNUSED)
    for t in terms:
        if t not in listed and not t.startswith("SW1.OFF"):
            problems.append(f"{t} is not in the schematic")
    # 5. one lead per hole
    for h, who in occ.items():
        if len(who) > 1:
            problems.append(f"hole {M.hname(h)} holds {len(who)} leads: {', '.join(who)}")
    # 6. nothing but the XIAO in holes under the XIAO
    for h in M.XIAO_COVERS:
        for who in occ.get(h, []):
            if not who.startswith("X1."):
                problems.append(f"{who} uses {M.hname(h)}, which is under the XIAO")
    # 7. rails carry the net they are named for
    for rail, net in M.RAIL_NET.items():
        r = d.find("rail " + rail)
        if r != net_root.get(net) and any(h[0] == rail for h in occ):
            problems.append(f"rail {rail} is not on net {net}")
    # 8. strips used only by one net, and only columns that exist
    for h in occ:
        if h[1] > M.MAX_COL or h[1] < 1:
            problems.append(f"{M.hname(h)} is outside columns 1-{M.MAX_COL}")
    # 8b. insulated leads carry no wire
    for w in M.WIRES:
        for end in ("a", "b"):
            if w[end][0] == "pin" and w[end][1] in M.INSULATE:
                problems.append(f"{w['id']} is attached to {w[end][1]}, which must stay insulated")
    # 9. the bottom rails stay empty
    for h in occ:
        if h[0] in ("B-", "B+"):
            problems.append(f"{M.hname(h)} is on a bottom rail; those stay empty")
    # 10. jumpers lie on the component side: they may not pass over a hole that holds a
    #     lead (other than their own ends) or over / under a part body
    problems += jumper_clearance(occ)
    # 11. the schematic's parts are all present
    # 6b. nothing but U1's own header under the MiniBoost (it sits over the lower strips on its header)
    x0, y0, x1, y1 = M.body("U1")
    for h, who in occ.items():
        if h[0] not in M.RAILS and x0 < M.hx(h[1]) < x1 and y0 < M.hy(h[0]) < y1:
            for w in who:
                if not w.startswith("U1."):
                    problems.append(f"{w} uses {M.hname(h)}, which is under the MiniBoost")
    for ref in ["X1", "R1", "R2", "R3", "R4", "R5", "R6", "C1", "C2", "C3", "Q1", "Q2", "U1"]:
        if ref not in M.PARTS:
            problems.append(f"{ref} missing from the layout")
    # 12. case wires physically fit the case
    problems += case_routes()
    return problems


# ------------------------------------------------------------------ case wiring geometry
def end_world(e):
    kind, val = e
    if kind == "hole":
        return M.world(val)
    if kind == "part":
        return M.part_pin_world(*val.split("."))
    mod, pin = val.split(".")
    return M.MODULES[mod]["pins"][pin]


def wire_points(w):
    return [end_world(w["a"])] + list(w["route"]) + [end_world(w["b"])]


def lead_points(ld):
    mod, pin = ld["a"].split(".")
    cm, cp = ld["b"].split(".")
    return [M.MODULES[mod]["pins"][pin]] + list(ld["route"]) + [M.MODULES[cm]["pins"][cp]]


def _inside(p, r, grow=0.0):
    return r[0] - grow < p[0] < r[2] + grow and r[1] - grow < p[1] < r[3] + grow


def _samples(a, b, step=0.1):
    n = max(1, int(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 / step))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def _rect(mod):
    x, y, w, h = M.MODULES[mod]["rect"]
    return (x, y, x + w, y + h)


BOARD_RECT = (M.BOARD_X0, M.BOARD_Y0, M.BOARD_X0 + M.BOARD_W, M.BOARD_Y0 + M.BOARD_H)
BAY_RECT = (M.BAY[0], M.BAY[1], M.BAY[0] + M.BAY[2], M.BAY[1] + M.BAY[3])


def case_routes() -> list[str]:
    out = []
    obstacles = ([("a rib", r) for r in M.RIBS] + [("an end-cap post", r) for r in M.POSTS] +
                 [("a keyhole", r) for r in M.KEYHOLES] + [("the cell", _rect("BT1")),
                 ("the charger", _rect("CHG")), ("the panel input plug", _rect("PNL")), ("the switch", M.SW1_BODY),
                 ("the 1N5817", M.SD1_RECT)])
    own = {"CHG": "the charger", "PNL": "the panel input plug", "SW1": "the switch", "BT1": "the cell",
           "SD1": "the 1N5817"}
    paths = [(w["id"], w, wire_points(w)) for w in M.WIRES]
    paths += [(f"battery lead {ld['a'][-1]}", None, lead_points(ld)) for ld in M.BATTERY_LEAD]
    for wid, w, pts in paths:
        grow = 1.0 if (w and w["awg"] == 20) else 0.8
        segs = list(zip(pts, pts[1:]))
        for a, b in segs:
            if abs(a[0] - b[0]) > 1e-6 and abs(a[1] - b[1]) > 1e-6:
                out.append(f"{wid}: segment {a} -> {b} is diagonal; routes run along x or y")
        # leaving its own module and arriving at the other end's module are allowed
        mods = set()
        if w:
            for e in (w["a"], w["b"]):
                if e[0] == "pin":
                    mods.add(own.get(e[1].split(".")[0]))
        else:
            mods = {"the cell", "the charger"}
        for name, r in obstacles:
            for i, (a, b) in enumerate(segs):
                if name in mods and (i == 0 or i == len(segs) - 1):
                    continue
                if any(_inside(p, r, grow) for p in _samples(a, b)):
                    out.append(f"{wid}: runs through {name} {tuple(round(v, 1) for v in r)}")
                    break
        # a wire that starts on the board may leave it once; one that starts off it may arrive once
        changes = 0
        prev = _inside(pts[0], BOARD_RECT)
        for a, b in segs:
            for p in _samples(a, b):
                ins = _inside(p, BOARD_RECT)
                if ins != prev:
                    changes += 1
                    prev = ins
        # a wire with both ends on the board may run round its edge (out and back in once)
        both_on = _inside(pts[0], BOARD_RECT) and _inside(pts[-1], BOARD_RECT)
        if changes > (2 if both_on else 1):
            out.append(f"{wid}: crosses the board's edge {changes} times")
        for p in pts:
            if not _inside(p, BAY_RECT, 0.01):
                out.append(f"{wid}: point {p} is outside the bay")
        # on the board a case wire, like a jumper, must not pass over a used hole or a part body
        if w is not None:
            out += _on_board_clearance(w, segs)
    # no two wires may run on top of each other
    flat = [(wid, a, b) for wid, _, pts in paths for a, b in zip(pts, pts[1:])]
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            w1, a1, b1 = flat[i]
            w2, a2, b2 = flat[j]
            if w1 == w2:
                continue
            for ax in (0, 1):              # ax = the axis the segment runs along
                o = 1 - ax
                if abs(a1[o] - b1[o]) < 1e-6 and abs(a2[o] - b2[o]) < 1e-6 and abs(a1[o] - a2[o]) < 0.9:
                    lo = max(min(a1[ax], b1[ax]), min(a2[ax], b2[ax]))
                    hi = min(max(a1[ax], b1[ax]), max(a2[ax], b2[ax]))
                    if hi - lo > 0.3:
                        out.append(f"{w1} and {w2} run on top of each other near "
                                   f"{tuple(round(v, 1) for v in a1)}")
    return out


def _on_board_clearance(w, segs):
    out = []
    _, occ, _ = build()
    own_ends = {e[1] for e in (w["a"], w["b"]) if e[0] == "hole"}
    own_ends |= {M.PARTS[e[1].split(".")[0]]["pins"][e[1].split(".")[1]] for e in (w["a"], w["b"]) if e[0] == "part"}
    own_parts = {e[1].split(".")[0] for e in (w["a"], w["b"]) if e[0] == "part"}
    for h, who in occ.items():
        if h in own_ends or w["id"] in who:
            continue
        p = M.world(h)
        for a, b in segs:
            if _inside(a, BOARD_RECT) or _inside(b, BOARD_RECT):
                if _seg_dist(p, a, b) < 1.0:
                    out.append(f"{w['id']} passes over {M.hname(h)}, which holds {', '.join(who)}")
                    break
    for ref in M.PARTS:
        if ref in own_parts:
            continue          # a wire soldered to a board part's pad reaches over that part
        x0, y0, x1, y1 = M.body(ref)
        r = (M.BOARD_X0 + x0, M.BOARD_Y0 + y0, M.BOARD_X0 + x1, M.BOARD_Y0 + y1)
        if any(any(_inside(p, r) for p in _samples(a, b)) for a, b in segs):
            out.append(f"{w['id']} passes over {ref}'s body")
    return out


def case_crossings():
    """Where two case wires cross (one lies over the other): reported, not a fault."""
    paths = [(w["id"], wire_points(w)) for w in M.WIRES]
    paths += [(f"lead{ld['a'][-1]}", lead_points(ld)) for ld in M.BATTERY_LEAD]
    found = []
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            (n1, p1), (n2, p2) = paths[i], paths[j]
            for a, b in zip(p1, p1[1:]):
                for c, d in zip(p2, p2[1:]):
                    h1, h2 = abs(a[1] - b[1]) < 1e-6, abs(c[1] - d[1]) < 1e-6
                    if h1 == h2:
                        continue
                    hz, vt = ((a, b), (c, d)) if h1 else ((c, d), (a, b))
                    x, y = vt[0][0], hz[0][1]
                    if (min(hz[0][0], hz[1][0]) < x < max(hz[0][0], hz[1][0]) and
                            min(vt[0][1], vt[1][1]) < y < max(vt[0][1], vt[1][1])):
                        found.append((n1, n2, (round(x, 1), round(y, 1))))
    return found


def link_points(ln):
    a = (M.hx(ln["a"][1]), M.hy(ln["a"][0]))
    b = (M.hx(ln["b"][1]), M.hy(ln["b"][0]))
    mid = ln["path"]() if ln.get("path") else []
    return [a] + mid + [b]


def _seg_dist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    qx, qy = ax + t * dx, ay + t * dy
    return ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5


def _seg_hits_rect(a, b, r, steps=60):
    x0, y0, x1, y1 = r
    for i in range(steps + 1):
        t = i / steps
        x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        if x0 < x < x1 and y0 < y < y1:
            return True
    return False


def jumper_clearance(occ):
    out = []
    for ln in M.LINKS:
        pts = link_points(ln)
        ends = {ln["a"], ln["b"]}
        for h, who in occ.items():
            if h in ends:
                continue
            p = (M.hx(h[1]), M.hy(h[0]))
            if any(_seg_dist(p, pts[i], pts[i + 1]) < 1.0 for i in range(len(pts) - 1)):
                out.append(f"{ln['id']} passes over {M.hname(h)}, which holds {', '.join(who)}")
        for ref in M.PARTS:
            r = M.body(ref)
            if any(_seg_hits_rect(pts[i], pts[i + 1], r) for i in range(len(pts) - 1)):
                out.append(f"{ln['id']} passes over or under {ref}'s body")
    return out


def jumper_crossings():
    segs = [(ln["id"], link_points(ln)) for ln in M.LINKS]
    found = []

    def inter(p1, p2, p3, p4):
        def orient(a, b, c):
            v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            return (v > 1e-9) - (v < -1e-9)
        return (orient(p1, p2, p3) * orient(p1, p2, p4) < 0 and
                orient(p3, p4, p1) * orient(p3, p4, p2) < 0)
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            a, pa = segs[i]
            b, pb = segs[j]
            for k in range(len(pa) - 1):
                for m in range(len(pb) - 1):
                    if inter(pa[k], pa[k + 1], pb[m], pb[m + 1]):
                        found.append((a, b))
    return found


def report() -> int:
    problems = check()
    d, occ, terms = build()
    print(f"rev4 check: {len(M.NETS)} nets, {len(M.PARTS)} board parts, {len(M.LINKS)} links, "
          f"{len(M.WIRES)} wires, {len(occ)} holes used")
    if problems:
        for p in problems:
            print("  FAIL:", p)
        return 1
    print("  OK: every net joined, no shorts, unused pins open, one lead per hole, nothing under the "
          "XIAO, bottom rails empty, no jumper over a lead or a part body")
    xs = jumper_crossings()
    print(f"  jumper crossings (insulated, on top): {len(xs)}: " + ", ".join(f"{a}/{b}" for a, b in xs))
    return 0


if __name__ == "__main__":
    sys.exit(report())
