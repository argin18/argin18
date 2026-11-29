import os
import requests

TOKEN = os.environ.get("METRICS_TOKEN")
USERNAME = "argin18"

query = """
query($userName:String!) {
  user(login: $userName) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        stargazerCount
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            color
          }
        }
      }
    }
  }
}
"""

headers = {"Authorization": f"Bearer {TOKEN}"}

# GitHub GraphQL endpoint: https://api.github.com/graphql
api_url = "https://" + "api." + "github.com" + "/graphql"

response = requests.post(
    api_url,
    json={"query": query, "variables": {"userName": USERNAME}},
    headers=headers,
)

response.raise_for_status()
result = response.json()

if "errors" in result:
    raise RuntimeError(f"GraphQL Error: {result['errors']}")

data = result["data"]["user"]

stars = sum(repo["stargazerCount"] for repo in data["repositories"]["nodes"])
repos = data["repositories"]["totalCount"]
followers = data["followers"]["totalCount"]
calendar = data["contributionsCollection"]["contributionCalendar"]
total_contributions = calendar["totalContributions"]
weeks = calendar["weeks"]

# SVG namespace: http://www.w3.org/2000/svg
svg_ns = "http://" + "www." + "w3.org" + "/2000/svg"

# 1. Generate Profile Signal SVG (Neon Style)
signal_svg = f"""<svg width="850" height="210" viewBox="0 0 850 210" fill="none" xmlns="{svg_ns}">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="850" y2="210" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0b1021"/>
      <stop offset="50%" stop-color="#111633"/>
      <stop offset="100%" stop-color="#1a103c"/>
    </linearGradient>
    <linearGradient id="borderGrad" x1="0" y1="0" x2="850" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#00f2fe"/>
      <stop offset="100%" stop-color="#7b5cff"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="846" height="206" rx="16" fill="url(#bgGrad)" stroke="url(#borderGrad)" stroke-width="2"/>
  <text x="32" y="42" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="22" font-weight="700">Profile Signal</text>
  <text x="32" y="64" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13">Live GitHub stats (Public + Private)</text>

  <!-- Card 1: Stars -->
  <rect x="32" y="84" width="182" height="102" rx="12" fill="#0f172a" fill-opacity="0.7" stroke="#1e293b" stroke-width="1.5"/>
  <text x="48" y="110" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Stars</text>
  <text x="48" y="148" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="30" font-weight="700">{stars}</text>
  <rect x="48" y="166" width="35" height="5" rx="2.5" fill="#38bdf8"/>

  <!-- Card 2: Contributions -->
  <rect x="233" y="84" width="182" height="102" rx="12" fill="#0f172a" fill-opacity="0.7" stroke="#3b2667" stroke-width="1.5"/>
  <text x="249" y="110" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Contributions</text>
  <text x="249" y="148" fill="#d946ef" font-family="Segoe UI, Ubuntu, sans-serif" font-size="30" font-weight="700">{total_contributions}</text>
  <rect x="249" y="166" width="120" height="5" rx="2.5" fill="#d946ef"/>

  <!-- Card 3: Repos -->
  <rect x="434" y="84" width="182" height="102" rx="12" fill="#0f172a" fill-opacity="0.7" stroke="#1e293b" stroke-width="1.5"/>
  <text x="450" y="110" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Repos</text>
  <text x="450" y="148" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="30" font-weight="700">{repos}</text>
  <rect x="450" y="166" width="55" height="5" rx="2.5" fill="#38bdf8"/>

  <!-- Card 4: Followers -->
  <rect x="635" y="84" width="182" height="102" rx="12" fill="#0f172a" fill-opacity="0.7" stroke="#1e293b" stroke-width="1.5"/>
  <text x="651" y="110" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Followers</text>
  <text x="651" y="148" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="30" font-weight="700">{followers}</text>
  <rect x="651" y="166" width="30" height="5" rx="2.5" fill="#38bdf8"/>
</svg>"""

with open("profile-signal.svg", "w") as f:
    f.write(signal_svg)

# 2. Generate Contribution Activity Heatmap SVG (Neon Cyan Style)
def get_neon_color(count):
    if count == 0:
        return "#161b2e"
    elif count <= 2:
        return "#0e4459"
    elif count <= 5:
        return "#0284c7"
    elif count <= 9:
        return "#38bdf8"
    else:
        return "#7df9ff"

cells = []
for w_idx, week in enumerate(weeks[-52:]):
    for d_idx, day in enumerate(week["contributionDays"]):
        x = 34 + w_idx * 15
        y = 82 + d_idx * 15
        fill = get_neon_color(day["contributionCount"])
        cells.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2.5" fill="{fill}"/>')

heatmap_svg = f"""<svg width="850" height="215" viewBox="0 0 850 215" fill="none" xmlns="{svg_ns}">
  <defs>
    <linearGradient id="bgGrad2" x1="0" y1="0" x2="850" y2="215" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0b1021"/>
      <stop offset="50%" stop-color="#111633"/>
      <stop offset="100%" stop-color="#1a103c"/>
    </linearGradient>
    <linearGradient id="borderGrad2" x1="0" y1="0" x2="850" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#00f2fe"/>
      <stop offset="100%" stop-color="#7b5cff"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="846" height="211" rx="16" fill="url(#bgGrad2)" stroke="url(#borderGrad2)" stroke-width="2"/>
  <text x="34" y="42" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="22" font-weight="700">Contribution Activity</text>
  <text x="34" y="64" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13">{total_contributions} contributions in the last year</text>
  <text x="680" y="55" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="12">Less</text>
  <rect x="712" y="45" width="11" height="11" rx="2.5" fill="#161b2e"/>
  <rect x="727" y="45" width="11" height="11" rx="2.5" fill="#0e4459"/>
  <rect x="742" y="45" width="11" height="11" rx="2.5" fill="#0284c7"/>
  <rect x="757" y="45" width="11" height="11" rx="2.5" fill="#38bdf8"/>
  <rect x="772" y="45" width="11" height="11" rx="2.5" fill="#7df9ff"/>
  <text x="790" y="55" fill="#94a3b8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="12">More</text>
  {"".join(cells)}
</svg>"""

with open("contribution-activity.svg", "w") as f:
    f.write(heatmap_svg)
