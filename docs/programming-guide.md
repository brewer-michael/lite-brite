# Programming guide

How to install the tools, build and flash the firmware, watch it run,
change its settings, update it over Wi-Fi, and find your way around the
code when you want to change it.

The firmware is a [PlatformIO](https://platformio.org/) project in
[`firmware/`](../firmware) for the Seeed XIAO ESP32-S3, written in C++ on
the Arduino-ESP32 core. You don't need to know C++ to build and flash it.

## 1. Install the tools

You need Python 3 and PlatformIO. Two ways:

**VS Code (easiest):** install [VS Code](https://code.visualstudio.com/),
then the **PlatformIO IDE** extension from the Extensions panel. It installs
its own Python and toolchains. Open the `firmware` folder as the project
(File → Open Folder). The PlatformIO toolbar at the bottom has Build (✓),
Upload (→) and Serial Monitor (🔌) buttons that do what the commands below do.

**Command line:**

```sh
pip install platformio
pio --version
```

On Windows, use PowerShell or the "PlatformIO Core CLI" terminal. The first
build downloads the ESP32 toolchain (about 1 GB); let it finish.

**USB driver:** the XIAO ESP32-S3 uses the chip's native USB, which Windows
10/11, macOS and Linux all support without a driver. On Linux add yourself
to the `dialout` group (or install PlatformIO's udev rules) so you can open
the port.

## 2. Get the code

```sh
git clone https://github.com/brewer-michael/lite-brite.git
cd lite-brite/firmware
```

## 3. Wi-Fi and MQTT details

```sh
cp include/secrets.example.h include/secrets.h
```

Edit `include/secrets.h`:

```c
#define LB_WIFI_SSID "your-wifi-name"        // 2.4 GHz network; the ESP32 can't join 5 GHz
#define LB_WIFI_PASSWORD "your-wifi-password"
#define LB_MQTT_HOST "192.168.1.10"          // Home Assistant's IP, if you use the Mosquitto add-on
#define LB_MQTT_PORT 1883
#define LB_MQTT_USER "lite-brite"            // the Home Assistant user you made for the sign
#define LB_MQTT_PASSWORD "change-me"
#define LB_OTA_PASSWORD "change-me-too"      // for Wi-Fi updates (section 7)
```

Use an IP address for the broker, not `homeassistant.local`: name lookups
add a second to every wake. The optional static-IP lines at the bottom of
the file save another half second to two seconds per wake; pick an address
outside your router's DHCP range.

`secrets.h` is git-ignored, so your passwords never end up in a commit.

## 4. Build and flash

Plug the XIAO in over USB-C, then:

```sh
pio run -t upload
```

The first run takes several minutes (toolchain download and a full build);
later builds take 10-30 seconds. The upload finds the port by itself.

If the upload fails with "no serial port" or a timeout: hold the XIAO's
**B** (boot) button, tap **R** (reset), release **B**. The board is now in
bootloader mode; run the upload again. Also try another cable: many USB-C
cables are charge-only.

## 5. Watch it run

```sh
pio device monitor
```

(115200 baud; Ctrl+C to quit.) Press the reset button and you'll see the
sign's life on a wake:

```
[   312] lite-brite 0.1.0: wake=power_on #1 battery=3987mV (ok) usb=1
[  2150] Wi-Fi up in 1800ms, rssi -58
[  2410] MQTT connected
[  2655] message 'keys': Welcome home! :key: Keys away first :smile:
[  2930] synced: 1 message(s) waiting
[  2931] published Home Assistant discovery
[ 33400] shown 'keys'
[ 53410] sleeping 3600s (motion wake on), awake for 53410ms
```

What the lines mean:

| Log line | Meaning |
| --- | --- |
| `wake=motion` / `timer` / `power_on` | Why the chip woke. `#n` counts wakes since power-on. |
| `battery=...mV (ok)` | Measured before the radio starts. `low`, `critical`, `empty` change the sign's behavior ([power.md](power.md#low-battery)). |
| `cached access point didn't answer; scanning` | The remembered Wi-Fi channel/BSSID didn't work (router rebooted, moved channel); a full scan follows. |
| `Wi-Fi connection failed` / `MQTT connection failed` | Gave up after 10 s. The sign shows a red Wi-Fi icon or "No MQTT" and sleeps; it retries at the next wake. |
| `synced: N message(s) waiting` | All retained messages from the broker have arrived. |
| `ignoring 'slot': reason` | A message the sign couldn't use (bad JSON, no text); also reported to Home Assistant as an `invalid` event. |
| `shown 'slot'` | A message finished playing; reported as a `shown` event. |
| `maintenance mode on` | **Stay awake** is on: the sign stays connected and accepts OTA updates. |
| `OTA ready at lite-brite-entryway.local` | Ready for `pio run -e xiao_esp32s3_ota -t upload`. |
| `sleeping Ns (motion wake on)` | Going to deep sleep; the USB port disappears until the next wake. |

The sign stays awake for a minute after a reset or power-on so you can read
the log. After that it sleeps, and USB serial goes away with it. To keep it
awake for a longer session, turn on the **Stay awake** switch in Home
Assistant (it turns itself off after 30 minutes on battery) or build with
`-D LB_ALWAYS_POWERED=1` (section 6).

## 6. Settings and build flags

Two kinds of settings:

- **Runtime settings** (brightness, scroll speed, message duration, listen
  time, check-in interval, stay awake) live in Home Assistant, on the sign's
  device page. They're stored on the MQTT broker, so they survive sleep and
  reflashes.
- **Build-time settings** (pins, panel size and layout, device name, battery
  thresholds, power limit) are `#define`s in
  [`include/config.h`](../firmware/include/config.h). Every one can be
  overridden per build environment with a `-D` flag in
  [`platformio.ini`](../firmware/platformio.ini) without editing the header:

```ini
[env:xiao_esp32s3]
extends = esp32
board = seeed_xiao_esp32s3
build_flags =
    ${esp32.build_flags}
    -D LB_BOARD_NAME=\"XIAO-ESP32S3\"
    -D LB_MATRIX_FLIP_X=1          ; the text came out mirrored
    -D LB_VBAT_DIVIDER=2.04f       ; battery read 2 % low against the meter
```

The ones you're most likely to touch:

| Flag | Default | Use |
| --- | --- | --- |
| `LB_DEVICE_ID`, `LB_DEVICE_NAME` | `entryway`, `Entryway sign` | MQTT topic prefix and Home Assistant name. Change both for a second sign. |
| `LB_MATRIX_WIDTH`, `LB_MATRIX_HEIGHT` | 32, 8 | Panel size. Chain two panels: width 64. |
| `LB_MATRIX_FLIP_X`, `LB_MATRIX_FLIP_Y`, `LB_MATRIX_SERPENTINE`, `LB_MATRIX_COLUMN_MAJOR`, `LB_LED_COLOR_ORDER` | | Panel wiring; see [hardware.md](hardware.md#checking-the-panel-wiring). |
| `LB_PIN_LED_DATA`, `LB_PIN_LED_POWER`, `LB_PIN_PIR`, `LB_PIN_VBAT` | 4, 5, 1, 2 | GPIO numbers. `-1` means not fitted. The PIR pin must be an RTC GPIO (0-21 on the S3). |
| `LB_VBAT_DIVIDER` | 2.0 | Battery volts per ADC volt; calibrate against a meter. |
| `LB_LED_MAX_MA` | 1000 | Power limiter: the brightest frame is scaled so the estimated LED current stays below this. |
| `LB_BATT_LOW_MV`, `LB_BATT_CRITICAL_MV`, `LB_BATT_EMPTY_MV` | 3700, 3500, 3350 | Battery thresholds. |
| `LB_ALWAYS_POWERED` | 0 | 1: never sleep (mains/USB-powered sign). |
| `LB_NTP_SERVER` | `pool.ntp.org` | Point at your router if the sign's network has no internet. |
| `LB_DEBUG` | 1 | 0 turns off serial logging. |

Build environments in `platformio.ini`:

| Environment | For |
| --- | --- |
| `xiao_esp32s3` (default) | The sign. |
| `xiao_esp32s3_ota` | Same firmware, uploaded over Wi-Fi. |
| `esp32s3_devkitc` | An ESP32-S3 DevKitC on USB power, never sleeps, no battery sense. Handy for bench work. |
| `native` | Unit tests on your computer. |
| `sim` | The desktop simulator (section 8). |

Add your own by copying one; for example a second sign in the garage:

```ini
[env:garage]
extends = env:xiao_esp32s3
build_flags =
    ${env:xiao_esp32s3.build_flags}
    -D LB_DEVICE_ID=\"garage\"
    -D LB_DEVICE_NAME=\"Garage\ sign\"
```

and flash it with `pio run -e garage -t upload`.

## 7. Updating over Wi-Fi

Once the sign is in its case you don't want to open it for updates.

1. In Home Assistant, turn on the sign's **Stay awake** switch. If the sign
   is asleep it picks this up at its next wake (within the check-in
   interval, or walk past it). The **Awake** sensor turns on and stays on.
2. Set the OTA password from `secrets.h` in your environment and upload:

   ```sh
   # macOS/Linux
   LB_OTA_PASSWORD=change-me-too pio run -e xiao_esp32s3_ota -t upload
   # Windows PowerShell
   $env:LB_OTA_PASSWORD="change-me-too"; pio run -e xiao_esp32s3_ota -t upload
   ```

   The upload goes to `lite-brite-entryway.local` (the device id is part of
   the name). If mDNS doesn't work on your network, add
   `upload_port = 192.168.1.60` (the sign's IP, from your router or the
   static IP in `secrets.h`) to the `xiao_esp32s3_ota` environment.
3. The sign reboots into the new firmware and **Stay awake** switches
   itself off after 30 minutes if you forget.

A failed or interrupted OTA leaves the old firmware running; just try again.

## 8. The simulator: see messages without hardware

The core drawing code also builds for your computer, so you can render any
message to an animated GIF and check how it reads before sending it to the
sign. It needs a C++17 compiler (`gcc`/`clang`; on Windows, MinGW or
MSYS2 on the `PATH`) and Pillow:

```sh
pip install pillow
cd firmware && pio run -e sim && cd ..
python3 tools/preview.py --out keys.gif \
  '{"text": "Welcome home! :key: Keys away first :smile:", "color": "orange", "effect": "flash"}'
```

Several payloads in a row play back to back, like several waiting messages.
`--width`, `--height`, `--speed` and `--duration` match the sign's
settings; `--pitch` sets GIF pixels per LED. The GIFs in [`docs/previews/`](previews) were made this way.

## 9. Tests

```sh
cd firmware
pio test -e native
```

runs the unit tests for the hardware-independent core (message parsing,
text layout, playback timing, power limiting, battery and sleep decisions,
Home Assistant discovery) on your computer in a few seconds. CI runs the
same tests plus both firmware builds, a check that the generated font tables
are fresh, and a validation of the Home Assistant YAML against a real Home
Assistant install ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)).

Run the tests after any change in `lib/litebrite_core`. `src/` (the
device-specific part) has no unit tests; build both ESP32 environments
after changing it:

```sh
pio run -e xiao_esp32s3 -e esp32s3_devkitc
```

## 10. A tour of the code

```
firmware/
├── platformio.ini            build environments and flags
├── include/
│   ├── config.h              every build-time default (pins, panel, thresholds)
│   └── secrets.example.h     template for secrets.h
├── assets/
│   ├── font.txt              the font, as ASCII art (edit it!)
│   └── icons.txt             the icons and their emoji, as ASCII art
├── lib/litebrite_core/src/lb/   portable C++17, no Arduino: everything that can be unit-tested
│   ├── Message.*             payload parsing: text, color, effect, duration, expiry ...
│   ├── MessageQueue.*        the waiting messages, by slot and priority
│   ├── Text.*, Font.*, Icons.*   markup (:icon:, {color}), glyph layout
│   ├── Canvas.*, Render.*    pixel buffer and drawing
│   ├── Player.*              the playback timeline: scroll, flash, blink, pulse, ticker
│   ├── Output.*              gamma, brightness, the power limiter, matrix layout → wire order
│   ├── Color.*               color names and parsing
│   ├── Battery.*, Policy.*   battery model, when to sleep and for how long
│   ├── Settings.*, Topics.*  runtime settings, MQTT topic names
│   ├── HomeAssistant.*       the MQTT discovery payload (entities, device info)
│   └── generated/            font and icon tables built from assets/ (don't edit)
├── src/                      ESP32-only, kept thin
│   ├── main.cpp              setup()/loop() → App
│   ├── App.*                 the state machine: connect → sync → show → linger → sleep
│   ├── hw/Board.*            GPIO, ADC, deep sleep and wake reason
│   ├── hw/LedStrip.*         WS2812B output over RMT, LED power switch
│   ├── net/Net.*             Wi-Fi with cached access point, NTP
│   ├── net/Mqtt.*            esp-mqtt wrapper
│   └── sim/main.cpp          the desktop simulator's entry point
└── test/                     Unity tests for the core, one folder per area
```

The rule that keeps it maintainable: **logic goes in the core, where it can
be tested on your computer**; `src/` only touches hardware. If you're
adding behavior and find yourself editing `App.cpp`, ask whether the
decision could be a pure function in `Policy.cpp` or `Player.cpp` with a
test next to it.

### How a wake works

`App::setup()` reads the wake reason and battery, then `loop()` runs three
phases:

1. **Connecting:** Wi-Fi via the cached BSSID/channel (falls back to a scan),
   then MQTT. Failure → show an error icon, sleep, retry next wake.
2. **Syncing:** subscribe to `msg/+`, `config/+`, `cmd`, `sync`; publish a
   random token to `sync`; when the token comes back, every retained message
   has arrived.
3. **Running:** expire old messages, queue the showable ones (motion seen,
   or `when: now`), play them, clear `once` messages from the broker,
   publish events and state, linger, then `goToSleep()`: publish
   `awake: OFF`, wait for QoS 1 acks, deep sleep with the PIR armed and a
   timer for the next check-in.

[`docs/mqtt-api.md`](mqtt-api.md#how-a-wake-works) has the same story from
the broker's point of view.

## 11. Common changes

**Change a letter or add an icon.** Edit
[`firmware/assets/font.txt`](../firmware/assets/font.txt) or
[`icons.txt`](../firmware/assets/icons.txt): each glyph is 8 rows of `#`
and `.` (icons use a palette of color letters). Then regenerate the tables
and rebuild:

```sh
python3 tools/gen_assets.py
cd firmware && pio run -t upload
```

The file headers explain the format; the simulator (section 8) shows the
result without flashing.

**Add a color name.** `lib/litebrite_core/src/lb/Color.cpp` has the table
of names. Add one, add a line to the list in
[`docs/mqtt-api.md`](mqtt-api.md#messages) and to the selector options in
[`homeassistant/packages/lite_brite.yaml`](../homeassistant/packages/lite_brite.yaml)
so it shows up in Home Assistant.

**Add an effect.** Effects are the `Effect` enum in `Message.h` (with
`effectName`/`parseEffect`) and their timelines in `Player.cpp`. Add a test
in `test/test_render/`, document it in `mqtt-api.md` and add it to the
script's `effect` selector.

**Add a setting Home Assistant can change.** Settings are the `SettingId`
list in `Settings.*` (range, default, topic key), their entities in
`HomeAssistant.cpp`, and their effect wherever `settings_` is read in
`App.cpp`. The discovery payload is validated in CI against Home Assistant,
so a wrong entity definition fails the build rather than the device page.

**Change a message field.** `Message.cpp` parses it, `test_message` tests
it, `mqtt-api.md` documents it, and the script in `packages/lite_brite.yaml`
and the blueprint pass it. Keep all four in step.

**Change the Home Assistant YAML.** Run `python3 tools/check_ha_yaml.py`
for a quick syntax check. The full validation against Home Assistant
(`tools/validate_ha.py`) needs a Python 3.13 virtualenv with
`pip install homeassistant`; CI runs it on every push, so you can also just
open a pull request and let it tell you.

## 12. Troubleshooting builds

| Problem | Fix |
| --- | --- |
| `secrets.h is missing` warning | Expected until you create it (section 3). The build uses placeholders. |
| `std::min`/`std::max` errors only on the ESP32 build | On the Xtensa toolchain `uint32_t` is `unsigned long`; give explicit template arguments: `std::min<uint32_t>(a, b)`. |
| Upload times out | Bootloader mode: hold **B**, tap **R**, release **B**; check the cable. |
| OTA: `No response from device` | **Stay awake** isn't on, or mDNS: use `upload_port = <ip>`. |
| `pio` not found on Windows | Use the PlatformIO terminal in VS Code, or add `%USERPROFILE%\.platformio\penv\Scripts` to `PATH`. |
| `sim` build fails: no compiler | Install gcc/clang (Xcode tools on macOS, build-essential on Debian/Ubuntu, MSYS2/MinGW on Windows). |
| Text looks wrong on the panel | It's the layout flags, not the code: [hardware.md](hardware.md#checking-the-panel-wiring). |
