# Enclosure

A two-piece wall-hung ticker bar for the 8 × 32 panel, as a parametric
[OpenSCAD](https://openscad.org/) model: [`lite_brite_enclosure.scad`](lite_brite_enclosure.scad).
Exported STLs for the default build are in [`stl/`](stl).

```
 368 mm long · 99 mm tall · 29 mm deep

 front                                                 back
 ┌──────────────────────────────┐ ┌─────────────────────────┐
 │ lip │ acrylic │ 5 mm │ panel │ │   13 mm bay   │ back 3  │
 └──────────────────────────────┘ └─────────────────────────┘
        bezel (13 mm)                   shell (16 mm)
```

| Piece | What it does |
| --- | --- |
| **Bezel** (front) | The lip with the window, a pocket for the 305 × 86 × 3 mm sheet (cut from a 12 × 12 in smoke grey sheet), chamfered ledges that set the 5 mm LED gap, the wider 327 mm cavity the panel sits in behind the sheet, the PIR hole and pocket in the right end cap, 8 screw holes. The sheet is 15 mm shorter than the panel, so the outermost LED column at each end sits behind the bezel: 30 of 32 columns show. For a full-width sheet set `diffuser_w = 326`. |
| **Shell** (back) | An open tray: the perfboard lies against the left end (the XIAO's USB-C end nests into a pocket in that wall so the port is flush; the switch slot is above it), the pouch cell lies between two ribs that press the panel against the bezel's ledges, the PIR's wires come in at the right. Closed back wall with two keyholes 200 mm apart. Eight M3 × 20 go through it into the bezel. |

The panel fills the face; the only border is a 6 mm rail above and below
the acrylic and an 18 mm end cap at each end. The bay is 13 mm deep, sized
for the flat 2500 mAh pouch cell (7 mm) and a XIAO soldered flat to the
perfboard (no female headers).

## Checked against the real parts

`part = "assembled"` renders the case with the acrylic, panel, perfboard,
XIAO (with its shield and USB-C receptacle), 1000 µF, pouch cell, PIR and
screws modeled at their real sizes. `part = "section_x"` with
`cut_at = <mm>` cuts through it (the XIAO at −175, the battery at 15, the
PIR at 172.5); `part = "section_y"` with `cut_at = 49.5` cuts along the
length. Those cuts are how the clearances were set: the XIAO's shield is
3.9 mm from the panel, the battery 6 mm, the capacitor 2.4 mm.

## Export the STLs

Open the file in OpenSCAD, set `part` in the Customizer, press F6, export.
Or from a terminal:

```sh
for p in bezel_left bezel_right shell_left shell_right; do
  openscad -o "stl/$p.stl" -D "part=\"$p\"" lite_brite_enclosure.scad
done
```

Each piece is split at the middle by default (`split = true`) into two
188 mm halves with alignment pegs, glued, so it prints on a 220 mm bed such
as the Flashforge Adventurer 5M Pro. Set `split = false` for one-piece
prints on a 380 mm bed.

## Printing

| Setting | Value |
| --- | --- |
| Material | PETG (tougher, less warping over 180 mm) or PLA |
| Layer height | 0.2 mm |
| Perimeters | 3 |
| Infill | 20 % |
| Supports | none |
| Brim | yes, 5 mm |
| Orientation | **Bezel:** front face down. **Shell:** back wall down (the tray opens upward). |

One piece per plate on a 220 mm bed. Print the bezel in a dark color: it's
the only piece that shows. About 60 g per bezel half and 50 g per shell
half; roughly 11 hours in all.

## Hardware

- 8 × M3 × 20 mm screws, self-tapping into the bezel's 2.5 mm holes, driven
  from the back of the shell. For metal threads set `screw_hole_d = 4.0`
  and press M3 heat-set inserts into the bezel.
- 2 × M2.5 × 8 mm screws with nuts for the perfboard (or foam tape).
- CA glue or 5-minute epoxy for the half-joints.
- 2 wall screws for the keyholes, heads about 3 mm proud.

## Adapting it

Everything is a parameter at the top of the file:

- **Thicker battery:** `bay_depth = 22` for the 6600 mAh three-cell pack
  (19 mm); the case becomes 38 mm deep.
- **Different panel:** `panel_w`/`panel_h` (and the acrylic 6 mm bigger
  each way). A 16 × 32 panel: `panel_h = 160`, `diffuser_h = 166`.
- **Softer letters:** `led_gap` 7-8 with frosted acrylic (adds to the depth).
- **Socketed XIAO:** `bay_depth = 21` and put the female headers back.

The model has been checked in section renders against the real part sizes
but not yet test-printed. Print one bezel half first and check the acrylic
and the panel fit; `clear` and `peg_clear` are the usual first things to
tune for a given printer.
