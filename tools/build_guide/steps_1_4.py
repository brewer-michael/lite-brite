"""Steps 1-4: broker, firmware, battery socket, MOSFET breakout."""
from .figures import *  # noqa: F401,F403
from .figures import t, lines, panel, arrow, callout, meter, probe, figure, table, check, warn, step, needs, xiao_top, sot23, FG, MUTED, ACCENT, LINE, CODE, RED, BLK, GRN, BLU, PINK, WHT


# ---------------------------------------------------------------- step 1
def fig_ha_setup():
    b = ""
    # panel 1: add-on store
    b += panel(10, 10, 280, 170, 1, "Settings → Add-ons → Add-on store")
    b += f'<rect x="24" y="40" width="252" height="34" rx="4" fill="{PANEL}" stroke="{LINE}"/>' + t(34, 62, "🔍  mosquitto", 11, color=MUTED)
    b += f'<rect x="24" y="84" width="252" height="84" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
    b += f'<rect x="34" y="96" width="40" height="40" rx="6" fill="#3f51b5"/>' + t(54, 122, "M", 18, "middle", "#fff", 700)
    b += t(84, 110, "Mosquitto broker", 12, weight=600) + t(84, 126, "An Open Source MQTT broker", 9, color=MUTED)
    b += f'<rect x="84" y="138" width="72" height="22" rx="4" fill="{ACCENT}"/>' + t(120, 153, "INSTALL", 9, "middle", "#fff", 700)
    b += t(166, 148, "then Start;", 9, color=MUTED) + t(166, 160, "Start on boot: on", 9, color=MUTED)
    # panel 2: add user
    b += panel(300, 10, 280, 170, 2, "Settings → People → Users → Add user")
    yy = 44
    for lab, val in (("Display name", "Lite-Brite sign"), ("Username", "lite-brite"), ("Password", "••••••••••••")):
        b += t(314, yy + 6, lab, 9, color=MUTED) + f'<rect x="314" y="{yy + 10}" width="252" height="22" rx="3" fill="{PANEL}" stroke="{LINE}"/>' + t(322, yy + 25, val, 10, mono=True)
        yy += 38
    b += t(314, 164, "Administrator", 10) + f'<rect x="500" y="154" width="36" height="16" rx="8" fill="#666"/><circle cx="508" cy="162" r="6" fill="#ddd"/>' + t(548, 166, "off", 9, color=MUTED)
    # panel 3: integration discovered
    b += panel(590, 10, 280, 170, 3, "Settings → Devices & services")
    b += f'<rect x="604" y="44" width="252" height="70" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
    b += t(616, 64, "Discovered", 9, color=MUTED) + t(616, 82, "MQTT", 13, weight=700) + t(616, 98, "Mosquitto broker add-on", 9, color=MUTED)
    b += f'<rect x="770" y="76" width="76" height="22" rx="4" fill="{ACCENT}"/>' + t(808, 91, "CONFIGURE", 9, "middle", "#fff", 700)
    b += t(604, 136, "Accept the defaults. The integration logs in", 9, color=MUTED)
    b += t(604, 150, "with the add-on's internal account; the sign", 9, color=MUTED)
    b += t(604, 164, "uses the lite-brite user you just made.", 9, color=MUTED)
    return figure(b, 880, 190, "The three screens in Home Assistant, in order: install and start the broker, create the sign's login, accept the MQTT integration.", "Home Assistant broker setup screens")


