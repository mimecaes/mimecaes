"""Builds assets/tech-stack.svg: tech icons grouped by category, with text labels.

Edit GROUPS below to add or remove technologies; the GitHub Action regenerates the image.
Icon keys come from https://skillicons.dev (keys starting with @ are custom tiles).
"""
import re, sys, urllib.request

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "assets"

GROUPS = [
    ("Languages",        [("cs", "C#"), ("py", "Python"), ("cpp", "C++")]),
    ("Web & APIs",       [("html", "HTML"), ("css", "CSS"), ("nodejs", "Node.js"), ("@api", "REST APIs")]),
    ("Databases",        [("@oracle", "Oracle")]),
    ("Desktop & tools",  [("qt", "Qt"), ("nix", "Nix"), ("git", "Git"), ("github", "GitHub")]),
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-builder"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

def inner_skillicon(key):
    s = fetch(f"https://skillicons.dev/icons?i={key}")
    start = s.index('<g transform="translate(0, 0)">')
    inner = s[start:]
    open_end = inner.index('>', inner.index('<svg')) + 1
    close = inner.rindex('</g>')
    body = inner[open_end:close].rstrip()
    assert body.endswith('</svg>'), key
    return body[:-len('</svg>')]

def prefix_ids(body, p):
    ids = set(re.findall(r'id="([^"]+)"', body))
    for i in ids:
        body = body.replace(f'id="{i}"', f'id="{p}{i}"')
        body = body.replace(f'url(#{i})', f'url(#{p}{i})')
        body = body.replace(f'href="#{i}"', f'href="#{p}{i}"')
    return body

TILE_BG = '<rect width="256" height="256" fill="#242938" rx="60"/>'

def oracle_tile():
    s = fetch("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/oracle/oracle-original.svg")
    path = re.search(r'(<path[^>]*/>)', s).group(1)
    # white ORACLE wordmark (x 1-128, y 56-72 in a 128 box) centred on a red tile
    path = path.replace('fill="#EA1B22"', 'fill="#ffffff"')
    return ('<rect width="256" height="256" fill="#C74634" rx="60"/>'
            f'<g transform="translate(20 22) scale(1.68)">{path}</g>')

def api_tile():
    return (TILE_BG +
            '<text x="128" y="122" text-anchor="middle" font-family="Consolas, \'Fira Code\', monospace" '
            'font-size="92" font-weight="700" fill="#F7C8D3">{ }</text>'
            '<text x="128" y="196" text-anchor="middle" font-family="\'Segoe UI\', Ubuntu, sans-serif" '
            'font-size="54" font-weight="800" fill="#A9B7C6" letter-spacing="4">API</text>')

TILE, PITCH, GROUP_W = 52, 74, 310
COLS = 2

def build():
    parts, n = [], 0
    for gi, (title, items) in enumerate(GROUPS):
        col, row = gi % COLS, gi // COLS
        gx, gy = 10 + col * (GROUP_W + 20), 10 + row * 118
        parts.append(f'<text x="{gx}" y="{gy + 14}" class="h">{title.replace("&", "&amp;")}</text>')
        parts.append(f'<rect x="{gx}" y="{gy + 22}" width="{GROUP_W - 20}" height="1.5" rx=".75" class="ln"/>')
        for ii, (key, name) in enumerate(items):
            x, y = gx + ii * PITCH, gy + 34
            n += 1
            if key == "@oracle":
                body = oracle_tile()
            elif key == "@api":
                body = api_tile()
            else:
                body = prefix_ids(inner_skillicon(key), f"i{n}_")
            parts.append(f'<svg x="{x + (PITCH - TILE) / 2 - 11}" y="{y}" width="{TILE}" height="{TILE}" viewBox="0 0 256 256">{body}</svg>')
            parts.append(f'<text x="{x + PITCH / 2 - 11}" y="{y + TILE + 17}" class="l" text-anchor="middle">{name}</text>')
    w = 10 + COLS * GROUP_W + 20
    h = 10 + 2 * 118
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            '<style>.h{font:700 15px \'Segoe UI\',Ubuntu,\'Helvetica Neue\',sans-serif;letter-spacing:.4px}'
            '.l{font:600 12px \'Segoe UI\',Ubuntu,\'Helvetica Neue\',sans-serif}'
            '.h{fill:#B46A72}.l{fill:#2D3A47}.ln{fill:#F7C8D3}'
            '@media (prefers-color-scheme:dark){.h{fill:#F7C8D3}.l{fill:#A9B7C6}.ln{fill:#B46A72}}</style>'
            + "".join(parts) + '</svg>\n')

with open(f"{OUT_DIR}/tech-stack.svg", "w", encoding="utf-8", newline="\n") as f:
    f.write(build())
print("wrote", f"{OUT_DIR}/tech-stack.svg")

