#!/usr/bin/env python3
"""
make_hero_svg.py

Two equal-size square terminal panels, side by side:
  - left:  terminal window "./portrait.sh" with the ASCII portrait
           and a footer command line "whoami NAME"
  - right: terminal window "./launch.sh" with a rocket rendered as
           ASCII art using the *same* brightness-to-character pipeline
           as the portrait (a clean vector shape is drawn with PIL,
           then downsampled the identical way) -- so both panels match
           in style, reveal animation, and visual weight.

Requires source-prepped.png (run scripts/prep_photo.py first).
Writes hero.svg.
"""
from PIL import Image, ImageDraw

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
# Shared grid settings -- both panels use the exact same character grid,
# so the two square panels line up pixel-for-pixel.
# ---------------------------------------------------------------------------
COLS, ROWS = 88, 46
RAMP = " .`:-=+*cs#%@"
FONT_SIZE = 8.0
CHAR_W = FONT_SIZE * 0.6
CHAR_H = FONT_SIZE * 1.0
ROW_DURATION = 0.5
ROW_STAGGER = 0.045

PANEL_W = COLS * CHAR_W + PAD * 2
BODY_H = ROWS * CHAR_H + PAD * 2

LEFT_W = PANEL_W
LEFT_H = TITLEBAR_H + BODY_H + FOOTER_H     # portrait panel has a footer

RIGHT_W = PANEL_W
RIGHT_H = TITLEBAR_H + BODY_H + FOOTER_H    # kept equal to LEFT_H for symmetry

GAP = 28
TOTAL_W = LEFT_W + GAP + RIGHT_W
TOTAL_H = LEFT_H


def brightness_to_char(v: int) -> str:
    idx = int((1 - v / 255) * (len(RAMP) - 1))
    return RAMP[max(0, min(len(RAMP) - 1, idx))]


def image_to_grid(img: Image.Image, cols: int, rows: int):
    img = img.convert("L").resize((cols, rows))
    return [[brightness_to_char(img.getpixel((x, y))) for x in range(cols)] for y in range(rows)]


def center_grid(small_grid, cols, rows, fill=" "):
    """Places a smaller char grid centered within a cols x rows blank canvas,
    preserving the small grid's own aspect ratio instead of stretching it."""
    sh = len(small_grid)
    sw = len(small_grid[0]) if sh else 0
    top = max(0, (rows - sh) // 2)
    left = max(0, (cols - sw) // 2)

    canvas = [[fill for _ in range(cols)] for _ in range(rows)]
    for r in range(sh):
        for c in range(sw):
            rr, cc = top + r, left + c
            if 0 <= rr < rows and 0 <= cc < cols:
                canvas[rr][cc] = small_grid[r][c]
    return canvas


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


def text_width_estimate(s, size=13):
    return len(s) * size * 0.6


def build_ascii_grid_panel(x, y, w, h, grid, title, footer_label=None, footer_value=None):
    """Generic panel: titlebar + row-wiped ASCII grid + optional footer line."""
    parts = ['<g>']
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PANEL_BG}" rx="10" stroke="{BORDER}"/>')
    parts.append(titlebar(x, y, w, title))

    body_top = y + TITLEBAR_H
    n_rows = len(grid)
    n_cols = len(grid[0]) if grid else 0
    for r, row in enumerate(grid):
        text = "".join(escape_xml(c) for c in row)
        ry = body_top + PAD + (r + 1) * CHAR_H
        start = r * ROW_STAGGER
        clip_id = f"clip_{int(x)}_{r}"
        parts.append(f'''
    <clipPath id="{clip_id}">
      <rect x="{x+PAD}" y="{ry - CHAR_H}" width="0" height="{CHAR_H + 2}">
        <animate attributeName="width" from="0" to="{n_cols * CHAR_W}"
                 begin="{start:.3f}s" dur="{ROW_DURATION:.3f}s" fill="freeze" calcMode="linear"/>
      </rect>
    </clipPath>
    <text x="{x+PAD}" y="{ry}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="{FONT_SIZE}" fill="{FILL_COLOR}" xml:space="preserve"
          clip-path="url(#{clip_id})">{text}</text>''')

    if footer_label is not None:
        footer_y = body_top + BODY_H
        cursor_x = x + PAD + text_width_estimate(footer_label + footer_value + " ")
        parts.append(f'<line x1="{x}" y1="{footer_y}" x2="{x+w}" y2="{footer_y}" stroke="{BORDER}"/>')
        parts.append(f'''
    <text x="{x+PAD}" y="{footer_y + FOOTER_H/2 + 5}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="13" fill="{DIM}">{footer_label}<tspan fill="{TEXT}" font-weight="600">{footer_value}</tspan></text>
    <rect x="{cursor_x}" y="{footer_y + FOOTER_H/2 - 11}" width="7" height="14" fill="{TEXT}">
      <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>
    </rect>''')

    parts.append('</g>')
    return "".join(parts)


def draw_rocket(size=(700, 900)):
    """Draws a clean vector rocket, dark on white, ready for the same
    brightness->ASCII pipeline used on the portrait photo."""
    img = Image.new("L", size, 255)
    d = ImageDraw.Draw(img)
    d.polygon([(350, 40), (255, 330), (445, 330)], fill=25)          # nose cone
    d.rectangle([255, 330, 445, 650], fill=25)                        # body
    d.ellipse([305, 400, 395, 490], fill=255, outline=25, width=10)   # window
    d.polygon([(255, 560), (140, 700), (255, 650)], fill=25)          # left fin
    d.polygon([(445, 560), (560, 700), (445, 650)], fill=25)          # right fin
    d.polygon([(290, 650), (350, 860), (410, 650)], fill=90)          # outer flame
    d.polygon([(315, 650), (350, 780), (385, 650)], fill=40)          # inner flame
    return img


def build_svg(out_path="hero.svg"):
    portrait_img = Image.open("source-prepped.png")
    portrait_grid = image_to_grid(portrait_img, COLS, ROWS)

    rocket_img = draw_rocket()
    rk_w, rk_h = rocket_img.size
    # size the rocket's own grid to match its real aspect ratio (accounting
    # for character cells not being square), then center it in the panel
    # instead of stretching it to fill the full 88x46 grid like the photo.
    rocket_rows = ROWS
    rocket_cols = round(rocket_rows * (CHAR_H / CHAR_W) * (rk_w / rk_h))
    rocket_cols = min(rocket_cols, COLS)
    small_rocket_grid = image_to_grid(rocket_img, rocket_cols, rocket_rows)
    rocket_grid = center_grid(small_rocket_grid, COLS, ROWS)

    left_svg = build_ascii_grid_panel(
        0, 0, LEFT_W, LEFT_H, portrait_grid,
        f"{PROMPT}: ~$ ./portrait.sh",
        footer_label=f"{PROMPT}:~$ whoami ", footer_value=NAME,
    )
    right_svg = build_ascii_grid_panel(
        LEFT_W + GAP, 0, RIGHT_W, RIGHT_H, rocket_grid,
        f"{PROMPT}: ~$ ./launch.sh",
        footer_label=f"{PROMPT}:~$ status ", footer_value="shipping \U0001F680",
    )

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