S1 = step("s1", 1, "Set up the MQTT broker in Home Assistant", f"""
        {needs(["Home Assistant 2024.12 or newer", "an admin login", "10 minutes"])}
        <p>The sign never talks to Home Assistant directly. Both sides talk to an <b>MQTT broker</b>, a tiny message server that holds the latest message on each topic. That's what lets the sign sleep: Home Assistant drops a message on the broker whenever it likes, and the sign collects it when it next wakes. Set the broker up first, because the firmware needs its address and login in the next step.</p>
        {fig_ha_setup()}
        <h3>If you run Home Assistant OS or Supervised (the usual case)</h3>
        <ol>
          <li><b>Settings → Add-ons → Add-on store.</b> Search for <b>Mosquitto broker</b> (the official one, by Home Assistant). <b>Install</b> it, then on its page turn on <i>Start on boot</i> and <i>Watchdog</i>, and press <b>Start</b>. The log tab should end with <code>mosquitto version 2.x running</code>.</li>
          <li><b>Settings → People → Users → Add user.</b> Display name <i>Lite-Brite sign</i>, username <code>lite-brite</code>, a password you'll type once into the firmware. Leave <i>Administrator</i> off; turn <i>Can only log in from the local network</i> on. The Mosquitto add-on accepts any Home Assistant user as an MQTT login, so this is the sign's MQTT account. Don't reuse your own account: if you ever change your password the sign would go deaf.</li>
          <li><b>Settings → Devices &amp; services.</b> A card <b>Discovered: MQTT</b> appears within a minute of the broker starting. Press <b>Configure</b> and accept the defaults (host <code>core-mosquitto</code>, port 1883). If the card doesn't appear, press <b>Add integration</b>, pick <b>MQTT</b>, and enter those values plus the <code>lite-brite</code> login.</li>
          <li><b>Settings → System → Network.</b> Note Home Assistant's IPv4 address, for example <code>192.168.1.10</code>. The firmware wants the IP, not a name: a DNS or mDNS lookup adds up to a second to every wake, which is battery.</li>
          <li>Give Home Assistant a fixed address if it doesn't have one already: either a DHCP reservation in your router for its MAC address, or a static IP under <b>Settings → System → Network → IPv4 → Static</b>. If the address ever changes, every sign needs reflashing.</li>
        </ol>
        <h3>If you already run a broker</h3>
        <p>Any MQTT 3.1.1 broker works (Mosquitto on a Pi, EMQX, HiveMQ, the Unifi one). Create a user for the sign with read and write rights on <code>lite-brite/#</code> and <code>homeassistant/#</code>, and make sure Home Assistant's MQTT integration points at the same broker with discovery enabled (it is by default, prefix <code>homeassistant</code>). Retained messages must be allowed; the sign depends on them.</p>
        {check("Check", "Open <b>Settings → Devices &amp; services → MQTT → Configure</b>. Under <i>Publish a packet</i>, topic <code>lite-brite/test</code>, payload <code>hello</code>, tick <i>Retain</i>, press <b>Publish</b>. Under <i>Listen to a topic</i>, enter <code>lite-brite/#</code> and press <b>Start listening</b>: <code>hello</code> appears immediately, because the broker kept it. That is exactly the mechanism the sign uses. Clear it afterwards by publishing an empty retained payload to the same topic.")}
        {table(["Problem", "Fix"], [
            ["Add-on won't start, log says <i>address already in use</i>", "Another broker is on port 1883 (an old Mosquitto container, a Zigbee2MQTT bundle). Stop it or change its port."],
            ["<b>Discovered: MQTT</b> never appears", "The add-on isn't running, or the integration was set up before and removed. Add it by hand with host <code>core-mosquitto</code>."],
            ["Integration says <i>cannot connect</i>", "Wrong port, or a user whose <i>local network only</i> rule blocks the Docker network. The add-on's own internal account (the default when you accept the discovery) avoids this."],
            ["Later, the sign logs <code>MQTT connection failed</code>", "The <code>lite-brite</code> user's password, or the broker IP changed. See Step 2."],
        ])}
""")


# ---------------------------------------------------------------- step 2
def fig_xiao_buttons():
    b = xiao_top(60, 40, 1.0)
    b += t(310, 60, "B = boot button. Hold it, tap R, release it, and the chip waits for a new firmware", 10)
    b += t(310, 76, "instead of running the old one. Only needed if an upload fails.", 10)
    b += t(310, 104, "R = reset button. The sign stays awake and chatty on the serial port for a minute after", 10)
    b += t(310, 120, "every reset, which is how you read the log once it has started sleeping.", 10)
    b += t(310, 148, "Charge LED: on steady with USB and no battery (30 s, then off); blinking while charging;", 10)
    b += t(310, 164, "off when the battery is full.", 10)
    b += t(310, 192, "The 7 + 7 pins come as a loose header strip unless you bought the pre-soldered version.", 10)
    b += t(310, 208, "Solder them now: pins down, plastic on the underside, so the board plugs into a breadboard.", 10)
    return figure(b, 900, 240, "Where things are on the XIAO ESP32-S3, USB-C to the left, top side up.", "XIAO ESP32-S3 top view with buttons and LEDs")


