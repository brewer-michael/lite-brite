"""Steps 5-9: the breadboard build, with hole-accurate diagrams from boards.py."""
from . import boards as B
from .figures import t, lines, panel, arrow, callout, meter, probe, figure, table, check, warn, step, needs, resistor_h, BAND, FG, MUTED, ACCENT, LINE, CODE, PANEL, RED, BLK, GRN, BLU, ORG, PINK


# ---------------------------------------------------------------- step 5
def fig_bb_anatomy():
    b = ""
    b += panel(10, 10, 420, 220, None, "How the holes connect")
    # five-hole strips
    for c in range(6):
        x = 50 + c * 40
        for r in range(5):
            y = 50 + r * 16
            b += f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="#8f8a7c"/>'
        b += f'<rect x="{x - 8}" y="42" width="16" height="72" rx="4" fill="none" stroke="{ACCENT}" stroke-dasharray="3 2"/>'
        for r in range(5):
            y = 150 + r * 16
            b += f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="#8f8a7c"/>'
        b += f'<rect x="{x - 8}" y="142" width="16" height="72" rx="4" fill="none" stroke="{ACCENT}" stroke-dasharray="3 2"/>'
    b += f'<rect x="30" y="122" width="240" height="14" fill="{LINE}"/>' + t(150, 132, "channel", 8, "middle", MUTED)
    b += t(300, 70, "a-e of one column:", 10) + t(300, 84, "one net", 10, weight=600)
    b += t(300, 170, "f-j of the same column:", 10) + t(300, 184, "a different net", 10, weight=600)
    b += t(300, 120, "Across the channel:", 10) + t(300, 134, "not connected", 10, weight=600)
    b += panel(440, 10, 440, 220, None, "Rails, and the split to watch for")
    for i, (yy, col, lab) in enumerate(((50, RED, "+ rail: one net along the whole edge"), (70, "#3a4a9a", "− rail: one net along the whole edge"))):
        b += f'<line x1="470" y1="{yy}" x2="860" y2="{yy}" stroke="{col}" stroke-width="2"/>'
        for c in range(25):
            if c % 6 == 5:
                continue
            b += f'<rect x="{472 + c * 16}" y="{yy + 6}" width="6" height="6" fill="#8f8a7c"/>'
        b += t(470, yy - 6 if i == 0 else yy + 24, lab, 9, color=MUTED)
    b += f'<line x1="470" y1="130" x2="650" y2="130" stroke="{RED}" stroke-width="2"/><line x1="680" y1="130" x2="860" y2="130" stroke="{RED}" stroke-width="2"/>'
    b += f'<rect x="652" y="122" width="26" height="16" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>'
    b += t(470, 118, "Some boards break every rail in the middle. The painted line has a gap:", 9, color=MUTED)
    b += t(470, 156, "If yours does, bridge each rail across the gap with a short jumper, or", 9, color=MUTED)
    b += t(470, 170, "everything right of column 30 is dead. Test it: continuity between the", 9, color=MUTED)
    b += t(470, 184, "rail's first and last hole should beep.", 9, color=MUTED)
    b += f'<path d="M640 134 Q665 150 690 134" fill="none" stroke="{BLK}" stroke-width="2.2"/>'
    b += t(470, 212, "Push jumpers in until they stop: a loose jumper is the commonest fault.", 9)
    return figure(b, 890, 240, "A breadboard's five-hole strips and its rails. Everything in the next five steps is described by hole: a letter for the row, a number for the column.", "Breadboard anatomy")


