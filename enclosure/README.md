# Enclosure

A wall-hung ticker bar for the 8 × 32 panel, as a parametric
[OpenSCAD](https://openscad.org/) model: [`lite_brite_enclosure.scad`](lite_brite_enclosure.scad).
Exported STLs for the default build are in [`stl/`](stl).

```
 368 mm long · 99 mm tall · 30 mm deep

 front                                                              back
 ┌─────┬───────┬───────────┬─────┬───────────┐ ┌──────────────────────┐
 │ lip │ sheet │   grid    │ pcb │ backplate │ │  13 mm bay  │ back 3 │
 │  2  │   3   │ 6.2, LEDs │ 0.8 │    2.8    │ │             │        │
 └─────┴───────┴───────────┴─────┴───────────┘ └──────────────────────┘
                  bezel (14 mm)                        shell (16 mm)
```

Four printed pieces:

| Piece | What it does |
| --- | --- |
| **Bezel** (front, 14 mm) | The lip with the 299 × 74 mm window, a pocket for the 305 × 86 × 3 mm smoke sheet (cut from a 12 × 12 in sheet), and the 327 × 87 mm cavity behind it for the stack. PIR hole and pocket in the right end cap; 8 screw holes. |
| **Grid** (6.2 mm) | A 32 × 8 lattice of 10 mm cells with 1.2 mm walls (three perimeters). Its frame fills the cavity, so it can't shift and every LED stays centered in its cell. It lies on the back of the sheet; the panel lies on it LEDs-down and every LED drops into its own cell. Black is best; a translucent color bleeds a little between pixels and can be spray-painted black. |
| **Backplate** (2.8 mm) | A rigid plate that fills the cavity, with a 0.8 mm pocket exactly the PCB's size and notches at both ends for the panel's leads. |
| **Shell** (back, 16 mm) | An open tray: the perfboard lies against the left end (USB-C and switch out of that wall), the pouch cell between the two ribs right of the middle, the PIR's wires in from the right. Four ribs and two full-length ledges along the opening press the backplate flat. Closed back wall with two keyholes 200 mm apart. Ten M3 × 20 through it into the bezel clamp the whole stack. |

**Why the grid and plate.** The panel is a flexible PCB and hangs
vertically. Tape on its edges would let it sag and slide. Every published
8 × 32 case does the same thing: a pixel grid in front keys all 256 LEDs
into cells so the panel cannot shift or bow forward, and a flat plate
behind stops it bowing back. The sheet is 15 mm shorter than the panel, so
the outermost LED column at each end sits behind the bezel: 30 of 32 columns
show. For a full-width sheet set `diffuser_w = 326`.

## Checked against the real parts

`part = "assembled"` renders the case with the sheet, grid, panel (PCB and
LEDs), backplate, perfboard, XIAO (shield and USB-C), 1000 µF, pouch cell,
PIR and screws at their real sizes. `part = "section_x"` with
`cut_at = <mm>` cuts through it (145 for an LED column inside its cell, −38
for the backplate seam over its rib, 0 for the center screws, 155 for a hidden column, −175 for the XIAO, 172.5 for
the PIR); `part = "section_y"` with `cut_at = 49.5` cuts along the length.

## Export the STLs

Open the file in OpenSCAD, set `part` in the Customizer, press F6, export.
Or from a terminal:

```sh
for p in bezel_left bezel_right grid_left grid_right backplate_left backplate_right shell_left shell_right; do
  openscad -o "stl/$p.stl" -D "part=\"$p\"" lite_brite_enclosure.scad
done
```

Each piece is split in two (`split = true`), every half at most 209 mm, for
a 220 mm bed such as the Flashforge Adventurer 5M Pro. The seams are
staggered so no two layers break at the same place, and every joint is a
lap or a dovetail whose faces are vertical as printed, so nothing needs
support:

| Piece | Joint | Where |
| --- | --- | --- |
| Bezel | each rail laps 20 mm: outer half (left piece) against inner half (right piece) | x −25 … −5 |
| Shell | rails lap 20 mm the same way; three dovetails across the back wall | x 5 … 25 |
| Grid | half-height lap over two cells; the right half is exported upside down so its tongue prints on the bed | x 25 … 45 |
| Backplate | three dovetails, right over a rib | x −38 |

The two screws in the middle (x 0) tie each shell half to both bezel
halves, so the bezel and shell bridge each other's seams. `part = "seams"`
shows all eight halves in place. `joint_gap` (0.1 mm per face) is the fit.
Set `split = false` on a 380 mm bed.

## Printing

`lite_brite_ad5m.3mf` is a ready Flash Studio / Orca project for the
Adventurer 5M Pro: four plates, one pair of halves each, with 3 walls,
20 % infill and no brim, set per object. Rebuild it after re-exporting the
STLs with `python3 tools/make_print_3mf.py`.

| Setting | Value |
| --- | --- |
| Material | PETG or PLA, any color (black grid is nicest) |
| Layer height | 0.2 mm |
| Perimeters | 3 (the grid's 1.2 mm walls come out as 3) |
| Infill | 20 % |
| Supports | none |
| Brim | none: a brim fuses into the lap joints, the dovetail sockets and the lead notches |
| Orientation | As exported: every STL is already in print orientation (bezel face-down, shell back-down, backplate pocket-up, right grid half upside down on purpose). Don't rotate them. |

Roughly 60 g per bezel half, 50 g per shell half, 12 g per grid half and
7 g per backplate half; about 14 hours in all. Print one bezel half and one
grid half first and test-fit the sheet, the grid and the panel: the LEDs
should drop into the cells with no force. `clear` is the parameter to tune
if not; `joint_gap` if a joint is tight.

## Hardware

- 10 × M3 × 20 mm screws, self-tapping into the bezel's 2.5 mm holes, driven
  from the back of the shell. For metal threads set `screw_hole_d = 4.0`
  and press M3 heat-set inserts into the bezel.
- 2 × M2.5 × 8 mm screws with nuts for the perfboard (or foam tape).
- CA glue for the laps and dovetails; hot glue to tack the sheet and the stack.
- 2 wall screws for the keyholes, heads about 3 mm proud.

## Adapting it

- **Thicker battery:** `bay_depth = 22` for the 6600 mAh three-cell pack;
  the case becomes 39 mm deep.
- **Frosted sheet instead of smoke:** no change; the grid height already
  gives the diffusion distance.
- **Different panel:** `panel_w`/`panel_h` and the sheet size; the grid and
  backplate follow.
- **Socketed XIAO:** `bay_depth = 21`.

Verified in section renders against the real part sizes; not yet
test-printed.
