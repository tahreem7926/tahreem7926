"""Draw the profile's live stats card from real GitHub data, in the profile theme.

Usage (in the GitHub Action):   python3 make_stats.py <login> <output.svg>
  needs the GITHUB_TOKEN environment variable (the Action's own token is enough)
For a local test without a token:  python3 make_stats.py <login> <output.svg> --fixture data.json
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape as esc

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import characters as ch  # noqa: E402  (shared robot drawings)

API = "https://api.github.com/graphql"
BG, PANEL, BORDER, TEXT, MUTED = "#0b0f1a", "#0f1524", "#1e2740", "#e6e9f5", "#8a93b2"
SANS = "'Segoe UI', -apple-system, 'Helvetica Neue', Ubuntu, Arial, sans-serif"
MONO = ch.MONO
LANG_COLORS = ["#7aa2f7", "#bb9af7", "#9ece6a", "#e0af68", "#f7768e", "#7dcfff", "#8a93b2"]


# ── data ────────────────────────────────────────────────────────────────
def gql(query, variables, token):
    req = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                                          "User-Agent": "profile-stats"})
    out = json.load(urllib.request.urlopen(req))
    if out.get("errors"):
        raise SystemExit(f"GitHub API error: {out['errors']}")
    return out["data"]


YEAR_Q = """query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
  contributionsCollection(from:$from,to:$to){ totalCommitContributions restrictedContributionsCount
    contributionCalendar{ weeks{ contributionDays{ date contributionCount } } } } } }"""

USER_Q = """query($login:String!){ user(login:$login){ createdAt followers{ totalCount }
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){ totalCount
    nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } } } } }"""


def fetch(login, token):
    u = gql(USER_Q, {"login": login}, token)["user"]
    start = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    days, commits = {}, 0
    frm = start
    while frm < now:  # the API allows at most one year per query
        to = min(frm + dt.timedelta(days=365), now)
        c = gql(YEAR_Q, {"login": login, "from": frm.isoformat(), "to": to.isoformat()}, token)["user"]["contributionsCollection"]
        commits += c["totalCommitContributions"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        frm = to
    langs = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {"since": start.date().isoformat(), "days": days, "commits": commits,
            "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
            "repos": u["repositories"]["totalCount"], "followers": u["followers"]["totalCount"],
            "languages": langs, "today": now.date().isoformat()}


def streaks(days, today):
    dates = sorted(days)
    longest = run = 0
    best = (None, None)
    start = None
    for d in dates:
        if days[d] > 0:
            run += 1
            start = start or d
            if run > longest:
                longest, best = run, (start, d)
        else:
            run, start = 0, None
    # current streak: count back from today (today may still be empty)
    cur, day = 0, dt.date.fromisoformat(today)
    if days.get(day.isoformat(), 0) == 0:
        day -= dt.timedelta(days=1)
    while days.get(day.isoformat(), 0) > 0:
        cur += 1
        day -= dt.timedelta(days=1)
    return cur, longest, best


# ── drawing ─────────────────────────────────────────────────────────────
def fmt_date(iso):
    return dt.date.fromisoformat(iso).strftime("%d %b %Y") if iso else "—"


def render(data):
    W, H = 900, 312
    total = sum(data["days"].values())
    cur, longest, (ls, le) = streaks(data["days"], data["today"])
    tiles = [
        (f"{total:,}", "contributions", f"since {fmt_date(data['since'])}", "#7aa2f7"),
        (f"{data['commits']:,}", "commits", "all time", "#bb9af7"),
        (f"{cur}", "day streak", "current" if cur else "start one today!", "#f7768e"),
        (f"{longest}", "longest streak", f"{fmt_date(ls)} → {fmt_date(le)}" if longest else "—", "#e0af68"),
    ]
    tw = (W - 40 - 3 * 12) / 4
    tile_svg = ""
    for i, (num, label, sub, col) in enumerate(tiles):
        x = 20 + i * (tw + 12)
        tile_svg += (f'<g class="st-in" style="animation-delay:{.15 + i*.12:.2f}s">'
                     f'<rect x="{x:.1f}" y="52" width="{tw:.1f}" height="104" rx="12" fill="{BG}" stroke="{BORDER}"/>'
                     f'<rect x="{x:.1f}" y="52" width="{tw:.1f}" height="3" rx="1.5" fill="{col}" opacity=".7"/>'
                     f'<text x="{x+18:.1f}" y="104" class="st-num" fill="{col}">{esc(num)}</text>'
                     f'<text x="{x+18:.1f}" y="126" class="st-lbl">{esc(label)}</text>'
                     f'<text x="{x+18:.1f}" y="143" class="st-sub">{esc(sub)}</text></g>')

    # languages bar
    langs = sorted(data["languages"].items(), key=lambda kv: -kv[1])
    top = langs[:6]
    rest = sum(v for _, v in langs[6:])
    if rest:
        top.append(("Other", rest))
    lsum = sum(v for _, v in top) or 1
    bx, bw, x = 20, 520, 20
    bar, legend = "", ""
    for i, (name, v) in enumerate(top):
        w = bw * v / lsum
        col = LANG_COLORS[i % len(LANG_COLORS)]
        bar += f'<rect x="{x:.1f}" y="200" width="{max(w - 2, 1):.1f}" height="12" fill="{col}"/>'
        lx, ly = bx + (i % 3) * 178, 236 + (i // 3) * 22
        legend += (f'<circle cx="{lx+5}" cy="{ly-4}" r="4" fill="{col}"/>'
                   f'<text x="{lx+15}" y="{ly}" class="st-leg">{esc(name)} <tspan fill="{MUTED}">{100*v/lsum:.0f}%</tspan></text>')
        x += w

    # last 30 days sparkline
    today = dt.date.fromisoformat(data["today"])
    last = [data["days"].get((today - dt.timedelta(days=29 - i)).isoformat(), 0) for i in range(30)]
    mx = max(last) or 1
    sx, sw = 580, 300
    spark = ""
    for i, v in enumerate(last):
        h = 4 + 52 * v / mx if v else 3
        col = "#7aa2f7" if v else "#1e2740"
        spark += (f'<rect x="{sx + i*10:.0f}" y="{256 - h:.1f}" width="7" height="{h:.1f}" rx="2" fill="{col}" '
                  f'class="st-bar" style="animation-delay:{.4 + i*.02:.2f}s"/>')
    month = sum(last)

    pcss, ping = ch.ping("stp")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .st-t {{ font: 500 11.5px {MONO}; fill: {MUTED}; }}
  .st-h {{ font: 600 10.5px {MONO}; fill: {MUTED}; letter-spacing: 2px; }}
  .st-num {{ font: 700 34px {SANS}; }}
  .st-lbl {{ font: 600 13px {SANS}; fill: {TEXT}; }}
  .st-sub {{ font: 400 11px {MONO}; fill: {MUTED}; }}
  .st-leg {{ font: 500 12px {SANS}; fill: {TEXT}; }}
  .st-in {{ opacity: 0; animation: st-in .6s ease forwards; }}
  .st-grow {{ transform-box: fill-box; transform-origin: 0 0; animation: st-grow 1.4s .5s ease forwards; transform: scaleX(0); }}
  .st-bar {{ transform-box: fill-box; transform-origin: 50% 100%; transform: scaleY(0); animation: st-up .5s ease forwards; }}
  .st-live {{ animation: st-live 1.6s ease-in-out infinite; }}
  @keyframes st-in {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes st-grow {{ to {{ transform: scaleX(1); }} }}
  @keyframes st-up {{ to {{ transform: scaleY(1); }} }}
  @keyframes st-live {{ 50% {{ opacity: .25; }} }}
  {pcss}
</style>
<defs><clipPath id="st-bar"><rect x="{bx}" y="200" width="{bw}" height="12" rx="6"/></clipPath></defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="{PANEL}" stroke="{BORDER}"/>
<path d="M.5,36 L.5,16 Q.5,.5 16,.5 L{W-16},.5 Q{W-.5},.5 {W-.5},16 L{W-.5},36 Z" fill="#161e33"/>
<line x1="0" y1="36" x2="{W}" y2="36" stroke="{BORDER}"/>
<circle cx="20" cy="18" r="5" fill="#f7768e"/><circle cx="37" cy="18" r="5" fill="#e0af68"/><circle cx="54" cy="18" r="5" fill="#9ece6a"/>
<text x="{W/2}" y="22" text-anchor="middle" class="st-t">~/stats — live from github</text>
<circle cx="{W-150}" cy="18" r="4" fill="#9ece6a" class="st-live"/>
<text x="{W-140}" y="22" class="st-t">updated {fmt_date(data["today"])}</text>
{tile_svg}
<text x="20" y="188" class="st-h">LANGUAGES · {data["repos"]} PUBLIC REPOS</text>
<rect x="{bx}" y="200" width="{bw}" height="12" rx="6" fill="{BG}"/>
<g clip-path="url(#st-bar)"><g class="st-grow">{bar}</g></g>
{legend}
<text x="{sx}" y="188" class="st-h">LAST 30 DAYS · {month} CONTRIBUTIONS</text>
<line x1="{sx}" y1="257" x2="{sx + 297}" y2="257" stroke="{BORDER}"/>
{spark}
<text x="{sx}" y="284" class="st-t">★ {data["stars"]} stars  ·  {data["followers"]} followers</text>
<g transform="translate({W-34},{H-14}) scale(.7)">{ping}</g>
</svg>'''


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    if "--fixture" in sys.argv:
        data = json.load(open(sys.argv[sys.argv.index("--fixture") + 1], encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN is not set")
        data = fetch(login, token)
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(data))
    print("stats card written to", out)
