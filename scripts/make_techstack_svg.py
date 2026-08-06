#!/usr/bin/env python3
"""
make_techstack_svg.py

Builds a neofetch-style "tech stack" panel: a title bar, then a grid of
icon + label chips, each fading/sliding in on a stagger. Icons are pulled
from the Simple Icons CDN (jsdelivr) as raw SVG paths and inlined directly
into the output SVG, so the result is a single self-contained file with no
runtime image requests -> it still renders correctly on GitHub.

Edit STACK below to match your own tools. `slug` must match a Simple Icons
slug (https://simpleicons.org) -- lowercase, no spaces, e.g. "react",
"python", "typescript", "docker", "postgresql", "nodedotjs".
"""
import json
import urllib.request

BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TITLE = "#e6edf3"
TEXT = "#9fb0c3"

# (label shown under the icon, simple-icons slug, brand hex color)
STACK = [
    ("Python", "python", "3776AB"),
    ("JavaScript", "javascript", "F7DF1E"),
    ("TypeScript", "typescript", "3178C6"),
    ("React", "react", "61DAFB"),
    ("Node.js", "nodedotjs", "5FA04E"),
    ("C++", "cplusplus", "00599C"),
    ("Docker", "docker", "2496ED"),
    ("Git", "git", "F05032"),
    ("PostgreSQL", "postgresql", "4169E1"),
    ("Linux", "linux", "FCC624"),
    ("TensorFlow", "tensorflow", "FF6F00"),
    ("PyTorch", "pytorch", "EE4C2C"),
]

ICON_SIZE = 34
CELL_W = 120
CELL_H = 92
COLS = 4
PAD = 24
TITLE_H = 44


def fetch_icon_path(slug: str) -> str:
    url = f"https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{slug}.svg"
    with urllib.request.urlopen(url, timeout=15) as r:
        svg = r.read().decode("utf-8")
    start = svg.index("<path")
    end = svg.index("/>", start) + 2
    return svg[start:end]


def build_svg(out_path: str):
    rows = (len(STACK) + COLS - 1) // COLS
    width = PAD * 2 + COLS * CELL_W
    height = TITLE_H + PAD + rows * CELL_H + PAD

    chips = []
    for i, (label, slug, color) in enumerate(STACK):
        try:
            path_tag = fetch_icon_path(slug)
        except Exception as e:
            print(f"warn: could not fetch icon for {slug}: {e}")
            path_tag = ""
        col = i % COLS
        row = i // COLS
        cx = PAD + col * CELL_W + CELL_W / 2
        cy = TITLE_H + PAD + row * CELL_H + CELL_H / 2 - 8
        icon_x = cx - ICON_SIZE / 2
        icon_y = cy - ICON_SIZE / 2

        delay = i * 0.09
        # icon is drawn at native viewBox 0..24, scaled+translated into place
        scale = ICON_SIZE / 24

        chips.append(f'''
    <g opacity="0" transform="translate(0,10)">
      <animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.4s" fill="freeze"/>
      <animateTransform attributeName="transform" type="translate"
                         from="0 10" to="0 0" begin="{delay:.2f}s" dur="0.4s" fill="freeze"/>
      <rect x="{cx - CELL_W/2 + 6}" y="{TITLE_H + PAD + row*CELL_H + 4}"
            width="{CELL_W - 12}" height="{CELL_H - 10}" rx="10"
            fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>
      <g transform="translate({icon_x},{icon_y}) scale({scale:.4f})" fill="#{color}">
        {path_tag}
      </g>
      <text x="{cx}" y="{cy + ICON_SIZE/2 + 20}" font-family="ui-monospace, Menlo, Consolas, monospace"
            font-size="12" fill="{TEXT}" text-anchor="middle">{label}</text>
    </g>''')

    svg = f'''<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{width}" height="{height}" fill="{BG}" rx="10"/>
  <rect x="0" y="0" width="{width}" height="{TITLE_H}" fill="{PANEL}" rx="10"/>
  <rect x="0" y="{TITLE_H/2}" width="{width}" height="{TITLE_H/2}" fill="{PANEL}"/>
  <circle cx="20" cy="{TITLE_H/2}" r="6" fill="#ff5f56"/>
  <circle cx="40" cy="{TITLE_H/2}" r="6" fill="#ffbd2e"/>
  <circle cx="60" cy="{TITLE_H/2}" r="6" fill="#27c93f"/>
  <text x="{width/2}" y="{TITLE_H/2 + 5}" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="13" fill="{TITLE}" text-anchor="middle">Lowkey@github ~ $ ./techstack.sh</text>
  {"".join(chips)}
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    build_svg("techstack.svg")
