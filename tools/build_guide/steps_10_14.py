"""Steps 10-14: battery test, Home Assistant scripts, perfboard, harness, printing."""
from . import boards as B
from .figures import t, lines, panel, arrow, callout, meter, probe, figure, table, check, warn, step, needs, FG, MUTED, ACCENT, LINE, CODE, PANEL, RED, BLK, GRN, BLU, ORG


# ---------------------------------------------------------------- step 10
def fig_sleep_current():
    b = ""
    b += panel(10, 10, 560, 230, None, "Meter in series with the battery's red lead, with a bypass for the wake-up")
    b += f'<rect x="40" y="90" width="70" height="60" rx="6" fill="#2f6fb5" stroke="#1b3f6b"/>' + t(75, 124, "battery", 10, "middle", "#fff")
    b += f'<path d="M110 105 H160" stroke="{RED}" stroke-width="3"/><path d="M110 135 H300 V160 H420" stroke="{BLK}" stroke-width="3"/>'
    b += meter(200, 40, "0.041", "mA", 120)
    b += f'<path d="M160 105 Q180 120 222 108" stroke="{RED}" stroke-width="3" fill="none"/><path d="M298 108 Q320 120 360 105" stroke="{RED}" stroke-width="3" fill="none"/>'
    b += f'<path d="M360 105 H420" stroke="{RED}" stroke-width="3"/>'
    b += f'<rect x="420" y="85" width="120" height="90" rx="6" fill="{CODE}" stroke="{LINE}"/>' + t(480, 125, "sign", 11, "middle", weight=600) + t(480, 142, "(XIAO pigtail)", 9, "middle", MUTED)
    # bypass
    b += f'<path d="M160 105 Q260 10 360 105" stroke="{ORG}" stroke-width="2.4" fill="none" stroke-dasharray="6 4"/>'
    b += lines(24, 190, ["Dashed: the bypass jumper, in place while the sign wakes, pulled out once it sleeps.",
                         "Cut the XIAO pigtail's red wire; meter mA/µA jack to the battery side, COM to the XIAO side.",
                         "The bypass matters: on the µA range the meter's own resistance drops volts at 150 mA and the chip resets.",
                         "No µA meter? A USB power meter on the XIAO's USB with the battery unplugged reads it, less precisely."], 8.6, 12.5)
    b += panel(580, 10, 300, 230, None, "What to expect")
    b += lines(594, 40, ["Asleep:            35-60 µA", "Waking, Wi-Fi:     100-150 mA, 1-2 s", "Listening (awake):  25-35 mA",
                          "Showing a message: 300-600 mA", "", "Per 30 s message:  ~4.5 mAh", "Per empty walk-by: ~0.2 mAh",
                          "Hourly check-in:   ~0.1 mAh", "", "6600 mAh pack, 30 walk-bys and", "2 messages a day: about 8 months.",
                          "3000 mAh: about 4 months."], 9.5, 14, mono=True)
    return figure(b, 890, 250, "Measuring the sleep current is the one test that tells you the battery design actually works.", "Sleep current measurement setup")


