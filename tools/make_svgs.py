"""Generates the custom animated SVGs for the GitHub profile README.
Run: python tools/make_svgs.py   -> writes profile/assets/*.svg
"""
import math, os, random
from xml.sax.saxutils import escape as esc
import sys
sys.path.insert(0, os.path.dirname(__file__))
import characters as ch

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

# ── palette ─────────────────────────────────────────────────────────────
BG      = "#0b0f1a"
PANEL   = "#0f1524"
BORDER  = "#1e2740"
TEXT    = "#e6e9f5"
MUTED   = "#8a93b2"
FAINT   = "#3a4566"
SANS = "'Segoe UI', -apple-system, 'Helvetica Neue', Ubuntu, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

CAT = {
    "ml":     ("MACHINE LEARNING",      "#7aa2f7"),
    "robo":   ("ROBOTICS & SIMULATION", "#9ece6a"),
    "games":  ("GAMES",                 "#f7768e"),
    "apps":   ("APPS & WEB",            "#e0af68"),
}

def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)

def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > n:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur: lines.append(cur)
    return lines

# ── header ──────────────────────────────────────────────────────────────
def header():
    W, H = 900, 280
    random.seed(7)
    layers = [3, 5, 5, 3, 1]
    x0, x1 = 560, 850
    nodes = []
    for li, n in enumerate(layers):
        x = x0 + (x1 - x0) * li / (len(layers) - 1)
        col = []
        for i in range(n):
            y = H / 2 + (i - (n - 1) / 2) * 44
            col.append((x, y))
        nodes.append(col)
    edges, signals = [], []
    k = 0
    for li in range(len(layers) - 1):
        for a in nodes[li]:
            for b in nodes[li + 1]:
                edges.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')
                if random.random() < 0.28:
                    col = random.choice([c for _, c in CAT.values()])
                    dur = random.uniform(1.6, 3.2)
                    beg = random.uniform(0, 3)
                    signals.append(
                        f'<circle r="2.6" fill="{col}" opacity="0">'
                        f'<animateMotion dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite" '
                        f'path="M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}"/>'
                        f'<animate attributeName="opacity" values="0;1;1;0" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                        f'</circle>')
                k += 1
    node_svg = []
    for li, col in enumerate(nodes):
        for i, (x, y) in enumerate(col):
            d = (li * 0.35 + i * 0.2) % 3
            node_svg.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" class="node" style="animation-delay:{d:.2f}s"/>')
    roles = ["machine learning", "robotics & embedded vision", "game development", "algorithms & systems"]
    role_svg = "".join(
        f'<text x="62" y="214" class="role" style="animation-delay:{i*3}s">{esc(r)}</text>' for i, r in enumerate(roles))
    total = len(roles) * 3
    bcss, bsvg = ch.bit_walker("hb", H - 6, 40, W - 40, 26, scale=.62)
    # grid dots
    dots = "".join(f'<circle cx="{gx}" cy="{gy}" r="0.9"/>' for gx in range(20, W, 24) for gy in range(20, H, 24))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .name {{ font: 700 54px {SANS}; fill: {TEXT}; letter-spacing: -1px;
          stroke: {TEXT}; stroke-width: 1; stroke-dasharray: 600; stroke-dashoffset: 600; fill-opacity: 0;
          animation: draw 2.2s ease forwards, fill .8s 1.6s ease forwards; }}
  .hello {{ font: 500 14px {MONO}; fill: #7aa2f7; opacity: 0; animation: up .6s .2s ease forwards; }}
  .sub {{ font: 400 16px {SANS}; fill: {MUTED}; opacity: 0; animation: up .6s 1.2s ease forwards; }}
  .prompt {{ font: 500 15px {MONO}; fill: #9ece6a; opacity: 0; animation: up .6s 1.6s ease forwards; }}
  .role {{ font: 500 15px {MONO}; fill: {TEXT}; opacity: 0; animation: cycle {total}s infinite; }}
  .cursor {{ animation: up .6s 1.6s ease forwards, blink 1s 2.2s steps(1) infinite; }}
  .node {{ fill: {BG}; stroke: #7aa2f7; stroke-width: 1.6; animation: pulse 3s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  .edges line {{ stroke: {FAINT}; stroke-width: .7; opacity: .55; }}
  .grid circle {{ fill: #1a2236; }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
  @keyframes fill {{ to {{ fill-opacity: 1; stroke-opacity: 0; }} }}
  @keyframes up {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes cycle {{ 0% {{ opacity: 0; }} 3% {{ opacity: 1; }} {100/len(roles)-3:.1f}% {{ opacity: 1; }} {100/len(roles):.1f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @keyframes pulse {{ 0%,100% {{ stroke: #7aa2f7; transform: scale(1); }} 50% {{ stroke: #bb9af7; transform: scale(1.25); }} }}
  {bcss}
</style>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0f1a"/><stop offset="1" stop-color="#121a2e"/></linearGradient>
  <linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="#7aa2f7"/><stop offset=".33" stop-color="#9ece6a"/><stop offset=".66" stop-color="#f7768e"/><stop offset="1" stop-color="#e0af68"/></linearGradient>
  <radialGradient id="glow" cx=".78" cy=".5" r=".45"><stop offset="0" stop-color="#7aa2f7" stop-opacity=".16"/><stop offset="1" stop-color="#7aa2f7" stop-opacity="0"/></radialGradient>
  <clipPath id="r"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#r)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <g class="grid">{dots}</g>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g class="edges">{"".join(edges)}</g>
  {"".join(signals)}
  {"".join(node_svg)}
  <text x="60" y="78" class="hello">// hello, world. i'm</text>
  <text x="58" y="138" class="name">Tahreem Fatima</text>
  <text x="60" y="172" class="sub">AI undergraduate · FAST-NUCES</text>
  <text x="40" y="214" class="prompt cursor">&gt;</text>
  {role_svg}
  <rect y="{H-4}" width="{W}" height="4" fill="url(#bar)"/>
  {bsvg}
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{BORDER}"/>
</svg>'''

# ── section title ───────────────────────────────────────────────────────
def section(num, title, note="", bug=False):
    W, H = 900, 64
    gcss, gsvg = "", ""
    if bug:
        x0, x1 = 90 + len(title)*13, W - (len(note)*7.5 + 50 if note else 30)
        gcss, pg = ch.ping("sp")
        gcss += f"\n  .sp-fly {{ animation: sp-fly 18s ease-in-out infinite; }} @keyframes sp-fly {{ 0%, 100% {{ transform: translateX({x0}px) scaleX(1); }} 48% {{ transform: translateX({x1}px) scaleX(1); }} 50% {{ transform: translateX({x1}px) scaleX(-1); }} 98% {{ transform: translateX({x0}px) scaleX(-1); }} }}"
        gsvg = f'<g transform="translate(0,36)"><g class="sp-fly"><g transform="scale(.7)">{pg}</g></g></g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .n {{ font: 600 13px {MONO}; fill: #7aa2f7; }}
  .t {{ font: 700 22px {SANS}; fill: {TEXT}; letter-spacing: .5px; }}
  .note {{ font: 400 12px {MONO}; fill: {MUTED}; }}
  .ln {{ stroke: url(#g); stroke-width: 1.5; stroke-dasharray: 700; stroke-dashoffset: 700; animation: d 1.6s .2s ease forwards; }}
  .dot {{ fill: #7aa2f7; animation: p 2s ease-in-out infinite; }}
  @keyframes d {{ to {{ stroke-dashoffset: 0; }} }}
  @keyframes p {{ 50% {{ opacity: .25; }} }}
  {gcss}
</style>
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#7aa2f7"/><stop offset="1" stop-color="#7aa2f7" stop-opacity="0"/></linearGradient></defs>
<circle cx="8" cy="34" r="4" class="dot"/>
<text x="24" y="39" class="n">{num}</text>
<text x="56" y="41" class="t">{esc(title)}</text>
<line x1="{70 + len(title)*13}" y1="34" x2="{W - (len(note)*7.5 + 30 if note else 10)}" y2="34" class="ln"/>
<text x="{W-6}" y="38" text-anchor="end" class="note">{esc(note)}</text>
{gsvg}
</svg>'''

# ── about panel ─────────────────────────────────────────────────────────
def about():
    W, H = 900, 210
    bio = ("I'm an Artificial Intelligence undergraduate at FAST-NUCES who likes building "
           "things end to end: from low-level code and algorithms to trained models, robots and games.")
    bio_lines = "".join(f'<tspan x="32" dy="{0 if i==0 else 24}">{esc(l)}</tspan>' for i, l in enumerate(wrap(bio, 50)))
    kv = [("building", "Robots · Games · Models"), ("studying", "BS Artificial Intelligence"),
          ("interests", "ML · Vision · Robotics"), ("also_into", "Algorithms · Systems")]
    rows = ""
    for i, (k, v) in enumerate(kv):
        y = 62 + i * 34
        rows += (f'<g class="row" style="animation-delay:{.3+i*.15:.2f}s">'
                 f'<text x="520" y="{y}" class="k">{k}</text>'
                 f'<text x="640" y="{y}" class="v">{esc(v)}</text>'
                 f'<line x1="520" y1="{y+12}" x2="868" y2="{y+12}" class="sep"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .bio {{ font: 400 16px {SANS}; fill: {TEXT}; }}
  .lbl {{ font: 600 11px {MONO}; fill: {MUTED}; letter-spacing: 2px; }}
  .k {{ font: 500 13px {MONO}; fill: #bb9af7; }}
  .v {{ font: 500 14px {SANS}; fill: {TEXT}; }}
  .sep {{ stroke: {BORDER}; }}
  .row {{ opacity: 0; animation: in .6s ease forwards; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateX(10px); }} to {{ opacity: 1; transform: none; }} }}
</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="{PANEL}" stroke="{BORDER}"/>
<line x1="488" y1="28" x2="488" y2="{H-28}" stroke="{BORDER}"/>
<text x="32" y="44" class="lbl">BIO</text>
<text x="32" y="82" class="bio">{bio_lines}</text>
{rows}
</svg>'''

# ── tech stack ──────────────────────────────────────────────────────────
def stack():
    groups = [
        ("LANGUAGES", "#7aa2f7", ["Python", "C++", "C", "x86 Assembly", "JavaScript", "HTML / CSS"]),
        ("ML & DATA", "#bb9af7", ["scikit-learn", "NumPy", "Pandas", "OpenCV", "Jupyter"]),
        ("HARDWARE",  "#9ece6a", ["Arduino", "ESP32-CAM", "MQTT"]),
        ("TOOLS",     "#e0af68", ["Git", "GitHub", "CMake", "SFML", "Visual Studio", "VS Code"]),
    ]
    W = 900
    H = 40 + len(groups) * 46
    out, n = [], 0
    for gi, (label, col, items) in enumerate(groups):
        y = 30 + gi * 46
        out.append(f'<text x="28" y="{y+19}" class="lbl" fill="{col}">{esc(label)}</text>')
        x = 160
        for it in items:
            w = len(it) * 8 + 34
            out.append(
                f'<g class="chip" style="animation-delay:{.1+n*.05:.2f}s">'
                f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="{BG}" stroke="{BORDER}"/>'
                f'<circle cx="{x+14}" cy="{y+14}" r="3.5" fill="{col}"/>'
                f'<text x="{x+24}" y="{y+18.5}" class="c">{esc(it)}</text></g>')
            x += w + 8
            n += 1
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .lbl {{ font: 600 11px {MONO}; letter-spacing: 2px; }}
  .c {{ font: 500 13px {MONO}; fill: {TEXT}; }}
  .chip {{ opacity: 0; animation: pop .5s ease forwards; }}
  @keyframes pop {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: none; }} }}
</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="{PANEL}" stroke="{BORDER}"/>
{"".join(out)}
</svg>'''

# ── legend ──────────────────────────────────────────────────────────────
def legend():
    W, H = 900, 34
    x, out = 4, []
    for key, (name, col) in CAT.items():
        out.append(f'<circle cx="{x+6}" cy="17" r="5" fill="{col}"/><text x="{x+18}" y="21.5" class="t">{esc(name)}</text>')
        x += 18 + len(name) * 7.4 + 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>.t {{ font: 600 11.5px {MONO}; fill: {MUTED}; letter-spacing: 1px; }}</style>
{"".join(out)}
</svg>'''

# ── project card ────────────────────────────────────────────────────────
def card(idx, cat, title, desc, tags):
    W, H = 440, 200
    name, col = CAT[cat]
    lines = wrap(desc, 57)[:2]
    desc_svg = "".join(f'<tspan x="28" dy="{0 if i==0 else 20}">{esc(l)}</tspan>' for i, l in enumerate(lines))
    x, pills = 28, []
    for t in tags:
        w = len(t) * 7.2 + 20
        pills.append(f'<rect x="{x}" y="{H-46}" width="{w:.0f}" height="24" rx="6" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".35"/>'
                     f'<text x="{x+10}" y="{H-29.5}" class="tag" fill="{col}">{esc(t)}</text>')
        x += w + 7
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .idx {{ font: 700 56px {MONO}; fill: {col}; fill-opacity: .07; }}
  .cat {{ font: 600 10.5px {MONO}; fill: {col}; letter-spacing: 1.6px; }}
  .ttl {{ font: 700 20px {SANS}; fill: {TEXT}; }}
  .dsc {{ font: 400 13.5px {SANS}; fill: {MUTED}; }}
  .tag {{ font: 500 11.5px {MONO}; }}
  .arrow {{ font: 500 18px {SANS}; fill: {FAINT}; }}
  .shine {{ animation: sweep 6s ease-in-out infinite; }}
  .pulse {{ animation: p 2.4s ease-in-out infinite; }}
  @keyframes sweep {{ 0% {{ transform: translateX(-200px); }} 60%,100% {{ transform: translateX({W+200}px); }} }}
  @keyframes p {{ 50% {{ opacity: .3; }} }}
</style>
<defs>
  <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}" stop-opacity=".9"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{PANEL}"/>
  <rect width="{W}" height="3" fill="{col}" fill-opacity=".25"/>
  <rect class="shine" x="0" width="160" height="3" fill="url(#sh)"/>
  <text x="{W-20}" y="66" text-anchor="end" class="idx">{idx:02d}</text>
  <circle cx="32" cy="34" r="4" fill="{col}" class="pulse"/>
  <text x="44" y="38" class="cat">{esc(name)}</text>
  <text x="28" y="74" class="ttl">{esc(title)}</text>
  <text x="28" y="102" class="dsc">{desc_svg}</text>
  {"".join(pills)}
  <text x="{W-28}" y="{H-27}" text-anchor="end" class="arrow">↗</text>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>
</svg>'''

def all_repos_card():
    W, H = 440, 200
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .t {{ font: 700 20px {SANS}; fill: {TEXT}; }}
  .s {{ font: 400 13.5px {SANS}; fill: {MUTED}; }}
  .a {{ font: 500 26px {SANS}; fill: #7aa2f7; animation: n 2s ease-in-out infinite; }}
  .b {{ stroke: url(#g); stroke-width: 1.5; fill: none; stroke-dasharray: 6 6; animation: m 20s linear infinite; }}
  @keyframes n {{ 50% {{ transform: translateX(6px); }} }}
  @keyframes m {{ to {{ stroke-dashoffset: -240; }} }}
</style>
<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#7aa2f7"/><stop offset=".33" stop-color="#9ece6a"/><stop offset=".66" stop-color="#f7768e"/><stop offset="1" stop-color="#e0af68"/></linearGradient></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{BG}" class="b"/>
<text x="{W/2}" y="92" text-anchor="middle" class="t">Browse all repositories</text>
<text x="{W/2}" y="118" text-anchor="middle" class="s">source code, notes and builds</text>
<text x="{W/2 - 8}" y="160" text-anchor="middle" class="a">→</text>
</svg>'''

# ── contact pill ────────────────────────────────────────────────────────
def pill(label, value, col):
    w = 22 + len(label) * 7.5 + 14 + len(value) * 7.6 + 22
    lw = 22 + len(label) * 7.5 + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="34" viewBox="0 0 {w:.0f} 34">
<style>.l {{ font: 600 11px {MONO}; fill: {col}; letter-spacing: 1.5px; }} .v {{ font: 500 13px {SANS}; fill: {TEXT}; }}</style>
<rect x=".5" y=".5" width="{w-1:.0f}" height="33" rx="17" fill="{PANEL}" stroke="{BORDER}"/>
<circle cx="16" cy="17" r="3.5" fill="{col}"/>
<text x="26" y="21" class="l">{label}</text>
<line x1="{lw+6:.0f}" y1="10" x2="{lw+6:.0f}" y2="24" stroke="{BORDER}"/>
<text x="{lw+16:.0f}" y="21.5" class="v">{esc(value)}</text>
</svg>'''

def footer():
    W, H = 900, 70
    pts = " ".join(f"{x},{35 + 10*math.sin(x/38)}" for x in range(0, W+1, 6))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .w {{ fill: none; stroke: url(#g); stroke-width: 1.5; stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: d 3s ease forwards; }}
  .t {{ font: 500 12px {MONO}; fill: {MUTED}; }}
  @keyframes d {{ to {{ stroke-dashoffset: 0; }} }}
</style>
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#7aa2f7" stop-opacity="0"/><stop offset=".25" stop-color="#7aa2f7"/><stop offset=".5" stop-color="#9ece6a"/><stop offset=".75" stop-color="#f7768e"/><stop offset="1" stop-color="#e0af68" stop-opacity="0"/></linearGradient></defs>
<polyline points="{pts}" class="w"/>
<rect x="{W/2-150}" y="24" width="300" height="22" fill="{BG}" fill-opacity="0"/>
</svg>'''

def footer2():
    W, H = 900, 130
    pts = " ".join(f"{x},{104 + 6*math.sin(x/38)}" for x in range(0, W+1, 6))
    c1, s1 = ch.bit_body("fb", box=False, wave=True)
    # Byte rolls left to right along the wave; Ping flies right to left above it
    c2, bsv = ch.byte("fy")
    c2 += "\n  .fy-go { animation: fy-go 26s linear infinite; } @keyframes fy-go { from { transform: translateX(-50px); } to { transform: translateX(%dpx); } }" % (W + 50)
    s2 = f'<g transform="translate(0,112)"><g class="fy-go"><g transform="scale(.8)">{bsv}</g></g></g>'
    c3, psv = ch.ping("fp")
    c3 += "\n  .fp-go { animation: fp-go 19s 3s linear infinite; transform: translateX(%dpx); } @keyframes fp-go { from { transform: translateX(%dpx) scaleX(-1); } to { transform: translateX(-40px) scaleX(-1); } }" % (W + 40, W + 40)
    s3 = f'<g transform="translate(0,62)"><g class="fp-go"><g transform="scale(.8)">{psv}</g></g></g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .w {{ fill: none; stroke: url(#g); stroke-width: 1.5; stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: d 3s ease forwards; }}
  .t {{ font: 600 12px {MONO}; fill: {INK_T}; }}
  @keyframes d {{ to {{ stroke-dashoffset: 0; }} }}
  {c1}{c2}{c3}
</style>
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#7aa2f7" stop-opacity="0"/><stop offset=".25" stop-color="#7aa2f7"/><stop offset=".5" stop-color="#9ece6a"/><stop offset=".75" stop-color="#f7768e"/><stop offset="1" stop-color="#e0af68" stop-opacity="0"/></linearGradient></defs>
<polyline points="{pts}" class="w"/>
{s2}
<g transform="translate({W/2},112)">{s1}</g>
<g transform="translate({W/2+30},24)">
  <rect x="0" y="0" width="200" height="26" rx="13" fill="#d3d9f5"/>
  <path d="M10,25 L2,36 L22,25 Z" fill="#d3d9f5"/>
  <text x="100" y="17.5" text-anchor="middle" class="t">thanks for stopping by!</text>
</g>
{s3}
</svg>'''

INK_T = "#0b0f1a"

# ── snake frame (template; the GitHub Action drops the snake into it) ───
SNAKE_DOTS = ["#1a2236", "#2b3f73", "#3d59a1", "#7aa2f7", "#bb9af7"]
SNAKE_COLOR = "#f7768e"

def snake_frame():
    W, H = 900, 322
    c1, bit = ch.bit_body("sb", box=False)
    lines = ["nom nom", "feed it commits!", "one square at a time"]
    n = len(lines)
    says = "".join(f'<text x="0" y="0" text-anchor="end" class="sb-say" style="animation-delay:{i*4}s">{l}</text>' for i, l in enumerate(lines))
    legend = "".join(f'<rect x="{612 + i*16}" y="{H-36}" width="11" height="11" rx="2.5" fill="{c}"/>' for i, c in enumerate(SNAKE_DOTS))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .fr-t {{ font: 500 11.5px {MONO}; fill: {MUTED}; }}
  .fr-live {{ animation: fr-live 1.6s ease-in-out infinite; }}
  @keyframes fr-live {{ 50% {{ opacity: .25; }} }}
  .sb-say {{ font: 600 11px {MONO}; fill: {BG}; opacity: 0; animation: sb-say {n*4}s infinite; }}
  @keyframes sb-say {{ 0% {{ opacity: 0; }} 2% {{ opacity: 1; }} {100/n - 2:.1f}% {{ opacity: 1; }} {100/n:.1f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
  {c1}
</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="{PANEL}" stroke="{BORDER}"/>
<path d="M.5,36 L.5,16 Q.5,.5 16,.5 L{W-16},.5 Q{W-.5},.5 {W-.5},16 L{W-.5},36 Z" fill="#161e33"/>
<line x1="0" y1="36" x2="{W}" y2="36" stroke="{BORDER}"/>
<circle cx="20" cy="18" r="5" fill="#f7768e"/><circle cx="37" cy="18" r="5" fill="#e0af68"/><circle cx="54" cy="18" r="5" fill="#9ece6a"/>
<text x="{W/2}" y="22" text-anchor="middle" class="fr-t">~/contributions — snake.exe</text>
<circle cx="{W-118}" cy="18" r="4" fill="#9ece6a" class="fr-live"/>
<text x="{W-108}" y="22" class="fr-t">live · every 6h</text>
<g transform="translate(10,42)"><!--SNAKE--></g>
<line x1="20" y1="{H-50}" x2="{W-20}" y2="{H-50}" stroke="{BORDER}" stroke-dasharray="3 5"/>
<text x="24" y="{H-26}" class="fr-t">the snake eats my contributions, one commit at a time</text>
<text x="604" y="{H-26.5}" text-anchor="end" class="fr-t">less</text>
{legend}
<text x="{612 + 5*16 + 4}" y="{H-26.5}" class="fr-t">more</text>
<g transform="translate({W-40},{H-8}) scale(.52)">{bit}</g>
<g transform="translate({W-75},{H-56})">
  <rect x="-150" y="-17" width="156" height="23" rx="11.5" fill="#d3d9f5"/>
  <path d="M-6,1 L6,10 L2,-2 Z" fill="#d3d9f5"/>
  <g transform="translate(-6,-1.5)">{says}</g>
</g>
</svg>'''

# ── build ───────────────────────────────────────────────────────────────
FEATURED_DESC = "Type a GitHub username and get an animated profile README, with a cast and a story that fit who you are."

PROJECTS = [
    ("ml", "Seen or Unseen Users?", "Evaluation leakage, error overlap and label-free adaptation in ensemble Human Activity Recognition.", ["Python", "scikit-learn"], "Seen-or-Unseen-Users-in-Ensemble-Human-Activity-Recognition"),
    ("ml", "Housing Price Prediction", "Zameen.com listings: gradient descent written from scratch, compared with a Random Forest.", ["Python", "NumPy", "sklearn"], "Housing-Price-Prediction"),
    ("ml", "Linear Algebra for ML", "Core linear algebra for machine learning, worked through in code.", ["Python", "NumPy"], "Linear-Algebra-for-ML"),
    ("robo", "Colour Courier Bot", "Line-following robot with dual ESP32-CAM vision that delivers and sorts objects by colour in real time.", ["OpenCV", "ESP32", "MQTT"], "Colour-Courier-Bot"),
    ("robo", "AI Rescue Robots", "Disaster-response simulator assigning robots to rescue requests as roads, stations and urgencies change.", ["C++", "Data Structures"], "AI-Rescue-Robots"),
    ("games", "Xonix", "Arcade territory-capture game with enemy AI, two-player mode and persistent high scores.", ["C++", "SFML", "CMake"], "Xonix"),
    ("games", "Subway Surfers 2D", "Endless runner with trains, obstacles, power-ups and a file-based leaderboard.", ["C++", "SFML"], "Subway-Surfers-2D"),
    ("games", "Rush Hour", "Console taxi game: drive the grid, pick up passengers and earn rewards.", ["x86 Assembly", "MASM"], "Rush-Hour-Game"),
    ("games", "Maze", "Maze game you can solve by hand or watch solve itself with breadth-first search.", ["Python", "Turtle", "BFS"], "Maze"),
    ("apps", "To-Do List", "Feature-rich, menu-driven task manager that runs in the terminal.", ["Python"], "To-Do-List"),
    ("apps", "Cherry Hydration", "Front-end for a mock skincare brand, simulating an e-commerce experience.", ["HTML", "CSS", "JS"], "Cherry-Hydration-Website"),
]

if __name__ == "__main__":
    write("header.svg", header())
    write("s-about.svg", section("01", "About", "whoami"))
    write("s-stack.svg", section("02", "Toolkit", "what i build with"))
    write("s-work.svg", section("03", "Work", f"{len(PROJECTS)} projects", bug=True))
    write("s-activity.svg", section("04", "Activity", "live from github"))
    write("about.svg", about())
    write("stack.svg", stack())
    write("legend.svg", legend())
    for i, (cat, t, d, tags, repo) in enumerate(PROJECTS, 1):
        write(f"p{i:02d}.svg", card(i, cat, t, d, tags))
    write("p-all.svg", all_repos_card())
    from make_banners import banner, featured_scene  # the Botfolio card uses the wide banner style
    write("featured.svg", banner("ml", "Botfolio", FEATURED_DESC, ["JavaScript", "SVG", "GitHub API", "GitHub Pages"], "botfolio",
                                 label="LIVE APP · OPEN IT", scene_fn=featured_scene, bar="tahreem7926.github.io/botfolio"))
    write("c-linkedin.svg", pill("LINKEDIN", "Tahreem Fatima", "#7aa2f7"))
    write("c-email.svg", pill("EMAIL", "tahreemfatima12545@gmail.com", "#f7768e"))
    write("c-github.svg", pill("GITHUB", "@tahreem7926", "#9ece6a"))
    write("footer.svg", footer2())
    write("snake-frame.svg", snake_frame())
    print("wrote", len(os.listdir(OUT)), "files")