S5 = step("s5", 5, "Lay out the breadboard", f"""
        {needs(["full-size breadboard", "the XIAO from Step 3", "jumper wires", "the battery (not plugged in yet)"])}
        <p>From here on every connection is named by its hole, the way they're printed on the breadboard: rows <b>a to e</b> above the channel and <b>f to j</b> below it, columns <b>1 to 63</b> left to right. The five holes of one column on one side of the channel are joined; the two sides aren't. The four power rails run along the edges.</p>
        {fig_bb_anatomy()}
        {B.bb_figure(5, (1, 14), "Step 5 placed: the XIAO in rows b and f, columns 1-7, with its USB-C port hanging off the left end; its GND pin to the top GND rail; the battery taps into the left end of the top rails; the two GND rails bridged at the right end.", "Breadboard after step 5")}
        <h3>Decide the rails</h3>
        <p>Top outer rail (the red line): <b>BAT+</b>, the raw battery. Top inner: <b>GND</b>. Bottom inner: <b>GND</b>. Bottom outer: <b>LED+</b>, the battery voltage <i>after</i> the switch, which only the panel sees. Keeping BAT+ and LED+ on different rails is what makes the "is the panel really off?" test in Step 8 a single meter reading. Mark the rails with a strip of tape and a pen.</p>
        <h3>Seat the XIAO</h3>
        <p>Its two rows of pins are 0.6 inches apart, which is not the usual 0.3 inch chip spacing, so it sits off-center on the channel: the pins go in rows <b>b</b> and <b>f</b>. Put the USB-C end at the left edge so the connector hangs past the end of the board and a cable can reach it. Line the 14 pins up over b1-b7 and f1-f7, then press straight down on the metal shield with a thumb until the board bottoms out on the header spacers. If it fights you, a pin is bent: lift it off and straighten the pin with pliers.</p>
        {B.table([
            ("XIAO, top row (row b)", "b1 · b2 · b3 · b4 · b5 · b6 · b7", "5V · GND · 3V3 · D10 · D9 · D8 · D7", "only row <b>a</b> is reachable above these pins; the body covers c-e"),
            ("XIAO, bottom row (row f)", "f1 · f2 · f3 · f4 · f5 · f6 · f7", "D0 · D1 · D2 · D3 · D4 · D5 · D6", "rows g-j are free below each pin"),
            ("Jumper (black)", "a2 (GND)", "top inner rail (GND)", "the XIAO's ground"),
            ("Battery tap, red", "XIAO BAT+ pad", "top outer rail, first hole", "BAT+"),
            ("Battery tap, black", "XIAO BAT− pad", "top inner rail, first hole", "GND"),
            ("Jumper (black)", "top inner rail, column 62", "bottom inner rail, column 62", "joins the two GND rails"),
        ])}
        <p>The pins this build uses, and where you can reach them:</p>
        {table(["Pin", "GPIO", "Hole", "Reachable holes", "Role"], [
            ["D0", "1", "f1", "g1-j1", "PIR output; wakes the chip from deep sleep"],
            ["D1", "2", "f2", "g2-j2", "battery voltage (through the divider)"],
            ["D3", "4", "f4", "g4-j4", "LED data"],
            ["D4", "5", "f5", "g5-j5", "LED power switch"],
            ["GND", "", "b2", "a2", "ground"],
            ["3V3", "", "b3", "a3", "PIR power (the regulator stays on in deep sleep)"],
        ], code_cols=(2, 3))}
        <p>D2, D5-D10 and 5V stay empty. Don't connect anything to <b>5V</b>: on battery it carries nothing, and on USB it would feed 5 V where the design expects 4.2 V at most.</p>
        {warn("Rail break", "Some 830-point boards split each rail at the middle (a gap in the painted line near column 30). If yours does, add a jumper across the gap on all four rails before going on, or Steps 6, 8 and 9 will mysteriously fail.")}
        {check("Check", "Meter on continuity (beep). Top inner rail to a2: beep. Top inner rail at column 1 to bottom inner rail at column 62: beep (the bridge, and no rail split in the way). Top outer rail to top inner rail: <b>silence</b>. Red tap to the top outer rail anywhere along it: beep. Then plug the battery in and press <b>R</b>: the serial log starts (if USB is connected) and <b>Awake</b> turns on in Home Assistant.")}
""")


# ---------------------------------------------------------------- step 6
def fig_pir_module():
    b = ""
    b += panel(10, 10, 300, 230, None, "AM312 module, 4× life size")
    b += f'<rect x="90" y="110" width="120" height="70" rx="4" fill="#1f6b3a" stroke="#0b2a17"/>'
    b += f'<circle cx="150" cy="100" r="40" fill="#f3f3f0" stroke="#bbb"/><circle cx="150" cy="100" r="30" fill="none" stroke="#ddd"/><circle cx="150" cy="100" r="18" fill="none" stroke="#ddd"/>'
    for i, lab in enumerate(("−", "O", "+")):
        px = 120 + i * 30
        b += f'<rect x="{px - 2}" y="180" width="4" height="40" fill="#aaa"/>' + t(px, 172, lab, 11, "middle", "#fff", 700) + t(px, 232, ("GND", "OUT", "VCC")[i], 9, "middle")
    b += t(230, 60, "fresnel lens:", 9, color=MUTED) + t(230, 74, "aim this at the", 9, color=MUTED) + t(230, 88, "door", 9, color=MUTED)
    b += panel(320, 10, 560, 230, None, "What it does")
    b += lines(334, 40, [
        "It watches for a warm body moving across its 100° field of view, out to about 3 m (5 m for a",
        "person walking straight at it). When it sees one, OUT goes to 3.3 V and stays there for about",
        "2 seconds after the motion stops. That rising edge is what wakes the XIAO from deep sleep.",
        "",
        "It draws about 15 µA, which is why it can stay powered all the time from the XIAO's 3V3 pin.",
        "After power-up it needs 10-30 seconds to settle; it may fire a few times on its own during that.",
        "",
        "Things that false-trigger it: a heater, sunlight sweeping across a wall, a cat, the XIAO's",
        "Wi-Fi radio if it's closer than about 10 cm. Every false trigger costs a wake (0.2 mAh);",
        "placement matters more than anything else for battery life.",
    ], 9.5, 14)
    return figure(b, 890, 250, "The AM312: three pins, a lens, nothing to adjust. Read the pin marks from the back of the board: − is GND, O is OUT, + is VCC.", "AM312 PIR module")


