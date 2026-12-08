"""Genera dist/stats.svg: tarjeta de estadísticas con degradado rosa -> celeste."""
import json
import os
import urllib.request
from xml.sax.saxutils import escape

LOGIN = os.environ["GH_LOGIN"]
TOKEN = os.environ["GH_TOKEN"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { stargazerCount }
    }
    contributionsCollection { totalCommitContributions }
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, REPOSITORY]) { totalCount }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as r:
    user = json.load(r)["data"]["user"]

name = (user["name"] or LOGIN).split()[0]
rows = [
    ("⭐", "Estrellas", sum(n["stargazerCount"] for n in user["repositories"]["nodes"])),
    ("💻", "Commits (último año)", user["contributionsCollection"]["totalCommitContributions"]),
    ("🔀", "Pull requests", user["pullRequests"]["totalCount"]),
    ("🐞", "Issues", user["issues"]["totalCount"]),
    ("📦", "Repos públicos", user["repositories"]["totalCount"]),
    ("🤝", "Contribuciones a repos", user["repositoriesContributedTo"]["totalCount"]),
]

W, ROW_H, TOP = 460, 30, 78
H = TOP + ROW_H * len(rows) + 14

lines = []
for i, (icon, label, value) in enumerate(rows):
    y = TOP + i * ROW_H
    lines.append(
        f'<g class="row" style="animation-delay:{0.15 + i * 0.12:.2f}s" transform="translate(30,{y})">'
        f'<text class="icon" x="0" y="0">{icon}</text>'
        f'<text class="label" x="34" y="0">{escape(label)}</text>'
        f'<text class="value" x="{W - 60}" y="0" text-anchor="end">{value}</text>'
        f"</g>"
    )

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#fcc2d7"/>
      <stop offset="100%" stop-color="#a5d8ff"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: 'Segoe UI', Ubuntu, 'Helvetica Neue', sans-serif; fill: #5c3d4e; dominant-baseline: middle; }}
    .title {{ font-size: 20px; font-weight: 700; }}
    .icon {{ font-size: 16px; }}
    .label {{ font-size: 15px; }}
    .value {{ font-size: 15px; font-weight: 700; }}
    .row {{ opacity: 0; animation: fadein .5s ease-out forwards; }}
    @keyframes fadein {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  </style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#bg)" stroke="#ffffff" stroke-opacity=".7" stroke-width="2"/>
  <text class="title" x="30" y="38">✿ Estadísticas de {escape(name)} ✿</text>
  {''.join(lines)}
</svg>
"""

os.makedirs("dist", exist_ok=True)
with open("dist/stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(svg)
