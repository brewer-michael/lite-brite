// lite-brite enclosure: a stock-ticker bar in four printed pieces
//
//   bezel     (front, 14 mm)  lip, the 3 mm smoke sheet, then the cavity for the stack below
//   grid      (6.2 mm)        32 x 8 lattice of 10 mm cells; every LED sits in its own cell
//   backplate (2.8 mm)        rigid plate with a pocket the flexible PCB lies in
//   shell     (back, 16 mm)   open tray: board, battery and PIR lie flat in it; closed back
//                             wall with keyhole hangers
//
// The panel is sandwiched between the grid and the backplate, which is how
// the published 8x32 builds keep a flexible panel flat and keyed: it cannot
// slide (256 LEDs in 256 cells), bow forward (grid) or bow back (plate).
//
// 368 x 99 x 30 mm. The right end cap carries the PIR; USB-C and the power
// switch come out of the left end. Ten M3 x 20 screws go from the back
// through the shell into the bezel and clamp the whole stack.
//
// part = "assembled" shows everything at real size; "section_x" / "section_y"
// with cut_at = <mm> cut through it; "open" is the bezel stack without the shell.
//
// Each piece is split in two for a 220 mm bed (split = true). The seams are
// staggered so no two layers break at the same place, and every joint is a
// lap or a dovetail whose faces are vertical as printed (no supports):
//   bezel      rails lap 20 mm (outer half / inner half), x -25 .. -5
//   shell      rails lap 20 mm, x 5 .. 25; back wall dovetailed at x 15
//   grid       half-height lap over two cells, x 25 .. 45 (right half prints flipped)
//   backplate  dovetailed at x -38, right over a rib
// The screws at x = 0 tie each shell half to both bezel halves.
//   openscad -o bezel_left.stl -D 'part="bezel_left"' lite_brite_enclosure.scad
//   (bezel_right, shell_left, shell_right, grid_left, grid_right, backplate_left, backplate_right)
//
// x along the sign (0 at the middle), y up (0 at the bottom edge), z from the
// front face (0) towards the wall. All dimensions mm.

/* [What to render] */
part = "assembled"; // ["assembled", "open", "exploded", "exploded_stack", "seams", "section_x", "section_y", "bezel", "shell", "grid", "backplate", "bezel_left", "bezel_right", "shell_left", "shell_right", "grid_left", "grid_right", "backplate_left", "backplate_right"]
split = true;

/* [LED panel and diffuser] */
panel_w = 320;
panel_h = 80;
fpc_t = 0.8;        // the flexible PCB itself
led_h = 1.6;        // LED height above the PCB
panel_t = fpc_t + led_h;
diffuser_w = 305;   // a 12 x 12 in smoke grey sheet cut to 305 x 86; the two outer LED columns sit behind the bezel
diffuser_h = 86;
diffuser_t = 3;
grid_wall = 1.2;    // pixel grid: 10 mm cells; 1.2 mm walls print as 3 perimeters, opaque enough in a colored filament
backplate_t = 2.8;  // rigid plate behind the panel, with a pocket the PCB lies in
pocket_d = 0.8;     // pocket depth = fpc_t

/* [Walls] */
wall = 2.4;         // end walls
rail = 6;           // top and bottom walls (the long screws go through them)
lip = 2;
clear = 0.5;
back_t = 3;         // the shell's back wall
bay_depth = 13;     // clear depth between the back wall and the panel
end_band = 18;      // end caps

/* [Parts inside, real sizes] */
pp_w = 81;  pp_h = 51;  pp_t = 1.6;      // Perma-Proto half-size, channel along x
pp_hole_spacing = 73.7;
xiao_w = 21; xiao_h = 17.8; xiao_t = 1.6; xiao_shield = 2.4; header_h = 2.5;   // XIAO on trimmed header pins
usb_w = 9; usb_h = 3.2;                  // USB-C receptacle on the XIAO
bat_w = 60; bat_h = 50; bat_t = 7;       // 2500 mAh pouch cell
cap_d = 8; cap_l = 12;                   // 1000 uF, lying flat on the board
pir_pcb = 10; pir_t = 1; pir_dome_d = 9; pir_dome_h = 6; pir_pins = 8;
pir_hole_d = 10.5; pir_pocket = 13;
switch_w = 9; switch_h = 4; switch_y = 80;