S6 = step("s6", 6, "Wire the motion sensor", f"""
        {needs(["AM312 mini PIR (BOM #3)", "one 100 nF capacitor", "three jumper wires: black, blue, and one other color", "a long jumper (at least 15 cm)"])}
        {fig_pir_module()}
        {B.bb_figure(6, (44, 58), "Step 6 placed: the PIR at e50-e52 at the far right, 43 columns (11 cm) from the XIAO's antenna. GND to the top rail, OUT across the board to D0, VCC to the XIAO's 3V3 at a3, and a 100 nF over the sensor's power pins.", "Breadboard after step 6")}
        <ol>
          <li>Hold the sensor lens-up with the three pins toward you, and find the <code>−</code> mark on the back of its little board. That pin is GND. Push the three pins into <b>e50, e51, e52</b> with the <code>−</code> pin in column 50, so the order left to right is GND, OUT, VCC. The far right end of the board is deliberate: the sensor must be at least 10 cm from the XIAO's antenna or Wi-Fi bursts will trigger it.</li>
          <li>Black jumper from <b>a50</b> to the <b>top inner rail (GND)</b>.</li>
          <li>Blue jumper from <b>d51</b> (OUT) all the way to <b>j1</b> (D0). It's a long wire; route it along the channel, not over the XIAO.</li>
          <li>Pink (or any color) jumper from <b>d52</b> (VCC) to <b>a3</b> (3V3). a3 is the only hole on the 3V3 pin's strip that the XIAO's body doesn't cover.</li>
          <li>100 nF capacitor from <b>b50</b> to <b>b52</b>: bend its legs out to 0.2 inch (two holes apart). It sits across the sensor's power pins and keeps Wi-Fi noise on the 3.3 V line from upsetting it.</li>
        </ol>
        {B.table([
            ("AM312 PIR", "e50 · e51 · e52", "GND · OUT · VCC", "lens up, − mark at column 50"),
            ("Jumper (black)", "a50", "top inner rail (GND)", "PIR GND"),
            ("Jumper (blue)", "d51", "j1", "PIR OUT → D0"),
            ("Jumper (pink)", "d52", "a3", "PIR VCC → XIAO 3V3"),
            ("100 nF", "b50", "b52", "across VCC and GND, legs bent to 0.2 in"),
        ])}
        {check("Check", "Press <b>R</b> and wait 30 seconds for the sensor to settle. Open the sign's device page in Home Assistant and wave a hand 30 cm over the lens: <b>Motion</b> turns on within a second and off two seconds later. In the serial log the same wave prints a <code>motion</code> line. Now wait for the minute to pass and <code>sleeping 3600s (motion wake on)</code> to print; the serial port disappears. Wave again: the port comes back and the first line says <code>wake=motion #2</code>. That's the whole wake mechanism working.")}
        {table(["Problem", "Fix"], [
            ["<b>Motion</b> never turns on", "Pin order (GND OUT VCC; the − mark is GND). d51 → j1 jumper seated. 3.3 V on the VCC pin? (meter: a3 to GND = 3.3 V)."],
            ["<b>Motion</b> is on constantly", "Sensor still settling (wait 30 s); sensor within 10 cm of the XIAO; a heater or a sunny window in its view; the 100 nF missing. The log says <code>PIR stuck</code> and the firmware stops counting it after a minute, but the battery still pays."],
            ["Wakes from sleep but no motion line", "That's a timer wake (<code>wake=timer</code>): the hourly check-in. Only <code>wake=motion</code> comes from the sensor."],
        ])}
""")


