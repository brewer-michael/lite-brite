# Bill of materials

Everything needed to build the sign, in the order you'll use it: first on a
solderless breadboard ([build guide part 1](build-guide-breadboard.md)), then
soldered onto a perfboard inside a 3D-printed case
([part 2](build-guide-final.md)).

Prices are approximate US list prices at the time of writing (October 2026)
and don't include shipping. Links go to the maker's own store where one
exists, otherwise to a stable search. Check stock before ordering: a couple
of the small parts go in and out of stock.

**Rough totals:** about $95 for the breadboard build, plus about $35 for the
permanent build, plus tools if you don't have them.

## 1. Electronics (needed for the breadboard build)

| # | Qty | Part | Link | Approx. | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | **Seeed Studio XIAO ESP32-S3** (plain, not *Sense* or *Plus*) | [Seeed](https://www.seeedstudio.com/XIAO-ESP32S3-p-5627.html) · [wiki](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) | $7.50 | Wi-Fi, USB-C, built-in 1S Li-ion charger, 14 µA deep sleep. The *Sense* variant's camera board sleeps at 3 mA: avoid it. Buy it with headers for the breadboard. |
| 2 | 1 | **8 × 32 WS2812B flexible LED matrix**, 10 mm pitch, 320 × 80 mm | [BTF-LIGHTING on Amazon](https://www.amazon.com/s?k=BTF-LIGHTING+WS2812B+8x32+flexible+panel) · [BTF-LIGHTING store](https://www.btf-lighting.com/) · [Tinytronics (EU)](https://www.tinytronics.nl/en/lighting/matrix/ws2812b-digitale-5050-rgb-led-matrix-32x8-flexible) | $20-25 | Must be **WS2812B** (3 wires: 5V, DIN, GND). Not the Pololu/APA102 panel, which needs a clock line. Comes with JST-SM 3-pin plugs and bare power leads on both ends. |
| 3 | 1 | **Mini PIR motion sensor (AM312 type)**, breadboard-friendly | [Adafruit 4871](https://www.adafruit.com/product/4871) | $3.95 | 3.3 V, about 15 µA, 100° field of view, 2-5 m. Pins: GND, OUT, VCC. Big HC-SR501 modules draw more and need 5 V. |
| 4 | 1 | **1S Li-ion pouch cell with protection circuit, JST-PH plug**, 2500 mAh, 7 mm thick | [Adafruit 328](https://www.adafruit.com/product/328) | $14.95 | Flat enough for the 30 mm ticker case; about 4 months per charge ([power.md](power.md)). Bigger option: [Adafruit 353](https://www.adafruit.com/product/353) 6600 mAh (three 18650s, 19 mm thick, $24.50) with `bay_depth = 22` in the case. Any protected 1S cell works. |
| 5 | 2 | **JST-PH 2-pin pigtail, female, 100 mm** | [Adafruit 261](https://www.adafruit.com/product/261) | $0.75 | One is soldered to the XIAO's battery pads; the spare is for the enclosure's power switch lead. |
| 6 | 2 (buy 5) | **AO3401A P-channel MOSFET**, SOT-23 | [Digi-Key search](https://www.digikey.com/en/products/result?keywords=AO3401A) · [Amazon](https://www.amazon.com/s?k=AO3401A+SOT-23) | $0.30 ea | The LED panel's power switch. Logic-level: fully on from a 3.3-4.2 V battery. Through-hole logic-level P-MOSFETs (NDP6020P and friends) are discontinued everywhere, so this surface-mount part goes on a breakout board (#7). |
| 7 | 1 set | **SOT-23 breakout PCBs** | [Adafruit 1230](https://www.adafruit.com/product/1230) · [SparkFun search](https://www.sparkfun.com/search/results?term=sot23+breakout) · [Amazon](https://www.amazon.com/s?k=SOT-23+to+DIP+adapter+board) | $4.95 | Turns the AO3401A into a 3-pin part that plugs into a breadboard. Two 5-minute solder joints each. |
| 8 | 1 (buy 3) | **2N7000 N-channel MOSFET**, TO-92 | [Digi-Key](https://www.digikey.com/en/products/detail/onsemi/2N7000/244278) | $0.50 | Drives the P-MOSFET's gate from the 3.3 V GPIO. Through-hole stand-in for the 2N7002 in `hardware.md`; same role, same wiring. |
| 9 | 1 kit | **Resistors, ¼ W**: 2 × 100 kΩ, 1 × 10 kΩ, 1 × 470 Ω, 2 × 470 kΩ | [SparkFun resistor kit](https://www.sparkfun.com/products/10969) · [Amazon](https://www.amazon.com/s?k=1%2F4W+resistor+kit+assortment) | $9 | A kit covers all values and the next project. |
| 10 | 1 | **1000 µF electrolytic capacitor, ≥ 6.3 V** | [Digi-Key search](https://www.digikey.com/en/products/result?keywords=1000uF+10V+radial+electrolytic) · [Amazon](https://www.amazon.com/s?k=1000uF+10V+electrolytic+capacitor) | $0.50 | Reservoir across the panel's power. Radial, 2.5 or 3.5 mm lead pitch. |
| 11 | 3 (buy 10) | **100 nF ceramic capacitor**, 0.1" pitch | [Digi-Key search](https://www.digikey.com/en/products/result?keywords=0.1uF+ceramic+capacitor+radial+50V) · [Amazon](https://www.amazon.com/s?k=0.1uF+ceramic+capacitor+kit) | $0.20 | Gate soft-start, PIR and ADC decoupling. |
| 12 | 1 | **JST-SM 3-pin plug + receptacle cable set** | [Adafruit 1663](https://www.adafruit.com/product/1663) | $1.50 | Mates with the panel's data connector so the panel stays unmodified. |
| 13 | 1 | **Full-size solderless breadboard** (830 points) | [Adafruit 239](https://www.adafruit.com/product/239) | $5.95 | |
| 14 | 1 | **Breadboard jumper wire bundle** | [Adafruit 153](https://www.adafruit.com/product/153) | $4.95 | |
| 15 | 1 | **USB-C data cable** | any | | Some cheap cables are charge-only; if the computer never sees the board, swap the cable first. |

Optional at this stage:

| # | Qty | Part | Link | Approx. | Notes |
| --- | --- | --- | --- | --- | --- |
| 16 | 1 | **External Li-ion charger, 500 mA-1 A** | [Adafruit 259](https://www.adafruit.com/product/259) | $12.50 | The XIAO charges at only 100 mA: a full 6600 mAh pack takes about three days through it. |
| 17 | 1 | **74AHCT125 level shifter** | [Adafruit 1787](https://www.adafruit.com/product/1787) | $1.50 | Only for a *mains-powered* variant where the panel runs from 5 V. On battery the ESP32's 3.3 V data signal is fine. |
| 18 | 1 | **USB power meter** or a multimeter with a µA range | [Amazon](https://www.amazon.com/s?k=usb+power+meter+tester) | $10-15 | To measure the sleep current in [bring-up.md](bring-up.md). |

## 2. Permanent build (perfboard + enclosure)

| # | Qty | Part | Link | Approx. | Notes |
| --- | --- | --- | --- | --- | --- |
| 19 | 1 | **Adafruit Perma-Proto half-size breadboard PCB** | [Adafruit 1609](https://www.adafruit.com/product/1609) · [Pololu 3-pack](https://www.pololu.com/product/2766) | $4.50 | Same hole layout as a breadboard, so the circuit moves over row for row. 51 × 81 mm. |
| 20 | 2 | **Female header, 7 pins** (cut from a 36-pin strip), optional | [Adafruit 598](https://www.adafruit.com/product/598) | $1.50 | Only for a removable XIAO on a bench board. In the 30 mm case the XIAO solders flat to the perfboard. |
| 21 | 1 | **22 AWG solid hook-up wire**, several colors | [Adafruit 1311](https://www.adafruit.com/product/1311) | $16 | Perfboard links. A single 25 ft spool of any color also works. |
| 22 | 1 m | **20 AWG stranded silicone wire**, red and black | [Amazon](https://www.amazon.com/s?k=20+awg+silicone+wire+red+black) | $8 | Panel power leads: the panel can pull over an amp. |
| 23 | 1 | **SPDT slide switch**, breadboard-friendly | [Adafruit 805](https://www.adafruit.com/product/805) | $0.95 | Battery disconnect for storage. |
| 24 | 1 | **Smoke grey polycarbonate or acrylic, 3 mm, 12 × 12 in sheet**, cut to 305 × 86 mm | [Amazon](https://www.amazon.com/s?k=smoke+grey+polycarbonate+sheet+12x12+3mm) · [TAP Plastics](https://www.tapplastics.com/) | $8-15 | Hides the panel when off; lit text reads as crisp dots. 305 mm hides the outermost LED column at each end (30 of 32 show). A 12 × 24 in sheet ($25-30) gives the full 326 mm; set `diffuser_w = 326` in the case file. Frosted instead of smoke blends the dots into strokes. |
| 25 | ~250 g | **PLA or PETG filament**, any color | any | $6 | Bezel, pixel grid, backplate and shell in [`enclosure/`](../enclosure/README.md). Black grid gives the crispest pixels; a translucent color works, paint it black if bleed shows. |
| 26 | 12 | **M3 × 20 mm screws** × 10, plus 2 × M2.5 × 8 with nuts | [Amazon](https://www.amazon.com/s?k=M3+screw+assortment+kit) | $5 | Self-tapping into the bezel's 2.5 mm printed holes, from the back of the shell; the M2.5 hold the perfboard. Heat-set inserts are optional (`screw_hole_d = 4.0` in the SCAD). |
| 27 | 1 | **Heat-shrink tubing assortment** | [Amazon](https://www.amazon.com/s?k=heat+shrink+tubing+kit) | $7 | |
| 28 | 1 | **Double-sided foam tape** (3M VHB or similar) and a few small cable ties | any | $5 | Panel, battery and PIR mounting. |

## 3. Tools

| Tool | Notes |
| --- | --- |
| Soldering iron with a fine tip, solder, flux pen | A temperature-controlled iron makes the SOT-23 breakout much easier. |
| Tweezers | For the AO3401A. |
| Multimeter | Required: checking battery polarity before the first connection, and the "panel is off while sleeping" check. |
| Wire strippers, flush cutters | |
| Computer with a USB port | Windows, macOS or Linux, for [flashing the firmware](programming-guide.md). |
| 3D printer (or a print service) with at least a 180 × 110 mm bed | The case prints as two halves to fit common printers. |

## Substitutions

- **Microcontroller:** any ESP32-S3 board works with pin changes in
  `platformio.ini` (see [hardware.md](hardware.md#other-panels)). For
  battery life you want one with a deep-sleep figure under ~50 µA *with its
  regulator and charger still attached*; many dev boards sit at 1-10 mA
  asleep because of their USB-serial chip or LDO.
- **Panel:** any WS2812B/SK6812 matrix works; set the width, height and
  layout flags. 16-row panels get a bigger font automatically. Rigid 8 × 32
  panels (with a PCB) are easier to mount than the flexible ones.
- **Battery:** any protected 1S Li-ion/LiPo. Unprotected cells are not
  recommended: the firmware stops at 3.35 V, but a protection circuit is the
  backstop if something goes wrong.
- **LED switch:** any logic-level P-channel MOSFET with Vgs(th) no more
  negative than about −1.5 V and Rds(on) under ~100 mΩ at Vgs = −2.5 V
  (AO3401A, IRLML6402, DMG3415U, SI2301 are all SOT-23 and all fine). The
  2N7000 can be any small N-MOSFET or even a 2N3904 NPN transistor with a
  10 kΩ base resistor.

## Safety notes

- Lithium cells: never short the leads, never puncture a pouch cell, and
  charge only with a proper Li-ion charger (the XIAO's is one). Keep the
  pack away from the soldering iron.
- **Check polarity with a multimeter before plugging a battery into
  anything.** JST-PH plugs from different vendors are wired both ways round.
  You'll solder the socket to the XIAO yourself, so match it to *your*
  battery, not to a drawing.
- The panel can draw several amps at full white. The firmware caps it at
  1.2 A, but the breadboard stage uses that current path through jumper
  wires: keep the panel leads short and use the thicker wire (#22) for them.