S2 = step("s2", 2, "Install PlatformIO and flash the firmware", f"""
        {needs(["XIAO ESP32-S3 with its headers soldered on", "USB-C data cable", "a computer", "the broker IP and login from Step 1", "30-45 minutes the first time"])}
        <p>Flash the bare board before you wire anything. If the sign reaches Home Assistant now, then every later problem is wiring, and you can see the firmware's own log while you build.</p>
        {fig_xiao_buttons()}
        <h3>2a. Solder the headers (skip if pre-soldered)</h3>
        <p>Push the two 7-pin header strips into a breadboard first, long pins down, so they stand perfectly straight. Set the XIAO on top, short pins through its holes, components up. Solder one pin at each corner, check the board sits flat on the plastic spacers, then solder the rest. Iron at 320-350 °C, 2 seconds per joint, a little solder; each joint should be a small shiny cone that wets both the pad and the pin.</p>
        <h3>2b. Install PlatformIO</h3>
        <ol>
          <li>Install <a href="https://code.visualstudio.com/">VS Code</a>.</li>
          <li>In VS Code open the Extensions panel (Ctrl+Shift+X), search <b>PlatformIO IDE</b>, install it. Wait for the "PlatformIO installed" notice (it installs its own Python and toolchains, 2-5 minutes) and restart VS Code when asked.</li>
          <li>Prefer a terminal? <code>pip install platformio</code> gives you the <code>pio</code> command instead; everything below works the same.</li>
        </ol>
        <p><b>Windows:</b> no driver is needed; the XIAO's USB is built into the chip and shows up as "USB Serial Device (COMx)". <b>macOS:</b> nothing to install. <b>Linux:</b> add yourself to the <code>dialout</code> group (<code>sudo usermod -aG dialout $USER</code>, then log out and in), or install PlatformIO's udev rules.</p>
        <h3>2c. Get the code and enter your details</h3>
<pre><code>git clone https://github.com/brewer-michael/lite-brite.git
cd lite-brite/firmware
cp include/secrets.example.h include/secrets.h      # Windows: copy include\\secrets.example.h include\\secrets.h</code></pre>
        <p>Open <code>firmware/include/secrets.h</code> in VS Code (File → Open Folder on the <code>firmware</code> folder also lets PlatformIO see the project) and fill in every line:</p>
<pre><code>#define LB_WIFI_SSID     "your-wifi-name"        // 2.4 GHz network. The ESP32 cannot join a 5 GHz-only network.
#define LB_WIFI_PASSWORD "your-wifi-password"
#define LB_MQTT_HOST     "192.168.1.10"          // Home Assistant's IP from Step 1. An IP, not a name.
#define LB_MQTT_PORT     1883
#define LB_MQTT_USER     "lite-brite"            // the user you created
#define LB_MQTT_PASSWORD "the-password-you-chose"
#define LB_OTA_PASSWORD  "pick-something"        // for Wi-Fi updates later (Step 18)

// Optional but worth it: a fixed address makes every wake 0.5-2 s shorter.
// Pick one outside your router's DHCP range.
#define LB_STATIC_IP "192.168.1.60"
#define LB_GATEWAY   "192.168.1.1"
#define LB_SUBNET    "255.255.255.0"
#define LB_DNS       "192.168.1.1"</code></pre>
        <p>This file is listed in <code>.gitignore</code>, so your passwords never end up in a commit. If you have a combined 2.4/5 GHz network with one name, that's fine: the chip picks the 2.4 GHz side.</p>
        <h3>2d. Build and upload</h3>
        <p>Plug the XIAO in. Then either press the <b>→ (Upload)</b> button in VS Code's bottom toolbar, or in the terminal:</p>
<pre><code>pio run -t upload</code></pre>
        <p>The first run downloads the ESP32 toolchain (about 1 GB) and compiles everything, 3-10 minutes. Later builds take 10-30 seconds. The upload finds the port by itself and ends with <code>Hash of data verified</code> and <code>Hard resetting via RTS pin</code>.</p>
        <h3>2e. Watch it come up</h3>
        <p>Press the <b>🔌 (Serial Monitor)</b> button, or <code>pio device monitor</code>. Press the XIAO's <b>R</b> button and read:</p>
<pre><code>[   312] lite-brite 0.1.0: wake=power_on #1 battery=0mV (unknown) usb=0   ← no battery yet, that's expected
[  2150] Wi-Fi up in 1800ms, rssi -58                                     ← joined your network; -50 is great, -80 is poor
[  2410] MQTT connected                                                   ← logged in to the broker
[  2930] synced: 0 message(s) waiting                                     ← collected everything retained on the broker
[  2931] published Home Assistant discovery                               ← told Home Assistant what it is
[ 61200] sleeping 3600s (motion wake on), awake for 61200ms               ← a minute later: deep sleep until the hourly check-in</code></pre>
        {check("Check", "In Home Assistant, <b>Settings → Devices &amp; services → MQTT</b> shows <b>1 device</b>. Open it: <b>Entryway sign</b>, with Battery, Motion, Message, settings sliders and, under Diagnostic, <b>Awake</b> turned on. When the log says <code>sleeping</code>, the USB serial port disappears from your computer (the chip is off); <b>Awake</b> turns off within a few seconds. Press <b>R</b> to wake it again.")}
        {table(["Problem", "Fix"], [
            ["<i>Could not open port</i> / no port found", "Charge-only cable (very common with phone cables): try another. Then put the chip in bootloader mode by hand: hold <b>B</b>, tap <b>R</b>, release <b>B</b>, upload again."],
            ["Upload reaches <i>Connecting....____</i> and times out", "Same bootloader trick. On Linux, the <code>dialout</code> group."],
            ["<code>Wi-Fi connection failed</code> repeating", "SSID or password typo (they're case-sensitive); 5 GHz-only network; the board is in a metal box or far from the router. The log's <code>rssi</code> tells you signal strength."],
            ["<code>MQTT connection failed</code>", "Broker IP (ping it from the computer), the <code>lite-brite</code> password, port 1883 open, broker running. The add-on's log shows <i>Client ... disconnected, not authorised</i> for a wrong password."],
            ["Wi-Fi and MQTT up, no device in Home Assistant", "MQTT integration not installed, or discovery turned off (MQTT → Configure → <i>Enable discovery</i>). Press <b>R</b>: the sign re-publishes discovery on every wake."],
            ["<code>secrets.h is missing</code> warning in the build", "You skipped 2c. The build used placeholders; the sign can't join anything."],
        ])}
""")


