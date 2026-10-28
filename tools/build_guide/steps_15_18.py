"""Steps 15-18: diffuser, assembly, hanging and automation, living with it."""
from .figures import t, lines, panel, arrow, callout, figure, table, check, warn, step, needs, FG, MUTED, ACCENT, LINE, CODE, PANEL, RED, BLK, GRN, BLU, ORG


# ---------------------------------------------------------------- step 15
def fig_acrylic():
    b = ""
    for i, (title, body) in enumerate((
        ("Mark 330 × 90", ["Film on. Steel rule, fine marker.", "Measure twice: the pocket has", "0.5 mm of play, no more."]),
        ("Score 8-10 passes", ["Acrylic scoring knife (or the", "back of a utility blade) along", "the rule, same groove each pass."]),
        ("Snap over an edge", ["Groove on the table's edge,", "press down evenly on the", "overhang. It breaks clean."]),
        ("Dress the edges", ["File, then 400-grit on a block.", "Round the corners 1 mm so they", "don't catch in the pocket."]),
    )):
        x = 10 + i * 220
        b += panel(x, 10, 210, 170, i + 1, title)
        b += f'<rect x="{x + 40}" y="70" width="130" height="50" fill="#2d2d35" fill-opacity="0.8" stroke="#777"/>'
        if i == 0:
            b += f'<line x1="{x + 150}" y1="64" x2="{x + 150}" y2="126" stroke="{ACCENT}" stroke-dasharray="3 2"/>'
        if i == 1:
            b += f'<line x1="{x + 150}" y1="70" x2="{x + 150}" y2="120" stroke="#fff" stroke-width="1.5"/><path d="M{x + 150} 60 L{x + 165} 30" stroke="#777" stroke-width="4"/>'
        if i == 2:
            b += f'<rect x="{x + 40}" y="70" width="110" height="50" fill="#2d2d35" fill-opacity="0.8" stroke="#777"/><rect x="{x + 152}" y="76" width="20" height="50" fill="#2d2d35" fill-opacity="0.8" stroke="#777" transform="rotate(12 {x + 152} 76)"/>' + arrow(x + 170, 50, x + 165, 70, FG)
        if i == 3:
            b += f'<rect x="{x + 170}" y="60" width="14" height="70" rx="2" fill="#888"/>'
        b += lines(x + 12, 140, body, 9, 12.5)
    return figure(b, 900, 190, "Score-and-snap is how acrylic is cut without a saw. Most sellers will cut 330 × 90 mm for you; ask.", "Cutting the acrylic diffuser")


S15 = step("s15", 15, "Cut the diffuser", f"""
        {needs(["3 mm smoke grey polycarbonate or acrylic, at least 305 × 86 mm (a 12 × 12 in sheet, BOM #24)", "steel rule, fine-tooth saw or jigsaw with a plastics blade", "masking tape, file and 400-grit paper"])}
        <p>The sheet sits 5 mm in front of the LEDs. <b>Smoke grey</b> (tinted, not frosted) hides the panel completely when the sign is off, so it's a plain dark bar on the wall until it speaks, and the lit text reads as a crisp dot matrix behind dark glass: the stock-ticker look. Frosted sheet instead blends the dots into solid strokes. Either works; smoke grey needs <b>Brightness</b> around 60-70 % instead of 40-50 %.</p>
        <p>The sheet is cut to <b>305 × 86 mm</b>, which comes out of a 12 × 12 in sheet with a 305 × 219 mm offcut left over. 305 is 15 mm shorter than the panel, so the outermost LED column at each end sits behind the bezel: 30 of the 32 columns show. Scrolling text just enters and leaves 10 mm further in, and short messages are centered anyway. (A full-width diffuser is 326 × 86 mm from a 12 × 24 in sheet; set <code>diffuser_w = 326</code> in the case file if you go that way.)</p>
        {fig_acrylic()}
        <ol>
          <li>Leave the protective film on both sides until the sign is assembled.</li>
          <li>Mark <b>305 × 86 mm</b> on the film with a fine marker against a steel rule. If your sheet is exactly 12 in (305 mm) one way, that edge is already the long side: you only cut the 86 mm width.</li>
          <li><b>Polycarbonate does not score-and-snap</b>; it bends. Run masking tape along the cut line on both faces and cut with a fine-tooth hand saw or a jigsaw with a plastics blade at low speed, the sheet clamped flat to a board. (Acrylic can be scored 8-10 passes and snapped over a table edge instead.)</li>
          <li>File the edge square, finish with 400-grit on a block, and round the four corners about 1 mm.</li>
          <li>Peel one corner of the film and test-fit in the frame half from Step 14: it should drop into the pocket and sit under the ledges without forcing. If it binds, take a little off that edge with the file.</li>
        </ol>
        {check("Preview", "Before committing, hold the sheet 5 mm in front of the panel (two stacked coins at each end as spacers) and press <b>Show test message</b>. Read the text from across the room. Smoke grey: crisp dots on black. Frosted: soft letters on a grey field. Too dim? Raise <b>Brightness</b> on the device page: 65 % through smoke grey matches 40 % bare.")}
""")


