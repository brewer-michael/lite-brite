# lite-brite

A battery-powered LED sign for the entryway that shows friendly reminders
from Home Assistant, like "keys away first!" as soon as someone walks in.

![The sign flashing "Welcome home! Keys away first"](docs/previews/keys-away.gif)

*Rendered by the project's simulator, which runs the firmware's own drawing code.*

- **Big, bright, readable:** an 8 × 32 LED ticker (32 × 8 cm) with a
  hand-drawn 7 cm tall font, icons, colors and attention-grabbing effects.
- **Home Assistant decides** what to show and when: any automation can leave
  a message, and the sign creates its own entities over MQTT discovery.
- **Months on a battery:** the sign sleeps at about 35 µA and wakes when its
  motion sensor sees someone, shows what's waiting, and goes back to sleep.

![Icons, colors and effects](docs/previews/sampler.gif)

## How it works

```
 Home Assistant                 MQTT broker                     the sign (asleep)
 ─────────────                  ───────────                     ─────────────────
 "she's home" ──► retained ──►  holds the message  ◄── wakes on motion, connects,
  automation      message       until collected        shows it, clears it, sleeps
```

Home Assistant never has to reach the sign directly. Messages wait on the
broker as retained MQTT messages; when someone walks up, the PIR sensor wakes
the sign, which reconnects in a second or two using the Wi-Fi access point it
remembered, collects what's waiting and shows it. It stays connected for a few
seconds more in case Home Assistant is a moment behind, then goes back to deep
sleep. The LED panel's power is switched off entirely whenever nothing is
showing. [docs/power.md](docs/power.md) has the numbers.

## The delivery test

When she arrives home, the sign flashes a large, bright, friendly message
telling her to put her keys away first:

1. Build the sign: the step-by-step guide is
   [docs/build-guide.html](docs/build-guide.html) (open it in a browser;
   supplies with links, breadboard first, then perfboard and the 3D-printed
   case). Reference docs: [parts](docs/bom.md),
   [breadboard](docs/build-guide-breadboard.md),
   [permanent build](docs/build-guide-final.md).
2. Flash the firmware ([docs/programming-guide.md](docs/programming-guide.md),
   or the short version below).
3. Set up Home Assistant and add the keys-away automation
   ([homeassistant/README.md](homeassistant/README.md)).

The automation triggers when her `person` entity changes to `home` and sends
`Welcome home! 🔑 Keys away first 🙂` in orange with the flash effect. When she
opens the door the sign wakes, flashes three times, scrolls the message for
30 seconds and reports back to Home Assistant that it was shown. Other
reminders (trash night, umbrella, packages) work the same way; see
[homeassistant/automations/more_examples.yaml](homeassistant/automations/more_examples.yaml).

## Flashing the firmware

The sign is an ESPHome device, built and flashed by **ESPHome Device Builder**
in Home Assistant. Nothing is installed on your computer. The
[programming guide](docs/programming-guide.md) has the details:

1. In Device Builder, add the secrets: Wi-Fi, MQTT broker IP and login.
2. Create a device from
   [`homeassistant/esphome/lite-brite-entryway.yaml`](homeassistant/esphome/lite-brite-entryway.yaml).
3. **Install** over USB the first time.

The sign appears in Home Assistant as **Entryway sign**. Pins, panel size and
layout, device name and the LED current cap are options in that YAML. Later
updates go over Wi-Fi: turn on the sign's **Stay awake** switch, then install
from Home Assistant or Device Builder.

## Repository layout

| Path | What's there |
| --- | --- |
| [`firmware/components/lite_brite/`](firmware/components/lite_brite) | The ESPHome component: wake/connect/show/sleep state machine, LED driver, MQTT |
| [`firmware/lib/litebrite_core/`](firmware/lib/litebrite_core) | Hardware-independent core: message format, text layout, font and icons, playback, power limiting, battery and sleep policy, Home Assistant discovery. Unit-tested on your computer. |
| [`firmware/src/sim/`](firmware/src/sim) | Desktop simulator |
| [`firmware/assets/`](firmware/assets) | The font and icons as editable ASCII art |
| [`homeassistant/`](homeassistant) | The ESPHome device YAML, scripts, blueprint, example automations, dashboard card |
| [`docs/`](docs) | [Build guide (HTML)](docs/build-guide.html), [bill of materials](docs/bom.md), [build guide part 1 (breadboard)](docs/build-guide-breadboard.md) and [part 2 (perfboard and case)](docs/build-guide-final.md), [programming guide](docs/programming-guide.md), [hardware reference](docs/hardware.md), [first power-up checklist](docs/bring-up.md), [power](docs/power.md), [MQTT API](docs/mqtt-api.md) |
| [`enclosure/`](enclosure) | Parametric OpenSCAD model of the 3D-printed case |
| [`tools/`](tools) | Asset generator and GIF previewer |

## Development

```sh
cd firmware
pio test -e native                  # unit tests for the core, on your computer
# device firmware, compiled as Device Builder does (from the repo root, in Docker):
#   docker run --rm -v "$PWD:/repo:ro" --entrypoint sh ghcr.io/esphome/esphome:2026.11.0 /repo/tools/esphome_build.sh
pio run -e sim                      # desktop simulator
cd ..
python3 tools/preview.py --out /tmp/test.gif '{"text": "Hi :heart:", "effect": "pulse"}'
python3 tools/gen_assets.py         # after editing firmware/assets/*.txt
```

`tools/preview.py` needs Pillow (`pip install pillow`). On every push, CI
runs the unit tests, both firmware builds and the simulator build, checks the
generated font tables are fresh, and validates the Home Assistant scripts,
automations, blueprint and the sign's discovery payload against a real Home
Assistant install (`tools/validate_ha.py`).

## Status

The firmware builds for the ESP32-S3, and the core logic (text rendering,
message handling, timing, power limiting, battery and sleep decisions, Home
Assistant discovery) is covered by unit tests. It has not yet been run on
real hardware: the first build will be the first real-world test of the LED
timing, the motion wake-up and the battery figures in
[docs/power.md](docs/power.md), which are estimates.
[docs/bring-up.md](docs/bring-up.md) walks through checking each part.
