# Programming guide

How to build and flash the sign from Home Assistant, watch it run, change
its settings, update it over Wi-Fi, and find your way around the code when
you want to change it.

The sign is an [ESPHome](https://esphome.io/) device. **ESPHome Device
Builder**, the Home Assistant add-on, builds and flashes it like any other
ESPHome device. Its Wi-Fi details live in Device Builder's secrets, and
updates install from Home Assistant. Nothing needs to be installed on your
computer.

- **ESPHome provides:** Wi-Fi, over-the-air updates, logging and the clock.
- **The sign's own code provides:** its MQTT session (Home Assistant leaves
  retained messages for it while it deep-sleeps), the LEDs, motion sensor,
  battery reading and sleep schedule. That code is the ESPHome component in
  [`firmware/components/lite_brite`](../firmware/components/lite_brite) plus
  the portable core in
  [`firmware/lib/litebrite_core`](../firmware/lib/litebrite_core), both pulled
  from GitHub at build time.

## 1. Add the device in ESPHome Device Builder

1. Home Assistant → **Settings → Add-ons → ESPHome Device Builder** → Open
   Web UI.
2. **Secrets** (top right). `wifi_ssid` and `wifi_password` are usually
   there already; the ESP32 needs a 2.4 GHz network. Add:

   ```yaml
   lite_brite_api_key: "..."          # 32-byte base64: copy the key Device Builder puts in any new device's YAML
   lite_brite_ota_password: "pick-something"
   mqtt_broker: "192.168.1.10"        # Home Assistant's IP, if you use the Mosquitto add-on
   lite_brite_mqtt_user: "lite-brite" # the Home Assistant user you made for the sign
   lite_brite_mqtt_password: "..."
   ```

   Use an IP address for the broker, not `homeassistant.local`: name
   lookups add a second to every wake.
3. **+ New device** → name it `lite-brite-entryway` → skip the wizard's
   code. **Edit** it, replace everything with
   [`homeassistant/esphome/lite-brite-entryway.yaml`](../homeassistant/esphome/lite-brite-entryway.yaml),
   and **Save**.

## 2. First install (USB)

The XIAO has never run the sign's firmware, so the first install goes over
USB. SW1 can be in either position: the USB cable powers the XIAO.

- **Install → Plug into this computer** flashes from your browser (Chrome
  or Edge) with the XIAO plugged into the computer you're using. This needs
  Home Assistant open over HTTPS.
- **Install → Plug into the computer running ESPHome Device Builder** works
  with the XIAO plugged into the Home Assistant machine.