# ---------------------------------------------------------------- step 16
def fig_assembly():
    b = ""
    # cross-section with callouts
    b += panel(10, 10, 440, 260, None, "Side section: bezel in front, shell behind")
    b += f'<rect x="40" y="60" width="28" height="160" fill="#3c3f47"/>' + t(54, 236, "frame", 8, "middle")
    b += f'<rect x="68" y="80" width="10" height="120" fill="#556" opacity="0.7"/>'
    b += f'<rect x="96" y="80" width="8" height="120" fill="#0d0d10"/>' + "".join(f'<rect x="{98}" y="{90 + i * 22}" width="4" height="6" fill="{ORG}"/>' for i in range(5))
    b += f'<rect x="104" y="60" width="116" height="160" fill="none" stroke="#777" stroke-dasharray="3 2"/>'
    b += f'<rect x="130" y="100" width="14" height="80" fill="{PANEL}" stroke="#777"/>' + f'<rect x="118" y="120" width="12" height="40" fill="#9aa3ad"/>'
    b += f'<rect x="170" y="90" width="36" height="90" fill="#8a9" stroke="#777"/>'
    b += f'<rect x="220" y="60" width="10" height="160" fill="#4a4d55"/>'
    b += f'<rect x="40" y="200" width="28" height="20" fill="#3c3f47"/><circle cx="54" cy="214" r="4" fill="#f3f3f0" stroke="#aaa"/>'
    b += callout(72, 52, 2) + callout(100, 52, 3) + callout(54, 252, 4) + callout(137, 92, 5) + callout(188, 82, 6) + callout(224, 52, 7)
    b += t(240, 104, "2  acrylic into the bezel pocket", 9) + t(240, 118, "3  panel into the bezel behind it", 9) + t(240, 132, "4  PIR into the right end cap", 9)
    b += t(240, 146, "5  board into the shell, USB-C into its wall pocket", 9) + t(240, 160, "6  pouch cell taped into the shell", 9) + t(240, 174, "7  shell onto bezel, 8 screws from the back", 9)
    b += panel(460, 10, 420, 260, None, "The shell from the front, before it goes on")
    b += f'<rect x="480" y="40" width="380" height="140" rx="4" fill="#4a4d55" stroke="#333"/>'
    b += f'<rect x="492" y="82" width="90" height="56" fill="{PANEL}" stroke="#888"/>' + t(537, 113, "board", 8, "middle") + f'<rect x="478" y="104" width="6" height="14" fill="#9aa3ad"/>' + t(470, 100, "USB-C", 7, "end", "#ddd")
    b += f'<rect x="478" y="60" width="6" height="10" fill="#333"/>' + t(470, 68, "switch", 7, "end", "#ddd")
    b += f'<rect x="600" y="86" width="70" height="50" fill="#8a9" stroke="#888"/>' + t(635, 114, "pouch cell", 8, "middle")
    b += f'<rect x="836" y="104" width="14" height="14" fill="#2a2d33" stroke="#888"/>' + t(843, 98, "PIR", 7, "middle", "#ddd")
    b += f'<rect x="496" y="96" width="10" height="20" fill="#111"/><rect x="834" y="96" width="10" height="20" fill="#111"/>' + t(501, 90, "wire slot", 6, "middle", "#ddd") + t(839, 90, "wire slot", 6, "middle", "#ddd")
    b += f'<path d="M506 106 Q560 60 600 110 T740 100" fill="none" stroke="{RED}" stroke-width="2"/><path d="M506 110 Q580 150 834 106" fill="none" stroke="{ORG}" stroke-width="2"/>'
    for cx, cy in ((490, 50), (850, 50), (490, 170), (850, 170), (650, 50), (670, 50), (650, 170), (670, 170)):
        b += f'<circle cx="{cx}" cy="{cy}" r="4" fill="#c9a24a" stroke="#8a6a1f"/>'
    b += lines(474, 200, ["Board against the left end (USB-C and switch out of that wall), pouch cell between", "the two ribs right of the middle, PIR wires in from the right end cap. Four ribs and", "two full-length ledges press the backplate flat; keyholes in the back wall."], 9, 13)
    return figure(b, 890, 280, "Assembly order (numbers match the steps below) and where everything lives in the bay.", "Case assembly section and bay layout")


