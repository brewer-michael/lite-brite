# Build guide, part 2: perfboard and enclosure

The breadboard version from [part 1](build-guide-breadboard.md) works. Now
make it permanent: solder the circuit onto a perfboard that has the same
layout as the breadboard, build a wiring harness, and put everything in a
3D-printed case with a smoked acrylic front.

**Time:** an evening for the soldering, a day of printing, an hour of
assembly.
**Parts:** section 2 of the [bill of materials](bom.md), plus the
electronics from part 1.

```
   front                                                        back
   ┌──────────────────────────────────────────────────────┐
   │ smoked acrylic ──► ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │  frame   (13 mm)
   │ LED panel ───────► ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
   ├──────────────────────────────────────────────────────┤
   │ perfboard + XIAO        wires          pouch cell    │  box     (15 mm)
   ├──────────────────────────────────────────────────────┤
   │                       lid + keyholes                 │  lid     (2.4 mm)
   └──────────────────────────────────────────────────────┘
   368 × 99 × 29 mm overall, two printed pieces
```

## Step 1: plan the perfboard

The Adafruit Perma-Proto half-size board (BOM #19) is a breadboard etched
in copper: 30 numbered rows, columns a-e and f-j joined in fives, and a +
and − rail down each long side. Whatever worked on the breadboard works
here row for row.

Orient the board with the center channel running **vertically** and the
row numbers increasing upward. The XIAO goes at the bottom so its USB-C
port faces the bottom edge of the board (and later a slot in the case).

```
            left rails        a b c d e   f g h i j        right rails
            BAT+  GND                                      GND  LED+
                            ┌─────────────────────┐
   row 30   │     │         │  spare              │         │     │
            │     │         │                     │         │     │
   row 26   │     │   PIR   │ 3V3  GND  OUT ──────│── to PIR (3 wires)
   row 25   │     │  panel  │ LED+ GND  DATA ─────│── to panel (3 wires + 2 power)
            │     │         │                     │         │     │
   row 22   │     │         │ 1000 µF  (+ to LED+ rail, − to GND rail)
   row 20   │     │         │ AO3401A breakout: G . S . D │
   row 18   │     │         │ 100 nF and 100 kΩ, P-gate to BAT+
   row 16   │     │         │ 10 kΩ gate node → P-gate     │
   row 14   │     │         │ 2N7000: S G D ;  100 kΩ G → GND
            │     │         │                     │         │     │
   row 12   │     │         │ 470 kΩ  BAT+ → midpoint       │
   row 11   │     │         │ 470 kΩ  midpoint → GND, 100 nF
   row 10   │     │         │ midpoint → D1 (wire link)    │
            │     │         │                     │         │     │
   row 7    │     │         │ ┌─────────────────┐ │         │     │
            │     │         │ │  XIAO ESP32-S3  │ │  in two 7-pin female headers,
   row 1    │     │         │ │   USB-C  ▼      │ │  straddling the channel
                            └─┴─────────────────┴─┘
```

Rails: left **+** = BAT+, left **−** = GND, right **−** = GND, right
**+** = LED+ (switched). Join the two GND rails with a wire link at the top.
Leave BAT+ and LED+ separate.

Row numbers above are a suggestion. The only rules: the XIAO's pins must
land in the same columns they did on the breadboard (its two rows of pins
straddle the channel), the data wire to the panel stays short, and the
1000 µF sits next to the AO3401A.

## Step 2: solder it

Work from lowest to tallest so the board lies flat on the bench:

1. **Wire links** (22 AWG solid): GND-rail bridge, midpoint → D1, D4 → 2N7000
   gate row, D3 → data terminal row, 3V3 → PIR terminal row, D0 → PIR OUT
   terminal row. Bend the ends through the holes and solder on the back.
2. **Resistors**, standing on end or flat: 470 kΩ × 2, 100 kΩ × 2, 10 kΩ,
   470 Ω.
3. **Ceramic capacitors** × 3.
4. **2N7000** (flat face toward the row numbers: S, G, D).
5. **Female headers** for the XIAO: push the XIAO into the two 7-pin
   headers first, place the assembly on the board, tack one pin at each end,
   check it's flat and square, then solder the rest. Remove the XIAO before
   soldering anything near it.
6. **AO3401A breakout** on its header pins.
7. **1000 µF**: stripe (−) to GND, + to the LED+ rail.
8. **Battery taps**: the two 22 AWG wires from the XIAO's battery pads go to
   the BAT+ and GND rails. Keep them short; they carry everything.

Then, with the XIAO out of its socket, check with the multimeter in
continuity mode:

- BAT+ rail to GND rail: open (no beep).
- LED+ rail to GND rail: open.
- BAT+ to LED+: open (the P-MOSFET is off with no gate drive).
- Each XIAO pin to where it should go.

Plug the XIAO back in, plug in the battery, and repeat the step 6-8 tests
from part 1 (LED+ is 0 V idle, jumps to battery voltage during **Wiring
test**, panel plays the test message). Fix anything now, before it goes in
the box.

## Step 3: power switch and battery lead

The slide switch (BOM #23) goes in the battery's positive lead so the sign
can be shut off for storage or shipping.

1. Cut the **red** wire of the JST-PH pigtail soldered to the XIAO, about
   halfway along.
2. Solder the two cut ends to the switch's **center** pin and **one outer**
   pin. Heat-shrink both joints.
3. The switch will mount in a slot in the case's bottom wall, next to the
   USB-C port.

With the switch off, the XIAO's battery pad sees nothing, and the sign is
completely dead (the panel's supply is downstream of the same point).

## Step 4: the harness

Cut and label these leads, 15-20 cm each unless noted:

| Lead | Wire | From | To |
| --- | --- | --- | --- |
| Panel data | JST-SM mate (BOM #12) | board DATA terminal, through the 470 Ω | panel input plug |
| Panel power, input end | 20 AWG red + black | LED+ / GND terminals | panel's bare input-end wires |
| Panel power, far end | 20 AWG red + black, 35 cm | LED+ / GND terminals | panel's bare output-end wires |
| PIR | 3 × 22 AWG, 20 cm | 3V3 / GND / OUT terminals | PIR pins (solder directly, or use a 3-pin female header) |

Solder the 20 AWG leads to the panel's power wires with a lap joint and
heat-shrink. Tie both power leads and the data lead into one bundle at the
board end with a small cable tie, so a tug on the panel doesn't reach a
solder joint.

Put the PIR on a 20 cm lead rather than on the board: it needs to be at
least 10 cm from the XIAO's antenna, and it lives in the front bezel.

## Step 5: test on the bench

Connect everything on the bench with the panel lying flat. Run the full
[bring-up checklist](bring-up.md) one more time, including the sleep-current
measurement if you have a meter that reads microamps. This is the last time
the circuit is easy to reach.

## Step 6: print the case

The case is a parametric OpenSCAD model in [`enclosure/`](../enclosure/README.md).
It prints as six support-free pieces (the front frame, the back box and the
lid, each split in two to fit a 220 mm printer bed), or three pieces if
your printer bed is 340 mm or longer.

Print settings, materials, and how to tweak the dimensions for a different
panel or battery are in the enclosure README. Allow a day of printing.

While that runs, install the heat-set inserts: 16 × M3 inserts, 8 in the
frame's screw bosses and 8 in the box's lid posts, pushed in with a
soldering iron at about 200 °C.

## Step 7: the diffuser

Cut 3 mm smoked or frosted acrylic to **330 × 90 mm** (most sellers cut to
size; otherwise score and snap, then file the edges). Peel the protective
film only after it's in the case. If you want to see the effect before
committing, hold the sheet 6 mm in front of the panel during a test
message: the dots blend into letters, and smoked acrylic hides the panel
entirely when it's off.

## Step 8: assemble

1. **Join the halves.** Glue the two frame halves together with CA glue or
   epoxy, using the alignment pegs; do the same for the box halves. The lid
   halves stay separate (each screws down on its own). Let the glue cure.
2. **Diffuser into the frame.** Lay the frame face down. Drop the acrylic
   into the pocket behind the front lip. It rests against the lip and under
   the chamfered ledges along the top and bottom.
3. **Panel onto the box.** Lay the box plate-side up. Stick the LED panel to
   the plate with strips of foam tape at both ends and the middle, LEDs
   facing up, input end on the **left** when viewed from the front, feeding
   its wires through the two slots in the plate. The panel must be flat:
   flexible panels like to curl, so tape them down everywhere they lift.
4. **Marry frame and box.** Put the box onto the back of the frame; the
   panel drops into the frame's cavity against the ledges, 6 mm behind the
   acrylic. Screw them together from inside the bay with 8 × M3 × 6 screws
   into the frame's inserts.
5. **PIR.** From inside the bay, push the PIR's lens through the hole in the
   bottom bezel until the dome sits proud of the front. A dab of hot glue on
   the inside holds it. Make sure its lead reaches the board.
6. **Board.** Screw the perfboard to the two standoffs on the left of the
   bay (M2.5 self-tapping screws, or M3 if you drill the standoffs), XIAO's
   USB-C port lined up with the slot in the bottom wall. Push the slide
   switch into its slot and secure it with a drop of hot glue.
7. **Battery.** Foam-tape the pack to the plate on the right of the bay.
   Keep its lead away from the panel's wire slots. Plug it into the switch
   lead.
8. **Wires.** Plug in the panel's data connector; route the power leads
   along the bottom of the bay. Nothing should press on the back of the
   panel.
9. **Last test with the lid off.** Switch on, wait for **Awake** in Home
   Assistant, press **Show test message**. Check the text is upright and
   reads left to right through the acrylic (if not: `LB_MATRIX_FLIP_X`/`_Y`
   and reflash over USB, which is still reachable through the slot).
10. **Lid.** Screw both lid halves onto the box's posts with 8 × M3 × 8
    screws.

## Step 9: hang it

The lid has two keyhole slots 200 mm apart. Put two screws in the wall at
eye level for someone walking in, leaving the heads 3 mm proud, and hang the
sign. Point the PIR's hole at the door. The sign should face where a person
stands when they step inside, not the hallway beyond it: every false wake
costs battery.

Then do the delivery test for real: the next arrival gets the flashing
"keys away" message.

## Maintenance

- **Charging:** plug a USB-C cable into the port through the bottom slot.
  The XIAO charges at 100 mA, so a flat 6600 mAh pack takes about three
  days; the sign keeps working meanwhile. For a faster charge, unplug the
  pack and use an external charger (BOM #16). Home Assistant's **Battery**
  sensor and the low-battery icon on the sign tell you when.
- **Updates:** turn on **Stay awake** in Home Assistant, then flash over
  Wi-Fi ([programming guide](programming-guide.md#7-updating-over-wi-fi)).
  No need to open the case.
- **Cleaning:** the acrylic scratches; use a microfiber cloth, no solvents.
- **Changing the message, adding reminders:** all from Home Assistant.
  Nothing in the case needs to change.