/* [Screws] */
screw_hole_d = 2.5;     // self-tapping M3 into the bezel
screw_depth = 7;
screw_clear_d = 3.4;
head_d = 5.8;
head_depth = 1.5;
board_hole_d = 2.7;     // M2.5 through the back wall into the perfboard (or foam tape)
standoff_h = 1;

/* [Hanging and joining] */
keyhole_x = 100;
keyhole_y = 84;
keyhole_d = 8;
keyhole_slot_w = 4.5;
keyhole_slot_l = 8;
bezel_lap = [-25, -5];  // x range of the bezel's rail lap
shell_lap = [5, 25];    // x range of the shell's rail lap; its back wall is dovetailed at the middle
grid_lap = [25, 45];    // x range of the grid's half-height lap (mid-cell to mid-cell)
plate_seam = -38;       // backplate dovetail line, over a rib
joint_gap = 0.1;        // per face, on every joint

$fn = 48;
eps = 0.01;

// ---- derived --------------------------------------------------------------
outer_w = panel_w + 2 * clear + 6 + 2 * end_band + 2 * wall;   // the panel cavity sets the length, not the acrylic
outer_h = diffuser_h + 2 * clear + 2 * rail;
yc = outer_h / 2;
z_grid0 = lip + diffuser_t;                           // grid front face, against the sheet (5)
grid_h = 6.2;                                         // sheet back to PCB front: the LEDs sit inside the cells
z_fpc = z_grid0 + grid_h;                             // PCB front (11.2)
z_plate = z_fpc + fpc_t - pocket_d;                   // backplate front (11.2)
bezel_d = z_plate + backplate_t;                      // 14
shell_d = back_t + bay_depth;                        // 15.4
pocket_w = diffuser_w + 2 * clear;   // acrylic pocket, just behind the lip
cav_w = panel_w + 2 * clear + 6;     // panel cavity behind the acrylic (327: the panel is wider than the acrylic)
cav_h = diffuser_h + 2 * clear;
cav_y0 = rail;
win_w = diffuser_w - 6;              // the lip overlaps the acrylic 3 mm each side
win_h = panel_h - 6;
bay_x0 = -outer_w / 2 + wall;
bay_x1 = outer_w / 2 - wall;
bay_y0 = rail;
bay_y1 = outer_h - rail;
band_xc = outer_w / 2 - wall - end_band / 2;          // center of the right end cap
xiao_nest = 1.4;                                      // the XIAO's USB end nests this far into the left end wall
pp_x = bay_x0 - xiao_nest + 3 + pp_w / 2;             // board: its left edge is 3 mm right of the XIAO's
pp_y = yc;
rib_x = [-70, plate_seam, 35, 115];                   // backplate support ribs; one sits on the backplate's seam
bat_x = 75;                                           // battery center, between the ribs at 35 and 115
ledge = 2.5;                                          // clamping ledges along the shell's opening, onto the backplate's rim
ledge_t = 2;

// z of things in the shell, measured from the shell's front (open) face
// (the shell is drawn with its open face at z = 0 and the back wall at z = shell_d).
z_back = shell_d - back_t;          // inside face of the back wall, 13
z_board = z_back - standoff_h - pp_t;               // top face of the perfboard
z_xiao_top = z_board - header_h - xiao_t;           // top face of the XIAO pcb
z_xiao_shield = z_xiao_top - xiao_shield;           // top of the shield = closest point to the panel
z_usb0 = z_xiao_top - usb_h;                        // USB-C receptacle spans z_usb0 .. z_xiao_top