S16 = step("s16", 16, "Assemble", f"""
        {needs(["the eight printed halves", "the smoke sheet", "CA glue or 5-minute epoxy", "double-sided foam tape", "hot glue", "10 × M3 × 20, 2 × M2.5 × 8 with nuts", "a 2 mm hex or Phillips driver"])}
        {fig_assembly()}
        <ol>
          <li><b>Join the halves.</b> Every seam is a lap or a dovetail, and the seams sit at different places along the sign, so no two layers break in the same spot. Dry-fit each pair first: lay one half flat and lower the other straight down into it; it should go by hand. <b>Bezel</b> (face-down): each rail laps for 20 mm, the outer half of the rail on the left piece against the inner half on the right. CA on both lap faces, press together on a flat surface, hold 60 seconds. <b>Shell</b> (back-down): the rails lap the same way and the back wall has three dovetails. CA on the lap faces and along the dovetails, lower the right half in, press flat. <b>Backplate</b>: three dovetails that lock on their own; a few drops of CA along the line. <b>Grid</b>: the halves overlap by two cells at half height. CA on the lapped wall tops, press them together flat and check that the cell walls line up. Let everything cure an hour; wipe squeeze-out off the bezel's face immediately.</li>
          <li><b>Sheet into the bezel.</b> Bezel face-down on a towel. Peel the film from the side that will face the LEDs only. Drop the 305 × 86 sheet into the pocket behind the lip; it rests on the lip between the pocket's end walls. A small dab of hot glue at each end holds it while you work; the grid holds it for good.</li>
          <li><b>Grid onto the sheet.</b> Lay the joined grid into the cavity, flat on the back of the sheet. It fills the cavity, so it can only go in one way and can't shift; the outer cells sit over the bezel material at each end, which is fine.</li>
          <li><b>Panel into the grid.</b> Lay the LED panel on the grid, LEDs down, <b>input end on the left as seen from the front</b>. Shift it until every LED drops into its cell and the panel sits flat on the grid walls; it clicks into place with no force. If it won't go flat, one LED is on a wall: lift and re-seat.</li>
          <li><b>Backplate over the panel.</b> Set the backplate on, pocket side down, so the PCB sits in the pocket and the panel's leads pass through the notches at the ends. The plate fills the cavity flush with the bezel's back face. A dab of hot glue at each corner of the plate, onto the bezel, keeps the stack together while the shell is off.</li>
          <li><b>PIR.</b> From the back of the bezel, push the sensor's dome through the hole in the right end cap until its little board bottoms in the square pocket; the dome stands about 3 mm proud of the front face. A dab of hot glue on the board's edge holds it; don't glue the lens. Its three wires come out of the pocket into the shell.</li>
          <li><b>Board into the shell.</b> Shell open side up, left end to your left. Lower the perfboard in, XIAO toward the left end, and slide it left until the XIAO's USB-C end seats in the pocket in the end wall and the port shows through the slot. Two M2.5 × 8 screws from the back through the two holes, nuts on top (or foam tape under the board). Push the slide switch into its slot in the same end wall, above the port, and secure it with hot glue from the inside. Check that a USB-C cable plugs in and latches.</li>
          <li><b>Battery.</b> Foam tape on the back wall between the two ribs right of the middle; press the pouch cell onto it flat, lead toward the board. Plug it into the switch lead. Switch off for now.</li>
          <li><b>Close it.</b> Plug the panel's data lead and both power leads into the board's leads, and the PIR's. Lower the shell onto the back of the bezel: the ribs and the two ledges land on the backplate, the posts line up with the holes. Ten M3 × 20 from the back, snug, not tight: self-tapped plastic threads strip. Wires must lie in the gaps at the rib ends, not under a rib or a ledge.</li>
          <li><b>Last test.</b> Switch on. Within a minute <b>Awake</b> turns on; press <b>Show test message</b>. Stand in front: the text must be upright and read left to right through the acrylic, and the PIR dome should be visible in the right end cap. Upside down or mirrored means the panel went in rotated; rather than opening it, set <code>LB_MATRIX_FLIP_X</code>/<code>LB_MATRIX_FLIP_Y</code> and reflash through the USB slot.</li>
        </ol>
        {check("Check", "Wave in front of the sign from 2 m: it wakes (<b>Awake</b> on). Leave a message with the <b>Message</b> text box and walk up: it shows through the acrylic, flat and even from end to end. Switch off: everything dead. Switch on: back within 5 seconds.")}
        {table(["Problem", "Fix"], [
            ["Light bleeds between pixels, or a pixel looks doubled", "The panel isn't fully seated in the grid: an LED is sitting on a cell wall. Open it and re-seat. A grid printed in a translucent color also bleeds a little; a coat of matte black spray paint on it fixes that."],
            ["One end of the text is dim", "The far-end power leads came loose."],
            ["PIR doesn't wake the sign in the case", "The dome isn't proud of the face (the cap shadows it). The sensor sits 300 mm from the XIAO at the other end, so Wi-Fi false triggers aren't the cause."],
            ["USB-C cable won't latch, or the shell won't close", "The XIAO is socketed instead of soldered flat (8 mm too tall), or the board isn't slid fully left so the XIAO's end sits in the wall pocket."],
        ])}
""")