S10 = step("s10", 10, "Run it on the battery and measure the sleep current", f"""
        {needs(["the finished breadboard", "the battery", "a multimeter with a µA or 0.1 mA range (or a USB power meter)", "three alligator leads", "wire cutters"])}
        <p>Everything so far ran with USB plugged in. Now the sign has to prove it can live on the battery: wake when someone walks past, show a message, and go back to a sleep current so low the battery lasts months. This step measures that number. If you don't have a meter that reads microamps, do the first half and skip the measurement; Home Assistant's battery graph over a week tells the same story more slowly.</p>
        <h3>On battery</h3>
        <ol>
          <li>Unplug USB. The XIAO keeps running from the pack. There's no serial log now; the device page in Home Assistant is your window.</li>
          <li>Press <b>R</b>. Within 5 seconds <b>Awake</b> turns on and <b>Battery voltage</b> updates. Press <b>Show test message</b>: the panel plays it from battery power. Watch the first LED while it does: no flicker means the data line is happy at battery voltage.</li>
          <li>Wait a minute. <b>Awake</b> turns off: the sign is in deep sleep. Wave at the PIR: <b>Awake</b> comes back within 3 seconds and <b>Last wake reason</b> says <i>motion</i>.</li>
        </ol>
        {fig_sleep_current()}
        <h3>Measure the sleep current</h3>
        <ol>
          <li>Unplug the battery. Cut the <b>red</b> wire of the XIAO's pigtail halfway along and strip 5 mm from each cut end. (Step 13 solders the power switch into this very cut, so nothing is wasted.)</li>
          <li>Clip the meter across the cut with two alligator leads: the meter's <b>mA/µA</b> jack to the battery-side end, <b>COM</b> to the XIAO-side end. Clip a third alligator lead directly from one cut end to the other: that's the <b>bypass</b>, and it stays on for now.</li>
          <li>Meter on its <b>mA</b> range (not µA yet). Plug the battery in, press <b>R</b>, let the sign connect and go to sleep (watch <b>Awake</b> in Home Assistant: on, then off after a minute).</li>
          <li>Once asleep, unclip the bypass. The meter now carries only the sleep current. Switch to the <b>µA</b> range if your meter has one. Read it.</li>
          <li>Before the next wake (don't wave!), clip the bypass back on. Waking through a meter on the µA range drops too much voltage and the chip resets in a loop.</li>
        </ol>
        {check("Check", "Asleep: <b>35 to 60 µA</b>. That's the XIAO (14 µA), the PIR (15 µA), the divider (5 µA) and the switch's leakage. A 6600 mAh pack at 50 µA would take 15 years to drain by sleep alone; the wakes are what cost.")}
        {table(["Reading", "Meaning"], [
            ["0.2-1 mA", "Something is held awake: the <b>Stay awake</b> switch in Home Assistant is on, or the PIR output is stuck high (<b>Motion</b> shows on). Or the 100 kΩ pull-down at g23-g27 is missing and the 2N7000 gate floats."],
            ["5-30 mA", "The XIAO isn't sleeping: check <b>Awake</b>. If it's off and the current is still this high, the AM312 is a 5 V module with a regulator (wrong part) or a HC-SR501."],
            ["150-250 mA", "The panel is powered while dark: the switch. LED+ rail should read 0 V."],
            ["Meter reads 0 and the sign reboots repeatedly", "You're waking through the µA range. Bypass during wakes."],
        ])}
""")


# ---------------------------------------------------------------- step 11
def fig_ha_action():
    b = ""
    b += panel(10, 10, 420, 250, 1, "Config folder")
    b += lines(30, 44, ["config/", "├── configuration.yaml      ← add the packages line", "├── automations.yaml", "├── packages/               ← create this folder",
                         "│   └── lite_brite.yaml     ← copy from the repo", "└── ..."], 10, 16, mono=True)
    b += f'<rect x="30" y="150" width="380" height="60" rx="4" fill="{PANEL}" stroke="{LINE}"/>'
    b += lines(40, 170, ["homeassistant:", "  packages: !include_dir_named packages"], 10, 16, mono=True)
    b += t(30, 230, "Then Developer tools → YAML → Check configuration:", 8.5, color=MUTED) + t(30, 242, "Configuration will not prevent Home Assistant from starting.", 8.5, color=MUTED)
    b += panel(440, 10, 440, 250, 2, "Developer tools → Actions → Lite-Brite: show a message")
    yy = 44
    for lab, val in (("Message", "Welcome home! :key: Keys away first :smile:"), ("Slot", "keys"), ("Color", "orange"), ("Effect", "Flash (grabs attention)"), ("Expires after", "30 min")):
        b += t(454, yy + 6, lab, 9, color=MUTED) + f'<rect x="454" y="{yy + 10}" width="412" height="22" rx="3" fill="{PANEL}" stroke="{LINE}"/>' + t(462, yy + 25, val, 10, mono=True)
        yy += 38
    b += f'<rect x="454" y="{yy + 6}" width="110" height="24" rx="4" fill="{ACCENT}"/>' + t(509, yy + 22, "PERFORM ACTION", 9, "middle", "#fff", 700)
    return figure(b, 890, 270, "Installing the package and running the show-message action by hand.", "Home Assistant package install and action form")


