#!/usr/bin/env python3
"""
make_ascii_svg.py

Downsamples source-prepped.png to a character grid, maps brightness to a
density ramp, and writes a monochrome SVG where each row wipes in
left-to-right (staggered top to bottom) via SMIL animation.
"""
from PIL import Image

RAMP = " .`:-=+*cs#%@"   # bright (sparse) -> dark (dense)
COLS = 100
ROWS = 53
FONT_SIZE = 9
CHAR_W = FONT_SIZE * 0.6
CHAR_H = FONT_SIZE * 1.0
FILL_COLOR = "#9fb0c3"     # single light-gray fill (monochrome by design)
BG_COLOR = "#0d1117"
ROW_DURATION = 0.55        # seconds per row wipe
ROW_STAGGER = 0.045        # seconds between row starts


def brightness_to_char(v: int) -> str:
    idx = int((1 - v / 255) * (len(RAMP) - 1))
    return RAMP[max(0, min(len(RAMP) - 1, idx))]


def image_to_grid(path: str, cols: int, rows: int):
    img = Image.open(path).convert("L")
    img = img.resize((cols, rows))
    grid = []
    for y in range(rows):
        row = []
        for x in range(cols):
            row.append(brightness_to_char(img.getpixel((x, y))))
        grid.append(row)
    return grid


def escape_xml(ch: str) -> str:
    return {"&": "&amp;", "<": "&lt;", ">": "&gt;"}.get(ch, ch)


def build_svg(grid, out_path: str):
    width = COLS * CHAR_W + 20
    height = ROWS * CHAR_H + 20

    rows_svg = []
    for r, row in enumerate(grid):
        text = "".join(escape_xml(c) for c in row)
        y = 10 + (r + 1) * CHAR_H
        start = r * ROW_STAGGER
        end = start + ROW_DURATION
        clip_id = f"clip{r}"

        # clip-path rectangle animates its width from 0 -> full row width,
        # giving the left-to-right "typing" wipe. A small cursor block
        # rides the leading edge and disappears once the row is done.
        rows_svg.append(f'''
    <clipPath id="{clip_id}">
      <rect x="10" y="{y - CHAR_H}" width="0" height="{CHAR_H + 2}">
        <animate attributeName="width" from="0" to="{COLS * CHAR_W}"
                 begin="{start:.3f}s" dur="{ROW_DURATION:.3f}s"
                 fill="freeze" calcMode="linear"/>
      </rect>
    </clipPath>
    <text x="10" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="{FONT_SIZE}" fill="{FILL_COLOR}" xml:space="preserve"
          clip-path="url(#{clip_id})">{text}</text>
    <rect x="10" y="{y - CHAR_H + 1}" width="{CHAR_W * 0.9}" height="{CHAR_H - 1}"
          fill="{FILL_COLOR}" opacity="0">
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.01;0.9;1"
               begin="{start:.3f}s" dur="{ROW_DURATION:.3f}s" fill="freeze"/>
      <animate attributeName="x" from="10" to="{10 + COLS * CHAR_W}"
               begin="{start:.3f}s" dur="{ROW_DURATION:.3f}s" fill="freeze" calcMode="linear"/>
    </rect>''')

    svg = f'''<svg viewBox="0 0 {width:.0f} {height:.0f}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{width:.0f}" height="{height:.0f}" fill="{BG_COLOR}" rx="10"/>
  <g>{"".join(rows_svg)}
  </g>
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    grid = image_to_grid("source-prepped.png", COLS, ROWS)
    build_svg(grid, "avi-ascii.svg")
