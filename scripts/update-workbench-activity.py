"""Refresh the public rolling contribution calendar without fabricating activity."""
import json
import os
import re
import subprocess
from base64 import b64encode
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

DEST = Path(__file__).resolve().parents[1] / "assets/workbench"
PROFILE = "SanjayG-xls"
QUERY = {"query": '{user(login:"SanjayG-xls"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'}
COLORS = ("#20323B", "#1E725F", "#37AE81", "#67E8AD", "#FFBD64")
LEVEL = {name: index for index, name in enumerate(
    ("NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"))}


def fetch_graphql():
    token = os.environ.get("GH_TOKEN")
    if token:
        request = Request("https://api.github.com/graphql", data=json.dumps(QUERY).encode(),
                          headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    else:
        payload = json.loads(subprocess.check_output(
            ["gh", "api", "graphql", "--input", "-"], input=json.dumps(QUERY), text=True))
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    cells = [(date.fromisoformat(day["date"]), day["contributionCount"], LEVEL[day["contributionLevel"]])
             for week in calendar["weeks"] for day in week["contributionDays"]]
    return cells, calendar["totalContributions"]


def fetch_public_calendar():
    with urlopen(f"https://github.com/users/{PROFILE}/contributions", timeout=30) as response:
        html = response.read().decode()
    counts = {ref: int(count.replace(",", "")) if count != "No" else 0 for ref, count in
              re.findall(r'<tool-tip[^>]+for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', html)}
    cells = []
    for stamp, ref, level in re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"\s+id="([^"]+)"\s+data-level="([0-4])"', html):
        cells.append((date.fromisoformat(stamp), counts[ref], int(level)))
    return cells, sum(cell[1] for cell in cells)


def render(cells, total, animated):
    start = cells[0][0] - timedelta(days=(cells[0][0].weekday()+1) % 7)
    last_day = max((day for day, count, _ in cells if count), default=None)
    font = b64encode((DEST / "source/preview/fonts/IBMPlexMono-Medium.ttf").read_bytes()).decode("ascii")
    chunks = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 938 208" role="img" aria-labelledby="title">',
        f'<title id="title">{total} public GitHub contributions through {cells[-1][0]}</title>',
        f'<style>@font-face{{font-family:IBM;src:url(data:font/ttf;base64,{font})}}'
        '@keyframes led-start{from{opacity:.23}to{opacity:1}}'
        '.led{animation:led-start .32s var(--delay) both}'
        '@media(prefers-reduced-motion:reduce){.scan{display:none}.led{animation:none}}</style>',
        '<rect x=".5" y=".5" width="937" height="207" rx="6" fill="#0a151b" stroke="#283840"/>',
        '<g font-family="IBM,monospace" font-size="15" fill="#9fadb9">',
        f'<text x="24" y="34"><tspan fill="#6cdebd">{total:,} contributions</tspan> in the last year</text>',
        '<text x="765" y="34">Less</text><text x="881" y="34">More</text>',
    ]
    for i, color in enumerate(COLORS):
        chunks.append(f'<circle cx="{811+i*15}" cy="29" r="5" fill="{color}"/>')
    last_label = -4
    for day, count, level in cells:
        week, row = divmod((day-start).days, 7)
        x, y = 33+week*16.15, 86+row*16
        if (day.day == 1 or last_label == -4) and week-last_label >= 3:
            chunks.append(f'<text x="{x:.2f}" y="65" font-size="12">{day:%b}</text>')
            last_label = week
        startup = f' class="led" style="--delay:{week*.025:.3f}s"' if animated and count else ""
        chunks.append(f'<circle cx="{x:.2f}" cy="{y}" r="5" fill="{COLORS[level]}"{startup}><title>{day} · {count}</title></circle>')
        if animated and count:
            repeat = f'<animate attributeName="opacity" values="0;.24;0;0" dur="15s" begin="{week*.035:.3f}s" keyTimes="0;.025;.05;1" repeatCount="indefinite"/>'
            radius = 6 if day == last_day else 5
            chunks.append(f'<circle class="scan" cx="{x:.2f}" cy="{y}" r="{radius}" fill="#e0fff2" opacity="0">{repeat}</circle>')
    chunks.append("</g></svg>\n")
    return "".join(chunks)


def main():
    try:
        cells, total = fetch_graphql()
        source = "GitHub GraphQL"
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        cells, total = fetch_public_calendar()
        source = "GitHub public profile calendar"
    cells.sort()
    if (not 350 <= len(cells) <= 372 or
            any(b[0]-a[0] != timedelta(days=1) for a, b in zip(cells, cells[1:])) or
            sum(c[1] for c in cells) != total):
        raise ValueError("Unexpected GitHub calendar coverage or contribution total")
    for filename, animated in (("activity.svg", True), ("activity-static.svg", False)):
        (DEST / filename).write_text(render(cells, total, animated), encoding="utf-8")
    print(f"Updated activity from {source}: {total} contributions through {cells[-1][0]}")


if __name__ == "__main__":
    main()