# ---------------------------------------------------------------- step 3
def fig_xiao_bottom():
    b = ""
    # underside outline, USB to the left, as if flipped over top-to-bottom
    b += f'<rect x="60" y="40" width="210" height="178" rx="14" fill="#1a1a1a" stroke="#444"/>'
    b += f'<rect x="36" y="102" width="40" height="54" rx="8" fill="#9aa0a8" stroke="#666"/>' + t(56, 94, "USB-C", 9, "middle", MUTED)
    # battery pads
    b += f'<rect x="88" y="78" width="26" height="26" rx="3" fill="#d9c27a" stroke="#8a7a3a"/>' + t(101, 96, "+", 16, "middle", "#1a1a1a", 700)
    b += f'<rect x="88" y="150" width="26" height="26" rx="3" fill="#d9c27a" stroke="#8a7a3a"/>' + t(101, 168, "−", 16, "middle", "#1a1a1a", 700)
    # other pads on the back (test points), small
    for i in range(5):
        b += f'<rect x="{150 + i * 20}" y="122" width="10" height="10" fill="#555"/>'
    b += t(200, 150, "other test pads: leave alone", 8, "middle", "#888")
    b += t(165, 232, "underside, flipped over, USB-C to the left", 9, "middle", MUTED)
    # row of header pins at top/bottom
    for i in range(7):
        px = 104 + i * 25.4
        b += f'<circle cx="{px}" cy="52" r="5" fill="#d9c27a" stroke="#8a7a3a"/><circle cx="{px}" cy="206" r="5" fill="#d9c27a" stroke="#8a7a3a"/>'
    b += t(295, 92, "BAT+  (the pad farther from the USB port)", 10, weight=600)
    b += t(295, 170, "BAT−  (the pad nearest the USB port)", 10, weight=600)
    # wires
    b += f'<path d="M114 91 C 180 60, 260 60, 300 102" fill="none" stroke="{RED}" stroke-width="3"/>'
    b += f'<path d="M114 165 C 180 196, 260 196, 300 154" fill="none" stroke="{BLK}" stroke-width="3"/>'
    b += f'<path d="M114 86 C 150 30, 230 30, 300 60" fill="none" stroke="{RED}" stroke-width="2"/>'
    b += f'<path d="M114 170 C 150 226, 230 226, 300 196" fill="none" stroke="{BLK}" stroke-width="2"/>'
    b += f'<rect x="300" y="94" width="34" height="18" rx="3" fill="#f3f3f3" stroke="#999"/>' + t(317, 106, "JST", 8, "middle", "#333")
    b += f'<rect x="300" y="146" width="34" height="18" rx="3" fill="#f3f3f3" stroke="#999"/>' + t(317, 158, "JST", 8, "middle", "#333")
    b += t(340, 108, "pigtail → battery plug", 9, color=MUTED)
    b += t(340, 176, "pigtail (one cable, drawn as two)", 9, color=MUTED)
    b += t(340, 62, "22 AWG tap, red → breadboard BAT+ rail", 9, color=MUTED)
    b += t(340, 198, "22 AWG tap, black → breadboard GND rail", 9, color=MUTED)
    # sequence panels
    b += panel(600, 30, 280, 200, None, "Order of work")
    b += lines(614, 60, ["1  Tin both pads: touch the iron to the pad,", "    feed a little solder, lift. 2 seconds each.",
                         "2  Tin the four wire ends (strip 3 mm).", "3  Red pigtail wire onto +, black onto −:",
                         "    press the tinned wire onto the tinned pad,", "    touch the iron for 1-2 s, hold still 3 s.",
                         "4  Red tap onto + beside the first wire,", "    black tap onto −.",
                         "5  Tug test each wire. Then a blob of hot glue", "    over all four joints as strain relief."], 9.5, 13.5)
    return figure(b, 900, 240, "The battery pads are on the underside at the USB-C end. Two wires go on each pad: the JST pigtail that the battery plugs into, and a solid-core tap that feeds the breadboard rails (the XIAO's header has no battery pin).", "XIAO underside with battery pads and wires")


