#!/usr/bin/env python3
"""
render_heatmap_svg.py

Reads data/contributions.json and draws the classic 53-week x 7-day
calendar of rounded boxes, revealed with a diagonal slide-down that plays
once on load, plus a legend and a stats footer.
"""
import json
import datetime

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353", "#69f0a0"]
BG = "#0d1117"
TEXT = "#9fb0c3"
TITLE = "#e6edf3"

BOX = 11
GAP = 3
LEFT_PAD = 28
TOP_PAD = 30
BOTTOM_PAD = 44
MONTH_LABEL_H = 16

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Mon", "", "Wed", "", "Fri", "", ""]


def week_columns(days):
    """Group days into week-columns like GitHub does, Sun-start."""
    if not days:
        return []
    dates = [datetime.date.fromisoformat(d["date"]) for d in days]
    by_date = {datetime.date.fromisoformat(d["date"]): d for d in days}
    start = min(dates)
    # roll back to the preceding Sunday
    start -= datetime.timedelta(days=(start.weekday() + 1) % 7)
    end = max(dates)

    weeks = []
    cur = start
    while cur <= end:
        col = []
        for i in range(7):
            d = cur + datetime.timedelta(days=i)
            col.append(by_date.get(d))
        weeks.append((cur, col))
        cur += datetime.timedelta(days=7)
    return weeks


def build_svg(data, out_path: str):
    days = data["days"]
    stats = data["stats"]
    username = data.get("username", "")

    weeks = week_columns(days)
    n_weeks = len(weeks)

    width = LEFT_PAD + n_weeks * (BOX + GAP) + 20
    height = TOP_PAD + MONTH_LABEL_H + 7 * (BOX + GAP) + BOTTOM_PAD

    boxes = []
    month_labels = []
    last_month = None
    idx = 0
    for wi, (week_start, col) in enumerate(weeks):
        m = week_start.month
        if m != last_month:
            month_labels.append(
                f'<text x="{LEFT_PAD + wi*(BOX+GAP)}" y="{TOP_PAD}" '
                f'font-family="ui-monospace, Menlo, Consolas, monospace" '
                f'font-size="10" fill="{TEXT}">{MONTHS[m-1]}</text>'
            )
            last_month = m
        for di, day in enumerate(col):
            level = day["level"] if day else 0
            color = PALETTE[min(level, len(PALETTE) - 1)]
            x = LEFT_PAD + wi * (BOX + GAP)
            y = TOP_PAD + MONTH_LABEL_H + di * (BOX + GAP)
            delay = (wi + di) * 0.012
            boxes.append(
                f'<rect x="{x}" y="{y - 6}" width="{BOX}" height="{BOX}" rx="2.5" '
                f'fill="{color}" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" '
                f'begin="{delay:.3f}s" dur="0.25s" fill="freeze"/>'
                f'<animate attributeName="y" from="{y-6}" to="{y}" '
                f'begin="{delay:.3f}s" dur="0.25s" fill="freeze" calcMode="spline" '
                f'keySplines="0.2 0 0.2 1"/>'
                f'</rect>'
            )
            idx += 1

    weekday_labels = []
    for di, label in enumerate(WEEKDAYS):
        if not label:
            continue
        y = TOP_PAD + MONTH_LABEL_H + di * (BOX + GAP) + BOX - 1
        weekday_labels.append(
            f'<text x="2" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace" '
            f'font-size="9" fill="{TEXT}">{label}</text>'
        )

    legend_x = width - 20 - 6 * (BOX + 3)
    legend_y = height - 20
    legend_boxes = []
    for i, color in enumerate(PALETTE):
        x = legend_x + i * (BOX + 3)
        legend_boxes.append(
            f'<rect x="{x}" y="{legend_y - BOX}" width="{BOX}" height="{BOX}" rx="2.5" fill="{color}"/>'
        )

    footer = (
        f'{stats["total"]:,} contributions in the last year &#183; '
        f'current streak {stats["current_streak"]}d &#183; longest {stats["longest_streak"]}d'
    )

    svg = f'''<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{width}" height="{height}" fill="{BG}" rx="10"/>
  {"".join(month_labels)}
  {"".join(weekday_labels)}
  {"".join(boxes)}
  <text x="{LEFT_PAD}" y="{height - 20}" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="11" fill="{TEXT}">{footer}</text>
  <text x="{legend_x - 8}" y="{legend_y}" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="10" fill="{TEXT}" text-anchor="end">Less</text>
  {"".join(legend_boxes)}
  <text x="{legend_x + 6*(BOX+3) + 6}" y="{legend_y}" font-family="ui-monospace, Menlo, Consolas, monospace"
        font-size="10" fill="{TEXT}">More</text>
</svg>'''

    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    with open("data/contributions.json") as f:
        data = json.load(f)
    build_svg(data, "contrib-heatmap.svg")
