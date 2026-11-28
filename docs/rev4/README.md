# Revision 4: the proto board and case wiring

This is the build revision for the perfboard and the wiring inside the case. Earlier revisions aren't
kept in the tree. This page records what they tried and why revision 4 looks the way it does.

| File | What it is |
|---|---|
| [`backplate-rev4.svg`](backplate-rev4.svg) | Perfboard: parts, jumpers, solder side, power path, pinouts, checks |
| [`case-wiring-rev4.svg`](case-wiring-rev4.svg) | Inside the case: cell, charger, switch, PIR, panel leads and wire routes |
| [`parts.md`](parts.md) | Every part's pins and ratings, with sources (saved in [`datasheets/`](datasheets/)) |
| [`validation.log`](validation.log) | Output of the last validation run |

Both sheets are generated from one model, `tools/rev4/model.py`. Edit the model, not the SVGs.

## Validate

```
pwsh tools/rev4/validate.ps1
```

It runs everything in a disposable Docker container and installs nothing on the machine:
1. **Netlist check** (`check.py`): every net joined, no shorts, one lead per hole, wire routes clear of
   the case's ribs, posts and keyholes.
2. **Sheets:** regenerated from the model and compared byte for byte with the committed SVGs.
3. **Render:** both sheets render to PNG.
4. **Power path** (`power.cir`, ngspice): cell current, protection drop, rail and XIAO 5V at peak load.

## How we got here

### Revision 3

Revision 3 laid out the perfboard that is being soldered:
- **Power:** the XIAO powered through its battery pads.
- **Charger:** an Adafruit 4410 (MCP73831), with the sign running off its BAT pad.
- **Battery sense:** a 470 kΩ / 470 kΩ divider on D1.
- **LED power:** a 2N7000 + AO3401A high-side switch.
- **Switch:** SW1 switched the XIAO's feed.

Two of its facts turned out wrong for the parts on hand:
- **No battery pads.** The installed XIAO has none, so its only power input is the 5V pin.
- **Charger too slow.** The 4410 charges at 100 mA, or about 0.55 A with its jumper closed. That is above
  the MCP73831's 500 mA programming range. The whole sign's current also ran through a thin trace on the
  4410's BAT pad.

### First revision 4 attempt (Codex)

A second pass, with a full electrical review. It found the real problems and fixed them:
- **XIAO power:** an Adafruit 4654 MiniBoost (TPS61023) in a26–a29 makes 5 V from the cell. A 1N5817
  feeds it into the XIAO's 5V pin.
- **Switch:** SW1 now grounds the MiniBoost's En instead of carrying current.
- **Cell:** the PKCELL LP785060 is drawn at its maximum outline, and the case wire routes clear it.

It also over-complicated the board:
- **Battery sense:** a 47 kΩ divider switched by two extra transistors (Q3/Q4), with four more
  resistors. That added about 30 solder joints and still drew about 60 µA, against about 4.5 µA for
  revision 3's divider.
- **Firmware:** separate rev 4 build targets and a D5 hook to drive the sense stage. Every OTA update
  then had to pick the right target.
- **Charger:** built around an Adafruit 6091. It isn't owned, it's out of stock, and it relied on
  charging while running.

### Revision 4 (this one)

Revision 3 plus what the first attempt fixed. Everything it over-complicated is back to revision 3:

| Change | Why |
|---|---|
| **Kept:** MiniBoost, 1N5817 into j1, SW1 on En, cell outline, case routes | They fix real faults |
| **Back to revision 3:** R1/R2 470 kΩ + C1 battery sense | Fewer joints, a fifteenth of the drain |
| **New:** L12, j9 to T+ col 9 | Strip 9 lost its switched feed. L12 brings BAT+ to the divider. |
| **New:** W16, the panel's input-plug red lead to g27 | The panel gets LED+ at its input end as well as in the middle, for full brightness at the first LEDs |
| **New charger:** HiLetgo TP4056 + DW01A USB-C board, in the 6091's place | It's on hand, charges at 1 A, and adds cell protection. It is charged from USB-A with an A-to-C cable, because the board has no CC resistors. |
| **Firmware:** one ESPHome device (built and updated by Device Builder in Home Assistant), LED cap 1.0 A by default | No per-board OTA targets. Home Assistant's device page shows "XIAO-ESP32S3-rev4, LED cap 1000 mA". |

Decisions made along the way:
- **Peak current.** Full white at the 1.0 A cap during a Wi-Fi burst peaks at 1.53 A from a 3.8 V cell,
  2 % over the cell's 1.5 A continuous rating and only for the burst. The worst outcome is a brownout and
  reboot, not damage. Normal amber text at 50 % brightness draws about 0.7 A. If brownouts ever show up,
  the fix is firmware only: a 950 mA cap.
- **Level shifter.** Room is reserved at the panel's input plug for an SN74LV1T34 DIN level shifter. Fit
  it only if the panel glitches with a full cell. See [`parts.md`](parts.md).
- **No further hardware revision is planned.** Both fallbacks above need no change to the proto board.