longest = max(outer_w / 2 - bezel_lap[0], outer_w / 2 + shell_lap[1], (cav_w - clear) / 2 + grid_lap[1], (cav_w - clear) / 2 - plate_seam + 7);
echo(str("outer ", outer_w, " x ", outer_h, " x ", bezel_d + shell_d, " mm; bezel ", bezel_d, "; longest half ", longest, " mm"));
assert(!split || longest <= 212, "a half is too long for a 220 mm bed");
echo(str("stack: lip ", lip, " | sheet ", diffuser_t, " | grid ", grid_h, " (LEDs ", led_h, " tall inside) | pcb ", fpc_t, " in a ", pocket_d, " pocket | backplate ", backplate_t));
echo(str("bay headroom: XIAO shield at ", z_xiao_shield, " mm from the panel (needs > 0); USB-C slot z ", z_usb0, "..", z_xiao_top, " of ", shell_d));

function cap_screws() = [[-band_xc + 2.5, 10], [band_xc - 2.5, 10], [-band_xc + 2.5, outer_h - 10], [band_xc - 2.5, outer_h - 10]];
function wall_screws() = [for (x = [-60, 0, 60]) each [[x, rail / 2], [x, outer_h - rail / 2]]];
function board_holes() = [[pp_x - pp_hole_spacing / 2, pp_y], [pp_x + pp_hole_spacing / 2, pp_y]];

// ---- bezel ----------------------------------------------------------------
module bezel() {
  difference() {
    translate([-outer_w / 2, 0, 0]) cube([outer_w, outer_h, bezel_d]);
    translate([-win_w / 2, yc - win_h / 2, -1]) cube([win_w, win_h, lip + 2]);                      // window
    translate([-pocket_w / 2, cav_y0, lip]) cube([pocket_w, cav_h, diffuser_t + eps]);              // sheet pocket
    translate([-cav_w / 2, cav_y0, z_grid0]) cube([cav_w, cav_h, bezel_d]);                         // grid + panel + backplate cavity
    translate([band_xc, yc, -1]) cylinder(d = pir_hole_d, h = bezel_d + 2);                        // PIR lens
    translate([band_xc - pir_pocket / 2, yc - pir_pocket / 2, 1.5]) cube([pir_pocket, pir_pocket, bezel_d]);
    for (p = concat(cap_screws(), wall_screws())) translate([p[0], p[1], bezel_d - screw_depth]) cylinder(d = screw_hole_d, h = screw_depth + 1);
  }
}

// ---- pixel grid: 32 x 8 cells of 10 mm, printed in two halves -------------
grid_w = cav_w - clear;     // the grid fills the cavity, so it can't slide and every LED stays centered in its cell
grid_hh = cav_h - clear;
module grid() {
  translate([0, 0, z_grid0]) difference() {
    translate([-grid_w / 2, yc - grid_hh / 2, 0]) cube([grid_w, grid_hh, grid_h]);
    for (c = [0 : 31]) for (r = [0 : 7])
      translate([-panel_w / 2 + c * 10 + grid_wall / 2, yc - panel_h / 2 + r * 10 + grid_wall / 2, -1])
        cube([10 - grid_wall, 10 - grid_wall, grid_h + 2]);
  }
}

// ---- backplate: fills the cavity, pocket for the PCB, notches for the panel's leads
module backplate() {
  translate([0, 0, z_plate]) difference() {
    translate([-cav_w / 2 + clear / 2, cav_y0 + clear / 2, 0]) cube([cav_w - clear, cav_h - clear, backplate_t]);
    translate([-(panel_w + 0.6) / 2, yc - (panel_h + 0.6) / 2, -1]) cube([panel_w + 0.6, panel_h + 0.6, pocket_d + 1]);   // PCB pocket
    for (sx = [-1, 1]) translate([sx * (panel_w / 2 - 4) - 7, yc - 6, -1]) cube([14, 12, backplate_t + 2]);               // lead notches at both ends
  }
}

