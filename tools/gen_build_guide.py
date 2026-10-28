#!/usr/bin/env python3
"""Rebuild the step sections of docs/build-guide.html from tools/build_guide/.

    python3 tools/gen_build_guide.py

The page's hero, introduction and supplies sections are kept as they are in
the HTML; every <section class="step" id="sN"> is regenerated. The
breadboard and perfboard diagrams come from tools/build_guide/boards.py.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_guide import steps_1_4, steps_5_9, steps_10_14, steps_15_18  # noqa: E402

PAGE = ROOT / "docs" / "build-guide.html"

STEPS = {
    "s1": steps_1_4.S1, "s2": steps_1_4.S2, "s3": steps_1_4.S3, "s4": steps_1_4.S4,
    "s5": steps_5_9.S5, "s6": steps_5_9.S6, "s7": steps_5_9.S7, "s8": steps_5_9.S8, "s9": steps_5_9.S9,
    "s10": steps_10_14.S10, "s11": steps_10_14.S11, "s12": steps_10_14.S12, "s13": steps_10_14.S13, "s14": steps_10_14.S14,
    "s15": steps_15_18.S15, "s16": steps_15_18.S16, "s17": steps_15_18.S17, "s18": steps_15_18.S18,
}

EXTRA_CSS = """
/* build guide extras */
.needs { display: flex; flex-wrap: wrap; gap: 0.4rem 0.6rem; align-items: center; margin: 0.6rem 0 1rem; font-size: 0.9rem; }
.needs > b { font-family: var(--display); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--muted); margin-right: 0.2rem; }
.needs > span { background: var(--code-bg); border-radius: 999px; padding: 0.15rem 0.6rem; }
"""


def replace_section(html: str, sid: str, new: str) -> str:
    start = html.index(f'<section class="step" id="{sid}">')
    end = html.index("</section>", start) + len("</section>\n")
    return html[:start] + new + html[end:]


def main() -> None:
    html = PAGE.read_text(encoding="utf-8")
    for sid, new in STEPS.items():
        html = replace_section(html, sid, new)
    if "/* build guide extras */" not in html:
        html = html.replace("\n/* tables */", EXTRA_CSS + "\n/* tables */", 1)
    PAGE.write_text(html, encoding="utf-8")
    print(f"wrote {PAGE} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