S11 = step("s11", 11, "Install the Home Assistant scripts and run the delivery test", f"""
        {needs(["access to Home Assistant's config folder (File editor add-on, Studio Code Server add-on, or Samba)", "the repo's homeassistant/packages/lite_brite.yaml"])}
        <p>Right now the sign only knows raw MQTT. The package from the repo gives Home Assistant two scripts, <b>Lite-Brite: show a message</b> and <b>Lite-Brite: clear a message</b>, with plain fields (message, color, effect, how long, expiry) that any automation can fill in. Under the hood they publish the JSON the sign expects, retained, to <code>lite-brite/entryway/msg/&lt;slot&gt;</code>.</p>
        {fig_ha_action()}
        <ol>
          <li>In your Home Assistant config folder (the one with <code>configuration.yaml</code>), create a folder <code>packages</code> if it isn't there.</li>
          <li>Copy <code>homeassistant/packages/lite_brite.yaml</code> from the repo into it. With the File editor add-on: open it in the browser, <i>Upload file</i>, then move it; with Samba: drag it over.</li>
          <li>Open <code>configuration.yaml</code> and make sure these two lines exist (add them at the top level if not):
<pre><code>homeassistant:
  packages: !include_dir_named packages</code></pre>
            If you already have a <code>homeassistant:</code> block, add just the <code>packages:</code> line inside it.</li>
          <li><b>Developer tools → YAML → Check configuration.</b> Green. Then <b>Restart</b> (the full restart, not a quick reload: scripts from packages load at startup).</li>
          <li>After the restart, <b>Settings → Automations &amp; scenes → Scripts</b> lists the two scripts.</li>
        </ol>
        <h3>Send the delivery-test message by hand</h3>
        <ol>
          <li><b>Developer tools → Actions.</b> In the action box type <i>lite</i> and pick <b>Lite-Brite: show a message</b>.</li>
          <li>Fill in: Message <code>Welcome home! :key: Keys away first :smile:</code>, Slot <code>keys</code>, Color <i>orange</i>, Effect <i>Flash</i>, Expires after <i>30</i> min. Leave the rest.</li>
          <li><b>Perform action.</b> On the sign's device page, <b>Waiting messages</b> goes to 1 within a few seconds even though the sign is asleep: it counts what's on the broker.</li>
          <li>Walk up to the PIR.</li>
        </ol>
        {check("Check: the delivery test", "Two to three seconds after the sensor sees you, the panel flashes orange three times and scrolls <i>Welcome home! 🔑 Keys away first 🙂</i> for 30 seconds, then goes dark. On the device page the <b>Message</b> event entity shows <code>shown</code> with slot <code>keys</code>, <b>Waiting messages</b> is back to 0, and the message is gone from the broker (it was a <i>once</i> message; the sign withdrew it). Walk past again: nothing shows, because nothing is waiting.")}
        <h3>How messages work, in two minutes</h3>
        <ul>
          <li><b>Slots.</b> Every message has a slot name. A new message in the same slot replaces the old one; different slots queue up, highest <i>priority</i> first. One slot per kind of reminder: <code>keys</code>, <code>trash</code>, <code>weather</code>.</li>
          <li><b>Once.</b> On by default: shown to the first person, then cleared. Off: a standing reminder that shows to everyone until you clear it with the clear script.</li>
          <li><b>When.</b> <i>When someone walks up</i> (default) waits for motion. <i>Right away</i> shows at the sign's next wake even with nobody there; use it for alerts, not greetings.</li>
          <li><b>Expires after.</b> Drops a message nobody has collected by then, so a greeting meant for one arrival doesn't surprise someone hours later. Needs the sign's clock, which it sets from the internet; without internet access see the repo's MQTT notes.</li>
          <li><b>Text.</b> <code>:key:</code> <code>:heart:</code> <code>:house:</code> <code>:smile:</code> <code>:trash:</code> <code>:umbrella:</code> <code>:paw:</code> <code>:pill:</code> <code>:package:</code> and about thirty more icons, or the matching emoji. <code>{{green}}...{{}}</code> colors a span. Up to about 400 characters; long text scrolls at the <b>Scroll speed</b> setting.</li>
        </ul>
        <p>Leave the breadboard near the door for a few days now. Use the <b>Message</b> text box on the device page to leave one-liners for each other. Watch three things: whether the PIR sees people where the sign will hang, whether the text is readable from where they stand (tune <b>Brightness</b> and <b>Scroll speed</b>), and whether <b>Battery voltage</b> falls faster than expected (false triggers, usually).</p>
        {table(["Problem", "Fix"], [
            ["The scripts don't appear after restart", "<code>packages:</code> line missing or indented wrong; a YAML error in the check. The log (Settings → System → Logs) names the line."],
            ["<b>Waiting messages</b> stays 0 after performing the action", "The action ran against a different sign id: the <i>Sign</i> field must match <code>LB_DEVICE_ID</code> (<code>entryway</code> unless you changed it). Or the MQTT integration isn't connected."],
            ["Message waits, sign wakes on motion, nothing shows", "<b>Battery</b> below 3.5 V (the sign refuses to light the panel; charge it). Or the message is <i>when: now</i> and was shown at the hourly wake already (check the event entity)."],
            ["Shows, but 20-30 seconds late", "Slow Wi-Fi join: no static IP, broker by name instead of IP, weak signal. The serial log's <code>Wi-Fi up in ...ms</code> line says which."],
        ])}
""")


