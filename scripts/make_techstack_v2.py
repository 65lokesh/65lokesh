#!/usr/bin/env python3
"""
make_techstack_v2_svg.py

Builds a categorized "Tech Stack" panel matching the grouped-chip style:
section headers, then rows of pill badges. Some badges are a single
label ("Docker"), others are two-tone "label | value" chips
("C++ | 20", "RAG | Retrieval Augmented Generation").

Icons are pulled from the Simple Icons GitHub repo and inlined so the
SVG is fully self-contained (works on GitHub with no external requests).
Entries with no available logo (OpenAI, Pinecone, Power BI, Tableau,
NLTK, Matplotlib, Seaborn, FAISS) render as plain colored text chips --
same pattern as "CSS3" / "Husky" style badges.

Edit SECTIONS below to change categories or entries.
"""
import urllib.request

BG = "#0d1117"
CARD_BG = "#0d1117"
TITLE_COLOR = "#f0f6fc"
SECTION_COLOR = "#e6edf3"
CHIP_TEXT = "#e6edf3"

WIDTH = 950
PAD_X = 28
TITLE_H = 56
SECTION_GAP = 34
ROW_GAP = 10
CHIP_H = 34
CHIP_GAP = 8
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

_icon_cache = {}


def fetch_icon_path(slug):
    if slug in _icon_cache:
        return _icon_cache[slug]
    if not slug:
        return None
    url = f"https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{slug}.svg"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            svg = r.read().decode("utf-8")
        start = svg.index("<path")
        end = svg.index("/>", start) + 2
        path = svg[start:end]
    except Exception as e:
        print(f"warn: no icon for {slug} ({e}) -- rendering text-only chip")
        path = None
    _icon_cache[slug] = path
    return path


def text_width(s, size=14, weight="600"):
    # rough average-char-width estimate for this sans stack; good enough
    # for badge auto-sizing without a real font-metrics dependency.
    per_char = size * (0.62 if weight == "600" else 0.58)
    return len(s) * per_char