def fig_polarity():
    b = ""
    b += panel(10, 10, 420, 200, 1, "Measure the battery's plug before anything is connected")
    b += f'<rect x="40" y="90" width="60" height="50" rx="6" fill="#2f6fb5" stroke="#1b3f6b"/>' + t(70, 120, "pack", 10, "middle", "#fff")
    b += f'<path d="M100 105 H150" stroke="{RED}" stroke-width="3"/><path d="M100 125 H150" stroke="{BLK}" stroke-width="3"/>'
    b += f'<rect x="150" y="96" width="26" height="38" rx="3" fill="#f3f3f3" stroke="#999"/>'
    b += f'<rect x="156" y="102" width="6" height="8" fill="#c9a94a"/><rect x="156" y="120" width="6" height="8" fill="#c9a94a"/>'
    b += meter(290, 70, "3.92", "V⎓", 120)
    b += probe(312, 136, 160, 106, RED) + probe(388, 136, 160, 124, BLK)
    b += lines(30, 166, ["Red probe on the contact that lines up with the pigtail's red wire,", "black on the other. Positive 3.5-4.2 V: polarity matches.", "Negative: the plug is wired the other way round."], 9, 13)
    b += panel(440, 10, 440, 200, 2, "If it reads negative: swap the two crimp contacts")
    b += f'<rect x="470" y="60" width="60" height="40" rx="3" fill="#f3f3f3" stroke="#999"/>'
    b += f'<rect x="478" y="66" width="8" height="10" fill="#c9a94a"/><rect x="478" y="84" width="8" height="10" fill="#c9a94a"/>'
    b += f'<path d="M470 71 H440" stroke="{RED}" stroke-width="3"/><path d="M470 89 H440" stroke="{BLK}" stroke-width="3"/>'
    b += f'<path d="M520 60 L560 40" stroke="{FG}" stroke-width="1.5"/>' + t(562, 38, "lift the plastic latch tab over each", 9)
    b += t(562, 52, "contact with a craft knife, 0.5 mm", 9)
    b += arrow(540, 120, 600, 120, FG) + t(610, 124, "pull the contact and wire out", 9)
    b += t(610, 138, "from the back, swap the two,", 9)
    b += t(610, 152, "push back in until they click.", 9)
    b += t(470, 180, "Alternative: solder the pigtail onto the XIAO the other way round", 9, color=MUTED)
    b += t(470, 194, "(black on +, red on −) and mark it clearly. Swapping the contacts is cleaner.", 9, color=MUTED)
    return figure(b, 900, 220, "Vendors wire JST-PH battery plugs both ways round. A backwards battery kills the XIAO's charger instantly, so this one-minute check is not optional.", "Battery polarity check with a multimeter")


