"""Banners for each project repo, in the same style as the profile cards.
Run: python tools/make_banners.py <folder-with-cloned-repos>
  -> writes <folder>/<repo>/assets/banner.svg for every project in make_svgs.PROJECTS
"""
import os
import sys
from xml.sax.saxutils import escape as esc

sys.path.insert(0, os.path.dirname(__file__))
import characters as ch  # noqa: E402
from make_svgs import BG, PANEL, BORDER, TEXT, MUTED, FAINT, SANS, MONO, CAT, PROJECTS, wrap  # noqa: E402

W, H = 900, 260


def scene(cat, col):
    """Right-hand corner: one robot plus a small motif for the category. Ground line at y=222."""
    if cat == "ml":  # Bit beside a bar chart that keeps growing
        css, bot = ch.bit_body("bb", box=False, faces={"normal": ""})
        bars = ""
        for i, h in enumerate((26, 40, 34, 58, 72)):
            bars += (f'<rect x="{742 + i*24}" y="{222 - h}" width="14" height="{h}" rx="3" fill="{col}" '
                     f'fill-opacity="{.35 + i*.13:.2f}" class="bn-up" style="animation-delay:{i*.18:.2f}s"/>')
        motif = (bars + f'<path d="M749,190 L773,176 L797,182 L821,158 L845,140" stroke="{ch.LILAC}" stroke-width="2" '
                 f'fill="none" stroke-linecap="round" class="bn-draw"/>'
                 f'<circle cx="845" cy="140" r="4" fill="{ch.LILAC}" class="bn-pulse"/>')
        return css, motif + f'<g transform="translate(680,222) scale(1.25)">{bot}</g>'
    if cat == "robo":  # Byte following a line, coloured parcels at the end
        css, bot = ch.byte("bb")
        css += ("\n  .bn-roll { animation: bn-roll 7s ease-in-out infinite alternate; }"
                "\n  @keyframes bn-roll { from { transform: translateX(0); } to { transform: translateX(120px); } }")
        parcels = "".join(f'<rect x="{828 + (i % 2)*20}" y="{204 - (i // 2)*18}" width="16" height="16" rx="3" fill="{c}"/>'
                          for i, c in enumerate((ch.ROSE, ch.BLUE, ch.AMBER)))
        motif = (f'<line x1="660" y1="224" x2="820" y2="224" stroke="{col}" stroke-width="3" stroke-dasharray="10 8" '
                 f'stroke-opacity=".6" class="bn-dash"/>{parcels}')
        return css, motif + f'<g class="bn-roll"><g transform="translate(680,222) scale(1.15)">{bot}</g></g>'
    if cat == "games":  # Ping hovering over a little arcade grid
        css, bot = ch.ping("bb")
        cells = ""
        lit = {(0, 1), (1, 3), (2, 0), (2, 4), (3, 2), (1, 0), (3, 4)}
        for r in range(4):
            for c in range(6):
                on = (r, c) in lit
                cells += (f'<rect x="{700 + c*26}" y="{124 + r*24}" width="20" height="18" rx="4" fill="{col if on else BORDER}" '
                          f'fill-opacity="{.85 if on else .6}"' + (f' class="bn-blink" style="animation-delay:{(r*6+c)*.21 % 2.4:.2f}s"' if on else "")
                          + "/>")
        return css, cells + f'<g transform="translate(792,112) scale(1.5)">{bot}</g>'
    # apps: Java next to a mini window with a ticking checklist
    css, bot = ch.java("bb")
    rows = ""
    for i in range(3):
        y = 150 + i * 22
        rows += (f'<rect x="742" y="{y}" width="12" height="12" rx="3" fill="none" stroke="{col}" stroke-width="1.6"/>'
                 f'<path d="M744.5,{y+6} l3,3 l5,-6" stroke="{col}" stroke-width="2" fill="none" stroke-linecap="round" '
                 f'class="bn-tick" style="animation-delay:{i*.9:.1f}s"/>'
                 f'<rect x="762" y="{y+3}" width="{70 - i*14}" height="6" rx="3" fill="{FAINT}"/>')
    win = (f'<rect x="728" y="112" width="140" height="110" rx="10" fill="{BG}" stroke="{BORDER}"/>'
           f'<path d="M728,130 L728,122 Q728,112 738,112 L858,112 Q868,112 868,122 L868,130 Z" fill="#161e33"/>'
           f'<circle cx="740" cy="121" r="3" fill="{ch.ROSE}"/><circle cx="750" cy="121" r="3" fill="{ch.AMBER}"/>'
           f'<circle cx="760" cy="121" r="3" fill="{ch.GREEN}"/>{rows}')
    return css, win + f'<g transform="translate(680,222) scale(1.4)">{bot}</g>'


