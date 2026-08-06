#!/usr/bin/env python3
"""
make_info_card.py

Hand-authors a neofetch-style info panel. Edit FIELDS below with your own
info. Each line fades/slides in on a stagger.
"""
BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TITLE = "#e6edf3"
KEY_COLOR = "#39d353"
VAL_COLOR = "#9fb0c3"

WIDTH = 490
LINE_H = 28

FIELDS = [
    ("OS", "Human.exe"),
    ("Now", "Building things that ship"),
    ("Prev", "Add your previous role here"),
    ("Stack", "See tech stack panel ->"),
    ("Highlights", "Add a standout project or achievement"),
    ("Fun fact", "Add something personal here"),
]


def escape_xml(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_svg(out_path: str):
    height = 60 + len(FIELDS) * LINE_H + 24

    rows = []
    y = 70
    for i, (key, val) in enumerate(FIELDS):
        delay = i * 0.12
        rows.append(f'''
    <g opacity="0" transform="translate(-8,0)">
      <animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.35s" fill="freeze"/>
      <animateTransform attributeName="transform" type="translate"
                         from="-8 0" to="0 0" begin="{delay:.2f}s" dur="0.35s" fill="freeze"/>
      <text x="24" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace"
            font-size="13" font-weight="600" fill="{KEY_COLOR}">{escape_xml(key)}:</text>
      <text x="130" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace"
            font-size="13" fill="{VAL_COLOR}">{escape_xml(val)}</text>
    </g>''')
        y += LINE_H

    svg = f'''<svg viewBox="0 0 {WIDTH} {height}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{WIDTH}" height="{height}" fill="{BG}" rx="10"/>
  <rect x="0" y="0" width="{WIDTH}" height="34" fill="{PANEL}" rx="10"/>
  <rect x="0" y="17" width="{WIDTH}" height="17" fill="{PANEL}"/>
  <circle cx="18" cy="17" r="6" fill="#ff5f56"/>
  <circle cx="36" cy="17" r="6" fill="#ffbd2e"/>
  <circle cx="54" cy="17" r="6" fill="#27c93f"/>
  <text x="{WIDTH/2}" y="22" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="12" fill="{TITLE}" text-anchor="middle">lowkey@github ~ $ neofetch</text>
  <rect x="1" y="1" width="{WIDTH-2}" height="{height-2}" fill="none" stroke="{BORDER}" rx="10"/>
  {"".join(rows)}
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    build_svg("info-card.svg")