def escape_xml(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------------------
# Badge definition: (icon_slug_or_None, label, value_or_None, bg, value_bg, icon_color)
# If value is None -> single-tone chip. If value is set -> two-tone chip.
# ---------------------------------------------------------------------------
SECTIONS = [
    ("Frameworks & Tools", [
        ("nextdotjs", "Next.js", None, "#171a21", None, "#ffffff"),
        ("react", "React", None, "#171a21", None, "#61DAFB"),
        ("django", "Django", None, "#0C4B33", None, "#ffffff"),
        ("flask", "Flask", None, "#171a21", None, "#ffffff"),
        ("fastapi", "FastAPI", None, "#046a54", None, "#ffffff"),
        ("tailwindcss", "Tailwind CSS", None, "#0d6b7a", None, "#38BDF8"),
        ("mongodb", "MongoDB", None, "#1b4a2e", None, "#47A248"),
        ("mysql", "MySQL", None, "#1c3a55", None, "#00758F"),
        ("postgresql", "PostgreSQL", None, "#20355c", None, "#4169E1"),
        ("sqlite", "SQLite", None, "#1c3550", None, "#7fb2e5"),
        ("redis", "Redis", None, "#5a1f1a", None, "#DC382D"),
        ("apachekafka", "Kafka", None, "#231F20", None, "#ffffff"),
    ]),
    ("Agentic AI & AI Systems", [
        ("langchain", "LangChain", "Agent Framework", "#3a3a3a", "#1f9d8a", "#1C3C3C"),
        (None, "LangGraph", "Agent Workflows", "#3a3a3a", "#8b3a9e", None),
        (None, "Agentic AI", "Autonomous Systems", "#3a3a3a", "#6d3fc9", None),
        (None, "Multimodal AI", "Image | Audio | Text", "#3a3a3a", "#c9622c", None),
        (None, "RAG", "Retrieval Augmented Generation", "#3a3a3a", "#3d6fa8", None),
        (None, "LLM Fine-tuning", None, "#3a3a3a", None, None),
        (None, "Prompt Engineering", None, "#3a3a3a", None, None),
        (None, "Vector Database", "FAISS, Pinecone", "#3a3a3a", "#2f6fb5", None),
        ("huggingface", "Hugging Face", "Model Hub", "#3a3a3a", "#c9a227", "#FFD21E"),
        (None, "OpenAI API", "GPT Models", "#3a3a3a", "#2e7d32", None),
        ("googlegemini", "Gemini API", "Multimodal", "#3a3a3a", "#3d6fa8", "#4285F4"),
        ("streamlit", "Streamlit", "Rapid Prototyping", "#3a3a3a", "#c0392b", "#FF4B4B"),
        ("n8n", "n8n", "Workflow Automation", "#3a3a3a", "#7a3fc9", "#EA4B71"),
    ]),
    ("Data Science & ML", [
        ("pandas", "Pandas", None, "#150e05", None, "#150458"),
        ("numpy", "NumPy", None, "#1c2a4a", None, "#4DABCF"),
        ("scikitlearn", "Scikit-learn", None, "#1c3550", None, "#F7931E"),
        ("tensorflow", "TensorFlow", None, "#5a2e0e", None, "#FF6F00"),
        ("pytorch", "PyTorch", None, "#5a1f16", None, "#EE4C2C"),
        ("plotly", "Plotly", None, "#171a21", None, "#3F4F75"),
        (None, "Matplotlib", None, "#2e4a2e", None, None),
        (None, "Seaborn", None, "#2a2a4a", None, None),
        (None, "NLTK", None, "#2e4a3e", None, None),
        ("spacy", "spaCy", None, "#0a2a3a", None, "#09A3D5"),
    ]),
    ("Programming Languages", [
        ("cplusplus", "C++", "17", "#171a21", "#4b4b4b", "#00599C"),
        ("python", "Python", "3.11", "#171a21", "#2f6fb5", "#3776AB"),
        ("javascript", "JavaScript", "ES6+", "#171a21", "#8a7a1f", "#F7DF1E"),
        (None, "SQL", None, "#171a21", None, None),
    ]),
    ("Tools, Cloud & MLOps", [
        ("docker", "Docker", None, "#0d3a5c", None, "#2496ED"),
        ("git", "Git", None, "#5a1f16", None, "#F05032"),
        ("github", "GitHub", None, "#171a21", None, "#ffffff"),
        ("postman", "Postman", None, "#5a3410", None, "#FF6C37"),
        ("socketdotio", "Socket.IO", None, "#171a21", None, "#ffffff"),
        ("googlecloud", "GCP", None, "#1c3550", None, "#4285F4"),
        (None, "Power BI", None, "#5a4310", None, None),
        (None, "Tableau", None, "#5a2e12", None, None),
    ]),
]


def build_chip(defn, x, y):
    slug, label, value, bg, value_bg, icon_color = defn
    icon_path = fetch_icon_path(slug) if slug else None
    icon_size = 18
    inner_pad = 12
    gap_icon_text = 8

    label_w = text_width(label, 14, "600")
    content_w = inner_pad + (icon_size + gap_icon_text if icon_path else 0) + label_w + inner_pad

    parts = []
    if value:
        value_w = text_width(value, 13, "400") + inner_pad * 2
        total_w = content_w + value_w
        # label section (rounded left)
        parts.append(f'<path d="M{x+8},{y} h{content_w-8} v{CHIP_H} h-{content_w-8} '
                      f'a8,8 0 0 1 -8,-8 v-{CHIP_H-16} a8,8 0 0 1 8,-8 z" fill="{bg}"/>')
        # value section (rounded right)
        parts.append(f'<path d="M{x+content_w},{y} h{value_w-8} a8,8 0 0 1 8,8 v{CHIP_H-16} '
                      f'a8,8 0 0 1 -8,8 h-{value_w-8} z" fill="{value_bg}"/>')
        parts.append(f'<text x="{x+content_w+value_w/2}" y="{y+CHIP_H/2+5}" '
                      f'font-family="{FONT}" font-size="13" fill="#ffffff" '
                      f'text-anchor="middle">{escape_xml(value)}</text>')
        total_w = content_w + value_w
    else:
        parts.append(f'<rect x="{x}" y="{y}" width="{content_w}" height="{CHIP_H}" rx="8" fill="{bg}"/>')
        total_w = content_w

    tx = x + inner_pad
    if icon_path:
        scale = icon_size / 24
        parts.append(f'<g transform="translate({tx},{y + (CHIP_H-icon_size)/2}) scale({scale:.4f})" '
                      f'fill="{icon_color or "#ffffff"}">{icon_path}</g>')
        tx += icon_size + gap_icon_text
    parts.append(f'<text x="{tx}" y="{y+CHIP_H/2+5}" font-family="{FONT}" '
                 f'font-size="14" font-weight="600" fill="{CHIP_TEXT}">{escape_xml(label)}</text>')

    return "".join(parts), total_w


def layout_section(chips_defs, start_y):
    """Flow chips left-to-right, wrapping to a new row when exceeding WIDTH."""
    x = PAD_X
    y = start_y
    svg_parts = []
    row_height = CHIP_H
    for defn in chips_defs:
        chip_svg, w = build_chip(defn, x, y)
        if x + w > WIDTH - PAD_X - 20 and x > PAD_X:
            x = PAD_X
            y += CHIP_H + ROW_GAP
            chip_svg, w = build_chip(defn, x, y)
        svg_parts.append(chip_svg)
        x += w + CHIP_GAP
    end_y = y + CHIP_H
    return "".join(svg_parts), end_y


def build_svg(out_path="techstack.svg"):
    y = TITLE_H
    body = []
    for title, chips in SECTIONS:
        body.append(f'<text x="{PAD_X}" y="{y}" font-family="{FONT}" font-size="17" '
                     f'font-weight="700" fill="{SECTION_COLOR}">{escape_xml(title)}</text>')
        y += 16
        section_svg, y = layout_section(chips, y + 20)
        body.append(section_svg)
        y += SECTION_GAP

    height = y + 10

    header = (f'<text x="{PAD_X}" y="34" font-family="{FONT}" font-size="24" '
              f'font-weight="800" fill="{TITLE_COLOR}">\U0001F527 Tech Stack</text>')

    svg = f'''<svg viewBox="0 0 {WIDTH} {height}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{WIDTH}" height="{height}" fill="{CARD_BG}" rx="12"/>
  {header}
  {"".join(body)}
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path} ({WIDTH}x{height:.0f})")


if __name__ == "__main__":
    build_svg()