def featured_scene(col):
    """Right-hand corner for the Botfolio card: a mini browser showing a generated profile, Bit waving beside it."""
    css, bot = ch.bit_body("bb", box=False, wave=True, faces={"happy": ""})
    css += ("\n  .bn-type { stroke-dasharray: 60; animation: bn-type 3.6s steps(12) infinite; }"
            "\n  @keyframes bn-type { 0% { stroke-dashoffset: 60; } 60%, 100% { stroke-dashoffset: 0; } }"
            "\n  .bn-walk { animation: bn-walk 6s linear infinite alternate; }"
            "\n  @keyframes bn-walk { from { transform: translateX(0); } to { transform: translateX(78px); } }")
    cards = "".join(f'<rect x="{708 + i * 52}" y="182" width="46" height="26" rx="4" fill="{c}" fill-opacity=".22" stroke="{c}" stroke-opacity=".5" '
                    f'class="bn-blink" style="animation-delay:{i * .6:.1f}s"/>' for i, c in enumerate((ch.BLUE, ch.GREEN, ch.ROSE)))
    walker_css, walker = ch.bit_body("bw", box=False)
    win = (f'<rect x="696" y="66" width="176" height="156" rx="10" fill="{BG}" stroke="{BORDER}"/>'
           f'<path d="M696,84 L696,76 Q696,66 706,66 L862,66 Q872,66 872,76 L872,84 Z" fill="#161e33"/>'
           f'<circle cx="707" cy="75" r="3" fill="{ch.ROSE}"/><circle cx="717" cy="75" r="3" fill="{ch.AMBER}"/><circle cx="727" cy="75" r="3" fill="{ch.GREEN}"/>'
           f'<rect x="740" y="71" width="120" height="8" rx="4" fill="{BORDER}"/>'
           f'<rect x="706" y="94" width="156" height="56" rx="6" fill="{PANEL}" stroke="{BORDER}"/>'
           f'<path d="M716,114 h60" stroke="{TEXT}" stroke-width="7" stroke-linecap="round" class="bn-type"/>'
           f'<path d="M716,128 h40" stroke="{MUTED}" stroke-width="4" stroke-linecap="round"/>'
           f'<g class="bn-walk"><g transform="translate(722,149) scale(.32)">{walker}</g></g>'
           f'<rect x="706" y="160" width="100" height="6" rx="3" fill="{FAINT}"/>{cards}')
    return css + walker_css, win + f'<g transform="translate(652,222) scale(1.05)">{bot}</g>'


