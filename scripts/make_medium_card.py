#!/usr/bin/env python3
"""
make_medium_card.py <medium-username>

Fetches your latest Medium post title + description via Medium's public
RSS feed (no API key needed: https://medium.com/feed/@<username>) and
renders it as a terminal-styled card that fades in line by line.

If the feed can't be reached (e.g. offline / blocked network), falls back
to placeholder text so the script always produces valid output --
edit FALLBACK_TITLE / FALLBACK_DESC to your latest post manually if needed.
"""
import sys
import textwrap
import urllib.request
import xml.etree.ElementTree as ET

BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TITLE_COLOR = "#e6edf3"
TEXT = "#9fb0c3"
ACCENT = "#39d353"

WIDTH = 490
LINE_H = 22

FALLBACK_TITLE = "How I Built an Animated GitHub Profile README"
FALLBACK_DESC = ("A monochrome ASCII portrait, a neofetch info card, and a "
                  "live contribution heatmap -- all pure SVG, no JS, no tokens.")
FALLBACK_URL = "https://avivashishta.com"


def fetch_latest_post(username: str):
    url = f"https://medium.com/feed/@{username}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        xml_bytes = r.read()
    root = ET.fromstring(xml_bytes)
    item = root.find("./channel/item")
    title = item.find("title").text.strip()
    link = item.find("link").text.strip()
    # description often contains the first paragraph as HTML; strip tags crudely
    desc_raw = item.find("description").text or ""
    import re
    desc_text = re.sub("<[^<]+?>", "", desc_raw).strip()
    desc_text = re.sub(r"\s+", " ", desc_text)
    return title, desc_text[:220], link


def wrap(text, width_chars):
    return textwrap.wrap(text, width_chars)


def escape_xml(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def build_svg(title: str, desc: str, url: str, out_path: str):
    title_lines = wrap(title, 40)
    desc_lines = wrap(desc, 48)[:4]

    lines = (
        [("title", l) for l in title_lines]
        + [("gap", "")]
        + [("desc", l) for l in desc_lines]
        + [("gap", "")]
        + [("link", url)]
    )

    height = 60 + len(lines) * LINE_H + 30

    body = []
    y = 60
    for i, (kind, text) in enumerate(lines):
        delay = i * 0.12
        if kind == "gap":
            y += LINE_H * 0.5
            continue
        color = {"title": TITLE_COLOR, "desc": TEXT, "link": ACCENT}[kind]
        size = 15 if kind == "title" else 12
        weight = "600" if kind == "title" else "400"
        body.append(f'''
    <text x="24" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace"
          font-size="{size}" font-weight="{weight}" fill="{color}" opacity="0">{escape_xml(text)}
      <animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.35s" fill="freeze"/>
    </text>''')
        y += LINE_H

    svg = f'''<svg viewBox="0 0 {WIDTH} {height}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{WIDTH}" height="{height}" fill="{BG}" rx="10"/>
  <rect x="0" y="0" width="{WIDTH}" height="34" fill="{PANEL}" rx="10"/>
  <rect x="0" y="17" width="{WIDTH}" height="17" fill="{PANEL}"/>
  <circle cx="18" cy="17" r="6" fill="#ff5f56"/>
  <circle cx="36" cy="17" r="6" fill="#ffbd2e"/>
  <circle cx="54" cy="17" r="6" fill="#27c93f"/>
  <text x="{WIDTH/2}" y="22" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="12" fill="{TITLE_COLOR}" text-anchor="middle">Lowkey@github ~ $ ./latest-blog.sh</text>
  <rect x="1" y="1" width="{WIDTH-2}" height="{height-2}" fill="none" stroke="{BORDER}" rx="10"/>
  {"".join(body)}
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else None
    if username:
        try:
            title, desc, url = fetch_latest_post(username)
        except Exception as e:
            print(f"warn: could not fetch Medium feed ({e}), using fallback content")
            title, desc, url = FALLBACK_TITLE, FALLBACK_DESC, FALLBACK_URL
    else:
        title, desc, url = FALLBACK_TITLE, FALLBACK_DESC, FALLBACK_URL

    build_svg(title, desc, url, "medium-card.svg")
