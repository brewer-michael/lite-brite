# Home Assistant integration guide

The sign talks to Home Assistant over MQTT. Home Assistant decides when a
message should appear and what it says; the sign only displays what it's
given. This guide takes you from a bare Home Assistant to the delivery
test (a flashing "keys away" reminder when she gets home), and then to
more reminders.

What's in this folder:

| File | What it is |
| --- | --- |
| [`packages/lite_brite.yaml`](packages/lite_brite.yaml) | Two scripts, `script.lite_brite_show` and `script.lite_brite_clear`, that any automation can call |
| [`automations/keys_away.yaml`](automations/keys_away.yaml) | The delivery-test automation, as YAML |
| [`blueprints/automation/lite_brite/arrival_message.yaml`](blueprints/automation/lite_brite/arrival_message.yaml) | The same as a blueprint, configurable from the UI |
| [`automations/more_examples.yaml`](automations/more_examples.yaml) | Trash night, umbrella, package delivered, "was it seen?" |
| [`dashboard_card.yaml`](dashboard_card.yaml) | A dashboard card for the sign |

## How it fits together

```
 person.wife → home ──► automation ──► script.lite_brite_show
                                             │
                                             ▼  mqtt.publish (retained)
                                   lite-brite/entryway/msg/keys
                                             │
                              broker keeps it until the sign wakes
                                             │
   she opens the door ──► PIR ──► sign wakes, connects, collects, shows,
                                  clears the slot, publishes event "shown"
```

Home Assistant never has to reach the sign directly, which is what lets the
sign sleep. Everything meant for the sign is a **retained** MQTT message:
the broker holds the latest value of each topic and hands it over the
moment the sign connects. Settings work the same way, so a slider you move
while the sign sleeps takes effect at its next wake.

Requirements: Home Assistant 2024.12 or newer (the sign uses MQTT *device*
discovery), and an MQTT broker.

## 1. The MQTT broker

If you don't already run a broker, the Mosquitto add-on is the easy path
(Home Assistant OS or Supervised):

1. **Settings → Add-ons → Add-on store**, search for **Mosquitto broker**,
   install it, and start it. Turn on *Start on boot*.
2. **Settings → People → Users → Add user.** Name it `lite-brite`, give it a
   password, and leave *Administrator* off. Mosquitto accepts Home Assistant
   users as MQTT logins. (Do not use your own account.)
3. **Settings → Devices & services.** Home Assistant discovers the broker
   and offers the **MQTT** integration; click *Configure* and accept the
   defaults. If it isn't offered, add the MQTT integration by hand with
   host `core-mosquitto`, port 1883 and the `lite-brite` login.