# ---------------------------------------------------------------- step 7
def fig_resistor_codes():
    b = ""
    b += panel(10, 10, 420, 230, None, "Read the bands")
    items = [("470 kΩ", ["yellow", "violet", "yellow", "gold"], "yellow · violet · yellow · gold", "4 7 × 10,000"),
             ("100 kΩ", ["brown", "black", "yellow", "gold"], "brown · black · yellow · gold", "1 0 × 10,000"),
             ("10 kΩ", ["brown", "black", "orange", "gold"], "brown · black · orange · gold", "1 0 × 1,000"),
             ("470 Ω", ["yellow", "violet", "brown", "gold"], "yellow · violet · brown · gold", "4 7 × 10")]
    for i, (name, bands, text, math) in enumerate(items):
        y = 56 + i * 44
        b += resistor_h(30, y, [BAND[c] for c in bands], 80)
        b += t(124, y + 4, name, 11, weight=700) + t(190, y - 4, text, 9, color=MUTED) + t(190, y + 10, math, 9, color=MUTED, mono=True)
    b += t(24, 228, "Gold band on the right. If you can't tell yellow from orange, measure with the meter on Ω.", 9)
    b += panel(440, 10, 440, 230, None, "What the divider does")
    b += f'<line x1="480" y1="50" x2="480" y2="200" stroke="{FG}" stroke-width="1.6"/>'
    b += t(486, 48, "BAT+  4.2 V max", 10, weight=600)
    b += f'<rect x="470" y="70" width="20" height="40" fill="#e9d9b4" stroke="#a08f63"/>' + t(498, 94, "470 kΩ", 10)
    b += f'<circle cx="480" cy="125" r="4" fill="{BLU}"/>' + t(498, 129, "midpoint → D1: exactly half, 2.1 V max", 10, weight=600)
    b += f'<rect x="470" y="140" width="20" height="40" fill="#e9d9b4" stroke="#a08f63"/>' + t(498, 164, "470 kΩ", 10)
    b += t(486, 204, "GND", 10, weight=600)
    b += f'<path d="M480 125 H560 V150 H570" stroke="{FG}" stroke-width="1.4" fill="none"/><line x1="560" y1="150" x2="560" y2="160" stroke="{FG}"/><line x1="553" y1="160" x2="567" y2="160" stroke="{FG}"/><line x1="553" y1="166" x2="567" y2="166" stroke="{FG}"/>' + t(574, 166, "100 nF: holds the reading steady", 9, color=MUTED)
    b += lines(640, 70, ["The ESP32's analog input tops out at", "about 3.1 V, so it can't read the", "battery directly. Two equal resistors",
                          "halve it; the firmware multiplies by 2.", "", "470 kΩ + 470 kΩ = 940 kΩ across the",
                          "battery: 4.2 V ÷ 940 kΩ = 4.5 µA, all", "day, every day. Smaller resistors", "would read a little better and cost",
                          "a lot more battery."], 9.5, 13.5)
    return figure(b, 890, 250, "The four resistor values in this build and how to tell them apart, plus what the divider is for.", "Resistor color codes and the divider")


S7 = step("s7", 7, "Wire the battery divider", f"""
        {needs(["two 470 kΩ resistors", "one 100 nF capacitor", "three jumpers: red, black, blue", "multimeter"])}
        {fig_resistor_codes()}
        {B.bb_figure(7, (1, 22), "Step 7 placed: two 470 kΩ in series from BAT+ (column 10) through the midpoint (column 14) to GND (column 18), a 100 nF from the midpoint to GND, and the midpoint wired to D1.", "Breadboard after step 7")}
        <ol>
          <li>Find the two 470 kΩ (yellow-violet-yellow). Measure one on the meter's Ω setting to be sure: 447 to 493 kΩ is within the 5 % band. Bend each lead down 90° at 0.4 inch apart (four holes).</li>
          <li>First 470 kΩ from <b>e10</b> to <b>e14</b>. Second from <b>d14</b> to <b>d18</b>. Column 14 is now the midpoint, column 10 will be BAT+, column 18 will be GND.</li>
          <li>100 nF from <b>b14</b> to <b>b18</b>, legs bent to 0.4 inch.</li>
          <li>Red jumper <b>a10</b> → top outer rail (BAT+). Black jumper <b>a18</b> → top inner rail (GND).</li>
          <li>Blue jumper <b>c14</b> → <b>j2</b> (D1).</li>
        </ol>
        {B.table([
            ("470 kΩ", "e10", "e14", "BAT+ side to midpoint"),
            ("470 kΩ", "d14", "d18", "midpoint to GND side"),
            ("100 nF", "b14", "b18", "midpoint to GND, legs bent to 0.4 in"),
            ("Jumper (red)", "a10", "top outer rail (BAT+)", ""),
            ("Jumper (black)", "a18", "top inner rail (GND)", ""),
            ("Jumper (blue)", "c14", "j2", "midpoint → D1"),
        ])}
        {check("Check", "Meter on DC volts, black probe on the GND rail. Red on a10: battery voltage (say 3.95 V). Red on c14: half of that (1.97 V). Red on j2: the same. Then press <b>R</b> and read the first log line: <code>battery=3950mV (ok)</code>, and on the device page <b>Battery voltage</b> 3.95 V, <b>Battery</b> about 80 %. Compare with the meter across the battery itself: within 0.05 V is fine.")}
        <p><b>If it reads more than 0.05 V off:</b> the two resistors aren't quite equal. Compute <code>meter ÷ reported × 2.0</code> (for example 3.95 ÷ 4.02 × 2.0 = 1.965) and put that in <code>platformio.ini</code> under the <code>xiao_esp32s3</code> environment: <code>-D LB_VBAT_DIVIDER=1.965f</code>. Reflash. A mismatch only shifts the battery percentage a little, but the low-battery thresholds are in volts, so it's worth the two minutes.</p>
        {table(["Reading at c14", "Meaning"], [
            ["0 V", "e10 → e14 resistor not in column 10/14, or a10 jumper missing."],
            ["Full battery voltage", "d14 → d18 resistor or a18 jumper missing (no path to GND)."],
            ["Half the battery, but Home Assistant shows 0 V", "The blue jumper isn't in j2, or the XIAO's D1 pin isn't in f2."],
        ])}
""")