# ---------------------------------------------------------------- step 17
def fig_hanging():
    b = ""
    b += panel(10, 10, 420, 220, None, "Wall template")
    b += f'<rect x="60" y="60" width="330" height="120" rx="4" fill="none" stroke="{LINE}" stroke-dasharray="4 3"/>'
    b += f'<circle cx="125" cy="86" r="6" fill="#222"/><rect x="122" y="74" width="6" height="12" fill="#222"/><circle cx="325" cy="86" r="6" fill="#222"/><rect x="322" y="74" width="6" height="12" fill="#222"/>'
    b += f'<line x1="125" y1="110" x2="325" y2="110" stroke="{FG}"/><line x1="125" y1="105" x2="125" y2="115" stroke="{FG}"/><line x1="325" y1="105" x2="325" y2="115" stroke="{FG}"/>' + t(225, 126, "200 mm between screw centers, level", 9, "middle")
    b += t(60, 200, "Two screws with heads 3 mm proud of the wall. Hang the keyholes over them and slide down.", 9)
    b += t(60, 214, "Height: the middle of the sign at the eye level of someone standing just inside the door.", 9)
    b += panel(440, 10, 440, 220, None, "PIR coverage, from above")
    b += f'<rect x="470" y="40" width="380" height="160" fill="none" stroke="{LINE}"/>'
    b += f'<rect x="470" y="150" width="60" height="6" fill="#8b5a2b"/>' + t(500, 172, "door", 8, "middle", MUTED)
    b += f'<rect x="700" y="40" width="120" height="8" fill="#3c3f47"/>' + t(760, 30, "sign on the wall", 8, "middle", MUTED)
    b += f'<path d="M760 48 L640 200 L880 200 Z" fill="{ACCENT}" fill-opacity="0.15" stroke="{ACCENT}" stroke-dasharray="3 2"/>' + t(760, 130, "100°, ~3 m", 9, "middle", ACCENT)
    b += f'<path d="M500 150 Q600 110 740 80" fill="none" stroke="{BLU}" stroke-width="2" stroke-dasharray="6 3"/>' + t(620, 100, "walking in", 8, "middle", BLU)
    b += t(474, 216, "Aim the sensor at where people stand after stepping in, not at the hallway beyond or a window.", 9)
    return figure(b, 890, 240, "Where to put the screws, and where to point the sensor.", "Hanging template and PIR coverage")