# ---------------------------------------------------------------- step 12
def fig_solder_joints():
    b = ""
    for i, (title, ok, body) in enumerate((
        ("Good", True, ["Shiny cone that climbs the lead", "and wets the whole pad.", "Iron on pad and lead together", "2 s, feed solder, lift, don't move."]),
        ("Cold / dry", False, ["Dull, lumpy, a gap at the pad.", "Pad wasn't hot. Re-heat with", "a touch of flux; the joint", "collapses into a cone."]),
        ("Too much", False, ["A ball that hides the lead and", "may bridge to the next pad.", "Wick the excess off with", "braid, re-do with less."]),
        ("Bridge", False, ["Solder joins two pads. On the", "Perma-Proto this joins two", "rows: a short. Flux + drag the", "clean tip between them."]),
    )):
        x = 10 + i * 220
        b += panel(x, 10, 210, 200, None, title)
        b += f'<rect x="{x + 40}" y="110" width="130" height="10" fill="#1f6b3a"/>'
        b += f'<rect x="{x + 80}" y="106" width="20" height="18" rx="2" fill="#d9c27a"/>' + f'<rect x="{x + 88}" y="60" width="4" height="64" fill="#aaa"/>'
        if i == 0:
            b += f'<path d="M{x + 76} 108 Q{x + 90} 88 {x + 104} 108 Z" fill="#ccc"/>'
        if i == 1:
            b += f'<ellipse cx="{x + 92}" cy="100" rx="8" ry="5" fill="#8a8a8a"/>'
        if i == 2:
            b += f'<circle cx="{x + 90}" cy="98" r="14" fill="#ccc"/>'
        if i == 3:
            b += f'<rect x="{x + 118}" y="106" width="20" height="18" rx="2" fill="#d9c27a"/><path d="M{x + 76} 108 Q{x + 110} 84 {x + 142} 108 Z" fill="#ccc"/>'
        b += lines(x + 12, 148, body, 9, 12.5)
        b += callout(x + 190, 28, "✓" if ok else "✗", GRN if ok else RED)
    return figure(b, 900, 220, "Through-hole joints on the Perma-Proto, seen from the side. Every joint in this build should look like the first one.", "Solder joint quality")


def fig_perf_sequence():
    b = ""
    items = [("Wire links first", "22 AWG solid, bent to length,", "pushed in, soldered, snipped."),
             ("Resistors, ceramics", "Flat on the board, leads bent", "out on the back to hold them."),
             ("2N7000, breakout", "Stand them 2 mm off the board.", "Check S G D before soldering."),
             ("Leads, then the XIAO", "Panel, PIR and battery leads;", "the XIAO last, after the checks."),
             ("1000 µF, 470 Ω", "Stripe to GND; the can lies flat", "along the board, under 13 mm.")]
    for i, (title, l1, l2) in enumerate(items):
        x = 10 + i * 176
        b += panel(x, 10, 166, 120, i + 1, None)
        b += t(x + 30, 28, title, 10, weight=600)
        b += lines(x + 12, 60, [l1, l2], 9, 13)
    return figure(b, 900, 140, "Lowest parts first so the board lies flat while you solder each one.", "Perfboard soldering order")