# ---------------------------------------------------------------- step 8
def fig_switch_parts():
    b = ""
    b += panel(10, 10, 280, 200, None, "2N7000, flat face toward you")
    b += f'<path d="M98 120 V72 A32 32 0 0 1 162 72 V120 Z" fill="#1a1a1a" stroke="#444"/>'
    for i, lab in enumerate("SGD"):
        px = 105 + i * 25
        b += f'<rect x="{px - 2}" y="120" width="4" height="40" fill="#aaa"/>' + t(px, 176, lab, 11, "middle", weight=700)
    b += t(130, 96, "2N7000", 9, "middle", "#ddd", mono=True)
    b += t(24, 196, "Printed flat side toward you, legs down: S, G, D.", 9)
    b += panel(300, 10, 290, 200, None, "1000 µF electrolytic")
    b += f'<rect x="380" y="50" width="60" height="90" rx="6" fill="#1d1d1d" stroke="#444"/><rect x="383" y="52" width="14" height="86" fill="#bbb"/>'
    b += t(390, 100, "−", 14, "middle", "#1d1d1d", 700)
    b += f'<rect x="398" y="140" width="4" height="40" fill="#aaa"/><rect x="420" y="140" width="4" height="30" fill="#aaa"/>'
    b += t(400, 196, "−  short leg, stripe", 9, "middle") + t(470, 196, "", 9)
    b += t(460, 160, "+  long leg", 9, "start")
    b += t(314, 42, "Polarity matters: backwards, it heats up and vents.", 9)
    b += panel(600, 10, 280, 200, None, "The breakout from Step 4")
    b += f'<rect x="690" y="60" width="90" height="60" rx="5" fill="#2a3b8f" stroke="#111"/>' + f'<rect x="725" y="80" width="20" height="18" fill="#111"/>'
    for i, lab in enumerate("GSD"):
        px = 710 + i * 25
        b += f'<rect x="{px - 2}" y="120" width="4" height="40" fill="#aaa"/>' + t(px, 176, lab, 11, "middle", weight=700)
    b += t(614, 196, "G S D left to right, as you labeled it.", 9)
    return figure(b, 890, 220, "The three parts you can get backwards in this step.", "Identifying the switch parts")