// ---- shell ----------------------------------------------------------------
// Drawn with its open face at z = 0 (against the bezel's back) and the back wall at z = shell_d.
module shell() {
  difference() {
    union() {
      difference() {
        translate([-outer_w / 2, 0, 0]) cube([outer_w, outer_h, shell_d]);
        translate([bay_x0, bay_y0, -1]) cube([bay_x1 - bay_x0, bay_y1 - bay_y0, z_back + 1]);   // the bay
      }
      // ribs flush with the open face: they press the backplate, and through it the panel, grid and sheet, against the lip
      for (x = rib_x) translate([x - 1, 16, -eps]) cube([2, outer_h - 32, z_back + eps]);
      // ledges along the top and bottom of the opening clamp the backplate's rim along its whole length;
      // 45-degree undersides, so they print without support (the shell prints back-down)
      for (m = [0, 1]) translate([-cav_w / 2, 0, 0]) rotate([90, 0, 90]) linear_extrude(cav_w)
        polygon(m == 0 ? [[bay_y0 - eps, -eps], [bay_y0 + ledge, -eps], [bay_y0 + ledge, ledge_t], [bay_y0 - eps, ledge_t + ledge + eps]]
                       : [[bay_y1 + eps, -eps], [bay_y1 - ledge, -eps], [bay_y1 - ledge, ledge_t], [bay_y1 + eps, ledge_t + ledge + eps]]);
      // standoff rings for the board
      for (p = board_holes()) translate([p[0], p[1], z_back - standoff_h]) cylinder(d = 6, h = standoff_h + eps);
      // guide posts for the end-cap screws, full bay depth
      for (p = cap_screws()) translate([p[0] - 3.5, p[1] - 3.5, -eps]) cube([7, 7, z_back + eps]);
    }
    // pocket in the left end wall for the XIAO's USB end, and the USB-C slot through what's left of the wall
    translate([-outer_w / 2 + wall - xiao_nest, pp_y - (xiao_h + 1) / 2, z_xiao_top - 1]) cube([xiao_nest + 1, xiao_h + 1, xiao_t + usb_h + 2]);
    // USB-C and switch slots through the left end wall
    translate([-outer_w / 2 - 1, pp_y - (usb_w + 2) / 2, z_usb0 - 1]) cube([wall + 2, usb_w + 2, usb_h + 2]);
    translate([-outer_w / 2 - 1, switch_y - switch_w / 2, 4]) cube([wall + 2, switch_w, switch_h]);
    // screws to the bezel: through the back wall (and the thick top/bottom walls), heads recessed
    for (p = concat(cap_screws(), wall_screws())) {
      translate([p[0], p[1], -1]) cylinder(d = screw_clear_d, h = shell_d + 2);
      translate([p[0], p[1], shell_d - head_depth]) cylinder(d = head_d, h = head_depth + 1);
    }
    // board screws through the back wall
    for (p = board_holes()) translate([p[0], p[1], z_back - standoff_h - 1]) cylinder(d = board_hole_d, h = back_t + standoff_h + 2);
    // keyholes in the back wall, slot upward
    for (sx = [-1, 1]) translate([sx * keyhole_x, keyhole_y, z_back - 1]) {
      cylinder(d = keyhole_d, h = back_t + 2);
      translate([-keyhole_slot_w / 2, 0, 0]) cube([keyhole_slot_w, keyhole_slot_l, back_t + 2]);
    }
  }
}