S12 = step("s12", 12, "Move the circuit to the perfboard", f"""
        {needs(["Adafruit Perma-Proto half-size (BOM #19)", "all the components from the breadboard (or a fresh set)", "22 AWG solid wire in a few colors", "iron, solder, flux, flush cutters, solder braid", "multimeter"])}
        <p>The Perma-Proto half-size board is a breadboard etched in copper: 30 numbered columns, rows a-e and f-j joined in fives, a + and − rail down each long edge, with the same channel in the middle. The circuit moves across almost hole for hole, compressed from 63 columns to 30. Orient it exactly as it sat on the breadboard: channel horizontal, the XIAO at the left end with its USB-C port facing the left edge, where the case's end wall has a slot for it. The case is only 13 mm deep behind the panel, so the XIAO is soldered flat to the board on its own header pins; there is no room for a socket.</p>
        {B.perf_fig}
        <p>Rails: left + is BAT+, left − is GND, right − is GND, right + is LED+. Bridge the two GND rails at the top end. Leave BAT+ and LED+ unconnected to each other. The one layout rule that is not negotiable: the XIAO's pins go in rows <b>b</b> and <b>f</b> exactly as on the breadboard.</p>
        {B.PERF_TABLE}
        {fig_perf_sequence()}
        {fig_solder_joints()}
        <h3>Solder it</h3>
        <ol>
          <li><b>Wire links.</b> Cut 22 AWG solid wire to each link's length plus 10 mm, strip 5 mm each end, bend the ends down with pliers, push through, bend the ends slightly outward on the back so the link stays put, solder, snip the excess flush. Links: a2 → GND rail, a9 → BAT+ rail, a15 → GND rail, c12 → j2, h18 → g5, j17 → GND rail, j21 → GND rail, i23 → i25, j25 → BAT+ rail (the long one; route it around the outside of the switch area), j24 → LED+ rail, and the GND-rail bridge at column 29.</li>
          <li><b>Resistors and the three 100 nF.</b> Bend leads to the spans in the table (0.3 inch for the resistors here, three holes), push in, splay the leads on the back, solder, snip.</li>
          <li><b>2N7000 and the AO3401A breakout.</b> Insert with 2 mm of lead showing above the board so they can lean a little; double-check S G D and G S D orientation against the diagram before you touch the iron. Solder one lead, re-check, solder the rest. Bend the 2N7000 over so it lies along the board: the bay behind the panel is 13 mm deep.</li>
          <li><b>1000 µF</b>: long leg into the LED+ rail at column 28, short leg (stripe) into the GND rail at column 29; it lies on its side along the board, held with a dab of hot glue. <b>470 Ω</b> from j4 to j8.</li>
          <li><b>Leads.</b> Solder the panel data wire into i8, 20 AWG panel power leads into the bottom rails at columns 10-11 (red to LED+, black to GND), the three PIR wires into j1 (OUT), a3 (VCC) and the GND rail, and the battery taps from the XIAO's pads into the first holes of the top rails. Leave the leads 20 cm long; you'll trim them in the case.</li>
        </ol>
        {check("Check, before the XIAO goes on", "Continuity (beep), with nothing in b1-b7/f1-f7 yet: BAT+ rail to GND rail: <b>silence</b>. LED+ rail to GND rail: silence. BAT+ rail to LED+ rail: silence. Hole a2 to the GND rail: beep. a3 to the PIR VCC lead: beep. j1 to the PIR OUT lead: beep. j2 to c12: beep. j4 to i8 through the resistor: 470 Ω on the Ω setting. g5 to h18: beep. Any unexpected beep is a bridge: look along the rows on the back with a magnifier for a solder web between two pads.")}
        <ol start="6">
          <li><b>The XIAO, last.</b> It solders straight in on its own header pins: set it into b1-b7 and f1-f7 with the USB-C port over the left edge, press it down onto the header spacers, solder one pin at each corner, check it's flat and square, solder the rest, then snip all 14 pins flush on the back. (On the breadboard the XIAO was removable; here it isn't, which is why the checks came first.)</li>
        </ol>
        {check("Check, powered", "Plug the battery in and repeat the Step 8 and Step 9 checks: LED+ rail 0 V idle, <b>Wiring test</b> lights the panel, <b>Show test message</b> plays, and the whole assembly is no more than 11 mm tall from the back of the perfboard to the top of the XIAO's shield (measure it; that is the bay's headroom).")}
""")


# ---------------------------------------------------------------- step 13
def fig_harness():
    b = ""
    b += panel(10, 10, 420, 230, None, "Power switch in the battery's red lead")
    b += f'<rect x="30" y="100" width="34" height="26" rx="3" fill="#f3f3f3" stroke="#999"/>' + t(47, 92, "to battery", 8, "middle", MUTED)
    b += f'<path d="M64 108 H130" stroke="{RED}" stroke-width="3"/><path d="M64 118 H330" stroke="{BLK}" stroke-width="3"/>'
    b += f'<rect x="130" y="96" width="60" height="24" rx="3" fill="#333" stroke="#111"/><rect x="138" y="90" width="18" height="10" rx="2" fill="#111"/>'
    for i in range(3):
        b += f'<rect x="{144 + i * 14}" y="120" width="3" height="10" fill="#aaa"/>'
    b += t(160, 150, "center pin + one outer pin", 8, "middle", MUTED)
    b += f'<path d="M190 108 H330" stroke="{RED}" stroke-width="3"/>'
    b += f'<rect x="120" y="100" width="18" height="16" fill="#111" opacity="0.6"/><rect x="186" y="100" width="18" height="16" fill="#111" opacity="0.6"/>' + t(162, 80, "heat-shrink over each joint", 8, "middle", MUTED)
    b += t(340, 112, "→ XIAO pads", 9)
    b += lines(24, 180, ["Cut the pigtail's red wire 4 cm from the XIAO. Strip, tin, solder the two", "ends to the switch's center and one outer pin, shrink tube over both.",
                         "Off = the battery sees nothing at all, panel included."], 9, 13)
    b += panel(440, 10, 440, 230, None, "The harness, with lengths")
    rows = [("Panel data", "JST-SM mating lead, 470 Ω inline", "20 cm", GRN), ("Panel power, input end", "20 AWG red + black", "20 cm", RED),
            ("Panel power, far end", "20 AWG red + black", "40 cm", RED), ("PIR", "3 × 22 AWG", "20 cm", BLU), ("Battery", "JST pigtail + switch", "10 cm", BLK)]
    yy = 44
    for name, what, ln, col in rows:
        b += f'<rect x="458" y="{yy - 8}" width="60" height="4" fill="{col}"/>' + t(526, yy - 3, name, 10, weight=600) + t(680, yy - 3, what, 9, color=MUTED) + t(866, yy - 3, ln, 9, "end", mono=True)
        yy += 30
    b += lines(458, 196, ["Lap joints on the panel's bare wires: overlap tinned ends 8 mm,", "heat, shrink tube. One cable tie around the three panel leads", "3 cm from the board is the strain relief."], 9, 13)
    return figure(b, 890, 250, "The power switch goes inline on the battery's positive wire; the harness is five leads with heat-shrunk joints and one cable tie.", "Power switch and harness")


