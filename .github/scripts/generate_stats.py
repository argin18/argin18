import os
import requests

TOKEN = os.environ["METRICS_TOKEN"]
USERNAME = "argin18"

query = """
query($username: String!) {
  user(login: $username) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER) {
      totalCount
      nodes { stargazerCount }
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

res = requests.post(
    "https://github.com",
    json={"query": query, "variables": {"username": USERNAME}},
    headers={"Authorization": f"Bearer {TOKEN}"},
).json()["data"]["user"]

stars = sum(r["stargazerCount"] for r in res["repositories"]["nodes"])
repos = res["repositories"]["totalCount"]
followers = res["followers"]["totalCount"]
calendar = res["contributionsCollection"]["contributionCalendar"]
contribs = calendar["totalContributions"]
weeks = calendar["weeks"]

# 1. Generate Profile Signal Card (Matches GitSkins Neon Style)
stats_svg = f"""<svg width="850" height="230" viewBox="0 0 850 230" fill="none" xmlns="http://w3.org">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="850" y2="230" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0d1128"/>
      <stop offset="50%" stop-color="#15193b"/>
      <stop offset="100%" stop-color="#0d1b3e"/>
    </linearGradient>
    <linearGradient id="borderGrad" x1="0" y1="0" x2="850" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#00f2fe"/>
      <stop offset="50%" stop-color="#7b5cff"/>
      <stop offset="100%" stop-color="#00f2fe"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="846" height="226" rx="14" fill="url(#bg)" stroke="url(#borderGrad)" stroke-width="2"/>
  <text x="32" y="46" fill="#5ce1e6" font-family="Segoe UI, Ubuntu, sans-serif" font-size="24" font-weight="700">Profile Signal</text>
  <text x="32" y="70" fill="#8b949e" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13">Live GitHub stats (Public + Private)</text>

  <!-- Stars -->
  <rect x="32" y="92" width="184" height="110" rx="10" fill="#0b0f24" stroke="#2d335a" stroke-width="1.5"/>
  <text x="48" y="120" fill="#c9d1d9" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Stars</text>
  <text x="48" y="162" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="32" font-weight="800">{stars}</text>
  <rect x="48" y="182" width="152" height="5" rx="2.5" fill="#1e293b"/>
  <rect x="48" y="182" width="35" height="5" rx="2.5" fill="#38bdf8"/>

  <!-- Contributions -->
  <rect x="232" y="92" width="184" height="110" rx="10" fill="#0b0f24" stroke="#2d335a" stroke-width="1.5"/>
  <text x="248" y="120" fill="#c9d1d9" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Contributions</text>
  <text x="248" y="162" fill="#c084fc" font-family="Segoe UI, Ubuntu, sans-serif" font-size="32" font-weight="800">{contribs}</text>
  <rect x="248" y="182" width="152" height="5" rx="2.5" fill="#1e293b"/>
  <rect x="248" y="182" width="130" height="5" rx="2.5" fill="#a855f7"/>

  <!-- Repos -->
  <rect x="432" y="92" width="184" height="110" rx="10" fill="#0b0f24" stroke="#2d335a" stroke-width="1.5"/>
  <text x="448" y="120" fill="#c9d1d9" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Repos</text>
  <text x="448" y="162" fill="#60a5fa" font-family="Segoe UI, Ubuntu, sans-serif" font-size="32" font-weight="800">{repos}</text>
  <rect x="448" y="182" width="152" height="5" rx="2.5" fill="#1e293b"/>
  <rect x="448" y="182" width="55" height="5" rx="2.5" fill="#3b82f6"/>

  <!-- Followers -->
  <rect x="632" y="92" width="184" height="110" rx="10" fill="#0b0f24" stroke="#2d335a" stroke-width="1.5"/>
  <text x="648" y="120" fill="#c9d1d9" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="600">Followers</text>
  <text x="648" y="162" fill="#38bdf8" font-family="Segoe UI, Ubuntu, sans-serif" font-size="32" font-weight="800">{followers}</text>
  <rect x="648" y="182" width="152" height="5" rx="2.5" fill="#1e293b"/>
  <rect x="648" y="182" width="25" height="5" rx="2.5" fill="#38bdf8"/>
</svg>"""

with open("custom-stats.svg", "w") as f:
    f.write(stats_svg)

# 2. Generate Contribution Activity Heatmap Card
def map_color(c):
    if c == 0: return "#161b33"
    if c <= 3: return "#1d4ed8"
    if c <= 7: return "#2563eb"
    if c <= 12: return "#38bdf8"
    return "#67e8f9"

rects = []
for w_idx, week in enumerate(weeks[-52:]):
    for d_idx, day in enumerate(week["contributionDays"]):
        x = 34 + w_idx * 15
        y = 92 + d_idx * 15
        fill = map_color(day["contributionCount"])
        rects.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2.5" fill="{fill}"/>')

heatmap_svg = f"""<svg width="850" height="220" viewBox="0 0 850 220" fill="none" xmlns="http://w3.org">
  <defs>
    <linearGradient id="bg2" x1="0" y1="0" x2="850" y2="220" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0d1128"/>
      <stop offset="50%" stop-color="#15193b"/>
      <stop offset="100%" stop-color="#0d1b3e"/>
    </linearGradient>
    <linearGradient id="borderGrad2" x1="0" y1="0" x2="850" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#00f2fe"/>
      <stop offset="50%" stop-color="#7b5cff"/>
      <stop offset="100%" stop-color="#00f2fe"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="846" height="216" rx="14" fill="url(#bg2)" stroke="url(#borderGrad2)" stroke-width="2"/>
  <text x="32" y="46" fill="#5ce1e6" font-family="Segoe UI, Ubuntu, sans-serif" font-size="22" font-weight="700">Contribution Activity</text>
  <text x="32" y="68" fill="#8b949e" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13">{contribs} contributions in the last year</text>
  <text x="665" y="54" fill="#8b949e" font-family="Segoe UI, Ubuntu, sans-serif" font-size="12">Less</text>
  <rect x="698" y="44" width="11" height="11" rx="2" fill="#161b33"/>
  <rect x="713" y="44" width="11" height="11" rx="2" fill="#1d4ed8"/>
  <rect x="728" y="44" width="11" height="11" rx="2" fill="#2563eb"/>
  <rect x="743" y="44" width="11" height="11" rx="2" fill="#38bdf8"/>
  <rect x="758" y="44" width="11" height="11" rx="2" fill="#67e8f9"/>
  <text x="776" y="54" fill="#8b949e" font-family="Segoe UI, Ubuntu, sans-serif" font-size="12">More</text>
  {"".join(rects)}
</svg>"""

with open("custom-heatmap.svg", "w") as f:
    f.write(heatmap_svg)
