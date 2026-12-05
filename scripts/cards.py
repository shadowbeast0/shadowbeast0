"""Draw the GitHub stat cards for the profile README from GitHub's GraphQL API.

Usage:  GH_TOKEN=... python scripts/cards.py shadowbeast0
Writes: cards/stats.svg, cards/streak.svg, cards/langs.svg
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "shadowbeast0"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
OUT = os.path.join(os.path.dirname(__file__), "..", "cards")

IGNORED = {"HTML", "CSS", "TeX", "Makefile", "CMake", "Shell", "Dockerfile", "QMake", "Lex", "Gnuplot", "Less",
           "SCSS", "Batchfile", "PowerShell"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    followers { totalCount }
    pullRequests { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        stargazerCount
        forkCount
        languages(first: 12, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}
"""

BG, BG2 = "#050506", "#0d0d11"
INK, INK2, MUTED = "#f1f0ec", "#bdbcb7", "#84837e"
ACCENT, WARM = "#9fe3ff", "#ffb45e"
DISPLAY = "Archivo,'Helvetica Neue','Segoe UI',Arial,sans-serif"
MONO = "'Geist Mono','JetBrains Mono','Cascadia Code',Consolas,ui-monospace,monospace"
SERIF = "'Instrument Serif',Georgia,'Times New Roman',serif"
RAMP = [ACCENT, WARM, "#6fb7d6", "#d98c3f", INK2, "#5d6b73"]


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i]:
        cur += 1
        i -= 1
    return cur, longest


def fmt(n):
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def frame(w, h, index, title, accent_word, body):
    perim = 2 * (w - 4) + 2 * (h - 4)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)} {escape(accent_word)}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
  <radialGradient id="glowA" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".22"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowW" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{WARM}" stop-opacity=".14"/><stop offset="1" stop-color="{WARM}" stop-opacity="0"/></radialGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACCENT}"/><stop offset="1" stop-color="{WARM}"/></linearGradient>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="card"><rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18"/></clipPath>
</defs>
<style>
  .eyebrow{{font:500 10.5px {MONO};letter-spacing:2px;fill:{MUTED}}}
  .title{{font:800 21px {DISPLAY};letter-spacing:-.3px;fill:{INK}}}
  .italic{{font:italic 400 23px {SERIF};fill:{ACCENT}}}
  .label{{font:500 12px {MONO};fill:{INK2}}}
  .num{{font:800 19px {DISPLAY};fill:{INK}}}
  .big{{font:800 30px {DISPLAY};letter-spacing:-.5px;fill:{INK}}}
  .small{{font:500 10.5px {MONO};fill:{MUTED}}}
  .drift{{animation:drift 9s ease-in-out infinite alternate}}
  .drift2{{animation:drift2 11s ease-in-out infinite alternate}}
  .run{{animation:run 6s linear infinite}}
  .grow{{animation:grow 1.3s cubic-bezier(.22,1,.36,1) both}}
  .rise{{animation:rise .9s cubic-bezier(.22,1,.36,1) both}}
  .breathe{{animation:breathe 2.6s ease-in-out infinite}}
  @keyframes drift{{to{{transform:translate(-60px,24px)}}}}
  @keyframes drift2{{to{{transform:translate(70px,-18px)}}}}
  @keyframes run{{from{{stroke-dashoffset:{perim}}}to{{stroke-dashoffset:0}}}}
  @keyframes grow{{from{{transform:scaleX(0)}}}}
  @keyframes rise{{from{{opacity:0;transform:translateY(8px)}}}}
  @keyframes breathe{{50%{{opacity:.35}}}}