Put the broker's address and the `lite-brite` login into ESPHome Device
Builder's secrets as `mqtt_broker`, `lite_brite_mqtt_user` and
`lite_brite_mqtt_password` ([programming guide](../docs/programming-guide.md#1-add-the-device-in-esphome-device-builder)).
Use Home Assistant's IP address as the host, which you can read under
**Settings → System → Network**.

Already have a broker (Mosquitto on another machine, EMQX, ...)? Any MQTT
3.1.1 broker works. Give the sign a login and make sure the Home Assistant
MQTT integration points at the same broker.

**Check:** install **MQTT Explorer** on your computer (or use the add-on's
*Listen to a topic* box under Settings → Devices & services → MQTT →
Configure, topic `lite-brite/#`). Once the sign has been flashed and
powered up, you'll see its topics appear.

## 2. The sign shows up by itself

Flash and power the sign ([programming guide](../docs/programming-guide.md)).
On its first connection it publishes one discovery message, and the
**Entryway sign** device appears under **Settings → Devices & services →
MQTT** with these entities:

| Entity | What it does |
| --- | --- |
| **Message** (text) | Type something and press enter; it shows the next time someone walks up, then the box empties |
| **Waiting messages** | How many messages are waiting on the broker |
| **Battery**, **Battery voltage** | Reported at every wake (at least hourly) |
| **Motion** | The sign's motion sensor, handy for other automations too |
| **Message** (event) | Fires `shown`, `expired` or `invalid` with the slot and text |
| **Clear messages**, **Show test message** | Buttons |
| **Brightness**, **Scroll speed**, **Message duration**, **Listen after motion**, **Check-in interval** | Settings ([power.md](../docs/power.md#tuning) explains their effect on battery life) |
| **Stay awake** | Keeps the sign online (for firmware updates); turns itself off after 30 minutes on battery |
| **Awake**, **Wi-Fi signal**, **Last wake reason**, **Wiring test**, **Restart** | Diagnostics (some disabled by default; enable them from the device page) |

The sign is asleep most of the time. The **Awake** sensor shows when it's
actually online; everything else keeps working while it sleeps, because
the broker remembers.

**First test:** type `Hello :smile:` into the **Message** text box. Walk up
to the sign (or wait for its next check-in if the PIR isn't wired yet). It
shows the text and the box empties.

## 3. The scripts

The scripts give automations a friendly interface (message, color, effect,
expiry) instead of raw MQTT.

1. Copy [`packages/lite_brite.yaml`](packages/lite_brite.yaml) to your
   Home Assistant config folder as `packages/lite_brite.yaml` (create the
   `packages` folder if needed; the *File editor* or *Studio Code Server*
   add-ons, or Samba, all work).
2. Make sure `configuration.yaml` loads packages:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

3. **Developer tools → YAML → Check configuration**, then restart Home
   Assistant.

You now have:

- `script.lite_brite_show`: leave a message. Fields: message, slot, color,
  effect, duration, expires_in, priority, once, when, brightness, sign.
- `script.lite_brite_clear`: take a message back before it's shown.

**Try it:** Developer tools → Actions → `Lite-Brite: show a message`. Fill in
message `Welcome home! :key: Keys away first :smile:`, slot `keys`, color
`orange`, effect `flash`, and run it. **Waiting messages** goes to 1. Walk
up to the sign.

### Slots

Every message lives in a **slot** (a short name). A new message in the same
slot replaces the old one; different slots queue up and show in priority
order. Use one slot per kind of reminder: `keys`, `trash`, `weather`,
`package`. Then the trash reminder can be cleared without touching the keys
one, and two arrivals in a row don't stack up two greetings.

### Icons, colors and emoji

Text can include `:key:`, `:heart:`, `:house:`, `:smile:`, `:trash:`,
`:umbrella:`, `:paw:`, `:pill:`, `:package:` and about thirty more icons
(or the matching emoji), and `{green}...{}` to color part of a message.
The full list is in [`docs/mqtt-api.md`](../docs/mqtt-api.md#text-markup).
`color: rainbow` cycles through the spectrum.

## 4. The keys reminder (the delivery test)

### Presence

The trigger is her `person` entity changing to `home`. For that, Home
Assistant needs to know where she is:

- Install the **Home Assistant Companion** app on her phone and sign in
  with her account. Under **Settings → People**, make sure her person
  entity has the phone's device tracker attached.
- The app's zone tracking usually marks someone home as they pull into the
  driveway, a minute or so before they reach the door. That's exactly the
  gap the sign needs: the message is already waiting when she walks in.
- If the phone is slow to report, add a router-based tracker (the UniFi,
  Fritz!Box, OpenWrt or Nmap integrations), which marks her home the moment
  her phone joins the Wi-Fi.

### The automation

Either paste the YAML or import the blueprint; they do the same thing.

**YAML:** Settings → Automations & scenes → Create automation → Create new
automation → ⋮ → *Edit in YAML*. Paste
[`automations/keys_away.yaml`](automations/keys_away.yaml) and replace
`person.REPLACE_ME` with her person entity (its id is under Settings →
People → her → entity id).

**Blueprint:** Settings → Automations & scenes → Blueprints → *Import
blueprint*, paste

```
https://github.com/brewer-michael/lite-brite/blob/main/homeassistant/blueprints/automation/lite_brite/arrival_message.yaml
```

then *Create automation* from it and pick her in the **Person** field. The
message, color, effect and expiry are editable there; the defaults are the
delivery test.

### What happens

1. Her phone tells Home Assistant she's home (usually as she pulls up).
2. The automation leaves `Welcome home! 🔑 Keys away first 🙂` in slot
   `keys`, in orange, with the flash effect, expiring in 30 minutes.
3. She opens the door; the sign's motion sensor wakes it; within a couple
   of seconds it flashes three times and scrolls the message for 30 seconds.
4. The sign clears the message and fires the **Message** event with
   `shown`.

**Test it without leaving the house:** Developer tools → States → her
person entity → set the state to `not_home`, then to `home`. The automation
fires and **Waiting messages** goes to 1. Walk up to the sign.

### Things to know

- **Motion can't tell people apart.** If someone else walks past the sign
  first, they get her greeting. The 30-minute expiry stops a stale greeting
  from lingering. For a stricter version, trigger on a door sensor *and*
  her presence, or add a condition on who else is home.
- **Expiry needs the sign's clock.** The sign sets its clock over NTP; if
  its network can't reach the internet, point `LB_NTP_SERVER` at your
  router ([mqtt-api.md](../docs/mqtt-api.md#messages)). Without a clock,
  messages never expire (they still show; nothing is lost).
- **Restarts don't fire it.** The trigger ignores `unknown` → `home`, which
  happens when Home Assistant starts up.

## 5. More reminders

[`automations/more_examples.yaml`](automations/more_examples.yaml) has
complete automations to copy:

| Reminder | How |
| --- | --- |
| **Trash night** | Sunday 18:00, `once: false` so it shows to everyone who walks past until a second automation clears it in the morning |
| **Umbrella** | `weather.home` turns `rainy` → a white message with `{sky blue}Rain today{}` |
| **Package** | A porch sensor → amber, pulse effect, priority 5 so it shows before other messages |
| **Was it seen?** | The sign's **Message** event with `event_type: shown` → a phone notification |

Patterns:

- **Standing reminders:** `once: false` keeps a message until you clear it
  with `script.lite_brite_clear`. Good for "take your meds", "dog walked?".
- **Show it now:** `when: now` shows a message the next time the sign is
  awake even without motion (within the check-in interval), rather than
  waiting for someone to walk up. Useful for alerts.
- **Priority:** higher shows first when several wait.
- **Per-person greetings:** use the blueprint once per person with a
  different slot and message each.
- **Quiet hours:** add a time condition to the automation, or a second
  automation that sets **Brightness** low at night.

## 6. Dashboard

[`dashboard_card.yaml`](dashboard_card.yaml) is an entities card with the
quick-message box, battery, waiting count and the settings. Edit dashboard →
Add card → *Manual* → paste. Entity ids assume the default device name;
check them on the device page if you renamed the sign.

## 7. Several signs

Copy the device in ESPHome Device Builder and give each its own `esphome: name:`,
`sign_id` and `sign_name` ([programming guide](../docs/programming-guide.md#4-settings)).
Each registers as its own device. The scripts and the blueprint take a
`sign` field (the device id) so one automation can address any of them.

## 8. Troubleshooting

| Symptom | Check |
| --- | --- |
| The device never appears | The sign's log (Device Builder → Logs) says `MQTT connected` and `published Home Assistant discovery`? If not: broker IP/login in Device Builder's secrets, the `lite-brite` user exists. If yes: the MQTT integration is installed and discovery is enabled (Settings → Devices & services → MQTT → Configure → *Enable discovery*, prefix `homeassistant`). |
| Entities are `unavailable` | Normal while the sign sleeps for the entities that need it awake; **Battery**, **Waiting messages** and the settings keep their last values. If everything is unavailable for more than the check-in interval, the sign isn't waking: battery, or look at the **Last wake reason**. |
| A message never shows | **Waiting messages** is 1? Then the sign hasn't woken: PIR, or the message has `when: motion` and nobody walked past. It's 0? The message was shown, expired (**Message** event says which), or rejected as `invalid`. |
| The message shows to the wrong person | See *Things to know* above; add a door sensor or a condition. |
| Shows up late | The sign takes 2-3 s from motion to text. Longer usually means a slow Wi-Fi join: a fixed address with a long DHCP lease ([programming guide](../docs/programming-guide.md#give-it-a-fixed-address)), broker by IP, 2.4 GHz network close by. |
| Script says `mqtt.publish` failed | The MQTT integration isn't connected to the broker. |
| Blueprint import fails | Paste the GitHub URL exactly; Home Assistant needs internet access to fetch it. Alternatively copy the file into `blueprints/automation/lite_brite/` in your config folder and reload automations. |
| Expiry doesn't work | The sign's clock: `state` topic's `clock` field is `false`. NTP server reachable? |

To see exactly what's on the broker, subscribe to everything the sign
touches:

```sh
mosquitto_sub -h <broker> -u lite-brite -P <password> -v -t 'lite-brite/#' -t 'homeassistant/device/#'
```

[`docs/mqtt-api.md`](../docs/mqtt-api.md) documents every topic and field,
and how to drive the sign from Node-RED or anything else that speaks MQTT.