S8 = step("s8", 8, "Build the LED power switch", f"""
        {needs(["2N7000", "AO3401A breakout from Step 4", "two 100 kΩ, one 10 kΩ", "one 100 nF", "the 1000 µF electrolytic", "jumpers: 2 black, 2 red (one at least 15 cm), 1 orange, 1 blue"])}
        <p>WS2812B LEDs draw about 0.7 mA each even when they're dark; 256 of them is 180 mA, which would flatten the battery in a day. So the panel's supply has to be cut off completely while the sign sleeps. That's this circuit: a P-channel MOSFET in the panel's positive lead, held <em>off</em> by a pull-up resistor, and pulled <em>on</em> by the 2N7000 when the XIAO raises D4. The resistors are what make "off" the default, including while the chip is asleep and its pins are floating; the 100 nF turns the switch on gently so the 1000 µF filling up doesn't dip the battery and reset the chip.</p>
        {fig_switch_parts()}
        {B.bb_figure(8, (19, 40), "Step 8 placed, all in the bottom half: the 2N7000 at f22-f24, its gate pull-down to column 27 (GND), the 10 kΩ to column 28 (the P-MOSFET gate node), the AO3401A breakout at f28-f30, the gate pull-up and 100 nF to column 32 (BAT+, brought down from the top rail), the drain to the bottom LED+ rail, and the 1000 µF across the bottom rails.", "Breadboard after step 8")}
        <p>Column 28 is the P-MOSFET's gate node. Column 32 is a BAT+ node in the bottom half, fed by one long jumper from the top rail. Columns 22 and 27 are GND. Build it in this order, pressing every lead fully home:</p>
        <ol>
          <li><b>2N7000</b> into <b>f22, f23, f24</b>, flat face toward the bottom edge of the board, so S is in 22, G in 23, D in 24.</li>
          <li>Black jumper <b>j22</b> → bottom inner rail (GND). That grounds the source.</li>
          <li>100 kΩ from <b>g23</b> to <b>g27</b> (gate pull-down), and black jumper <b>j27</b> → bottom inner rail (GND).</li>
          <li>Blue jumper <b>h23</b> → <b>g5</b>: the gate is driven by D4.</li>
          <li>10 kΩ from <b>i24</b> to <b>i28</b>: the 2N7000's drain pulls the P-gate node down through it.</li>
          <li><b>AO3401A breakout</b> into <b>f28, f29, f30</b> with G in 28, S in 29, D in 30.</li>
          <li>100 kΩ from <b>g28</b> to <b>g32</b> (gate pull-up) and 100 nF from <b>h28</b> to <b>h32</b>, legs bent to 0.4 inch.</li>
          <li>Short red jumper <b>i29</b> → <b>i32</b>: the source sits on the BAT+ node.</li>
          <li>Long red jumper <b>j32</b> → top outer rail (BAT+), near column 33. Route it straight across; it's the only wire that crosses from the top rails to the bottom half.</li>
          <li>Orange jumper <b>j30</b> → bottom outer rail (LED+). The drain is the switched output.</li>
          <li>1000 µF: <b>long leg (+)</b> into the bottom outer rail (LED+) at column 35, <b>short leg (stripe, −)</b> into the bottom inner rail (GND) at column 36. Bend the leads apart to reach; the can lies on its side.</li>
        </ol>
        {B.table([
            ("2N7000", "f22 · f23 · f24", "S · G · D", "flat face toward the bottom edge of the board"),
            ("Jumper (black)", "j22", "bottom inner rail (GND)", "2N7000 source"),
            ("100 kΩ", "g23", "g27", "gate pull-down"),
            ("Jumper (black)", "j27", "bottom inner rail (GND)", ""),
            ("Jumper (blue)", "h23", "g5", "2N7000 gate ← XIAO D4"),
            ("10 kΩ", "i24", "i28", "2N7000 drain → P-gate node"),
            ("AO3401A breakout", "f28 · f29 · f30", "G · S · D", "as labeled on the breakout"),
            ("100 kΩ", "g28", "g32", "gate pull-up to BAT+"),
            ("100 nF", "h28", "h32", "gate to BAT+, slows the switch-on"),
            ("Jumper (red)", "i29", "i32", "AO3401A source → BAT+ node"),
            ("Jumper (red, long)", "j32", "top outer rail (BAT+), column 33", "brings BAT+ to the bottom half"),
            ("Jumper (orange)", "j30", "bottom outer rail (LED+)", "AO3401A drain → LED+ rail"),
            ("1000 µF", "bottom outer rail, column 35 (+)", "bottom inner rail, column 36 (−)", "stripe = negative leg"),
        ])}
        {check("Check, before the panel is connected", "Meter on DC volts, black probe on GND. <b>Idle:</b> red on j32 (BAT+ node): battery voltage. Red on g28 (P-gate): battery voltage too, held up by the pull-up. Red on the LED+ rail: <b>0 V</b>. <b>Switched on:</b> in Home Assistant open the sign's device page, find <b>Wiring test</b> under Diagnostic (it's disabled by default: click <i>+N entities not shown</i>, open it, enable it), and press it. For about ten seconds: g28 drops to about 0.1 V, and the LED+ rail reads battery voltage. Then both return to idle. The 1000 µF makes the LED+ rail fall back slowly (a few seconds); that's normal.")}
        {table(["Reading", "Meaning"], [
            ["LED+ rail at battery voltage all the time", "The 100 kΩ pull-up at g28-g32 is missing or in the wrong column, so the gate floats low; or the breakout is in backwards (S and D swapped: the body diode conducts). Check the G S D labels against f28-f30."],
            ["LED+ never comes on, g28 stays at battery voltage during the test", "The 2N7000 isn't pulling: it's turned round (D in 22), the j22 ground is missing, or the blue h23-g5 jumper is loose. Meter on g23 during the test: it should read 3.3 V."],
            ["g28 drops to ~0.1 V but LED+ stays at 0 V", "The breakout's S (f29) has no BAT+: the i29-i32 or j32 jumper. Or the orange j30 jumper."],
            ["The XIAO reboots when the test starts", "The 100 nF at h28-h32 is missing (the switch snaps on and the inrush into the 1000 µF dips the battery), or the battery is nearly flat."],
            ["LED+ reads ~0.6 V idle", "Breakout in backwards: that's the body diode. Turn it round."],
        ])}
        <figure>
          <svg viewBox="0 0 980 360" role="img" aria-label="Schematic of the high-side switch">
            <line class="wire red" x1="60" y1="40" x2="840" y2="40"/><text x="60" y="32" fill="#d33">BAT+</text>
            <line class="wire blk" x1="60" y1="330" x2="840" y2="330"/><text x="60" y="350" fill="#777">GND</text>
            <rect class="box" x="400" y="80" width="40" height="18"/><text x="420" y="74" text-anchor="middle">100k</text>
            <line class="wire" x1="420" y1="40" x2="420" y2="80"/><line class="wire" x1="420" y1="98" x2="420" y2="160"/>
            <line class="wire" x1="500" y1="40" x2="500" y2="85"/><line class="wire" x1="485" y1="85" x2="515" y2="85"/><line class="wire" x1="485" y1="93" x2="515" y2="93"/><line class="wire" x1="500" y1="93" x2="500" y2="160"/><text x="528" y="93">100 nF</text>
            <line class="wire" x1="420" y1="160" x2="560" y2="160"/>
            <text class="lbl" x="440" y="150">P-gate node (column 28)</text>
            <rect class="chip" x="560" y="120" width="120" height="80" rx="6"/><text x="620" y="150" text-anchor="middle" font-weight="600">AO3401A</text><text class="lbl" x="620" y="170" text-anchor="middle">f28 G · f29 S · f30 D</text>
            <line class="wire red" x1="620" y1="40" x2="620" y2="120"/><text x="630" y="110">S</text>
            <line class="wire org" x1="620" y1="200" x2="620" y2="260"/><text x="630" y="225">D</text>
            <line class="wire org" x1="620" y1="260" x2="840" y2="260"/><text x="760" y="252" fill="var(--accent)">LED+ rail (to the panel)</text>
            <line class="wire" x1="720" y1="260" x2="720" y2="285"/><line class="wire" x1="700" y1="285" x2="740" y2="285"/><line class="wire" x1="700" y1="295" x2="740" y2="295"/><line class="wire" x1="720" y1="295" x2="720" y2="330"/><text x="748" y="295">1000 µF, + up</text>
            <rect class="box" x="300" y="190" width="18" height="40"/><text x="285" y="214" text-anchor="end">10k</text>
            <line class="wire" x1="309" y1="160" x2="309" y2="190"/><line class="wire" x1="309" y1="160" x2="420" y2="160"/>
            <line class="wire" x1="309" y1="230" x2="309" y2="250"/>
            <rect class="chip" x="250" y="250" width="120" height="50" rx="6"/><text x="310" y="272" text-anchor="middle" font-weight="600">2N7000</text><text class="lbl" x="310" y="290" text-anchor="middle">f22 S · f23 G · f24 D</text>
            <text x="318" y="246">D</text>
            <line class="wire" x1="330" y1="300" x2="330" y2="330"/><text x="338" y="322">S</text>
            <line class="wire" x1="250" y1="275" x2="150" y2="275"/><text x="238" y="268" text-anchor="end">G</text>
            <rect class="chip" x="60" y="250" width="90" height="50" rx="6"/><text x="105" y="272" text-anchor="middle" font-weight="600">XIAO D4</text><text class="lbl" x="105" y="290" text-anchor="middle">GPIO 5, hole g5</text>
            <rect class="box" x="190" y="290" width="18" height="30"/><text x="215" y="310">100k</text>
            <line class="wire" x1="199" y1="275" x2="199" y2="290"/><line class="wire" x1="199" y1="320" x2="199" y2="330"/>
          </svg>
          <figcaption>The same circuit as a schematic, with the breadboard holes named. D4 high turns on the 2N7000, which pulls the P-MOSFET's gate low through the 10 kΩ and connects the panel to the battery. With D4 low or floating, the 100 kΩ pull-down keeps the 2N7000 off and the 100 kΩ pull-up keeps the panel off.</figcaption>
        </figure>
""")


