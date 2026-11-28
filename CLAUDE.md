# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build, flash and test

The sign is an ESPHome device: ESPHome Device Builder (the Home Assistant add-on) builds and flashes `homeassistant/esphome/lite-brite-entryway.yaml`, which pulls the external component `firmware/components/lite_brite` and the core library `firmware/lib/litebrite_core` from GitHub `main`. ESPHome owns Wi-Fi (credentials in Device Builder's secrets), OTA, logging and the sntp clock; the component keeps its own esp-mqtt session, LEDs, PIR, battery and deep sleep. ArduinoJson is the only external library. PlatformIO in `firmware/` is only for host builds.

- `pio test -e native`: unit tests for `lib/litebrite_core` on the host (Unity). Run after any core change.
- `docker run --rm -v "$PWD:/repo:ro" --entrypoint sh ghcr.io/esphome/esphome:2026.11.0 /repo/tools/esphome_build.sh` (repo root): compiles the device YAML exactly as Device Builder does, against this checkout. Run after changing anything in `components/lite_brite/`, which has no unit tests. Keep the image tag in step with the Device Builder version in Home Assistant (and in `.github/workflows/ci.yml`).
- Flashing and updates go through Device Builder: first install over USB, then wirelessly once the sign's "Stay awake" switch is on in Home Assistant (`docs/programming-guide.md`).
- Build options (identity, MQTT broker, pins, panel, `led_max_ma`) are YAML options under `lite_brite:`; `components/lite_brite/__init__.py` turns them into the defines `lb_config.h` reads.
- `pio run -e sim`, then from the repo root `python3 tools/preview.py --out x.gif '<payload>'`: render messages to a GIF with the firmware's own drawing code (needs Pillow).
- `python3 tools/gen_assets.py`: regenerate the font and icon tables after editing `firmware/assets/*.txt`. CI runs it with `--check`.
- `python3 tools/make_print_3mf.py`: packs `enclosure/stl/` into `enclosure/lite_brite_ad5m.3mf`, a four-plate Flash Studio project for the Adventurer 5M Pro. Rerun after re-exporting STLs.
- `python3 tools/check_ha_yaml.py`: checks that the Home Assistant YAML parses.
- `python3 tools/gen_build_guide.py`: regenerates the step sections of `docs/build-guide.html` (the illustrated build guide) from `tools/build_guide/`. Edit the step modules there, not the HTML.
- `tools/validate_ha.py --discovery <file>`: validates the scripts, automations, blueprint, payload templates and the discovery payload (`.pio/build/sim/program --discovery`) with a real Home Assistant install. It needs its own Python 3.13+ venv with `pip install homeassistant`; CI runs it.
- Credentials live in Device Builder's secrets (`wifi_ssid`, `wifi_password`, `mqtt_broker`, `lite_brite_*`), never in the repo.

## Architecture

- **Hardware:** Seeed XIAO ESP32-S3, 8×32 WS2812B panel, AM312 PIR, 1S Li-ion. The panel runs from the battery through a MOSFET high-side switch (GPIO5); data goes out on GPIO4 via RMT. The PIR is on GPIO1 (ext0 deep-sleep wake) and the battery divider on GPIO2. Pins, panel geometry and power thresholds are defaults in `firmware/components/lite_brite/lb_config.h`, set from the device YAML. See `docs/hardware.md`.
- **Core vs device:** `firmware/lib/litebrite_core` is portable C++17 with no Arduino/IDF includes: message parsing, queue, font/icons, text layout with `:icon:`/`{color}` markup, playback timeline and effects, gamma/brightness/power limiting, battery model, sleep policy, Home Assistant discovery JSON. `firmware/components/lite_brite/` is the ESP32-only ESPHome component, kept thin: `sign.cpp` (state machine), `lb_board` (board I/O, deep sleep via ESPHome's safe shutdown), `lb_led_strip` (RMT), `lb_mqtt` (esp-mqtt wrapper), `lb_net` (Wi-Fi status and clock from ESPHome). `firmware/src/sim/` is the desktop simulator. Put logic in the core, where it can be tested.
- **Battery strategy:** the sign deep-sleeps and wakes on the PIR or an hourly timer. Home Assistant leaves retained MQTT messages per slot (`lite-brite/<id>/msg/<slot>`). On wake the sign reconnects using a cached BSSID/channel, subscribes, and publishes a sync token to itself; the token's echo means all retained state has arrived. It shows messages only when someone is present (motion in the last 30 s) unless a message says `when: now`. `once` messages are cleared with an empty retained publish, and QoS 1 acks are awaited before sleeping. It lingers after the last motion, then sleeps. The LED supply is off except while showing. See `docs/power.md`.
- **Docs for builders:** `docs/bom.md` (parts with links), `docs/build-guide-breadboard.md` and `docs/build-guide-final.md` (step-by-step assembly), `docs/programming-guide.md` (toolchain, flashing, OTA, code tour), `homeassistant/README.md` (integration guide), `enclosure/` (OpenSCAD case). When pins, parts or the message format change, update these along with `docs/hardware.md` and `docs/mqtt-api.md`.
- **Home Assistant:** MQTT device discovery (one retained config message). Settings are retained `config/<key>` topics backing number/switch entities, so a sleeping sign still gets changes. The scripts, blueprint and delivery-test automation are in `homeassistant/`. The payload format is documented in `docs/mqtt-api.md`; keep the docs, the scripts and `Message.cpp` in sync.

Gotchas:
- ESPHome drops IDF's `mqtt` component from builds by default; `__init__.py` re-includes it with `include_builtin_idf_component("mqtt")`.
- `board::deepSleep()` must run ESPHome's shutdown hooks first (it does): they mark the boot good for `safe_mode`, which would otherwise count every short wake as a failed boot.
- On Xtensa `uint32_t` is `unsigned long`, so `std::min`/`std::max` with mixed types compile on the host but fail on the ESP32. Give explicit template arguments.
- `RtcState` in `sign.cpp` lives in `RTC_NOINIT_ATTR` memory and must stay a trivial type (no constructors or default member initializers), validated by a magic number.
- Rendering is a pure function of time. The app renders at scheduled frame times, not `millis()`, so scroll steps stay even; frame intervals divide the scroll step exactly.
- The loop's `now` can be a few ms older than timestamps set later in the same loop iteration. Compare `millis()` values with signed deltas or `elapsed()` in `Policy.cpp`, never a bare unsigned `now - then`.
- Message slots starting with `_` are reserved for the sign's own status/test messages. Those are never queued, so they have `seq == 0`.

## What this is

"lite-brite" is a small battery-powered color LED sign that shows instructions when someone arrives home. The brief allowed about 4" across or a longer, stock-ticker-style scrolling strip, whichever reads better; it is the strip (8×32 LEDs, 32×8 cm), because a 4" panel only fits two or three small letters (see `docs/hardware.md`).

Hard requirements:
- **Wi-Fi** connectivity.
- **Home Assistant integration.** HA decides when to show a message and what it says. The sign should be controllable from HA automations (for example, triggered by a person's presence changing to `home`).
- **Battery powered.** This makes power draw a first-class design constraint. Always-on Wi-Fi and bright full-color LEDs both drain a battery quickly, so weigh any design choice against battery life.
- **Large, friendly, bright, color text** that's readable at a glance from across an entryway.

## Delivery test (acceptance condition)

When the user's wife arrives home, the sign must flash a large, bright, friendly message telling her to put her keys away first.

The sign will support other, similar arrival or prompt messages later. Keep message content and triggers configurable from Home Assistant rather than hard-coded in the firmware.