// ---- the parts inside, at real size (bezel coordinates, z from the front face) ----------
module acrylic_body() { translate([-diffuser_w / 2, yc - diffuser_h / 2, lip]) cube([diffuser_w, diffuser_h, diffuser_t]); }
module panel_body() { translate([-panel_w / 2, yc - panel_h / 2, z_fpc]) cube([panel_w, panel_h, fpc_t]); }
module leds_body() {
  for (c = [0 : 31]) for (r = [0 : 7])
    translate([-panel_w / 2 + 5 + c * 10 - 2.5, yc - panel_h / 2 + 5 + r * 10 - 2.5, z_fpc - led_h]) cube([5, 5, led_h]);
}
module perfboard_body() { translate([0, 0, bezel_d]) translate([pp_x - pp_w / 2, pp_y - pp_h / 2, z_board]) cube([pp_w, pp_h, pp_t]); }
xiao_x0 = bay_x0 - xiao_nest;    // XIAO's left edge, nested into the wall; the USB-C face ends up 0.3 mm inside the outer face
module xiao_body() {
  translate([0, 0, bezel_d]) {
    translate([xiao_x0, pp_y - xiao_h / 2, z_xiao_top]) cube([xiao_w, xiao_h, xiao_t]);
    for (sx = [0, 1]) translate([xiao_x0 + 2 + sx * 12.7, pp_y - 8, z_board - header_h]) cube([2.5, 16, header_h]);
  }
}
module xiao_metal_body() {
  translate([0, 0, bezel_d]) {
    translate([xiao_x0 + 5, pp_y - 6, z_xiao_shield]) cube([12, 12, xiao_shield]);
    translate([xiao_x0 - 1, pp_y - usb_w / 2, z_usb0]) cube([8, usb_w, usb_h]);
  }
}
module cap_body() { translate([0, 0, bezel_d]) translate([pp_x + 20, pp_y + 10, z_board - cap_d / 2]) rotate([0, 90, 0]) cylinder(d = cap_d, h = cap_l); }
module battery_body() { translate([0, 0, bezel_d]) translate([bat_x - bat_w / 2, pp_y - bat_h / 2, z_back - bat_t]) cube([bat_w, bat_h, bat_t]); }
module pir_body() {
  translate([band_xc - pir_pcb / 2, yc - pir_pcb / 2, 1.5]) cube([pir_pcb, pir_pcb, pir_t]);
  for (i = [-1, 0, 1]) translate([band_xc + i * 2.54 - 0.3, yc - 0.3, 1.5 + pir_t]) cube([0.6, 0.6, pir_pins]);
}
module pir_dome_body() { translate([band_xc, yc, 1.5 - 5]) cylinder(d = pir_dome_d, h = 5); }   // dome stands 5 mm proud of the pcb, out through the hole
module screws_body() { for (p = concat(cap_screws(), wall_screws())) translate([p[0], p[1], bezel_d + shell_d - head_depth - 17]) cylinder(d = 2.9, h = 20); }

// every part with its color; `clip` is applied to each one so section cuts keep the colors
module clip(axis, at) {
  intersection() {
    children();
    if (axis == "x") translate([at, -10, -10]) cube([outer_w, outer_h + 20, 100]);
    else if (axis == "y") translate([-outer_w, at, -10]) cube([2 * outer_w, outer_h, 100]);
    else children();
  }
}
module assembly(axis = "none", at = 0, with_shell = true) {
  color("DarkSlateGray")         clip(axis, at) bezel();
  if (with_shell) color("SteelBlue") clip(axis, at) translate([0, 0, bezel_d]) shell();
  color("LightSteelBlue", 0.6)   clip(axis, at) acrylic_body();
  color("black")                 clip(axis, at) panel_body();
  color("#303030")               clip(axis, at) grid();
  color("Sienna")                clip(axis, at) backplate();
  color("orange")                clip(axis, at) leds_body();
  color("DarkGreen")             clip(axis, at) perfboard_body();
  color("black")                 clip(axis, at) xiao_body();
  color("silver")                clip(axis, at) xiao_metal_body();
  color("DimGray")               clip(axis, at) cap_body();
  color("RoyalBlue")             clip(axis, at) battery_body();
  color("ForestGreen")           clip(axis, at) pir_body();
  color("white")                 clip(axis, at) pir_dome_body();
  color("gray")                  clip(axis, at) screws_body();
}
cut_at = 0;   // -D cut_at=<mm> with part = "section_x" or "section_y"