S3 = step("s3", 3, "Solder the battery socket onto the XIAO", f"""
        {needs(["XIAO (flashed)", "JST-PH 2-pin pigtail (BOM #5)", "two 8 cm pieces of 22 AWG solid wire, red and black", "the battery pack", "soldering iron, multimeter, hot glue"])}
        <p>The XIAO has a lithium charger built in, but its battery connection is two bare solder pads on the underside rather than a socket. You'll solder a JST-PH pigtail to them so the battery plugs in, and a second pair of wires that carry the battery to the breadboard, because none of the XIAO's header pins carries the battery voltage (the 5V pin is USB only, and is dead on battery).</p>
        {fig_xiao_bottom()}
        <ol>
          <li>Unplug USB. Flip the XIAO over, USB-C to the left. The two big pads at the USB end are the battery pads. The one <b>nearest the USB port is negative (−)</b>; the other is positive (+). They're also marked on the silkscreen.</li>
          <li>Hold the board down with tape or a helping-hand clip. Iron at 330 °C. Tin each pad: iron on the pad, feed solder until a small dome forms, lift. The pad is a big copper area and sinks heat, so hold the iron on it 2-3 seconds before feeding solder.</li>
          <li>Strip 3 mm from the pigtail's red and black wires and from the two 22 AWG tap wires; tin all four ends.</li>
          <li>Lay the red pigtail wire on the + pad, pointing away from the board. Touch the iron to wire and pad together; the two solder blobs merge. Hold the wire still for three seconds while it sets. Repeat black on −.</li>
          <li>Add the red tap beside the red pigtail wire on +, and the black tap on −. Two wires on one pad is normal; just re-melt the dome and lay the second wire in.</li>
          <li>Tug each wire gently. If any moves, re-flow it. Then put a pea of hot glue over all four joints and the first centimeter of wire. Hot glue is the strain relief; pads torn off the board are the number-one way XIAOs die.</li>
        </ol>
        {fig_polarity()}
        {warn("Polarity, every time", "Measure the pack's plug as shown, with nothing else connected. Only plug it into the pigtail when the reading is <b>positive</b> on the red side. A reversed pack destroys the XIAO's charger and may take the chip with it. The Adafruit packs in the BOM match the Adafruit pigtail, but check anyway: one swapped batch is all it takes.")}
        {check("Check", "Plug the battery in. Measure the two tap wires: 3.5 to 4.2 V, red positive. Plug in USB as well: the XIAO's charge LED starts blinking (charging) or stays off (already full). Press <b>R</b> and look at the serial log: the first line now says <code>battery=3900mV (ok)</code> instead of <code>0mV</code>: the firmware reads the battery through the divider you'll add in Step 7, so it's reading a floating pin now, and the number is meaningless until then. Unplug USB: the board keeps running from the battery (the <b>Awake</b> sensor stays on in Home Assistant for the usual minute).")}
        {table(["Problem", "Fix"], [
            ["Solder won't stick to the pad", "Pad not hot enough. Clean the tip, add flux, hold the iron on the pad longer before feeding solder."],
            ["A pad lifted off the board", "Scrape the solder mask next to it to expose the trace and solder the wire to that, or, for −, use any GND pin instead. For a lifted + pad the board is best replaced."],
            ["Battery plugged in, nothing happens, no charge LED with USB", "Reversed polarity (see above) or a dead pack (measure it: under 3.0 V means its protection circuit has tripped; charge it on the external charger first)."],
        ])}
""")


# ---------------------------------------------------------------- step 4
def fig_sot23_id():
    b = ""
    b += panel(10, 10, 300, 230, None, "The part, 6× life size")
    b += sot23(110, 80, 3.0)
    b += t(118, 182, "1", 11, "middle", weight=700) + t(179, 182, "2", 11, "middle", weight=700) + t(155, 54, "3", 11, "middle", weight=700)
    b += t(118, 196, "G", 10, "middle", MUTED) + t(179, 196, "S", 10, "middle", MUTED) + t(155, 42, "D", 10, "middle", MUTED)
    b += t(236, 120, "A19T", 10, "start", MUTED) + t(236, 134, "is the marking", 9, "start", MUTED)
    b += t(236, 148, "code AOS puts", 9, "start", MUTED) + t(236, 162, "on the AO3401A", 9, "start", MUTED)
    b += t(24, 218, "Marking readable, single leg up:", 9) + t(24, 231, "1 bottom-left, 2 bottom-right, 3 top.", 9)
    b += panel(320, 10, 280, 230, None, "The breakout, from the top")
    b += f'<rect x="380" y="56" width="150" height="110" rx="6" fill="#2a3b8f" stroke="#111"/>'
    b += f'<rect x="438" y="88" width="14" height="10" fill="#c9a94a"/><rect x="438" y="110" width="14" height="10" fill="#c9a94a"/><rect x="458" y="99" width="14" height="10" fill="#c9a94a"/>'
    b += f'<rect x="420" y="86" width="50" height="40" fill="none" stroke="#aaa" stroke-dasharray="3 2"/>'
    b += t(430, 80, "1", 8, "middle", "#fff") + t(430, 134, "2", 8, "middle", "#fff") + t(482, 104, "3", 8, "middle", "#fff")
    for i, lab in enumerate(("1", "2", "3")):
        b += f'<circle cx="{404 + i * 51}" cy="150" r="5" fill="#d9c27a" stroke="#8a7a3a"/>' + t(404 + i * 51, 182, lab, 9, "middle")
    b += f'<circle cx="396" cy="66" r="3" fill="#fff"/>' + t(404, 70, "pin-1 dot", 8, "start", "#fff")
    b += t(334, 206, "Three pads, each traced to a 0.1 in hole below.", 9)
    b += t(334, 220, "Match the chip's pin 1 to the pad marked 1.", 9)
    b += panel(610, 10, 270, 230, None, "Why it exists")
    b += lines(624, 40, ["The AO3401A is the switch that connects", "the LED panel to the battery. It has to",
                         "turn fully on with only the battery's", "3.3-4.2 V on its gate, which rules out",
                         "every through-hole P-channel MOSFET", "still in production. SOT-23 parts do it",
                         "easily; the breakout just gives it legs", "a breadboard can take.",
                         "", "Get the 3-pin kind of adapter (pins in", "one row). A 6-pin adapter also works:",
                         "run three short wires from it instead", "of plugging it in."], 9.5, 13.5)
    return figure(b, 890, 250, "Identify the pins before you solder: the marking must be readable with the single leg pointing up. Pin 1 is Gate, 2 Source, 3 Drain. The breakout's pad 1 is marked with a dot or a 1.", "AO3401A pinout and SOT-23 breakout")