- **Without HTTPS:** use **Install → Manual download → Factory format**,
  then open [web.esphome.io](https://web.esphome.io) in Chrome or Edge →
  Connect → Install, and pick the downloaded file.

The first build takes several minutes (toolchain download); later builds
take one or two. If the port doesn't show up, hold the XIAO's **B** button
while plugging it in, and try another cable (many USB-C cables are
charge-only).

After it boots, the sign scrolls a green "OK!" and three things appear in
Home Assistant:
- **The sign's device:** under the MQTT integration, with its settings,
  battery, motion and buttons. Its hardware line reads
  "XIAO-ESP32S3-rev4, LED cap 1000 mA".
- **The ESPHome device:** Home Assistant offers to add `lite-brite-entryway`
  under **Settings → Devices & services**. Add it with the API key; it gives
  the firmware-update entity.
- **Device Builder:** shows the device online while it's awake.

### Give it a fixed address

The sign joins on DHCP, so you don't need to know its address before the
first install.
1. After the first boot, find `lite-brite-entryway` in your router's client
   list (Omada: **Clients**) and reserve the address it got, or a free one,
   for its MAC. Press the XIAO's reset button so it picks up the reserved
   address.
2. Set the DHCP lease time on the sign's network to a day or more (Omada:
   the LAN network's DHCP settings).

The device YAML has ESPHome's `lease_cache: true`. After one DHCP request,
the sign keeps the lease in RTC memory and later wakes skip DHCP. A wake
asks DHCP again only when the lease is half used, then caches the new one.
With a lease of a day, that's one request in every twelve hours. With a lease
of an hour or two, most hourly check-ins still ask.

You can also put the reserved address in `manual_ip:` under `wifi:` (the
commented example in the YAML) and **Install** again. It does the same with
no lease to track. Include `dns1` (usually the router), or the clock can't
look up its time server.

What it saves is in [power.md](power.md#fixed-address): mostly speed, and a
little battery.

## 3. Watch it run

In Device Builder, **Logs** on the device card shows the log, over Wi-Fi
while the sign is awake or over USB. Press the XIAO's reset button and
you'll see a wake:

```
[I][lite_brite]: lite-brite 0.1.0: wake=power_on #1 battery=3987mV (ok) usb=0
[I][lite_brite]: Wi-Fi up in 1800ms, rssi -58
[I][lite_brite]: MQTT connected
[I][lite_brite]: message 'keys': Welcome home! :key: Keys away first :smile:
[I][lite_brite]: synced: 1 message(s) waiting
[I][lite_brite]: published Home Assistant discovery
[I][lite_brite]: clock set
[I][lite_brite]: shown 'keys'
[I][lite_brite]: sleeping 3600s (motion wake on), awake for 53410ms
```

| Log line | Meaning |
| --- | --- |
| `wake=motion` / `timer` / `power_on` | Why the chip woke. `#n` counts wakes since power-on. |
| `battery=...mV (ok)` | Measured before the radio starts. `low`, `critical`, `empty` change the sign's behavior ([power.md](power.md#low-battery)). |
| `Wi-Fi connection failed` / `MQTT connection failed` | Gave up after 10 s (20 s after power-on). The sign shows a red Wi-Fi icon or "No MQTT" and sleeps; it retries at the next wake. |
| `synced: N message(s) waiting` | All retained messages from the broker have arrived. |
| `ignoring 'slot': reason` | A message the sign couldn't use (bad JSON, no text); also reported to Home Assistant as an `invalid` event. |
| `shown 'slot'` | A message finished playing; reported as a `shown` event. |
| `maintenance mode on` | **Stay awake** is on: the sign stays connected and accepts updates. |
| `sleeping Ns (motion wake on)` | Going to deep sleep; the log stops until the next wake. |

The sign stays awake for a minute after a reset or power-on so you can read
the log. To keep it awake for longer, turn on the **Stay awake** switch in
Home Assistant (it turns itself off after 30 minutes on battery).

## 4. Settings

Two kinds of settings:

- **Runtime settings** (brightness, scroll speed, message duration, listen
  time, check-in interval, stay awake) live in Home Assistant, on the sign's
  device page. They're stored on the MQTT broker, so they survive sleep and
  reinstalls.
- **Build settings** (identity, broker, pins, panel size and layout, power
  limit) are options under `lite_brite:` in the device's YAML in Device
  Builder. Change one, then **Install**. The defaults match the rev 4 wiring:

| Option | Default | Use |
| --- | --- | --- |
| `sign_id`, `sign_name` | `entryway`, `Entryway sign` | MQTT topic prefix and Home Assistant name. Change both for a second sign. |
| `mqtt_broker`, `mqtt_port`, `mqtt_username`, `mqtt_password` | (required), 1883, empty, empty | The broker Home Assistant uses. |
| `board_name` | `XIAO-ESP32S3-rev4` | Shown on the device page next to the LED cap. |
| `led_max_ma` | 1000 | Power limiter: the brightest frame is scaled so the estimated LED current stays below this. |
| `matrix_width`, `matrix_height` | 32, 8 | Panel size. Chain two panels: width 64. |
| `matrix_flip_x`, `matrix_flip_y`, `matrix_serpentine`, `matrix_column_major`, `color_order` | false, false, true, true, GRB | Panel wiring; see [hardware.md](hardware.md#checking-the-panel-wiring). |
| `led_data_pin`, `led_power_pin`, `pir_pin`, `battery_pin` | 4, 5, 1, 2 | GPIO numbers (XIAO D3, D4, D0, D1). `-1` means not fitted. The PIR pin must be an RTC GPIO (0-21 on the S3). |
| `led_power_active_high`, `pir_active_high` | true, true | Polarity of the LED power switch and the PIR output. |
| `battery_divider` | 2.0 | Battery volts per ADC volt; calibrate against a meter. |
| `usb_sense_pin` | -1 | Optional input that reads high while USB power is connected. |
| `always_powered` | false | true: never sleep (mains/USB-powered sign). |

The rest of the YAML is standard ESPHome: `wifi:` (fixed address: see
[Give it a fixed address](#give-it-a-fixed-address)), `time:` (point `sntp` at
your router if the sign's network has no internet), `logger:`, `api:`,
`ota:`.

**A second sign:** in Device Builder, copy the device. Give it a new
`esphome: name:` plus its own `sign_id` and `sign_name`.

## 5. Updating over Wi-Fi

Once the sign is in its case you don't want to open it for updates. Device
Builder builds the latest `main` from GitHub on every install
(`refresh: 0s` in the YAML).

1. In Home Assistant, turn on the sign's **Stay awake** switch. If the sign
   is asleep it picks this up at its next wake: within the check-in
   interval, or wave at the PIR. The **Awake** sensor turns on and stays on.
2. Then either:
   - press **Install** on the firmware-update entity of the ESPHome device in
     Home Assistant, or
   - in Device Builder, choose **Install → Wirelessly**.
3. The sign reboots into the new firmware. **Stay awake** switches itself
   off after 30 minutes if you forget.

A failed or interrupted update leaves the old firmware running; just try
again.

## 6. The simulator: see messages without hardware

The core drawing code also builds for your computer, so you can render any
message to an animated GIF and check how it reads before sending it to the
sign. It needs PlatformIO, a C++17 compiler (`gcc`/`clang`; on Windows,
MinGW or MSYS2 on the `PATH`) and Pillow:

```sh
pip install platformio pillow
cd firmware && pio run -e sim && cd ..
python3 tools/preview.py --out keys.gif \
  '{"text": "Welcome home! :key: Keys away first :smile:", "color": "orange", "effect": "flash"}'
```

Several payloads in a row play back to back, like several waiting messages.
`--width`, `--height`, `--speed` and `--duration` match the sign's
settings; `--pitch` sets GIF pixels per LED. The GIFs in [`docs/previews/`](previews) were made this way.

## 7. Tests and local builds

```sh
cd firmware
pio test -e native
```

runs the unit tests for the hardware-independent core (message parsing,
text layout, playback timing, power limiting, battery and sleep decisions,
Home Assistant discovery) on your computer in a few seconds. Run them after
any change in `lib/litebrite_core`.

`components/lite_brite` (the device layer) has no unit tests. After
changing it, compile the device exactly as Device Builder does, against your
checkout, in a throwaway container:

```sh
docker run --rm -v "$PWD:/repo:ro" --entrypoint sh ghcr.io/esphome/esphome:2026.11.0 /repo/tools/esphome_build.sh
```

(from the repo root; add `-v "$PWD/out:/out"` to keep the firmware images).

CI runs all of these on every push: the tests, the simulator, that ESPHome
compile, a check that the generated font tables are fresh, and a validation
of the Home Assistant YAML against a real Home Assistant install
([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)).

## 8. A tour of the code

```
homeassistant/esphome/
└── lite-brite-entryway.yaml  the device, for ESPHome Device Builder
firmware/
├── components/lite_brite/    the ESPHome component (ESP32-only, kept thin)
│   ├── __init__.py           YAML options → defines; adds the core and esp-mqtt to the build
│   ├── lite_brite.*          the ESPHome component: hosts Sign, hooks up the sntp clock
│   ├── lb_config.h           every build default (pins, panel, thresholds)
│   ├── sign.*                the state machine: connect → sync → show → linger → sleep
│   ├── lb_board.*            GPIO, ADC, deep sleep and wake reason
│   ├── lb_led_strip.*        WS2812B output over RMT, LED power switch
│   ├── lb_mqtt.*             esp-mqtt wrapper
│   └── lb_net.*              Wi-Fi status and the clock (ESPHome owns both)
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
├── src/sim/main.cpp          the desktop simulator's entry point
├── platformio.ini            host builds: tests and simulator
└── test/                     Unity tests for the core, one folder per area
```

The rule that keeps it maintainable: **logic goes in the core, where it can
be tested on your computer**; the component only touches hardware and
ESPHome. If you're adding behavior and find yourself editing `sign.cpp`,
ask whether the decision could be a pure function in `Policy.cpp` or
`Player.cpp` with a test next to it.

### How a wake works

`Sign::setup()` runs before ESPHome starts Wi-Fi. It reads the wake reason
and battery, and a wake that only re-arms the PIR goes straight back to
sleep. Then `loop()` runs three phases:

1. **Connecting:** wait for ESPHome's Wi-Fi (fast connect, with a scan
   fallback), then MQTT. Failure → show an error icon, sleep, retry next
   wake.
2. **Syncing:** subscribe to `msg/+`, `config/+`, `cmd`, `sync`; publish a
   random token to `sync`; when the token comes back, every retained message
   has arrived.
3. **Running:** expire old messages, queue the showable ones (motion seen,
   or `when: now`), play them, clear `once` messages from the broker,
   publish events and state, linger, then `goToSleep()`: publish
   `awake: OFF`, wait for QoS 1 acks, shut ESPHome down cleanly, deep sleep
   with the PIR armed and a timer for the next check-in.

[`docs/mqtt-api.md`](mqtt-api.md#how-a-wake-works) has the same story from
the broker's point of view.

## 9. Common changes

**Change a letter or add an icon.** Edit
[`firmware/assets/font.txt`](../firmware/assets/font.txt) or
[`icons.txt`](../firmware/assets/icons.txt): each glyph is 8 rows of `#`
and `.` (icons use a palette of color letters). Then regenerate the tables,
push, and install from Device Builder:

```sh
python3 tools/gen_assets.py
```

The file headers explain the format; the simulator (section 6) shows the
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
`sign.cpp`. The discovery payload is validated in CI against Home Assistant,
so a wrong entity definition fails the build rather than the device page.

**Add a build option.** Add it to `OPTIONS` (and `VALIDATORS` if it isn't
a boolean) in `components/lite_brite/__init__.py`, give it a default in
`lb_config.h`, and add a row to the table in section 4.

**Change a message field.** `Message.cpp` parses it, `test_message` tests
it, `mqtt-api.md` documents it, and the script in `packages/lite_brite.yaml`
and the blueprint pass it. Keep all four in step.

**Change the Home Assistant YAML.** Run `python3 tools/check_ha_yaml.py`
for a quick syntax check. The full validation against Home Assistant
(`tools/validate_ha.py`) needs a Python 3.13 virtualenv with
`pip install homeassistant`; CI runs it on every push, so you can also just
open a pull request and let it tell you.

## 10. Troubleshooting

| Problem | Fix |
| --- | --- |
| Device Builder: `Could not find components folder` | The YAML's `external_components` source must stay as in the repo file (`path: firmware/components`). |
| Device Builder: `mqtt_broker is required` or a missing secret | Add the secrets from section 1. |
| `std::min`/`std::max` errors only in the ESPHome build | On the Xtensa toolchain `uint32_t` is `unsigned long`; give explicit template arguments: `std::min<uint32_t>(a, b)`. |
| USB install: no port | Hold **B** while plugging the XIAO in; try a cable you know carries data. |
| Wireless install: `Connecting to ... failed` | The sign is asleep. Turn on **Stay awake**, wave at the PIR, wait for **Awake**, retry. |
| `sim` build fails: no compiler | Install gcc/clang (Xcode tools on macOS, build-essential on Debian/Ubuntu, MSYS2/MinGW on Windows). |
| Text looks wrong on the panel | It's the layout options, not the code: [hardware.md](hardware.md#checking-the-panel-wiring). |