S13 = step("s13", 13, "Power switch and harness", f"""
        {needs(["slide switch (BOM #23)", "20 AWG silicone wire, red and black", "heat-shrink, 3 mm and 5 mm", "small cable ties", "the panel, the PIR"])}
        {fig_harness()}
        <h3>The switch</h3>
        <ol>
          <li>With the battery unplugged, find the cut you made in the pigtail's <b>red</b> wire in Step 10 (or make it now, about 4 cm from the board).</li>
          <li>Slide a 15 mm piece of 3 mm heat-shrink onto each cut end. Strip and tin the ends.</li>
          <li>Solder one end to the switch's <b>center</b> pin and the other to <b>one outer</b> pin (either; the third pin stays empty). Slide the tubing over each joint and shrink it with the iron's barrel or a lighter held well away.</li>
          <li>Flick the switch and measure continuity across the red wire: beep in one position, silence in the other. Mark the on position with a dot of paint.</li>
        </ol>
        <p>Off means the battery sees nothing: the XIAO's pads, and therefore the whole board and the panel, are disconnected. Use it for storage, shipping, and any time you work on the board.</p>
        <h3>The harness</h3>
        <ol>
          <li><b>Panel data:</b> the JST-SM mating lead's green wire already goes to i8 through the 470 Ω; its red and white go to the LED+ and GND rails. 20 cm is plenty.</li>
          <li><b>Panel power, input end:</b> the panel's two bare wires are thin. Lap-joint them to 20 cm of 20 AWG: overlap the tinned ends 8 mm, heat until the solder flows through, slide 5 mm heat-shrink over. Other ends into the LED+ and GND rails (Step 12 already has holes for them at columns 10-11).</li>
          <li><b>Panel power, far end:</b> same, 40 cm, to reach along the back of the panel. Into the same rails.</li>
          <li><b>PIR:</b> three 22 AWG wires 20 cm long soldered to the sensor's pins (or to a 3-pin female header that plugs onto it), heat-shrink each, and the 100 nF soldered across VCC and GND right at the sensor under the shrink. The other ends into j1, a3 and the GND rail.</li>
          <li>One cable tie around the three panel leads 3 cm from the board, pulled snug. A tug on the panel now pulls on the tie, not on a solder joint.</li>
          <li>Label the far end of each lead with a strip of masking tape: DATA, IN+, IN−, FAR+, FAR−, PIR.</li>
        </ol>
        {check("Check", "Lay everything out on the bench: board, panel flat, PIR on its lead, battery through the switch. Switch on. Run the Step 10 checks one more time: <b>Awake</b>, test message from the battery, motion wake, LED+ 0 V when idle, sleep current if you can. This is the last time the circuit is easy to reach; fix anything now.")}
""")