def fig_sot23_solder():
    b = ""
    for i, (title, body) in enumerate((
        ("Tin pad 1", ["Clean the tip. Touch pad 1", "for one second, feed the", "tiniest amount of solder:", "a low dome, not a ball."]),
        ("Place the part", ["Tweezers on the body, marking", "up, single leg away from pads", "1-2. Rest legs 1-2 on their pads.", "Re-melt pad 1; it grabs leg 1."]),
        ("Check, then pins 2 and 3", ["Legs 2 and 3 centered on their", "pads? If not, re-melt pad 1 and", "nudge. Then touch each other", "leg with the iron + a dab of solder."]),
        ("Headers and labels", ["Three header pins from a strip", "into the holes, long legs down,", "solder from the top. Write", "G S D next to holes 1 2 3."]),
    )):
        x = 10 + i * 220
        b += panel(x, 10, 210, 220, i + 1, title)
        # mini drawing
        b += f'<rect x="{x + 50}" y="{70}" width="110" height="70" rx="5" fill="#2a3b8f" stroke="#111"/>'
        pads = [(x + 86, 92), (x + 86, 112), (x + 108, 102)]
        for j, (px, py) in enumerate(pads):
            b += f'<rect x="{px}" y="{py}" width="12" height="9" fill="#c9a94a"/>'
        if i == 0:
            b += f'<ellipse cx="{x + 92}" cy="96" rx="7" ry="5" fill="#ccc"/>'
            b += f'<path d="M{x + 110} 60 L{x + 96} 94" stroke="#777" stroke-width="4"/><path d="M{x + 110} 60 L{x + 130} 40" stroke="#333" stroke-width="7"/>'
        if i >= 1:
            b += f'<rect x="{x + 92}" y="{88}" width="22" height="26" rx="2" fill="#151515" stroke="#444"/>' + t(x + 103, 104, "A19T", 6, "middle", "#ddd", mono=True)
        if i == 1:
            b += f'<path d="M{x + 130} 40 L{x + 112} 86" stroke="#999" stroke-width="2"/><path d="M{x + 136} 40 L{x + 118} 86" stroke="#999" stroke-width="2"/>'
            b += t(x + 150, 44, "tweezers", 8, "start", MUTED)
        if i == 2:
            b += f'<path d="M{x + 60} 150 L{x + 90} 118" stroke="#777" stroke-width="4"/>' + t(x + 56, 164, "iron", 8)
            b += f'<ellipse cx="{x + 114}" cy="104" rx="5" ry="4" fill="#ccc"/>'
        if i == 3:
            for j in range(3):
                b += f'<rect x="{x + 70 + j * 30}" y="140" width="4" height="34" fill="#aaa"/>'
            b += t(x + 72, 190, "G", 9, "middle") + t(x + 102, 190, "S", 9, "middle") + t(x + 132, 190, "D", 9, "middle")
        b += lines(x + 12, 160 if i != 3 else 204, body, 9, 12.5) if i != 3 else lines(x + 12, 204, body[:2], 9, 12.5)
    return figure(b, 900, 240, "Soldering a SOT-23 by hand: one tinned pad holds the part while you do the other two legs. Use flux; it makes the solder flow onto a leg you can barely see.", "Four-panel soldering sequence for the SOT-23 breakout")


def fig_diode_test():
    b = ""
    b += panel(10, 10, 430, 170, None, "Body diode: red on D, black on S")
    b += f'<rect x="60" y="60" width="90" height="60" rx="5" fill="#2a3b8f" stroke="#111"/>'
    for j, lab in enumerate("GSD"):
        b += f'<rect x="{80 + j * 25}" y="120" width="4" height="26" fill="#aaa"/>' + t(82 + j * 25, 160, lab, 9, "middle")
    b += meter(250, 50, "0.68", "⏵|", 130)
    b += probe(272, 116, 132, 120, RED) + probe(358, 116, 107, 120, BLK)
    b += t(24, 166, "0.5 to 0.8 V: the body diode conducts from D to S.", 9) + t(24, 178, "Reverse the probes: OL.", 9)
    b += panel(450, 10, 430, 170, None, "Gate: red on G, black on S, then swapped")
    b += f'<rect x="500" y="60" width="90" height="60" rx="5" fill="#2a3b8f" stroke="#111"/>'
    for j, lab in enumerate("GSD"):
        b += f'<rect x="{520 + j * 25}" y="120" width="4" height="26" fill="#aaa"/>' + t(522 + j * 25, 160, lab, 9, "middle")
    b += meter(690, 50, "OL", "⏵|", 130)
    b += probe(712, 116, 522, 120, RED) + probe(798, 116, 547, 120, BLK)
    b += t(464, 166, "OL both ways between G and S, and between G and D.", 9) + t(464, 178, "Anything else is a solder bridge.", 9)
    return figure(b, 890, 190, "A 30-second test on the meter's diode setting proves the part is alive and oriented right before it goes anywhere near the battery.", "Multimeter diode test of the AO3401A breakout")


