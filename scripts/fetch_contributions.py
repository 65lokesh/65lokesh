#!/usr/bin/env python3
"""
fetch_contributions.py <username>

Scrapes the public (no-token) contribution calendar HTML fragment GitHub
serves at https://github.com/users/<username>/contributions and writes
data/contributions.json with raw days + derived stats.
"""
import sys
import json
import datetime
import urllib.request
from bs4 import BeautifulSoup


def fetch_html(username: str) -> str:
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8")


def parse_days(html: str):
    soup = BeautifulSoup(html, "html.parser")

    # Counts aren't on the <td> itself -- they live in a linked <tool-tip>
    # ("9 contributions on August 3rd.") referenced via for="<td id>".
    tooltip_by_for = {}
    for tip in soup.select("tool-tip"):
        target_id = tip.get("for")
        if target_id:
            tooltip_by_for[target_id] = tip.get_text(strip=True)

    import re

    days = []
    for td in soup.select("td.ContributionCalendar-day"):
        date = td.get("data-date")
        level = td.get("data-level")
        if date is None:
            continue

        count = 0
        tooltip_text = tooltip_by_for.get(td.get("id"), "")
        if tooltip_text:
            if tooltip_text.lower().startswith("no contributions"):
                count = 0
            else:
                m = re.match(r"([\d,]+)\s+contribution", tooltip_text)
                if m:
                    count = int(m.group(1).replace(",", ""))

        days.append({
            "date": date,
            "level": int(level) if level is not None else 0,
            "count": count,
        })
    return sorted(days, key=lambda d: d["date"])


def derive_stats(days):
    total = sum(d["count"] for d in days)
    current_streak = 0
    longest_streak = 0
    run = 0
    today = datetime.date.today()
    for d in days:
        if d["count"] > 0:
            run += 1
            longest_streak = max(longest_streak, run)
        else:
            run = 0
    # current streak: walk backwards from most recent day
    for d in reversed(days):
        if d["count"] > 0:
            current_streak += 1
        else:
            break
    best_day = max(days, key=lambda d: d["count"], default=None)
    return {
        "total": total,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "best_day": best_day,
        "generated_at": today.isoformat(),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fetch_contributions.py <username>")
        sys.exit(1)
    username = sys.argv[1]
    html = fetch_html(username)
    days = parse_days(html)
    stats = derive_stats(days)
    out = {"username": username, "days": days, "stats": stats}
    with open("data/contributions.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"Wrote data/contributions.json ({len(days)} days, {stats['total']} total)")