# ---------------------------------------------------------------- step 14
def fig_case_exploded():
    b = ""
    # three slabs in a pseudo-3D exploded stack
    def slab(x, y, w, h, d, fill, label):
        s = f'<path d="M{x} {y} h{w} l{d} -{d} h-{w} Z" fill="{fill}" opacity="0.7"/>'
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#333"/>'
        s += f'<path d="M{x + w} {y} l{d} -{d} v{h} l-{d} {d} Z" fill="{fill}" opacity="0.5" stroke="#333"/>'
        s += t(x + w / 2, y + h + 16, label, 10, "middle", weight=600)
        return s
    b += slab(40, 70, 300, 90, 30, "#3c3f47", "Bezel 14 mm · grid 6.2 · backplate 2.8")
    b += f'<rect x="62" y="84" width="248" height="62" fill="#0d0d10"/>'
    b += f'<rect x="58" y="80" width="256" height="70" fill="#556" opacity="0.5"/>' + t(186, 118, "acrylic + LED panel fill the face", 9, "middle", "#ddd")
    b += f'<circle cx="326" cy="115" r="4" fill="#111" stroke="#888"/>' + t(326, 136, "PIR", 7, "middle", "#ddd")
    b += slab(360, 70, 300, 90, 30, "#4a4d55", "Shell: 13 mm bay + 3 mm back, keyholes")
    b += f'<rect x="366" y="92" width="80" height="48" fill="{PANEL}" stroke="#888"/>' + t(406, 120, "board", 8, "middle")
    b += f'<rect x="460" y="94" width="64" height="44" fill="#8a9" stroke="#888"/>' + t(492, 120, "pouch cell", 8, "middle")
    for cx, cy in ((372, 78), (648, 78), (372, 152), (648, 152), (500, 78), (520, 78), (500, 152), (520, 152)):
        b += f'<circle cx="{cx}" cy="{cy}" r="3" fill="#c9a24a"/>'
    b += f'<rect x="358" y="110" width="4" height="12" fill="#111"/>' + t(352, 140, "USB-C ·", 7, "end", "#aaa") + t(352, 150, "switch", 7, "end", "#aaa")
    b += t(40, 210, "Each piece prints as two halves of at most 209 mm, joined by laps and dovetails at staggered places. Bezel face-down, shell back-down. No supports.", 9)
    return figure(b, 890, 225, "The two printed pieces of the 368 × 99 × 29 mm bar. The bezel holds the acrylic 5 mm in front of the LEDs and the panel behind it; the shell is the tray the electronics lie in, with the keyholes in its back.", "Exploded case")


def fig_inserts():
    b = ""
    for i, (title, body) in enumerate((
        ("Set the iron to 200 °C", ["PLA: 200 °C. PETG: 230 °C.", "A dedicated insert tip is ideal;", "a plain conical tip works."]),
        ("Rest the insert in the hole", ["Knurled end down, flat top up.", "It should sit in the 4 mm hole", "by its chamfer, not fall in."]),
        ("Press it in, slowly", ["Iron on the insert's top. When", "it sinks, follow it down with light", "pressure, 5-8 s, until flush."]),
        ("Let it cool, check", ["Lift the iron straight up. 20 s.", "Thread an M3 screw in by hand:", "smooth, and the insert stays put."]),
    )):
        x = 10 + i * 220
        b += panel(x, 10, 210, 170, i + 1, title)
        b += f'<rect x="{x + 60}" y="90" width="90" height="60" fill="#3c3f47"/><rect x="{x + 94}" y="90" width="22" height="40" fill="#1c1e22"/>'
        if i == 1:
            b += f'<rect x="{x + 96}" y="76" width="18" height="22" rx="2" fill="#c9a24a" stroke="#8a6a1f"/>'
        if i == 2:
            b += f'<rect x="{x + 96}" y="92" width="18" height="22" rx="2" fill="#c9a24a" stroke="#8a6a1f"/><path d="M{x + 105} 92 L{x + 105} 40" stroke="#777" stroke-width="6"/>'
        if i == 3:
            b += f'<rect x="{x + 96}" y="108" width="18" height="22" rx="2" fill="#c9a24a" stroke="#8a6a1f"/><rect x="{x + 102}" y="70" width="6" height="40" fill="#999"/><rect x="{x + 96}" y="64" width="18" height="8" rx="2" fill="#777"/>'
        b += lines(x + 12, 160 - 36, body, 9, 12.5)
    return figure(b, 900, 190, "Optional: heat-set inserts instead of self-tapping screws. Set screw_hole_d = 4.0 in the SCAD and press ten M3 inserts into the bezel.", "Heat-set insert sequence")


