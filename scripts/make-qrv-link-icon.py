#!/usr/bin/env python3
"""Draw an app icon for QRV Link in the style of the other KB0RB project icons.

The palette and geometry are sampled from memkey-705-icon.png and
node-control-icon.png: a cool grey diagonal gradient behind a dark slate device,
one light-blue panel, a green status LED, and a flat vector glyph. Here the
device is the adapter itself, carrying a "D750" label and a Bluetooth rune.

macOS only: qlmanage rasterises the SVG, sips scales it to 256px like its
siblings.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

RENDER = 1024          # render large, downsample for clean edges
FINAL = 256            # matches the other project icons
OUT = Path("/Users/jon/Developer/kb0rb-net/assets/img/qrv-link-icon.png")
TMP = Path(tempfile.mkdtemp(prefix="qrv-icon-"))

# Sampled from the sibling icons.
BG_A, BG_B = "#e1e9f3", "#a9bbd0"   # background gradient, top-left to bottom-right
BODY_A, BODY_B = "#2b3644", "#161d29"  # device body, top to bottom
EDGE = "#3e4c5f"                     # body bevel / secondary dark
BLUE = "#76d0ff"                     # the one accent
INK = "#0e1622"                      # text on the blue panel
GREY = "#56667c"                     # inert hardware details
LED = "#34c759"

FONT = "SF Pro Rounded, SF Pro Display, -apple-system, Helvetica Neue, Helvetica, sans-serif"

# Geometry on a 256 grid, scaled up at render time.
BODY = dict(x=24, y=70, w=208, h=116, rx=28)
PANEL = dict(x=42, y=94, w=110, h=68, rx=14)
BT_CX, BT_CY, BT_H = 193, 133, 66    # Bluetooth rune centre and height

# Lucide's bluetooth glyph, authored in a 24x24 box.
BT_PATH = "m7 7 10 10-5 5V2l5 5L7 17"
BT_SCALE = BT_H / 24.0
BT_TX = BT_CX - 12 * BT_SCALE
BT_TY = BT_CY - 12 * BT_SCALE

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{RENDER}" height="{RENDER}"
     viewBox="0 0 256 256">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_A}"/>
      <stop offset="1" stop-color="{BG_B}"/>
    </linearGradient>
    <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{BODY_A}"/>
      <stop offset="1" stop-color="{BODY_B}"/>
    </linearGradient>
    <filter id="drop" x="-30%" y="-30%" width="160%" height="170%">
      <feDropShadow dx="0" dy="5" stdDeviation="6"
                    flood-color="#24324a" flood-opacity="0.34"/>
    </filter>
  </defs>

  <rect width="256" height="256" fill="url(#bg)"/>

  <g filter="url(#drop)">
    <rect x="{BODY['x']}" y="{BODY['y']}" width="{BODY['w']}" height="{BODY['h']}"
          rx="{BODY['rx']}" fill="url(#body)"/>
    <rect x="{BODY['x'] + 0.75}" y="{BODY['y'] + 0.75}"
          width="{BODY['w'] - 1.5}" height="{BODY['h'] - 1.5}"
          rx="{BODY['rx'] - 0.75}" fill="none" stroke="{EDGE}" stroke-width="1.5"/>
  </g>

  <!-- the radio-side USB port, inset into the left edge -->
  <rect x="29" y="121" width="8" height="22" rx="3.5" fill="{GREY}"/>

  <!-- D750 label panel -->
  <rect x="{PANEL['x']}" y="{PANEL['y']}" width="{PANEL['w']}" height="{PANEL['h']}"
        rx="{PANEL['rx']}" fill="{BLUE}"/>
  <text x="{PANEL['x'] + PANEL['w'] / 2}" y="{PANEL['y'] + PANEL['h'] / 2}"
        font-family="{FONT}" font-size="37" font-weight="700" fill="{INK}"
        text-anchor="middle" dominant-baseline="central"
        letter-spacing="-1">D750</text>

  <!-- Bluetooth -->
  <g transform="translate({BT_TX:.2f} {BT_TY:.2f}) scale({BT_SCALE:.4f})">
    <path d="{BT_PATH}" fill="none" stroke="{BLUE}" stroke-width="2.6"
          stroke-linecap="round" stroke-linejoin="round"/>
  </g>

  <!-- status LED -->
  <circle cx="211" cy="87" r="6.5" fill="{LED}"/>
</svg>
'''

TMP.mkdir(parents=True, exist_ok=True)
svg_path = TMP / "icon.svg"
rendered = TMP / "icon.svg.png"
svg_path.write_text(svg)
rendered.unlink(missing_ok=True)

subprocess.run(["qlmanage", "-t", "-s", str(RENDER), "-o", str(TMP), str(svg_path)],
               check=True, capture_output=True)
if not rendered.exists():
    sys.exit("qlmanage produced nothing")

subprocess.run(["sips", "-z", str(FINAL), str(FINAL), str(rendered), "--out", str(OUT)],
               check=True, capture_output=True)
print(f"wrote {OUT}")