# ---------------------------------------------------------------- step 9
def fig_panel_ends():
    b = ""
    b += panel(10, 10, 560, 200, None, "Find the input end")
    b += f'<rect x="60" y="60" width="440" height="110" rx="4" fill="#0d0d10" stroke="#333"/>'
    for r in range(4):
        for c in range(16):
            b += f'<rect x="{72 + c * 27}" y="{72 + r * 24}" width="10" height="10" rx="2" fill="#2a2a2e"/>'
    for x in (120, 200, 280, 360, 440):
        b += t(x, 118, "►", 14, "middle", "#666")
    b += t(80, 160, "DIN", 9, "start", "#aaa") + t(470, 160, "DOUT", 9, "end", "#aaa")
    b += f'<rect x="24" y="100" width="36" height="30" rx="4" fill="#f3f3f3" stroke="#999"/>' + t(42, 120, "JST", 8, "middle", "#333")
    b += f'<path d="M24 92 H4" stroke="{RED}" stroke-width="3"/><path d="M24 138 H4" stroke="#999" stroke-width="3"/>'
    b += f'<rect x="500" y="100" width="36" height="30" rx="4" fill="#f3f3f3" stroke="#999"/>' + t(518, 120, "JST", 8, "middle", "#333")
    b += f'<path d="M536 92 H556" stroke="{RED}" stroke-width="3"/><path d="M536 138 H556" stroke="#999" stroke-width="3"/>'
    b += t(24, 190, "The printed arrows point away from the input. Data goes in at DIN (left) and the chain runs to DOUT.", 9)
    b += t(24, 204, "Both ends have a 3-pin plug and two bare power wires. All four power wires get used.", 9)
    b += panel(580, 10, 300, 200, None, "What the wiring test should show")
    b += f'<rect x="600" y="60" width="260" height="70" rx="3" fill="#0d0d10" stroke="#333"/>'
    for r in range(8):
        for c in range(32):
            fill = "#2a2a2e"
            if r == 0 and c == 0: fill = "#e33"
            if r == 0 and c == 31: fill = "#3c3"
            if r == 7 and c == 0: fill = "#36f"
            if r == 2 and c == 11: fill = "#fff"
            b += f'<rect x="{603 + c * 8}" y="{63 + r * 8}" width="6" height="6" rx="1" fill="{fill}"/>'
    b += t(600, 150, "Red top-left, green top-right, blue bottom-left,", 9) + t(600, 164, "and a white dot walking each row left to right,", 9) + t(600, 178, "top row first. Anything else is a layout flag.", 9)
    return figure(b, 890, 220, "Which end is which on the panel, and the pattern the firmware's wiring test draws when the layout flags match your panel.", "Panel input end and wiring test pattern")


