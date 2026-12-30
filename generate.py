"""Génère activity.svg à partir des contributions GitHub des 364 derniers jours."""
import json
import os
import urllib.request

COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
DAYS_PER_BAR = 4
BARS = 91


def fetch_days(user, token):
    query = """query($login: String!) { user(login: $login) { contributionsCollection {
      contributionCalendar { weeks { contributionDays { contributionCount } } } } } }"""
    body = json.dumps({"query": query, "variables": {"login": user}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", body,
        {"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if "errors" in result:
        raise SystemExit(result["errors"])
    calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"]]


def render(days):
    days = days[-BARS * DAYS_PER_BAR:]
    days = [0] * (BARS * DAYS_PER_BAR - len(days)) + days
    totals = [sum(days[i:i + DAYS_PER_BAR]) for i in range(0, len(days), DAYS_PER_BAR)]
    active = sorted(t for t in totals if t)
    # Seuils par quartiles : un seul gros pic n'écrase pas le reste
    cuts = [active[len(active) * q // 4] for q in (1, 2, 3)] if active else []

    bars = []
    for i, total in enumerate(totals):
        level = 1 + sum(total > c for c in cuts) if total else 0
        bars.append(f'<rect x="{4 + i * 10.23:.2f}" y="50" width="6.2" height="16" '
                    f'rx="1" fill="{COLORS[level]}"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="941" height="112" viewBox="0 0 941 112" role="img" aria-label="Contribution activity over the past year">
<rect width="941" height="112" rx="6" fill="#0d1117"/>
<g font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif">
<text x="4" y="30" font-size="18" font-weight="600" fill="#e6edf3">CONTRIBUTION ACTIVITY</text>
<text x="4" y="97" font-size="15" fill="#8b949e">Activity over the past year</text>
</g>
{"".join(bars)}
</svg>
'''


if __name__ == "__main__":
    svg = render(fetch_days(os.environ["GH_USER"], os.environ["GH_TOKEN"]))
    with open("activity.svg", "w", encoding="utf-8") as file:
        file.write(svg)
