#!/usr/bin/env python3
"""
make_hero_svg.py

Two equal-size square terminal panels, side by side:
  - left:  terminal window "./portrait.sh" with the ASCII portrait
           and a footer command line "whoami NAME"
  - right: terminal window "./wordmark.sh --3d" with a solid,
           depth-shaded 3D block wordmark (rects, not characters --
           precise sizing, no font-metric guesswork)

No header pill -- the README's own <h3> already provides that line.

Requires source-prepped.png (run scripts/prep_photo.py first).
Writes hero.svg.
"""
from PIL import Image

# ---------------------------------------------------------------------------
# Shared palette
# ---------------------------------------------------------------------------
BG = "#0d1117"
PANEL_BG = "#0d1117"
TITLEBAR = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
DIM = "#7d8590"
FILL_COLOR = "#c9d1d9"
NAME = "LOKI"
PROMPT = "loki@github"

TITLEBAR_H = 34
FOOTER_H = 34
PAD = 14

# ---------------------------------------------------------------------------
# Portrait panel -- drives the overall panel size (kept square-ish)
# ---------------------------------------------------------------------------
COLS, ROWS = 88, 46
RAMP = " .`:-=+*cs#%@"
FONT_SIZE = 8.0
CHAR_W = FONT_SIZE * 0.6
CHAR_H = FONT_SIZE * 1.0
ROW_DURATION = 0.5
ROW_STAGGER = 0.045

LEFT_W = COLS * CHAR_W + PAD * 2
LEFT_BODY_H = ROWS * CHAR_H + PAD * 2
LEFT_H = TITLEBAR_H + LEFT_BODY_H + FOOTER_H

# Right panel matches the left panel exactly -> two clean equal squares
RIGHT_W = LEFT_W
RIGHT_H = LEFT_H

GAP = 28
TOTAL_W = LEFT_W + GAP + RIGHT_W
TOTAL_H = LEFT_H

# ---------------------------------------------------------------------------
# Wordmark block font (7 rows x 5 cols, 1 = filled)
# ---------------------------------------------------------------------------
FONT5x7 = {
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
}
LETTER_COLORS = {"L": "#39d353", "O": "#58a6ff", "K": "#d29922", "I": "#f778ba"}

LETTER_COLS, LETTER_ROWS = 5, 7
CELL = 12          # px size of one filled block
CELL_GAP = 2        # px gap between adjacent blocks
LETTER_GAP = 18      # px gap between letters
SHEAR_PER_ROW = 5    # px horizontal shift added per row (3D slant)


def brightness_to_char(v: int) -> str:
    idx = int((1 - v / 255) * (len(RAMP) - 1))
    return RAMP[max(0, min(len(RAMP) - 1, idx))]


def image_to_grid(path: str, cols: int, rows: int):
    img = Image.open(path).convert("L")
    img = img.resize((cols, rows))
    return [[brightness_to_char(img.getpixel((x, y))) for x in range(cols)] for y in range(rows)]