S14 = step("s14", 14, "Print the case", f"""
        {needs(["a 3D printer with at least a 200 × 110 mm bed (or a print service)", "~240 g PETG or PLA, any color", "10 × M3 × 20 screws, 2 × M2.5 × 8 with nuts", "OpenSCAD (free) to export the STLs"])}
        <p>The case is a parametric OpenSCAD model in the repo, <code>enclosure/lite_brite_enclosure.scad</code>. Every dimension that depends on your parts is a variable at the top of the file: panel size, acrylic size, battery thickness, where the board and the PIR go. The defaults match this build exactly: a bar 368 × 99 × 30 mm in <b>four pieces</b>. The <b>bezel</b> (14 mm) is the lip and the pocket for the smoke sheet, with a cavity behind it. Into that cavity go the <b>grid</b>, a 32 × 8 lattice of 10 mm cells 6.2 mm tall, and the <b>backplate</b>, a 2.8 mm plate with a 0.8 mm pocket exactly the PCB's size. The flexible panel is sandwiched between them: each LED sits in its own cell, so the panel can't slide, and the grid in front and the plate behind keep it flat. That is how the published 8 × 32 builds mount this panel; tape alone doesn't. The <b>shell</b> (16 mm) is the open tray the board, battery and PIR lie flat in, with a closed back and the keyholes; its ten M3 × 20 screws clamp the whole stack to the bezel. The right end cap carries the PIR, the USB-C port and the power switch come out of the left end wall. The file renders the assembled sign with every part at real size (<code>part = "assembled"</code>) and cross-sections through it (<code>part = "section_x"</code> with <code>cut_at</code>), which is how the clearances were checked.</p>
        {fig_case_exploded()}
        <h3>Export the STLs</h3>
        <ol>
          <li>Install <a href="https://openscad.org/">OpenSCAD</a> and open the <code>.scad</code> file.</li>
          <li>In the Customizer panel (Window → Customizer), set <code>part</code> to <code>bezel_left</code>, press <b>F6</b> (render; 10-30 s), then <b>File → Export → STL</b>. Repeat for <code>bezel_right</code>, <code>grid_left</code>, <code>grid_right</code>, <code>backplate_left</code>, <code>backplate_right</code>, <code>shell_left</code>, <code>shell_right</code>.</li>
          <li>Or, in a terminal in the <code>enclosure</code> folder:
<pre><code>for p in bezel_left bezel_right grid_left grid_right backplate_left backplate_right shell_left shell_right; do
  openscad -o "$p.stl" -D "part=\\"$p\\"" lite_brite_enclosure.scad
done</code></pre></li>
          <li>Bed 380 mm or longer? Set <code>split = false</code> and export <code>bezel</code>, <code>grid</code>, <code>backplate</code> and <code>shell</code> as single pieces.</li>
        </ol>
        <h3>Slice and print</h3>
        {table(["Setting", "Value", "Why"], [
            ["Material", "PETG, or PLA", "PETG warps less over 170 mm and tolerates a sunny hallway; PLA is fine indoors."],
            ["Layer height", "0.2 mm", ""],
            ["Walls", "3 perimeters", "The grid's 1.2 mm cell walls print as three perimeters, which keeps them opaque even in a colored filament."],
            ["Infill", "20 %", ""],
            ["Supports", "none", "Everything prints flat; the slots are short bridges."],
            ["Brim", "none", "A brim fuses into the lap joints, the dovetail sockets and the lead notches, and can't be cleaned out of them. The textured PEI plate holds these parts without one."],
            ["Orientation", "as exported, don't rotate", "Every STL comes out in print orientation: bezel face-down, shell back-down, backplate pocket-up, the right grid half upside down so its lap tongue is on the bed. On an Adventurer 5M Pro, open enclosure/lite_brite_ad5m.3mf instead: all four plates are laid out."],
            ["Color", "anything; one color is fine", "Black for the grid gives the crispest pixels. A translucent color (red PLA, natural) lets a lit pixel tint its neighbors faintly; the smoke sheet hides most of it, and a coat of matte black spray paint on the grid removes it entirely."],
        ])}
        <p>Print one bezel half and the left grid half first and test-fit: the sheet should drop into the bezel's pocket with a little play, the grid into the cavity on top of it, and the panel's LEDs into the cells with no force. If the sheet or grid is tight, raise <code>clear</code> by 0.2 and re-export. When the other halves are printed, dry-fit each joint; if one is tight, raise <code>joint_gap</code> by 0.05. Total print time is roughly 14 hours on an Adventurer 5M Pro.</p>
        {fig_inserts()}
        <h3>Screws</h3>
        <p>Ten M3 × 20 go in from the back of the shell: four through the end-cap guide posts and six through the thick top and bottom walls (the two in the middle tie each shell half to both bezel halves, across both seams), each cutting its own thread in the bezel's 2.5 mm holes (fine for an assembly that happens once). Their heads sit half-recessed in the back; the sign hangs on the keyhole screws, not on them. The perfboard is held by two M2.5 × 8 from the back with nuts on top, or simply foam tape. If you'd rather have metal threads in the bezel, set <code>screw_hole_d = 4.0</code>, re-export, and press in heat-set inserts as shown.</p>
        {check("Check", "Dry-assemble: shell onto bezel, the ten long screws from the back, snug. Nothing rocks, the seams line up. Then take it apart again for Step 16.")}
""")