S17 = step("s17", 17, "Hang it and set up the arrival automation", f"""
        {needs(["two wall screws (and anchors for drywall)", "a level", "her phone with the Home Assistant Companion app"])}
        {fig_hanging()}
        <h3>Hang it</h3>
        <ol>
          <li>Pick the spot: a wall that someone faces as they step inside, sign center at their eye level, the PIR's 100° cone covering the place they stand. Not facing a window or a heater.</li>
          <li>Mark two points 200 mm apart, level. Drive the screws (anchors in drywall), leaving the heads 3 mm proud.</li>
          <li>Switch the sign on, fit the keyholes in the shell's back over the heads, slide down. It should sit flat and not rock; adjust the screws in or out if it does.</li>
        </ol>
        <h3>Presence: how Home Assistant knows she's home</h3>
        <p>The trigger is her <code>person</code> entity changing to <code>home</code>. For that, Home Assistant needs a device tracker for her:</p>
        <ol>
          <li>On her phone, install the <b>Home Assistant Companion</b> app (iOS or Android), sign in with <i>her</i> Home Assistant account (make one under Settings → People → Users if she doesn't have one), and allow location access <i>always</i>. The app creates a <code>device_tracker</code> for the phone.</li>
          <li><b>Settings → People</b>, open her person, and make sure the phone's tracker is listed under <i>Track device</i>.</li>
          <li>Check the Home zone (<b>Settings → Areas, labels &amp; zones → Zones</b>): its radius should cover the driveway or the street in front, 100 m is typical. Zone tracking marks her home as she arrives at the edge of it, usually a minute or two before she reaches the door. That gap is what the sign needs: the message is waiting on the broker when she walks in.</li>
          <li>Optional, for faster detection: a router-based tracker (UniFi, Fritz!Box, OpenWrt, Nmap or ASUSWRT integrations) marks her phone home the moment it joins the Wi-Fi. Add it to her person as a second tracker; whichever reports first wins.</li>
        </ol>
        <h3>The automation</h3>
        <p>Two ways to make it, same result. The blueprint is quicker; the YAML is easier to extend later.</p>
        <p><b>Blueprint:</b> <b>Settings → Automations &amp; scenes → Blueprints → Import blueprint</b>, paste</p>
<pre><code>https://github.com/brewer-michael/lite-brite/blob/main/homeassistant/blueprints/automation/lite_brite/arrival_message.yaml</code></pre>
        <p><b>Preview</b>, <b>Import</b>, then <b>Create automation</b> from it. Pick her in <b>Person</b>; the defaults are the delivery test: <i>Welcome home! :key: Keys away first :smile:</i>, orange, flash, expires after 30 minutes. <b>Save</b>, name it.</p>
        <p><b>YAML:</b> <b>Settings → Automations &amp; scenes → Create automation → Create new automation → ⋮ → Edit in YAML</b>, paste the repo's <code>homeassistant/automations/keys_away.yaml</code>, replace <code>person.REPLACE_ME</code> with her person entity id (shown under Settings → People → her, e.g. <code>person.jane</code>), save:</p>
<pre><code>alias: "Lite-Brite: keys away when she gets home"
mode: single
triggers:
  - trigger: state
    entity_id: person.jane
    to: home
    not_from: [unknown, unavailable]     # don't fire when Home Assistant restarts
actions:
  - action: script.lite_brite_show
    data:
      slot: keys
      message: "Welcome home! :key: Keys away first :smile:"
      color: orange
      effect: flash
      duration: 30
      expires_in: 30                     # minutes; drop it if nobody comes through the door</code></pre>
        {check("Test it without leaving the house", "<b>Developer tools → States</b>, find her person entity, set its state to <code>not_home</code> and press <i>Set state</i>; then set it to <code>home</code>. The automation's <i>last triggered</i> updates and <b>Waiting messages</b> goes to 1. Walk up to the sign: three orange flashes, the message scrolls for 30 seconds, the <b>Message</b> event reports <code>shown</code>. Then wait for the real thing: the next time she comes home.")}
        {table(["Worth knowing", ""], [
            ["Motion can't tell people apart", "If someone else walks past first, they get her greeting; the 30-minute expiry keeps a stale one from lingering. For a stricter version add a door sensor to the trigger, or a condition that nobody else is home."],
            ["Expiry needs the sign's clock", "The sign sets it from an internet time server on each wake. If its network has no internet access, point <code>LB_NTP_SERVER</code> at your router; without a clock, messages never expire (they still show)."],
            ["Restarts don't fire it", "The <code>not_from</code> list ignores the <code>unknown → home</code> transition at startup."],
            ["She's already home when you set it up", "Nothing fires until she leaves and comes back. Use the States trick above to test."],
        ])}
""")


