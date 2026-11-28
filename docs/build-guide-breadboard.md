# Build guide, part 1: the breadboard prototype

Build the whole sign on a solderless breadboard first. Everything is easy to
change, you learn how each piece behaves, and by the end of this part the
sign already passes the delivery test: it wakes when someone walks in and
shows the message Home Assistant left for it. Part 2 moves the same circuit
onto a perfboard and into a 3D-printed case.

**Time:** an afternoon (2-3 hours), not counting waiting for parts.
**Skills:** basic soldering (four joints on the XIAO, two tiny ones on a
breakout board), reading a multimeter, following a wiring diagram. No
programming is needed beyond copying a config file.

What you'll end up with:

```
                 ┌──────────────────────────────────────────┐
   PIR ──┐       │  ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ●  │  8 × 32 LED panel
         │       │  ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ●  │  (320 × 80 mm)
  ┌──────┴────┐  │  ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ●  │
  │ XIAO      ├──┤  ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ● ●  │
  │ ESP32-S3  │  └──────────────────────────────────────────┘
  │ + switch  │
  └─────┬─────┘
     battery
```

## Before you start

- Order everything in sections 1 and 3 of the [bill of materials](bom.md).
- Read the safety notes at the end of the BOM. Short version: lithium
  battery, multimeter before you plug anything in.
- Have Home Assistant running with the Mosquitto broker add-on installed
  ([Home Assistant guide](../homeassistant/README.md), steps 1-2). You'll
  need the broker's IP address and the sign's MQTT login in step 1.
- Install PlatformIO ([programming guide](programming-guide.md), step 1).

Reference diagrams live in [hardware.md](hardware.md). This guide walks
through the same circuit one piece at a time, with a test after each piece.

### How the circuit works, in one paragraph

The XIAO sleeps almost all the time at about 14 µA. The PIR motion sensor
stays powered from the XIAO's 3.3 V pin and pulls a GPIO high when someone
walks up, which wakes the chip. The chip connects to Wi-Fi, collects any
retained MQTT messages, and, if there is something to show, turns on the LED
panel through a P-channel MOSFET switch (the panel draws 180 mA even when
dark, so it must be physically disconnected while sleeping), draws the text,
switches the panel off, and sleeps again. A resistor divider lets the chip
read the battery voltage.

## Step 0: flash the firmware on the bare board

Do this before any wiring, with nothing but the XIAO and a USB-C cable.
It proves the board, the cable, your Wi-Fi details and the MQTT broker, so
that later problems can only be wiring.

1. Follow the [programming guide](programming-guide.md) sections 1-2: add the
   device in ESPHome Device Builder and install it over USB.
2. In Device Builder's **Logs** you should see, within about 15 seconds:

   ```
   lite-brite 0.1.0: wake=power_on #1 battery=0mV (unknown) usb=0
   Wi-Fi up in 1800ms, rssi -58
   MQTT connected
   synced: 0 message(s) waiting
   published Home Assistant discovery
   ```

3. In Home Assistant, Settings → Devices & services → MQTT now lists
   **Entryway sign**. Open it. The **Awake** diagnostic is on.

The board stays awake for a minute after a reset, then sleeps. With no PIR
connected it will only wake on its hourly timer, which is fine for now.

> **Tip:** leave the serial monitor open for the rest of the build. The log
> tells you what the sign is doing at every step.

## Step 1: solder the battery socket onto the XIAO

The XIAO's battery connection is two solder pads on the **underside**, at
the USB-C end of the board, labeled `+` and `−`. The negative pad is the one
closer to the USB port.