def banner(cat, title, desc, tags, repo, label=None, scene_fn=None, bar=None):
    name, col = CAT[cat]
    name = label or name
    lines = wrap(desc, 64)[:3]
    desc_svg = "".join(f'<tspan x="40" dy="{0 if i == 0 else 22}">{esc(l)}</tspan>' for i, l in enumerate(lines))
    ty = 160 + 22 * (len(lines) - 1) + 26
    x, pills = 40, ""
    for t in tags:
        w = len(t) * 7.6 + 22
        pills += (f'<rect x="{x}" y="{ty}" width="{w:.0f}" height="26" rx="7" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".35"/>'
                  f'<text x="{x + 11}" y="{ty + 17.5}" class="bn-tag" fill="{col}">{esc(t)}</text>')
        x += w + 8
    scss, sc = scene_fn(col) if scene_fn else scene(cat, col)
    title_size = 34 if len(title) <= 24 else 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .bn-bar {{ font: 500 11.5px {MONO}; fill: {MUTED}; }}
  .bn-cat {{ font: 600 11px {MONO}; fill: {col}; letter-spacing: 2px; }}
  .bn-ttl {{ font: 700 {title_size}px {SANS}; fill: {TEXT}; }}
  .bn-dsc {{ font: 400 15px {SANS}; fill: {MUTED}; }}
  .bn-tag {{ font: 500 12px {MONO}; }}
  .bn-shine {{ animation: bn-sweep 6s ease-in-out infinite; }}
  .bn-pulse {{ animation: bn-p 2.4s ease-in-out infinite; }}
  .bn-blink {{ animation: bn-p 2.4s ease-in-out infinite; }}
  .bn-up {{ transform-box: fill-box; transform-origin: 50% 100%; animation: bn-up 3.2s ease-in-out infinite alternate; }}
  .bn-draw {{ stroke-dasharray: 140; animation: bn-draw 3.2s ease-in-out infinite alternate; }}
  .bn-dash {{ animation: bn-dash 1.2s linear infinite; }}
  .bn-tick {{ stroke-dasharray: 14; stroke-dashoffset: 14; animation: bn-tick 2.7s ease infinite; }}
  .bn-in {{ opacity: 0; animation: bn-in .7s ease forwards; }}
  @keyframes bn-sweep {{ 0% {{ transform: translateX(-200px); }} 60%,100% {{ transform: translateX({W + 200}px); }} }}
  @keyframes bn-p {{ 50% {{ opacity: .3; }} }}
  @keyframes bn-up {{ from {{ transform: scaleY(.55); }} to {{ transform: scaleY(1); }} }}
  @keyframes bn-draw {{ from {{ stroke-dashoffset: 140; }} to {{ stroke-dashoffset: 0; }} }}
  @keyframes bn-dash {{ to {{ stroke-dashoffset: -18; }} }}
  @keyframes bn-tick {{ 0%, 15% {{ stroke-dashoffset: 14; }} 35%, 85% {{ stroke-dashoffset: 0; }} 100% {{ stroke-dashoffset: 14; }} }}
  @keyframes bn-in {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
  {scss}
</style>
<defs>
  <linearGradient id="bn-sh" x1="0" x2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}" stop-opacity=".9"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>
  <radialGradient id="bn-glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{col}" stop-opacity=".16"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>
  <pattern id="bn-grid" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{BORDER}"/></pattern>
  <clipPath id="bn-c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#bn-c)">
  <rect width="{W}" height="{H}" fill="{PANEL}"/>
  <rect x="620" y="36" width="{W - 620}" height="{H - 36}" fill="url(#bn-grid)" opacity=".7"/>
  <circle cx="780" cy="170" r="150" fill="url(#bn-glow)"/>
  <rect width="{W}" height="36" fill="#161e33"/>
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="{BORDER}"/>
  <circle cx="20" cy="18" r="5" fill="#f7768e"/><circle cx="37" cy="18" r="5" fill="#e0af68"/><circle cx="54" cy="18" r="5" fill="#9ece6a"/>
  <text x="{W / 2}" y="22" text-anchor="middle" class="bn-bar">{esc(bar or "~/" + repo.lower())}</text>
  <text x="{W - 20}" y="22" text-anchor="end" class="bn-bar">@tahreem7926</text>
  <rect y="{H - 3}" width="{W}" height="3" fill="{col}" fill-opacity=".25"/>
  <rect class="bn-shine" x="0" y="{H - 3}" width="160" height="3" fill="url(#bn-sh)"/>
  <g class="bn-in">
    <circle cx="44" cy="74" r="4" fill="{col}" class="bn-pulse"/>
    <text x="56" y="78" class="bn-cat">{esc(name)}</text>
    <text x="40" y="124" class="bn-ttl">{esc(title)}</text>
  </g>
  <g class="bn-in" style="animation-delay:.2s"><text x="40" y="160" class="bn-dsc">{desc_svg}</text></g>
  <g class="bn-in" style="animation-delay:.4s">{pills}</g>
  {sc}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{BORDER}"/>
</svg>'''


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "project-repos")
    for cat, title, desc, tags, repo in PROJECTS:
        folder = os.path.join(root, repo)
        if not os.path.isdir(folder):
            print("skip (not cloned):", repo)
            continue
        os.makedirs(os.path.join(folder, "assets"), exist_ok=True)
        with open(os.path.join(folder, "assets", "banner.svg"), "w", encoding="utf-8") as f:
            f.write(banner(cat, title, desc, tags, repo))
        print("banner:", repo)