# ---------------------------------------------------------------- step 18
S18 = step("s18", 18, "Live with it: more reminders, updates, charging", f"""
        <div class="cols">
          <div>
            <h3>More reminders</h3>
            <p>Every automation uses the same show-message script. The repo's <code>homeassistant/automations/more_examples.yaml</code> has complete ones to paste:</p>
            <ul>
              <li><b>Trash night:</b> Sunday 18:00, <i>Clear after showing</i> off, so it greets everyone who walks past until a second automation clears it at 08:00 Monday.</li>
              <li><b>Umbrella:</b> <code>weather.home</code> turns <i>rainy</i> → "☔ {{sky blue}}Rain today{{}} - grab an umbrella", expires in 4 hours.</li>
              <li><b>Package:</b> a porch sensor → amber, pulse, priority 5 so it jumps the queue.</li>
              <li><b>Was it seen?</b> the sign's <b>Message</b> event with <code>event_type: shown</code> and slot <code>keys</code> → a notification to your phone.</li>
            </ul>
            <p>One-offs: type into the <b>Message</b> text box on the device page; it shows to the next person and the box empties. Standing reminders ("dog walked?"): the show script with <i>Clear after showing</i> off, then the clear script when done.</p>
            <h3>Settings that matter</h3>
            <ul>
              <li><b>Brightness</b> 40-60 % through smoked acrylic. It's the biggest lever on battery while a message shows.</li>
              <li><b>Listen after motion</b> 20 s: how long the sign stays connected after a walk-by in case Home Assistant is a moment late. 10 s saves battery on a busy hallway.</li>
              <li><b>Check-in interval</b> 60 min: how often it reports the battery. Settings you change while it sleeps apply at the next check-in or walk-by, whichever is first.</li>
            </ul>
          </div>
          <div>
            <h3>Updates over Wi-Fi</h3>
            <p>Turn on the sign's <b>Stay awake</b> switch in Home Assistant (it picks it up at its next wake; walk past it). <b>Awake</b> stays on. Then from the repo's <code>firmware</code> folder:</p>
<pre><code>LB_OTA_PASSWORD=your-ota-password pio run -e xiao_esp32s3_ota -t upload</code></pre>
            <p>(PowerShell: <code>$env:LB_OTA_PASSWORD="..."; pio run -e xiao_esp32s3_ota -t upload</code>.) The sign reboots into the new firmware; <b>Stay awake</b> turns itself off after 30 minutes. If mDNS doesn't resolve <code>lite-brite-entryway.local</code>, add <code>upload_port = 192.168.1.60</code> (the sign's IP) to the OTA environment in <code>platformio.ini</code>.</p>
            <h3>Charging</h3>
            <p>USB-C through the slot in the bottom. The XIAO charges at 100 mA: a flat 6600 mAh pack takes about three days, and the sign keeps working meanwhile. Faster: switch off, unplug the pack, charge it on the external charger. The <b>Battery</b> sensor and a red battery icon after messages tell you when; below 3.5 V the sign stops lighting the panel but keeps every waiting message, and shows them once it's charged.</p>
            <h3>A second sign</h3>
            <p>Build it with a different <code>LB_DEVICE_ID</code> and <code>LB_DEVICE_NAME</code> in a new <code>platformio.ini</code> environment; it registers as its own device, and the scripts and blueprint take a <i>Sign</i> field to address it.</p>
          </div>
        </div>
        {table(["If, months later...", "Then"], [
            ["<b>Battery</b> drops 5 % a day instead of 0.5 %", "False PIR triggers: <b>Last wake reason</b> is always <i>motion</i> and <b>Motion</b> fires with nobody there. Re-aim, or move it away from a heater/window."],
            ["Messages arrive 10-20 s late", "Your router changed channel and the sign's cached access point is stale; it re-scans and caches again on its own. If it persists, Wi-Fi signal: the serial log's <code>rssi</code>."],
            ["Entities all <i>unavailable</i> for hours", "The sign stopped waking: empty battery (charge it), or the switch got knocked off."],
            ["The sign shows an icon of a red Wi-Fi symbol or \"No MQTT\" when you walk past", "It couldn't connect: Wi-Fi password changed, Home Assistant's IP changed, broker stopped. Fix the cause; the sign retries on every wake."],
        ])}
        <p>That's the build. The firmware's full documentation, the MQTT API for Node-RED or anything else, the power budget and the first power-up checklist are in the <a href="https://github.com/brewer-michael/lite-brite">repo's docs folder</a>.</p>
""")