// every layer pulled apart along z, in its color
module exploded_stack() {
  color("DarkSlateGray") bezel();
  translate([0, 0, 25])  color("LightSteelBlue", 0.7) acrylic_body();
  translate([0, 0, 50])  color("#303030") grid();
  translate([0, 0, 80])  { color("black") panel_body(); color("orange") leds_body(); }
  translate([0, 0, 105]) color("Sienna") backplate();
  translate([0, 0, 140]) { color("DarkGreen") perfboard_body(); color("black") xiao_body(); color("silver") xiao_metal_body(); color("DimGray") cap_body(); color("RoyalBlue") battery_body(); }
  translate([0, 0, 150]) color("SteelBlue") translate([0, 0, bezel_d]) shell();
}
module exploded() { bezel(); translate([0, 0, 20]) grid(); translate([0, 0, 40]) backplate(); translate([0, 0, bezel_d + 60]) shell(); }


// ---- splitting -------------------------------------------------------------
// Each seam is a 2D profile in x-y (the region that belongs to the left half),
// extruded through the part's full height, so every joint face is vertical as
// printed. Each half is shrunk joint_gap off the profile.
W = outer_w;
module dovetail(x, y, dir, neck = 8, head = 12, len = 7) {   // dir +1: a tab of the left half into the right
  polygon([[x, y - neck / 2], [x + dir * len, y - head / 2], [x + dir * len, y + head / 2], [x, y + neck / 2]]);
}
// bezel: the outer half of each rail (y 0..3, 96..99) belongs to the left half up to x = -5,
// the inner half and the lip strips to the right half from x = -25
module bezel_profile() {
  polygon([[-W, -1], [bezel_lap[1], -1], [bezel_lap[1], rail / 2], [bezel_lap[0], rail / 2], [bezel_lap[0], outer_h - rail / 2],
           [bezel_lap[1], outer_h - rail / 2], [bezel_lap[1], outer_h + 1], [-W, outer_h + 1]]);
}
// shell: rails lapped the same way over x 5..25; the back wall between them is dovetailed at x = 15
shell_mid = (shell_lap[0] + shell_lap[1]) / 2;
ledge_y = rail + ledge_t + ledge + 2;   // above the ledge and its chamfer
module shell_profile() {
  difference() {
    union() {
      // the ledges split where the inner rail does (x 5), so neither half has a ledge stub hanging past the rail;
      // the back wall jogs to x 15 above them
      polygon([[-W, -1], [shell_lap[1], -1], [shell_lap[1], rail / 2], [shell_lap[0], rail / 2], [shell_lap[0], ledge_y],
               [shell_mid, ledge_y], [shell_mid, outer_h - ledge_y], [shell_lap[0], outer_h - ledge_y], [shell_lap[0], outer_h - rail / 2],
               [shell_lap[1], outer_h - rail / 2], [shell_lap[1], outer_h + 1], [-W, outer_h + 1]]);
      dovetail(shell_mid, 25, 1); dovetail(shell_mid, 75, 1);
    }
    dovetail(shell_mid, 50, -1);
  }
}
module plate_profile() {
  difference() {
    union() { translate([-W, -1]) square([W + plate_seam, outer_h + 2]); dovetail(plate_seam, 25, 1); dovetail(plate_seam, 75, 1); }
    dovetail(plate_seam, 50, -1);
  }
}
// keep the left region (side -1) or everything outside it (side +1), each joint_gap off the line
module keep_side(side, h) {
  if (side < 0) linear_extrude(h) offset(delta = -joint_gap) children();
  else linear_extrude(h) difference() { translate([-2 * W, -10]) square([4 * W, outer_h + 20]); offset(delta = joint_gap) children(); }
}
module bezel_half(side) {
  intersection() { bezel(); translate([0, 0, -1]) keep_side(side, bezel_d + 2) bezel_profile(); }
}
module shell_half(side) {
  intersection() { shell(); translate([0, 0, -1]) keep_side(side, shell_d + 2) shell_profile(); }
}
module backplate_half(side) {
  intersection() { backplate(); translate([0, 0, -1]) keep_side(side, 100) plate_profile(); }
}
// grid: left keeps everything left of x = 25 and the front half-height over 25..45,
// right keeps everything right of 45 and the back half-height over 25..45
grid_mid_z = z_grid0 + grid_h / 2;
module grid_half(side) {
  intersection() {
    grid();
    if (side < 0) union() {
      translate([-W, -10, -1]) cube([W + grid_lap[0] - joint_gap, outer_h + 20, 100]);
      translate([grid_lap[0] - 1, -10, -1]) cube([grid_lap[1] - grid_lap[0] + 1 - joint_gap, outer_h + 20, grid_mid_z + 1]);
    } else union() {
      translate([grid_lap[1] + joint_gap, -10, -1]) cube([W, outer_h + 20, 100]);
      translate([grid_lap[0] + joint_gap, -10, grid_mid_z]) cube([grid_lap[1] - grid_lap[0] + 1, outer_h + 20, 100]);
    }
  }
}
// all eight halves in place, layers pulled apart, left halves orange and right halves blue
module seams_view() {
  gapz = 8;
  for (sd = [-1, 1]) color(sd < 0 ? "DarkOrange" : "SteelBlue") {
    bezel_half(sd);
    translate([0, 0, 1 * gapz]) grid_half(sd);
    translate([0, 0, 2 * gapz]) backplate_half(sd);
    translate([0, 0, bezel_d + 3 * gapz]) shell_half(sd);
  }
}