1. Take one JST-PH pigtail (BOM #5). Tin its red and black wire ends.
2. Solder red to `+` and black to `−`. Keep the joints low and neat; the
   board will sit on a breadboard later.
3. Solder a second pair of wires to the **same two pads**: 22 AWG solid
   core, about 8 cm, red to `+` and black to `−`. These are the "battery
   taps" that carry the battery to the breadboard rails, because the XIAO's
   header has no battery pin.
4. Put a dab of hot glue or a strip of Kapton over the joints for strain
   relief.

**Check polarity before plugging in the battery.** Set the multimeter to DC
volts and measure the battery's own plug: red probe on the wire that lines
up with the pigtail's red wire when the plugs mate. You must read a positive
3.5-4.2 V. If it reads negative, the plug's wires are swapped relative to
the pigtail: carefully lift the two crimp pins out of one plug housing with
a craft knife and swap them (or re-solder the pigtail the other way round).

Then plug the battery in. The XIAO's orange charge LED comes on if USB is
also connected. Measure the taps: 3.5-4.2 V between red and black.

## Step 2: make the P-MOSFET breakout

The AO3401A is a tiny surface-mount part. It goes on a SOT-23 breakout
board (BOM #7) so it can plug into the breadboard.

1. Tin one of the three pads on the breakout with a little solder.
2. Hold the AO3401A with tweezers, flat side up, legs down, and slide one
   leg onto the tinned pad while re-melting it. Let it cool.
3. Solder the other two legs. Add a little flux if the solder won't flow.
4. Solder three header pins into the breakout's 0.1" holes.
5. With a marker, label the pins. Looking at the chip's printed side with
   the single leg at the top:

   ```
            ┌─────┐
    pin 3 D ┤     ├        AO3401A, SOT-23
            │     │        pin 1 = Gate   (G)
    pin 1 G ┤     ├ pin 2 S   pin 2 = Source (S)
            └─────┘        pin 3 = Drain  (D)
   ```

   The breakout's silkscreen usually numbers the pads 1-2-3 in the same
   order.

Make a second one while the iron is hot: they're easy to damage with static
or a slip of the iron, and the spare saves a week's wait.

## Step 3: lay out the breadboard

Orient the breadboard with its long side towards you. You'll use both pairs
of power rails:

| Rail | Carries | Color |
| --- | --- | --- |
| Top outer | **BAT+** (battery, 3.3-4.2 V), from the red tap wire | red |
| Top inner | **GND** | black |
| Bottom inner | **GND** | black |
| Bottom outer | **LED+** (the *switched* battery voltage for the panel) | orange or yellow |

Join the two GND rails with a jumper at one end. Leave the top-outer and
bottom-outer rails separate: one is the raw battery, the other is the
switched panel supply.

Plug the XIAO in at the left end, straddling the center channel, USB-C
port facing out past the end of the board so the cable can reach. Its pins
sit in two rows; the labels on the top of the board tell you which is
which. The ones we use:

| XIAO pin | GPIO | Role |
| --- | --- | --- |
| D0 | 1 | PIR output (wake-up) |
| D1 | 2 | Battery voltage |
| D3 | 4 | LED data |
| D4 | 5 | LED power switch |
| 3V3 | | PIR power |
| GND | | ground |

Plan of the board (not to scale; columns run left to right):

```
 BAT+ ═══════════════════════════════════════════════════════════════ (top outer)
 GND  ═══════════════════════════════════════════════════════════════ (top inner)

   ┌──────────┐    ┌────────────┐   ┌────────────┐   ┌─────────────────┐
   │   XIAO   │    │ battery    │   │  2N7000 +  │   │ AO3401A breakout│
   │  ESP32S3 │    │ divider    │   │  resistors │   │ + 100 nF        │
   │ (USB ◄──)│    │ 470k/470k  │   │            │   │ + 1000 µF       │
   └──────────┘    └────────────┘   └────────────┘   └─────────────────┘
                              ┌─────┐                          470 Ω ──► panel
                              │ PIR │  (at least 10 cm from the XIAO)
                              └─────┘
 GND  ═══════════════════════════════════════════════════════════════ (bottom inner)
 LED+ ═══════════════════════════════════════════════════════════════ (bottom outer)
```

Connect the XIAO's GND pin to the GND rail, and the two battery tap wires
from step 1 to the BAT+ and GND rails.

## Step 4: the motion sensor

The AM312's three pins, reading from the side with the `−` mark:
**GND, OUT, VCC**.

1. Plug the PIR into the breadboard at the right-hand end, as far from the
   XIAO's antenna as the board allows. Cheap PIRs can false-trigger on Wi-Fi
   bursts from a few centimeters away.
2. VCC → XIAO **3V3**. GND → GND rail. OUT → XIAO **D0**.
3. A 100 nF capacitor between the PIR's VCC and GND pins, right next to it.

**Test:** press the XIAO's reset button so the sign is awake, then open the
device page in Home Assistant. Wave a hand over the sensor: the **Motion**
entity turns on within a second or two (it holds for about 2 s). The serial
log also notes the motion. The sensor needs 10-30 seconds after power-up to
settle; ignore triggers before that.

Now the sign will also wake from deep sleep on motion. Watch the log: a
minute after reset it prints `sleeping ...`, the USB serial port disappears,
and when you wave at the sensor the board reboots with `wake=motion`.

## Step 5: the battery divider

The chip's inputs can't take the battery's 4.2 V directly, so two equal
resistors halve it. 470 kΩ keeps the divider's own drain at about 5 µA.

1. 470 kΩ from the **BAT+** rail to an empty row; call it the midpoint.
2. 470 kΩ from the midpoint to the **GND** rail.
3. 100 nF from the midpoint to GND (steadies the reading).
4. Jumper from the midpoint to XIAO **D1**.

**Test:** reset the sign, open the device page. **Battery voltage** should
match a multimeter reading across the battery within about 0.05 V. If it's
off by more, 470 kΩ resistors from a kit are typically ±5 %: fix it later
in software with `LB_VBAT_DIVIDER` ([bring-up.md](bring-up.md#3-battery-reading)).

## Step 6: the LED power switch

This is the only part with a few components. Build it exactly as drawn;
the two resistors around the gate are what keep the panel *off* while the
chip is asleep and its pin is floating.

```
 BAT+ rail ──────┬────────────┬──────────────────┐
                 │            │                  │ S (pin 2)
               100 kΩ       100 nF         ┌─────┴─────┐
                 │            │            │  AO3401A  │ P-MOSFET on breakout
                 └─────┬──────┘            │           │
                       ├─────────── G ─────┤ (pin 1)   │
                     10 kΩ                 └─────┬─────┘
                       │                         │ D (pin 3)
                       │ D                       ├─────────────► LED+ rail
                 ┌─────┴─────┐                   │
 XIAO D4 ──┬─ G ─┤  2N7000   │              1000 µF  (+ to LED+, − to GND)
           │     └─────┬─────┘                   │
         100 kΩ        │ S                      GND rail
           │          GND rail
          GND rail
```

The 2N7000's pins, flat face toward you, legs down: **S, G, D** left to
right.

1. Plug in the 2N7000. S → GND rail. D → an empty row ("gate node").
2. 10 kΩ from the gate node to a second empty row ("P-gate").
3. 100 kΩ from P-gate to the BAT+ rail, and 100 nF from P-gate to the BAT+
   rail (yes, both go to BAT+: the resistor holds the gate up, the capacitor
   slows the switch-on so the panel's capacitor charging doesn't dip the
   battery and reset the chip).
4. Plug in the AO3401A breakout. G → P-gate row. S → BAT+ rail. D → the
   **LED+** rail (bottom outer).
5. 1000 µF between the LED+ rail (its **+** leg) and the GND rail. The
   stripe on the can marks the **negative** leg. Get this right; backwards
   electrolytics vent.
6. XIAO **D4** → the 2N7000's G row, and a 100 kΩ from that row to GND.

**Test, before connecting the panel:** multimeter between the LED+ rail and
GND. Asleep or idle: **0 V**. Now enable the **Wiring test** button in Home
Assistant (device page → "+N entities not shown" → enable it) and press it:
the LED+ rail jumps to battery voltage for about ten seconds while the test
runs, then drops back to 0 V. If LED+ sits at battery voltage all the time,
the 100 kΩ pull-up to BAT+ is missing or the AO3401A's S and D are swapped.
If it never comes on, check the 2N7000 orientation and the D4 jumper.

## Step 7: connect the LED panel

Find the panel's **input** end: the small arrows printed on the panel point
*away* from it, and it's usually labeled `DIN`. Each end has a 3-pin JST-SM
plug and a pair of bare power wires.

1. Plug the mating JST-SM lead (BOM #12) into the input end. Its wires
   follow the panel's: **red = +5V, white (or black) = GND, green = data**.
   Check the printing on the panel; colors vary.
2. Green → a 470 Ω resistor → XIAO **D3**. Put the resistor at the panel
   end of the wire. Keep this wire under 20 cm.
3. Red → **LED+** rail. White → **GND** rail.
4. The bare power wires on **both** ends of the panel also go to LED+ and
   GND, using the 20 AWG wire. Feeding both ends keeps the far end as
   bright as the near end. Nothing from the panel ever connects to the
   BAT+ rail directly.
5. Lay the panel flat, LEDs up, with nothing conductive underneath.

**Test:**

1. Press **Wiring test** in Home Assistant. You should see red top-left,
   green top-right, blue bottom-left, and a white dot walking along each
   row, left to right, top to bottom. If it looks mirrored, flipped or
   scrambled, the fix is one build flag:
   [hardware.md, "Checking the panel wiring"](hardware.md#checking-the-panel-wiring).
2. Press **Show test message**: a rainbow "Hello from lite-brite!" flashes
   and scrolls across the panel.
3. Measure LED+ to GND again while nothing is showing: **0 V**.

If the LEDs show random colors or the first LED flickers, the data signal is
marginal: shorten the data wire, make sure the 470 Ω is in place, and make
sure the panel is powered from the battery (3.3-4.2 V) and not from a 5 V
supply.

## Step 8: run it on the battery

Unplug USB. The sign is now battery-powered: it runs the same, but the USB
serial log is gone, so Home Assistant is your window. Press the reset
button, wait for **Awake** to come on, press **Show test message**.

**Sleep current (optional but worth it):** after the sign sleeps, put the
multimeter in series with the battery's red lead on its lowest current
range. Expect 35-60 µA ([bring-up.md](bring-up.md#5-sleep-current)). A
reading in the milliamps means the panel is still powered (step 6) or the
PIR is a 5 V type.

## Step 9: the delivery test, on the breadboard

With the [Home Assistant package](../homeassistant/README.md#3-the-scripts)
installed:

1. Developer tools → Actions → `script.lite_brite_show`, slot `keys`,
   message `Welcome home! :key: Keys away first :smile:`, color orange,
   effect flash. Run it.
2. The sign is probably asleep; the message waits on the broker. Walk up to
   the PIR. Within 2-3 seconds the panel flashes three times and scrolls
   the message for 30 seconds, then goes dark.
3. The device's **Message** event entity shows `shown` with slot `keys`,
   and the script's message is gone from the broker.

Then add the real automation ([keys reminder](../homeassistant/README.md#4-the-keys-reminder-the-delivery-test))
and leave the breadboard near the door for a few days. Things to look for
before you commit to the permanent build:

- Does the PIR see the doorway from where you plan to hang the sign?
- Is the message readable from where people stand? Adjust **Brightness**
  and **Scroll speed** on the device page.
- Does the battery reading drift down faster than [power.md](power.md)
  predicts? False PIR triggers are the usual reason.

## Troubleshooting

| Symptom | Look at |
| --- | --- |
| Computer never sees the board | Charge-only USB cable. Hold the XIAO's **B** (boot) button while plugging it in, then install again. |
| Log says `Wi-Fi connection failed` | `wifi_ssid`/`wifi_password` in Device Builder's secrets; 2.4 GHz network (the ESP32 can't do 5 GHz); signal strength. |
| Log says `MQTT connection failed` | Broker IP and login; the sign's user exists in Home Assistant; port 1883 open. |
| Device doesn't appear in Home Assistant | MQTT integration installed; discovery enabled (it is by default); look at the broker's log in the add-on. |
| Motion never turns on | PIR pin order (GND, OUT, VCC); it needs 30 s to settle; D0 jumper. |
| Motion is on all the time | PIR too close to the XIAO, pointed at a heater or a window; a 5 V-only PIR module. |
| Panel never lights | Step 6's test; data wire on D3 through 470 Ω; panel input end. |
| Panel glows dimly or draws current while asleep | AO3401A S/D swapped; missing 100 kΩ pull-up on its gate. |
| Random colors, flicker | Data wire too long; panel on 5 V instead of battery; missing 470 Ω. |
| Text mirrored, upside down, scrambled, wrong colors | Layout flags in [hardware.md](hardware.md#checking-the-panel-wiring). |
| Chip resets when the panel turns on | Missing 100 nF on the P-MOSFET gate or missing 1000 µF; weak battery. |
| Battery voltage reads 0 or garbage | D1 jumper; divider midpoint; 100 nF. |

When it works, go to [part 2](build-guide-final.md).
