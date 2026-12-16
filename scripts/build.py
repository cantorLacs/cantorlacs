"""Build the profile SVGs: the neofetch-style card and the tech tree, light and dark.

    python scripts/build.py            # fetch fresh GitHub stats, then build
    python scripts/build.py --offline  # reuse data/stats.json

Needs a token in GITHUB_TOKEN (the Action provides one) or a logged-in `gh`.
"""
import datetime as dt
import html
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, ASSETS = ROOT / "data", ROOT / "assets"

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", text="#c9d1d9", key="#ffa657", dots="#484f58",
                 value="#a5d6ff", ascii="#8b949e", accent="#7ee787", add="#3fb950", sub="#f85149",
                 pill_text="#0d1117", branch_alpha="0.9", muted="#8b949e"),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#24292f", key="#953800", dots="#afb8c1",
                  value="#0a3069", ascii="#57606a", accent="#116329", add="#1a7f37", sub="#cf222e",
                  pill_text="#ffffff", branch_alpha="0.85", muted="#57606a"),
}
FONT = "ConsolasFallback, Consolas, Menlo, 'DejaVu Sans Mono', 'Courier New', monospace"
CHAR_W, LINE_H, FONT_SIZE = 8.8, 20, 16


# ----------------------------------------------------------------------------- stats
def token():
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def gql(query, tok, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {tok}", "User-Agent": "profile-readme-build"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.load(resp)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


USER_Q = """
query($login: String!) {
  user(login: $login) {
    id
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      nodes { nameWithOwner stargazerCount }
    }
    repositoriesContributedTo(first: 100, includeUserRepositories: false, privacy: PUBLIC,
                              contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]) {
      totalCount
      nodes { nameWithOwner }
    }
  }
}"""

HISTORY_Q = """
query($owner: String!, $name: String!, $id: ID!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef { target { ... on Commit {
      history(first: 100, after: $cursor, author: {id: $id}) {
        totalCount
        pageInfo { hasNextPage endCursor }
        nodes { additions deletions }
      }
    } } }
  }
}"""


def fetch_stats(login):
    tok = token()
    user = gql(USER_Q, tok, login=login)["user"]
    repos = [r["nameWithOwner"] for r in user["repositories"]["nodes"]]
    repos += [r["nameWithOwner"] for r in user["repositoriesContributedTo"]["nodes"]]
    commits = adds = dels = 0
    for full in dict.fromkeys(repos):
        owner, name = full.split("/")
        cursor = None
        while True:
            repo = gql(HISTORY_Q, tok, owner=owner, name=name, id=user["id"], cursor=cursor)["repository"]
            ref = repo and repo["defaultBranchRef"]
            if not ref:
                break
            hist = ref["target"]["history"]
            if cursor is None:
                commits += hist["totalCount"]
            for n in hist["nodes"]:
                adds += n["additions"]
                dels += n["deletions"]
            if not hist["pageInfo"]["hasNextPage"]:
                break
            cursor = hist["pageInfo"]["endCursor"]
    return {
        "repos": user["repositories"]["totalCount"],
        "contributed": user["repositoriesContributedTo"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
        "followers": user["followers"]["totalCount"],
        "commits": commits,
        "additions": adds,
        "deletions": dels,
        "updated": dt.date.today().isoformat(),
    }


def uptime(since, today=None):
    today = today or dt.date.today()
    start = dt.date.fromisoformat(since)
    months = (today.year - start.year) * 12 + today.month - start.month
    if today.day < start.day:
        months -= 1
    anchor_m = start.month - 1 + months
    anchor = dt.date(start.year + anchor_m // 12, anchor_m % 12 + 1, min(start.day, 28))
    days = (today - anchor).days
    y, m = divmod(months, 12)
    plural = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    return f"{plural(y, 'year')}, {plural(m, 'month')}, {plural(days, 'day')}"


# ----------------------------------------------------------------------------- neofetch card
def esc(s):
    return html.escape(s, quote=False)


def kv_line(key, value, width, t):
    """'Key: ..... value' padded with dot leaders to a fixed width."""
    dots = width - len(key) - len(value) - 3
    return (f'<tspan fill="{t["key"]}">{esc(key)}</tspan>:'
            f'<tspan fill="{t["dots"]}"> {"." * max(dots, 1)} </tspan>'
            f'<tspan fill="{t["value"]}">{esc(value)}</tspan>')


def header_line(title, width, t):
    return f'- {esc(title)} <tspan fill="{t["dots"]}">{"-" * (width - len(title) - 3)}</tspan>'


def stat_cells(cells, width, t):
    """Two 'key: value' cells on one line separated by '|'."""
    half = (width - 3) // 2
    parts = []
    for i, (k, v) in enumerate(cells):
        w = half if i == 0 else width - half - 3
        parts.append(kv_line(k, v, w, t))
    return f' <tspan fill="{t["dots"]}">|</tspan> '.join(parts)


def neofetch_svg(theme, profile, stats, portrait):
    t = THEMES[theme]
    width = 58
    rows, cols, frames = portrait["rows"], portrait["cols"], portrait["frames"]
    pad_x, pad_y = 20, 30
    panel_x = pad_x + (cols + 3) * CHAR_W

    info = []
    info.append(f'<tspan fill="{t["accent"]}">{esc(profile["prompt"])}</tspan> '
                f'<tspan fill="{t["dots"]}">{"-" * (width - len(profile["prompt"]) - 1)}</tspan>')
    for item in profile["info"]:
        if item is None:
            info.append("")
            continue
        k, v = item
        v = v.replace("{uptime}", uptime(profile["github_since"]))
        info.append(kv_line(k, v, width, t))
    contact = [c for c in profile["contact"] if c[1]]
    if contact:
        info.append("")
        info.append(header_line("Contact", width, t))
        info += [kv_line(k, v, width, t) for k, v in contact]
    info.append("")
    info.append(header_line("GitHub Stats", width, t))
    repos = f'{stats["repos"]}' + (f' {{Contributed: {stats["contributed"]}}}' if stats["contributed"] else "")
    info.append(stat_cells([("Repos", repos), ("Commits", f'{stats["commits"]:,}')], width, t))
    if stats["stars"] or stats["followers"]:  # only once there is something to show
        info.append(stat_cells([("Stars", f'{stats["stars"]:,}'),
                                ("Followers", f'{stats["followers"]:,}')], width, t))
    loc = stats["additions"] - stats["deletions"]
    loc_val = f'{loc:,} ( {stats["additions"]:,}++, {stats["deletions"]:,}-- )'
    line = kv_line("Lines of Code on GitHub", loc_val, width, t)
    line = line.replace(f'{stats["additions"]:,}++', f'<tspan fill="{t["add"]}">{stats["additions"]:,}++</tspan>')
    line = line.replace(f'{stats["deletions"]:,}--', f'<tspan fill="{t["sub"]}">{stats["deletions"]:,}--</tspan>')
    info.append(line)

    n_lines = max(rows, len(info))
    height = pad_y + n_lines * LINE_H + 10
    total_w = panel_x + width * CHAR_W + pad_x

    # Timing: hold the front view, then turn 360 degrees.
    turn, hold = 0.16, 3.5
    n = len(frames)
    cycle = hold + turn * n
    starts = [0.0] + [hold + turn * i for i in range(1, n)]
    ends = starts[1:] + [cycle]
    css = [f".f{{opacity:0;animation:{cycle:.2f}s step-end infinite}}"]
    for i, (s, e) in enumerate(zip(starts, ends)):
        a, b = 100 * s / cycle, 100 * e / cycle
        if i == 0:
            css.append(f"@keyframes k0{{0%{{opacity:1}}{b:.3f}%{{opacity:0}}100%{{opacity:1}}}}")
        else:
            css.append(f"@keyframes k{i}{{0%{{opacity:0}}{a:.3f}%{{opacity:1}}{b:.3f}%{{opacity:0}}}}")
        css.append(f".f{i}{{animation-name:k{i}}}")
    css.append(".l{opacity:0;animation:in .35s ease-out forwards}")
    css.append("@keyframes in{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}")
    css.append("@media (prefers-reduced-motion: reduce){.f,.l{animation:none!important}.f0,.l{opacity:1}}")

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" width="{total_w:.0f}px" '
           f'height="{height}px" font-size="{FONT_SIZE}px" role="img" aria-label="Luis Cantor - profile card">',
           f"<style>{''.join(css)}text,tspan{{white-space:pre}}</style>",
           f'<rect x="0.5" y="0.5" width="{total_w - 1:.0f}px" height="{height - 1}px" fill="{t["bg"]}" '
           f'stroke="{t["border"]}" rx="15"/>']
    top = pad_y + (n_lines - rows) * LINE_H / 2
    for i, frame in enumerate(frames):
        out.append(f'<text class="f f{i}" x="{pad_x}" y="{top:.0f}" fill="{t["ascii"]}">')
        for r, line in enumerate(frame):
            out.append(f'<tspan x="{pad_x}" y="{top + r * LINE_H:.0f}">{esc(line)}</tspan>')
        out.append("</text>")
    out.append(f'<text x="{panel_x:.0f}" y="{pad_y}" fill="{t["text"]}">')
    for r, line in enumerate(info):
        if line:
            out.append(f'<tspan class="l" style="animation-delay:{0.25 + r * 0.06:.2f}s" '
                       f'x="{panel_x:.0f}" y="{pad_y + r * LINE_H}">{line}</tspan>')
    out.append("</text></svg>")
    return "\n".join(out)


# ----------------------------------------------------------------------------- tech tree
def text_w(s, size):
    return len(s) * size * 0.6


def tree_svg(theme, stack):
    t = THEMES[theme]
    pill_size, gap = 12.5, 8
    root_x, cat_x, grp_x, pill_x = 30, 200, 395, 600
    max_w = 1060
    row_h, branch_gap = 31, 16

    # lay out every group as one or more rows of pills
    rows_y, y = [], 40
    layout = []
    for b in stack["branches"]:
        groups = []
        for g in b["groups"]:
            lines, cur, cur_w = [], [], 0
            for item in g["items"]:
                w = text_w(item, pill_size) + 22
                if cur and pill_x + cur_w + w > max_w - 20:
                    lines.append(cur)
                    cur, cur_w = [], 0
                cur.append((item, w))
                cur_w += w + gap
            lines.append(cur)
            gy = y + (len(lines) - 1) * row_h / 2
            groups.append(dict(name=g["name"], y=gy, lines=[(y + i * row_h, ln) for i, ln in enumerate(lines)]))
            y += len(lines) * row_h
        cy = (groups[0]["y"] + groups[-1]["y"]) / 2
        layout.append(dict(name=b["name"], color=b["color"], y=cy, groups=groups))
        y += branch_gap
    height = y + 10
    root_y = (layout[0]["y"] + layout[-1]["y"]) / 2

    def curve(x1, y1, x2, y2):
        mx = (x1 + x2) / 2
        return f"M{x1:.1f},{y1:.1f} C{mx:.1f},{y1:.1f} {mx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"

    css = [".b{fill:none;stroke-linecap:round;stroke-dasharray:var(--len);stroke-dashoffset:var(--len);"
           "animation:grow .7s ease-out forwards}",
           "@keyframes grow{to{stroke-dashoffset:0}}",
           ".n{opacity:0;animation:pop .45s ease-out forwards}",
           "@keyframes pop{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}",
           "@media (prefers-reduced-motion: reduce){.b{animation:none;stroke-dashoffset:0}.n{animation:none;opacity:1}}"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{max_w}px" height="{height:.0f}px" '
           f'font-family="{FONT}" role="img" aria-label="Tech stack tree">',
           f"<style>{''.join(css)}</style>",
           f'<rect x="0.5" y="0.5" width="{max_w - 1}px" height="{height - 1:.0f}px" fill="{t["bg"]}" '
           f'stroke="{t["border"]}" rx="15"/>']

    root_label = stack["root"]
    rw = text_w(root_label, 15) + 24
    trunk_end = root_x + rw
    delay = 0.0
    branches, nodes = [], []
    nodes.append(f'<g class="n" style="animation-delay:0s">'
                 f'<rect x="{root_x}" y="{root_y - 15:.1f}" width="{rw:.1f}" height="30" rx="8" '
                 f'fill="none" stroke="{t["accent"]}" stroke-width="1.5"/>'
                 f'<text x="{root_x + 12}" y="{root_y + 5:.1f}" font-size="15px" fill="{t["accent"]}">{esc(root_label)}</text></g>')
    for bi, b in enumerate(layout):
        d1 = 0.3 + bi * 0.12
        path = curve(trunk_end, root_y, cat_x - 8, b["y"])
        branches.append((path, b["color"], 2.6, d1))
        nodes.append(f'<g class="n" style="animation-delay:{d1 + 0.55:.2f}s">'
                     f'<circle cx="{cat_x - 4}" cy="{b["y"]:.1f}" r="4" fill="{b["color"]}"/>'
                     f'<text x="{cat_x + 6}" y="{b["y"] + 5:.1f}" font-size="15px" font-weight="bold" '
                     f'fill="{b["color"]}">{esc(b["name"])}</text></g>')
        cat_end = cat_x + 6 + text_w(b["name"], 15) + 10
        for gi, g in enumerate(b["groups"]):
            d2 = d1 + 0.7 + gi * 0.1
            branches.append((curve(cat_end, b["y"], grp_x - 8, g["y"]), b["color"], 1.8, d2))
            nodes.append(f'<g class="n" style="animation-delay:{d2 + 0.55:.2f}s">'
                         f'<circle cx="{grp_x - 4}" cy="{g["y"]:.1f}" r="3" fill="{b["color"]}"/>'
                         f'<text x="{grp_x + 5}" y="{g["y"] + 4.5:.1f}" font-size="13.5px" '
                         f'fill="{t["text"]}">{esc(g["name"])}</text></g>')
            grp_end = grp_x + 5 + text_w(g["name"], 13.5) + 10
            for li, (ly, line) in enumerate(g["lines"]):
                d3 = d2 + 0.7
                branches.append((curve(grp_end, g["y"], pill_x - 4, ly), b["color"], 1.2, d3))
                x = pill_x
                for pi, (item, w) in enumerate(line):
                    nodes.append(f'<g class="n" style="animation-delay:{d3 + 0.45 + pi * 0.08:.2f}s">'
                                 f'<rect x="{x:.1f}" y="{ly - 12:.1f}" width="{w:.1f}" height="24" rx="12" '
                                 f'fill="{b["color"]}"/>'
                                 f'<text x="{x + 11:.1f}" y="{ly + 4.5:.1f}" font-size="{pill_size}px" '
                                 f'fill="{t["pill_text"]}" font-weight="bold">{esc(item)}</text></g>')
                    x += w + gap
            delay = max(delay, d3)
    for path, color, sw, d in branches:
        out.append(f'<path class="b" d="{path}" stroke="{color}" stroke-width="{sw}" '
                   f'stroke-opacity="{t["branch_alpha"]}" pathLength="1" '
                   f'style="--len:1;animation-delay:{d:.2f}s"/>')
    out += nodes
    out.append("</svg>")
    return "\n".join(out)


# ----------------------------------------------------------------------------- main
def main():
    profile = json.loads((DATA / "profile.json").read_text(encoding="utf-8"))
    stack = json.loads((DATA / "stack.json").read_text(encoding="utf-8"))
    portrait = json.loads((DATA / "portrait.json").read_text(encoding="utf-8"))
    stats_file = DATA / "stats.json"
    if "--offline" in sys.argv:
        stats = json.loads(stats_file.read_text(encoding="utf-8"))
    else:
        try:
            stats = fetch_stats(profile["login"])
            stats_file.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
        except Exception as exc:  # keep yesterday's numbers rather than failing the build
            print(f"stats fetch failed, using cached numbers: {exc}", file=sys.stderr)
            stats = json.loads(stats_file.read_text(encoding="utf-8"))
    ASSETS.mkdir(exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"neofetch-{theme}.svg").write_text(neofetch_svg(theme, profile, stats, portrait), encoding="utf-8")
        (ASSETS / f"stack-tree-{theme}.svg").write_text(tree_svg(theme, stack), encoding="utf-8")
    print("built", ", ".join(sorted(p.name for p in ASSETS.glob("*.svg"))), "|", stats)


if __name__ == "__main__":
    main()