if (part == "assembled") assembly();
else if (part == "open") assembly(with_shell = false);          // bezel with everything in place, shell removed
else if (part == "exploded") exploded();
else if (part == "exploded_stack") exploded_stack();
else if (part == "section_x") assembly("x", cut_at);
else if (part == "section_y") assembly("y", cut_at);
else if (part == "bezel") bezel();
else if (part == "grid") translate([0, 0, -z_grid0]) grid();
else if (part == "backplate") translate([0, 0, -z_plate]) backplate();
else if (part == "grid_left")  translate([0, 0, -z_grid0]) grid_half(-1);
else if (part == "grid_right") translate([0, 0, -z_grid0]) grid_half(1);
// exported in print orientation: backplate pocket-up, shell back-down
else if (part == "backplate_left")  translate([0, 0, z_plate + backplate_t]) rotate([180, 0, 0]) backplate_half(-1);
else if (part == "backplate_right") translate([0, 0, z_plate + backplate_t]) rotate([180, 0, 0]) backplate_half(1);
else if (part == "seams") seams_view();
else if (part == "grid_left")  translate([0, 0, -z_grid0]) grid_half(-1);
else if (part == "grid_right") translate([0, 0, z_grid0 + grid_h]) rotate([180, 0, 0]) grid_half(1);   // flipped: its lap tongue prints on the bed
// exported in print orientation: backplate pocket-up, shell back-down
else if (part == "backplate_left")  translate([0, 0, z_plate + backplate_t]) rotate([180, 0, 0]) backplate_half(-1);
else if (part == "backplate_right") translate([0, 0, z_plate + backplate_t]) rotate([180, 0, 0]) backplate_half(1);
else if (part == "bezel_left")  bezel_half(-1);
else if (part == "bezel_right") bezel_half(1);
else if (part == "shell_left")  translate([0, 0, shell_d]) rotate([180, 0, 0]) shell_half(-1);
else if (part == "shell_right") translate([0, 0, shell_d]) rotate([180, 0, 0]) shell_half(1);