S9 = step("s9", 9, "Connect the LED panel", f"""
        {needs(["the 8 × 32 panel", "JST-SM 3-pin mating lead (BOM #12)", "470 Ω resistor", "four 20 AWG leads, 2 red 2 black, about 25 cm, ends stripped and tinned"])}
        {fig_panel_ends()}
        {B.bb_figure(9, (1, 30), "Step 9 placed: the 470 Ω from D3 to column 8, the panel's green data lead into i8, its red and white input-end leads into the bottom LED+ and GND rails near column 9, and the far-end power leads into the same rails at the right end.", "Breadboard after step 9, with the panel connected")}
        <ol>
          <li>Lay the panel flat on the bench, LEDs up, on a sheet of paper or foam (never on anything conductive). Find the input end: the arrows printed between the LEDs point <em>away</em> from it, and it's labeled DIN.</li>
          <li>Plug the mating JST-SM lead into the input end's plug. Its three wires follow the panel's: <b>red = power, white or black = ground, green = data</b>. Check the printing next to the panel's own connector; colors vary by maker.</li>
          <li>470 Ω from <b>j4</b> to <b>j8</b>. Push the lead's <b>green</b> wire into <b>i8</b>. The resistor damps ringing on the data line; without it the first LED often flickers.</li>
          <li>The lead's <b>red</b> wire into the <b>bottom outer rail (LED+)</b> at column 9, its <b>white</b> wire into the <b>bottom inner rail (GND)</b> at column 10.</li>
          <li>The panel's bare input-end power wires: solder or twist-and-tape them to a red and a black 20 AWG lead; red into the LED+ rail next to the plug's red, black into the GND rail next to it. (The plug's red and the bare red are the same net on the panel; using both just halves the current through each.)</li>
          <li>The far end's bare power wires: another red and black 20 AWG lead, red into the LED+ rail at column 57, black into the GND rail at column 58. Feeding both ends keeps the last column of LEDs as bright as the first; a 320 mm panel fed from one end alone goes visibly dimmer and pinker at the far end.</li>
        </ol>
        {B.table([
            ("470 Ω", "j4", "j8", "D3 → data, the resistor at the board end of the wire"),
            ("Panel data (green)", "i8", "panel DIN plug", "keep it under 20 cm"),
            ("Panel power, input end (red)", "bottom outer rail (LED+), column 9", "panel power wire", "20 AWG; never to BAT+"),
            ("Panel power, input end (white/black)", "bottom inner rail (GND), column 10", "panel GND wire", ""),
            ("Panel power, far end (red)", "bottom outer rail (LED+), column 57", "panel's output-end power wire", "feeds both ends"),
            ("Panel power, far end (white/black)", "bottom inner rail (GND), column 58", "panel's output-end GND wire", ""),
        ])}
        <p>Nothing from the panel ever goes to the BAT+ rail. The panel runs at the battery's 3.3-4.2 V rather than the 5 V on its label; WS2812B LEDs are fine down to about 3.5 V, and running them at battery voltage is what lets the XIAO's 3.3 V data signal count as a logic high without a level-shifter chip.</p>
        {check("Check", "Press <b>Wiring test</b> on the device page. Red at the top-left corner, green top-right, blue bottom-left, and a white dot walks each row left to right, top row first, about ten seconds in all. Then press <b>Show test message</b>: a rainbow \"Hello from lite-brite!\" flashes three times and scrolls across for 30 seconds. Afterwards, meter between the LED+ rail and GND: <b>0 V</b>, the panel is off again. If the panel is drawing power while dark you'd see it here first.")}
        {table(["What you see", "Fix"], [
            ["Nothing lights, LED+ rail at battery voltage during the test", "Data: the green wire in i8, the 470 Ω in j4-j8, the plug on the <i>input</i> end."],
            ["Nothing lights, LED+ rail at 0 V during the test", "Step 8's switch; go back to its check."],
            ["Only the first LED lights, or random colors, or flicker", "Marginal data: shorten the green wire, confirm the 470 Ω, check the panel isn't on a 5 V supply. A 1000 µF that's missing shows up here too."],
            ["Red is top-right (mirrored)", "<code>-D LB_MATRIX_FLIP_X=1</code> in <code>platformio.ini</code>, reflash."],
            ["Red is bottom-left (upside down)", "<code>-D LB_MATRIX_FLIP_Y=1</code>"],
            ["The white dot jumps around instead of walking", "Toggle <code>LB_MATRIX_SERPENTINE</code> or <code>LB_MATRIX_COLUMN_MAJOR</code> (0 or 1)."],
            ["Red shows as green (colors wrong)", "<code>-D LB_LED_COLOR_ORDER=RGB</code> (or another order; GRB is the default)."],
            ["Far end dimmer or pinkish", "The far-end power leads aren't connected, or thin wire. Both ends need 20 AWG."],
        ])}
""")
