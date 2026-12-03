"""Render the last 31 days of contributions as an SVG line graph (react-dark style)."""
import datetime
import json
import os
import sys
import urllib.request

USER = "Zura16"
NAME = "Aalind"
DAYS = 31
W, H = 1200, 420
PAD_L, PAD_R, PAD_T, PAD_B = 70, 40, 70, 60
BG, TITLE, TEXT, LINE, POINT, GRID = "#20232a", "#61dafb", "#ffffff", "#5bcdec", "#ffffff", "#3b404a"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def fetch(token):
    to = datetime.datetime.now(datetime.timezone.utc)
    frm = to - datetime.timedelta(days=DAYS)
    body = json.dumps({"query": QUERY, "variables": {
        "login": USER, "from": frm.isoformat(), "to": to.isoformat()}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"bearer {token}", "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req))["data"]["user"]
    days = [d for w in data["contributionsCollection"]["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]]
    return days[-DAYS:]


def render(days):
    counts = [d["contributionCount"] for d in days]
    top = max(max(counts), 1)
    step = max(1, -(-top // 5))
    top = step * 5
    pw, ph = W - PAD_L - PAD_R, H - PAD_T - PAD_B
    x = lambda i: PAD_L + pw * i / (len(days) - 1)
    y = lambda c: PAD_T + ph * (1 - c / top)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">',
           f'<rect width="{W}" height="{H}" rx="6" fill="{BG}"/>',
           f'<text x="{W / 2}" y="40" text-anchor="middle" font-size="22" fill="{TITLE}">'
           f"{NAME}'s Contribution Graph</text>"]
    for v in range(0, top + 1, step):
        out.append(f'<line x1="{PAD_L}" x2="{W - PAD_R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{GRID}"/>')
        out.append(f'<text x="{PAD_L - 12}" y="{y(v) + 4:.1f}" text-anchor="end" font-size="12" fill="{TEXT}">{v}</text>')
    for i, d in enumerate(days):
        out.append(f'<text x="{x(i):.1f}" y="{H - PAD_B + 22}" text-anchor="middle" font-size="12" '
                   f'fill="{TEXT}">{int(d["date"][-2:])}</text>')
    pts = " ".join(f"{x(i):.1f},{y(c):.1f}" for i, c in enumerate(counts))
    out.append(f'<polygon points="{PAD_L},{y(0):.1f} {pts} {W - PAD_R},{y(0):.1f}" fill="{LINE}" fill-opacity="0.15"/>')
    out.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, c in enumerate(counts):
        out.append(f'<circle cx="{x(i):.1f}" cy="{y(c):.1f}" r="3.5" fill="{POINT}"><title>{days[i]["date"]}: {c}</title></circle>')
    out.append(f'<text x="{W / 2}" y="{H - 12}" text-anchor="middle" font-size="13" fill="{TEXT}">Days</text>')
    out.append(f'<text x="20" y="{H / 2}" text-anchor="middle" font-size="13" fill="{TEXT}" '
               f'transform="rotate(-90 20 {H / 2})">Contributions</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    with open(sys.argv[1], "w") as f:
        f.write(render(fetch(os.environ["GITHUB_TOKEN"])))
