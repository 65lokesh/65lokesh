#!/usr/bin/env python3
"""
make_hero_svg.py

Builds the two-panel terminal hero image:
  - a header pill: "loki@github ~ $ whoami"
  - left panel: terminal window "./portrait.sh" with the ASCII portrait
    and a footer command line "whoami LOKI"
  - right panel: terminal window "./wordmark.sh --3d" with a slanted,
    3D-block-style "LOKI" wordmark built from S/s characters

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

# ---------------------------------------------------------------------------
# Portrait panel settings
# ---------------------------------------------------------------------------
COLS, ROWS = 100, 53
RAMP = " .`:-=+*cs#%@"
FONT_SIZE = 8.6
CHAR_W = FONT_SIZE * 0.6
CHAR_H = FONT_SIZE * 1.0
ROW_DURATION = 0.5
ROW_STAGGER = 0.04
TITLEBAR_H = 34
FOOTER_H = 34
PAD = 14

LEFT_W = COLS * CHAR_W + PAD * 2
LEFT_BODY_H = ROWS * CHAR_H + PAD * 2
LEFT_H = TITLEBAR_H + LEFT_BODY_H + FOOTER_H

# ---------------------------------------------------------------------------
# Wordmark panel settings
# ---------------------------------------------------------------------------
RIGHT_W = 720
RIGHT_H = LEFT_H

HEADER_H = 70
GAP = 26
TOTAL_W = LEFT_W + GAP + RIGHT_W
TOTAL_H = HEADER_H + LEFT_H

# Tiny 7x5 block font (1 = filled cell)
FONT5x7 = {
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
}
LETTER_ACCENTS = {"L": "c", "O": "+", "K": "*", "I": "="}
CELL_W = 3             # chars per pixel-cell, horizontally
LETTER_GAP = 1         # blank cells between letters
SHEAR = 1              # extra leading spaces added per row (3D slant)
WORD_FONT_SIZE = 14
LINE_H_MULT = 1.6


def brightness_to_char(v: int) -> str:
    idx = int((1 - v / 255) * (len(RAMP) - 1))
    return RAMP[max(0, min(len(RAMP) - 1, idx))]


def image_to_grid(path: str, cols: int, rows: int):
    img = Image.open(path).convert("L")
    img = img.resize((cols, rows))
    return [[brightness_to_char(img.getpixel((x, y))) for x in range(cols)] for y in range(rows)]


def escape_xml(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def titlebar(x, y, w, label):
    return f'''
  <rect x="{x}" y="{y}" width="{w}" height="{TITLEBAR_H}" fill="{TITLEBAR}" rx="10"/>
  <rect x="{x}" y="{y + TITLEBAR_H/2}" width="{w}" height="{TITLEBAR_H/2}" fill="{TITLEBAR}"/>
  <circle cx="{x+20}" cy="{y+TITLEBAR_H/2}" r="6" fill="#ff5f56"/>
  <circle cx="{x+40}" cy="{y+TITLEBAR_H/2}" r="6" fill="#ffbd2e"/>
  <circle cx="{x+60}" cy="{y+TITLEBAR_H/2}" r="6" fill="#27c93f"/>
  <text x="{x+w/2}" y="{y+TITLEBAR_H/2+5}" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="13" fill="{DIM}" text-anchor="middle">{escape_xml(label)}</text>'''


def build_portrait_panel(x, y, grid):
    parts = [f'<g>']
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
    parts.append(f'<line x1="{x}" y1="{footer_y}" x2="{x+LEFT_W}" y2="{footer_y}" stroke="{BORDER}"/>')
    parts.append(f'''
    <text x="{x+PAD}" y="{footer_y + FOOTER_H/2 + 5}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="13" fill="{DIM}">{PROMPT}:~$ whoami <tspan fill="{TEXT}" font-weight="600">{NAME}</tspan><tspan fill="{TEXT}">
      <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>
    </tspan></text>
    <rect x="{x+PAD + text_width_estimate(f"{PROMPT}:~$ whoami {NAME} ")}" y="{footer_y + FOOTER_H/2 - 11}"
          width="7" height="14" fill="{TEXT}">
      <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>
    </rect>''')

    parts.append('</g>')
    return "".join(parts)


def text_width_estimate(s, size=13):
    return len(s) * size * 0.6


def build_letter_cells(letter):
    """Returns list of rows, each a list of (is_on) for the 5x7 font."""
    return [[c == "1" for c in row] for row in FONT5x7[letter]]


def build_wordmark_lines(word):
    """Compose all letters into 7 text lines (block-scaled + accented).
    Horizontally-adjacent 'on' cells in a row are merged into one
    continuous run (single leading accent char) so shapes like O's top
    curve render as an unbroken stroke instead of separated blobs."""
    letters = [build_letter_cells(ch) for ch in word]
    lines = []
    for r in range(7):
        line_parts = []
        for li, letter in enumerate(letters):
            accent = LETTER_ACCENTS[word[li]]
            row_cells = letter[r]
            fill_char = "S" if r < 4 else "s"

            segment = []
            i = 0
            n = len(row_cells)
            while i < n:
                if not row_cells[i]:
                    segment.append(" " * CELL_W)
                    i += 1
                else:
                    j = i
                    while j < n and row_cells[j]:
                        j += 1
                    run_len = (j - i) * CELL_W
                    segment.append(accent + fill_char * (run_len - 1))
                    i = j
            line_parts.append("".join(segment))
            if li != len(letters) - 1:
                line_parts.append(" " * (LETTER_GAP * CELL_W))
        lines.append("".join(line_parts))
    return lines


def build_wordmark_panel(x, y, word):
    lines = build_wordmark_lines(word)
    max_len = max(len(l) for l in lines) + (len(lines) - 1) * SHEAR

    parts = [f'<g>']
    parts.append(f'<rect x="{x}" y="{y}" width="{RIGHT_W}" height="{RIGHT_H}" fill="{PANEL_BG}" rx="10" stroke="{BORDER}"/>')
    parts.append(titlebar(x, y, RIGHT_W, f"{PROMPT}: ~$ ./wordmark.sh --3d"))

    char_w = WORD_FONT_SIZE * 0.62
    content_w = max_len * char_w
    start_x = x + (RIGHT_W - content_w) / 2
    body_top = y + TITLEBAR_H
    content_h = len(lines) * (WORD_FONT_SIZE * LINE_H_MULT)
    start_y = body_top + (LEFT_BODY_H - content_h) / 2 + WORD_FONT_SIZE

    for r, line in enumerate(lines):
        indent = " " * (r * SHEAR)
        full = indent + line
        ry = start_y + r * (WORD_FONT_SIZE * LINE_H_MULT)
        delay = 0.15 + r * 0.09
        parts.append(f'''
    <text x="{start_x}" y="{ry}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="{WORD_FONT_SIZE}" fill="{FILL_COLOR}" xml:space="preserve" opacity="0">{escape_xml(full)}
      <animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.4s" fill="freeze"/>
    </text>''')

    parts.append('</g>')
    return "".join(parts)


def build_header(cx, y):
    label = f"{PROMPT} ~ $ whoami"
    w = text_width_estimate(label, 20) + 60
    x = cx - w / 2
    return f'''
  <rect x="{x}" y="{y}" width="{w}" height="46" rx="23" fill="{TITLEBAR}" stroke="{BORDER}"/>
  <text x="{cx}" y="{y+31}" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="20" font-weight="700" fill="{TEXT}" text-anchor="middle">{escape_xml(label)}</text>'''


def build_svg(out_path="hero.svg"):
    grid = image_to_grid("source-prepped.png", COLS, ROWS)

    header_svg = build_header(TOTAL_W / 2, 8)
    left_svg = build_portrait_panel(0, HEADER_H, grid)
    right_svg = build_wordmark_panel(LEFT_W + GAP, HEADER_H, NAME)

    svg = f'''<svg viewBox="0 0 {TOTAL_W:.0f} {TOTAL_H:.0f}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{TOTAL_W:.0f}" height="{TOTAL_H:.0f}" fill="{BG}"/>
  {header_svg}
  {left_svg}
  {right_svg}
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path} ({TOTAL_W:.0f}x{TOTAL_H:.0f})")


if __name__ == "__main__":
    build_svg()