def escape_xml(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def shade(hex_color, factor):
    """factor > 1 lightens, < 1 darkens."""
    r, g, b = hex_to_rgb(hex_color)
    r = max(0, min(255, int(r * factor)))
    g = max(0, min(255, int(g * factor)))
    b = max(0, min(255, int(b * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


def titlebar(x, y, w, label):
    return f'''
  <rect x="{x}" y="{y}" width="{w}" height="{TITLEBAR_H}" fill="{TITLEBAR}" rx="10"/>
  <rect x="{x}" y="{y + TITLEBAR_H/2}" width="{w}" height="{TITLEBAR_H/2}" fill="{TITLEBAR}"/>
  <circle cx="{x+20}" cy="{y+TITLEBAR_H/2}" r="6" fill="#ff5f56"/>
  <circle cx="{x+40}" cy="{y+TITLEBAR_H/2}" r="6" fill="#ffbd2e"/>
  <circle cx="{x+60}" cy="{y+TITLEBAR_H/2}" r="6" fill="#27c93f"/>
  <text x="{x+w/2}" y="{y+TITLEBAR_H/2+5}" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="13" fill="{DIM}" text-anchor="middle">{escape_xml(label)}</text>'''


def text_width_estimate(s, size=13):
    return len(s) * size * 0.6


def build_portrait_panel(x, y, grid):
    parts = ['<g>']
    parts.append(f'<rect x="{x}" y="{y}" width="{LEFT_W}" height="{LEFT_H}" fill="{PANEL_BG}" rx="10" stroke="{BORDER}"/>')
    parts.append(titlebar(x, y, LEFT_W, f"{PROMPT}: ~$ ./portrait.sh"))

    body_top = y + TITLEBAR_H
    for r, row in enumerate(grid):
        text = "".join(escape_xml(c) for c in row)
        ry = body_top + PAD + (r + 1) * CHAR_H
        start = r * ROW_STAGGER
        clip_id = f"pclip{r}"
        parts.append(f'''
    <clipPath id="{clip_id}">
      <rect x="{x+PAD}" y="{ry - CHAR_H}" width="0" height="{CHAR_H + 2}">
        <animate attributeName="width" from="0" to="{COLS * CHAR_W}"
                 begin="{start:.3f}s" dur="{ROW_DURATION:.3f}s" fill="freeze" calcMode="linear"/>
      </rect>
    </clipPath>
    <text x="{x+PAD}" y="{ry}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="{FONT_SIZE}" fill="{FILL_COLOR}" xml:space="preserve"
          clip-path="url(#{clip_id})">{text}</text>''')

    footer_y = body_top + LEFT_BODY_H
    prompt_text = f"{PROMPT}:~$ whoami "
    cursor_x = x + PAD + text_width_estimate(prompt_text + NAME + " ")
    parts.append(f'<line x1="{x}" y1="{footer_y}" x2="{x+LEFT_W}" y2="{footer_y}" stroke="{BORDER}"/>')
    parts.append(f'''
    <text x="{x+PAD}" y="{footer_y + FOOTER_H/2 + 5}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="13" fill="{DIM}">{prompt_text}<tspan fill="{TEXT}" font-weight="600">{NAME}</tspan></text>
    <rect x="{cursor_x}" y="{footer_y + FOOTER_H/2 - 11}" width="7" height="14" fill="{TEXT}">
      <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>
    </rect>''')

    parts.append('</g>')
    return "".join(parts)


def build_wordmark_panel(x, y, word):
    pitch = CELL + CELL_GAP
    letter_w = LETTER_COLS * pitch - CELL_GAP
    letter_h = LETTER_ROWS * pitch - CELL_GAP
    max_shear = (LETTER_ROWS - 1) * SHEAR_PER_ROW
    content_w = len(word) * letter_w + (len(word) - 1) * LETTER_GAP + max_shear
    content_h = letter_h

    body_top = y + TITLEBAR_H
    body_h = LEFT_H - TITLEBAR_H - FOOTER_H
    origin_x = x + (RIGHT_W - content_w) / 2
    origin_y = body_top + (body_h - content_h) / 2

    parts = ['<g>']
    parts.append(f'<rect x="{x}" y="{y}" width="{RIGHT_W}" height="{RIGHT_H}" fill="{PANEL_BG}" rx="10" stroke="{BORDER}"/>')
    parts.append(titlebar(x, y, RIGHT_W, f"{PROMPT}: ~$ ./wordmark.sh --3d"))

    letter_x = origin_x
    for li, ch in enumerate(word):
        base_color = LETTER_COLORS.get(ch, "#39d353")
        matrix = FONT5x7[ch]
        for row in range(LETTER_ROWS):
            row_shift = row * SHEAR_PER_ROW
            depth_factor = 1.0 - (row / (LETTER_ROWS - 1)) * 0.5   # bright top -> dim bottom
            fill = shade(base_color, depth_factor)
            for col in range(LETTER_COLS):
                if matrix[row][col] != "1":
                    continue
                cx = letter_x + col * pitch + row_shift
                cy = origin_y + row * pitch
                delay = 0.03 * (row * LETTER_COLS + col) + li * 0.15
                parts.append(f'''
    <rect x="{cx:.1f}" y="{cy:.1f}" width="{CELL}" height="{CELL}" rx="2.5" fill="{fill}" opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.3s" fill="freeze"/>
    </rect>''')
        letter_x += letter_w + LETTER_GAP

    parts.append('</g>')
    return "".join(parts)


def build_svg(out_path="hero.svg"):
    grid = image_to_grid("source-prepped.png", COLS, ROWS)

    left_svg = build_portrait_panel(0, 0, grid)
    right_svg = build_wordmark_panel(LEFT_W + GAP, 0, NAME)

    svg = f'''<svg viewBox="0 0 {TOTAL_W:.0f} {TOTAL_H:.0f}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{TOTAL_W:.0f}" height="{TOTAL_H:.0f}" fill="{BG}"/>
  {left_svg}
  {right_svg}
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path} ({TOTAL_W:.0f}x{TOTAL_H:.0f})")


if __name__ == "__main__":
    build_svg()