</style>
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18" fill="url(#bg)"/>
<g clip-path="url(#card)">
  <ellipse class="drift" cx="{w - 70}" cy="20" rx="190" ry="120" fill="url(#glowA)"/>
  <ellipse class="drift2" cx="40" cy="{h}" rx="170" ry="100" fill="url(#glowW)"/>
</g>
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18" fill="none" stroke="{INK}" stroke-opacity=".12"/>
<rect class="run" x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18" fill="none" stroke="url(#beam)" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="110 {perim - 110}" filter="url(#soft)"/>
<text class="eyebrow" x="26" y="34">{escape(index)}</text>
<text x="26" y="62"><tspan class="title">{escape(title)} </tspan><tspan class="italic">{escape(accent_word)}</tspan></text>
{body}
</svg>"""


def stats_card(u):
    repos = u["repositories"]["nodes"]
    cc = u["contributionsCollection"]
    rows = [
        ("Commits, past year", cc["totalCommitContributions"] + cc["restrictedContributionsCount"]),
        ("Public repos", u["repositories"]["totalCount"]),
        ("Pull requests", u["pullRequests"]["totalCount"]),
        ("Stars earned", sum(r["stargazerCount"] for r in repos)),
        ("Followers", u["followers"]["totalCount"]),
    ]
    top = max(v for _, v in rows) or 1
    body = ""
    for i, (label, val) in enumerate(rows):
        y = 94 + i * 24
        width = max(4, 170 * (val / top) ** 0.6)
        body += f"""<g class="rise" style="animation-delay:{i * 0.1:.2f}s">
  <text class="label" x="26" y="{y}">{escape(label)}</text>
  <rect x="210" y="{y - 5}" width="170" height="2" rx="1" fill="{INK}" opacity=".1"/>
  <rect class="grow" style="transform-origin:210px 0;animation-delay:{0.25 + i * 0.1:.2f}s" x="210" y="{y - 5.5}" width="{width:.1f}" height="3" rx="1.5" fill="url(#beam)"/>
  <circle cx="{210 + width:.1f}" cy="{y - 4}" r="2.6" fill="{WARM if i == 0 else ACCENT}" filter="url(#soft)"/>
  <text class="num" x="469" y="{y + 2}" text-anchor="end">{fmt(val)}</text>
</g>"""
    return frame(495, 215, "01 / GITHUB", "By the", "numbers", body)


def streak_card(u):
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, longest = streaks(days)
    first = dt.date.fromisoformat(days[0]["date"]).strftime("%b %Y") if days else ""
    cols = [
        (fmt(cal["totalContributions"]), "Contributions", f"since {first}", ACCENT),
        (str(cur), "Current streak", "days in a row", WARM),
        (str(longest), "Longest streak", "days, past year", ACCENT),
    ]
    body = ""
    r, circ = 34, 2 * 3.14159 * 34
    for i, (v, label, sub, col) in enumerate(cols):
        cx, cy = 92 + i * 156, 128
        fill = 0.78 if i != 1 else min(1.0, 0.25 + cur / max(longest, 1) * 0.75)
        dot = f'<circle class="breathe" cx="{cx + 46}" cy="{cy - 32}" r="3" fill="{WARM}" filter="url(#soft)"/>' if i == 1 and cur else ""
        body += f"""<g class="rise" style="animation-delay:{i * 0.12:.2f}s">
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-opacity=".1" stroke-width="2"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="{circ * fill:.1f} {circ:.1f}" transform="rotate(-90 {cx} {cy})" filter="url(#soft)"/>
  {dot}
  <text class="big" x="{cx}" y="{cy + 10}" text-anchor="middle">{v}</text>
  <text class="label" x="{cx}" y="{cy + 58}" text-anchor="middle">{label}</text>
  <text class="small" x="{cx}" y="{cy + 74}" text-anchor="middle">{sub}</text>
</g>"""
    return frame(495, 215, "02 / RHYTHM", "Showing", "up", body)


def langs_card(u):
    sizes = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            if n in IGNORED:
                continue
            sizes[n] = sizes.get(n, 0) + e["size"] ** 0.5
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:6]
    bar, x = "", 26
    for i, (n, s) in enumerate(top):
        w = 443 * s / total
        bar += f'<rect class="grow" style="transform-origin:26px 0;animation-delay:{i * 0.08:.2f}s" x="{x:.1f}" y="84" width="{max(w - 2, 2):.1f}" height="6" rx="3" fill="{RAMP[i]}"/>'
        x += w
    body = bar
    for i, (n, s) in enumerate(top):
        col, row = i % 2, i // 2
        bx, by = 26 + col * 226, 124 + row * 28
        body += f"""<g class="rise" style="animation-delay:{0.3 + i * 0.08:.2f}s">
  <rect x="{bx}" y="{by - 9}" width="10" height="10" rx="2" fill="{RAMP[i]}"/>
  <text class="label" x="{bx + 20}" y="{by}" fill="{INK}">{escape(n)}</text>
  <text class="small" x="{bx + 205}" y="{by}" text-anchor="end">{100 * s / total:.1f}%</text>
</g>"""
    return frame(495, 215, "03 / LANGUAGES", "What I", "write", body)


def main():
    if not TOKEN:
        raise SystemExit("Set GH_TOKEN (or GITHUB_TOKEN) to read GitHub's GraphQL API.")
    u = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("stats", stats_card(u)), ("streak", streak_card(u)), ("langs", langs_card(u))):
        with open(os.path.join(OUT, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote", name)


if __name__ == "__main__":
    main()