S4 = step("s4", 4, "Make the P-MOSFET breakout", f"""
        {needs(["AO3401A, 2 of them (BOM #6)", "SOT-23 breakout board (BOM #7)", "3 header pins from a strip", "fine-tip iron, thin solder, flux pen, tweezers", "multimeter with a diode setting", "a magnifier or your phone's camera zoomed in"])}
        <p>This is the one surface-mount part in the build, and the step people worry about. It's easier than it looks: the technique is to glue the part down with one tinned pad, then solder the other two legs. The whole thing takes five minutes once the first attempt has taught your hands the scale. Make two; the second one is your spare and will take you ninety seconds.</p>
        {fig_sot23_id()}
        <h3>Identify the pins</h3>
        <p>Hold the part with the printed marking (<code>A19T</code>) readable and the single leg pointing up. Pin 1 is bottom-left, pin 2 bottom-right, pin 3 the single one on top. For the AO3401A that is <b>1 = Gate, 2 = Source, 3 = Drain</b>. The breakout board's pad 1 has a dot or a printed 1; its three header holes are in the same order. If the marking has worn off, the body-diode test below still tells you which leg is which: the diode conducts from D to S, so the leg that reads 0.6 V against both others with the red probe on it is D.</p>
        {fig_sot23_solder()}
        <h3>Solder it</h3>
        <ol>
          <li>Tape the breakout to the bench, pads up. Draw flux over the three pads with the flux pen. Iron at 320 °C with a fine conical or small chisel tip; thin solder (0.5 mm or less).</li>
          <li><b>Tin pad 1 only.</b> Touch the iron to the pad, feed about 1 mm of solder, lift. You want a low dome.</li>
          <li>Pick the part up by its body with tweezers, marking up, and set it on the footprint with legs 1 and 2 over pads 1 and 2 and leg 3 over pad 3. Hold it there with the tweezers, re-melt pad 1 with the iron, and let the solder flow onto leg 1. Lift the iron, count three, let go. Look from the side: the body should sit flat and all three legs should be centered on their pads. If not, re-melt pad 1 and nudge it.</li>
          <li>Solder legs 2 and 3: touch the iron to the leg and pad together for one second, feed a touch of solder, lift. The flux pulls the solder onto the leg. A fillet that wets both the leg and the pad is right; a round ball sitting on top is not (re-flow with more flux).</li>
          <li>Look for bridges between legs 1 and 2 (the close pair). A bridge looks like a dull solder web between them. Clear it by adding flux and dragging the clean iron tip along the gap, or wick it with solder braid.</li>
          <li>Break three pins off a header strip, push them into the breakout's three holes from the bottom (long legs down, so the plastic spacer is under the board), and solder them from the top.</li>
          <li>Write <b>G S D</b> on the board next to holes 1, 2, 3 with a fine permanent marker. You'll be reading this label in Step 8 and again in Step 12.</li>
        </ol>
        {fig_diode_test()}
        {check("Check with the meter", "Diode setting. <b>Red on D, black on S: 0.5-0.8 V.</b> Swap: <b>OL</b>. Red on G, black on S: OL; swapped: OL. Red on G, black on D: OL; swapped: OL. Six readings, four of them OL, two of them the body diode. Any reading near 0.0 V is a solder bridge; a diode reading in the wrong pair means the part is rotated. Then do the same on the spare.")}
        {table(["Problem", "Fix"], [
            ["The part jumps away when the solder melts (tombstoning)", "Too much solder on pad 1 pulling it up. Wick some off, re-tin low, try again with the tweezers holding the body down."],
            ["Solder balls on the legs instead of fillets", "No flux, or the iron is too cool. Flux the joint and re-touch it."],
            ["0.0 V between G and S", "Bridge between legs 1 and 2. Flux and drag the tip through the gap."],
            ["Diode reading between G and D", "The part is rotated 180°: D is where G should be. Remove it (heat both pads alternately while lifting with tweezers), clean the pads with braid, start over with the spare."],
            ["Everything reads OL including D-S", "Dead part (overheated) or leg 3 not soldered. Re-flow leg 3; if still OL, use the spare."],
        ])}
""")
