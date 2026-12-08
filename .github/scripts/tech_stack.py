"""Builds assets/tech-stack.svg: one row of small tech logos.

Edit ITEMS below to add, remove or reorder technologies; the GitHub Action regenerates the image.
Keys come from https://skillicons.dev, except "@oracle" (skillicons has no Oracle logo).
"""
import re, sys, urllib.request

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "assets"

ITEMS = ["cs", "py", "cpp", "html", "css", "nodejs", "@oracle", "qt", "nix", "git", "github"]

TILE, GAP = 40, 10

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-builder"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

def inner_skillicon(key):
    s = fetch(f"https://skillicons.dev/icons?i={key}")
    inner = s[s.index('<g transform="translate(0, 0)">'):]
    open_end = inner.index('>', inner.index('<svg')) + 1
    body = inner[open_end:inner.rindex('</g>')].rstrip()
    assert body.endswith('</svg>'), key
    return body[:-len('</svg>')]

def prefix_ids(body, p):
    for i in set(re.findall(r'id="([^"]+)"', body)):
        body = body.replace(f'id="{i}"', f'id="{p}{i}"')
        body = body.replace(f'url(#{i})', f'url(#{p}{i})')
        body = body.replace(f'href="#{i}"', f'href="#{p}{i}"')
    return body

def oracle_tile():
    s = fetch("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/oracle/oracle-original.svg")
    path = re.search(r'(<path[^>]*/>)', s).group(1).replace('fill="#EA1B22"', 'fill="#ffffff"')
    # white ORACLE wordmark (x 1-128, y 56-72 in a 128 box) centred on a red tile
    return ('<rect width="256" height="256" fill="#C74634" rx="60"/>'
            f'<g transform="translate(20 22) scale(1.68)">{path}</g>')

def build():
    parts = []
    for n, key in enumerate(ITEMS):
        body = oracle_tile() if key == "@oracle" else prefix_ids(inner_skillicon(key), f"i{n}_")
        parts.append(f'<svg x="{n * (TILE + GAP)}" y="0" width="{TILE}" height="{TILE}" viewBox="0 0 256 256">{body}</svg>')
    w = len(ITEMS) * (TILE + GAP) - GAP
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{TILE}" viewBox="0 0 {w} {TILE}">' + "".join(parts) + '</svg>\n')

with open(f"{OUT_DIR}/tech-stack.svg", "w", encoding="utf-8", newline="\n") as f:
    f.write(build())
print("wrote", f"{OUT_DIR}/tech-stack.svg")
