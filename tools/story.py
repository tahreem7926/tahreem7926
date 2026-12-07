"""'The Midnight Bug': a looping five-scene animated story as one SVG.
Run: python tools/story.py  -> profile/assets/story.svg
"""
import os, random, sys
from xml.sax.saxutils import escape as esc
sys.path.insert(0, os.path.dirname(__file__))
import characters as ch

T = 36.0  # loop length in seconds
W, H = 900, 350
FLOOR = 262
SANS = "'Segoe UI', -apple-system, 'Helvetica Neue', Ubuntu, Arial, sans-serif"
MONO = ch.MONO
BLUE, GREEN, ROSE, AMBER, LILAC = ch.BLUE, ch.GREEN, ch.ROSE, ch.AMBER, ch.LILAC
TEXT, MUTED, BORDER, PANEL = "#e6e9f5", "#8a93b2", "#1e2740", "#0f1524"

css, svg, n = [], [], [0]


def uid(pfx="a"):
    n[0] += 1
    return f"{pfx}{n[0]}"


def pc(t):
    return f"{max(0, min(100, t / T * 100)):.3f}%"


def vis(windows, fade=0.3):
    """Class name whose opacity is 1 only inside the given (start, end) windows."""
    c = uid("v")
    stops = [(0, 0)]
    for a, b in windows:
        stops += [(a, 0), (min(a + fade, b), 1), (max(b - fade, a), 1), (b, 0)]
    stops.append((T, 0))
    body = " ".join(f"{pc(t)} {{ opacity: {o}; }}" for t, o in stops)
    css.append(f".{c} {{ opacity: 0; animation: {c} {T}s linear infinite; }} @keyframes {c} {{ {body} }}")
    return c


def move(stops, ease="ease-in-out"):
    """Class animating transform through (t, x, y, extra) stops."""
    c = uid("m")
    if stops[0][0] > 0:
        stops = [(0,) + tuple(stops[0][1:])] + stops
    if stops[-1][0] < T:
        stops = stops + [(T,) + tuple(stops[-1][1:])]
    body = " ".join(f"{pc(t)} {{ transform: translate({x}px, {y}px) {e}; }}" for t, x, y, *r in stops for e in [r[0] if r else ""])
    css.append(f".{c} {{ animation: {c} {T}s {ease} infinite; }} @keyframes {c} {{ {body} }}")
    return c


def bounce(start, end, period=0.5, h=14):
    stops, t = [(0, 0, 0)], start
    while t + period <= end:
        stops += [(t, 0, 0), (t + period / 2, 0, -h), (t + period, 0, 0)]
        t += period
    return move(stops, "ease-in-out")


def bubble(x, y, text, windows, dark=False):
    """Speech bubble with its tail tip at (x, y)."""
    w = len(text) * 6.9 + 22
    fill = "#d3d9f5"
    c = vis(windows, 0.2)
    svg.append(f'<g class="{c}"><rect x="{x - w/2:.0f}" y="{y-30}" width="{w:.0f}" height="23" rx="11.5" fill="{fill}"/>'
               f'<path d="M{x-5},{y-8} L{x},{y} L{x+5},{y-8} Z" fill="{fill}"/>'
               f'<text x="{x}" y="{y-14.5}" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="600" fill="#0b0f1a">{esc(text)}</text></g>')


# ── scenes ──────────────────────────────────────────────────────────────
SCENES = [
    (0.0, 8.6, "11:58 PM. Bit is shipping one last feature before bed."),
    (8.6, 14.6, "Uh-oh. The build crashes with an error."),
    (14.6, 22.0, "Byte rolls in. Pair programming: two robots, one bug."),
    (22.0, 29.0, "Fixed! Tests are green, and Ping wakes up to cheer."),
    (29.0, T, "git push. Shipped! On to the next idea..."),
]

TERM = [  # (start, scene_end, text, colour)
    (0.3, 8.6, "$ vim new_feature.py", TEXT), (1.5, 8.6, "  writing code...", MUTED),
    (4.5, 8.6, "$ make build", TEXT), (6.2, 8.6, "  compiling ██████░░", MUTED),
    (8.7, 14.6, "✗ BUILD FAILED", ROSE), (9.5, 14.6, "  IndexError: list index out of range", MUTED),
    (11.0, 14.6, "  at loop.py, line 42", AMBER),
    (14.7, 22.0, "$ git diff loop.py", TEXT), (17.0, 22.0, "- for i in range(1, n + 1):", ROSE),
    (18.6, 22.0, "+ for i in range(n):", GREEN), (20.0, 22.0, "✓ found it: off-by-one", GREEN),
    (22.2, 29.0, "$ git commit -m 'fix loop'", TEXT), (23.8, 29.0, "$ make test", TEXT),
    (25.3, 29.0, "✓ 42 passed · 0 failed", GREEN),
    (29.2, T, "$ git push origin main", TEXT), (30.4, T, "  uploading ████████ 100%", MUTED),
    (32.0, T, "✓ shipped! next idea?", GREEN),
]


def build():
    random.seed(11)
    # room
    stars = "".join(f'<circle cx="{random.randint(72, 168)}" cy="{random.randint(64, 132)}" r="{random.choice([.7, 1, 1.2])}" fill="#c0caf5" class="tw" style="animation-delay:{random.uniform(0, 3):.1f}s"/>' for _ in range(14))
    svg.append(f'''
<rect width="{W}" height="{H}" fill="url(#wall)"/>
<rect x="60" y="52" width="120" height="92" rx="6" fill="#0a0e19" stroke="#2a3552" stroke-width="4"/>
{stars}<circle cx="150" cy="80" r="11" fill="#e6e9f5"/><circle cx="156" cy="76" r="10" fill="#0a0e19"/>
<line x1="120" y1="52" x2="120" y2="144" stroke="#2a3552" stroke-width="3"/><line x1="60" y1="98" x2="180" y2="98" stroke="#2a3552" stroke-width="3"/>
<rect y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#0d1322"/>
<line x1="0" y1="{FLOOR}" x2="{W}" y2="{FLOOR}" stroke="#222c48" stroke-width="2"/>
<text x="24" y="30" font-family="{MONO}" font-size="11" font-weight="600" letter-spacing="2" fill="{MUTED}">EPISODE 01 · THE MIDNIGHT BUG</text>
''')
    # plant
    svg.append(f'<g transform="translate(492,{FLOOR})"><rect x="-11" y="-20" width="22" height="20" rx="3" fill="#3a4566"/>'
               f'<path d="M0,-20 C-4,-34 -14,-38 -16,-44 C-8,-44 -2,-36 0,-26 C2,-40 8,-48 14,-48 C12,-38 6,-30 0,-20 Z" fill="#4f7a3a"/></g>')

    # terminal on the wall
    tx, ty, tw, th = 525, 50, 350, 160
    svg.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="10" fill="#070a12" stroke="#2a3552" stroke-width="2"/>'
               f'<rect x="{tx}" y="{ty}" width="{tw}" height="24" rx="10" fill="#161e33"/><rect x="{tx}" y="{ty+14}" width="{tw}" height="10" fill="#161e33"/>'
               f'<circle cx="{tx+16}" cy="{ty+12}" r="4" fill="{ROSE}"/><circle cx="{tx+30}" cy="{ty+12}" r="4" fill="{AMBER}"/><circle cx="{tx+44}" cy="{ty+12}" r="4" fill="{GREEN}"/>'
               f'<text x="{tx+tw/2}" y="{ty+16}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">bit@desk: ~/projects</text>')
    for col, win in ((ROSE, [(8.6, 14.6)]), (GREEN, [(25.3, 29.0), (32.0, T)])):
        svg.append(f'<rect x="{tx-1}" y="{ty-1}" width="{tw+2}" height="{th+2}" rx="11" fill="none" stroke="{col}" stroke-width="2.5" class="{vis(win)}"/>')
    scene_line = {}
    for start, end, text, col in TERM:
        k = scene_line.get(end, 0); scene_line[end] = k + 1
        y = ty + 50 + k * 24
        weight = "700" if text.startswith(("✗", "✓")) else "500"
        svg.append(f'<text x="{tx+18}" y="{y}" font-family="{MONO}" font-size="13" font-weight="{weight}" fill="{col}" class="{vis([(start, end)], .15)}" xml:space="preserve">{esc(text)}</text>')

    # desk + laptop + mug
    svg.append(f'<rect x="232" y="210" width="240" height="9" rx="3" fill="#3a2f45"/>'
               f'<rect x="246" y="219" width="8" height="{FLOOR-219}" fill="#2c2436"/><rect x="450" y="219" width="8" height="{FLOOR-219}" fill="#2c2436"/>'
               f'<rect x="250" y="205" width="64" height="5" rx="2" fill="#9aa3c7"/>'
               f'<path d="M311,207 L300,166 L306,165 L317,206 Z" fill="#b8c0e0"/>'
               f'<circle cx="306" cy="184" r="4" fill="{ROSE}"/><text x="300" y="196" font-family="{MONO}" font-size="6" font-weight="700" fill="{BLUE}">{{}}</text>')
    glow = vis([(0, 8.6), (22, T)])
    svg.append(f'<path d="M300,168 L236,150 L236,212 L312,206 Z" fill="url(#screen)" class="{glow}"/>')
    red_glow = vis([(8.6, 14.6)])
    svg.append(f'<path d="M300,168 L236,150 L236,212 L312,206 Z" fill="url(#screenRed)" class="{red_glow}"/>')

    jh, jw = vis([(0, 8.9), (13.8, T)], .2), vis([(8.9, 13.8)], .2)
    c_, j = ch.java("jv", {"happy": jh, "worried": jw}); css.append(c_)
    svg.append(f'<g transform="translate(415,210)"><g class="{bounce(32, 35.5, .55, 10)}">{j}</g></g>')

    # Bit
    faces = {"normal": vis([(0, 8.8)], .1), "error": vis([(8.8, 15.0)], .1),
             "think": vis([(15.0, 19.9)], .1), "happy": vis([(19.9, T)], .1)}
    c_, b = ch.bit_body("bt", box=False, faces=faces, typing=vis([(0, 8.6), (22.2, 29.0)], .1)); css.append(c_)
    svg.append(f'<g transform="translate(205,{FLOOR})"><g class="{bounce(31.5, 35.5, .6, 16)}">{b}</g></g>')
    # lightbulb
    lb = vis([(19.8, 22.2)], .15)
    svg.append(f'<g class="{lb}" transform="translate(205,118)">'
               + "".join(f'<line x1="0" y1="-8" x2="0" y2="-15" stroke="{AMBER}" stroke-width="2" stroke-linecap="round" transform="rotate({a})"/>' for a in (-60, -30, 0, 30, 60))
               + f'<circle cx="0" cy="6" r="8" fill="#ffe27a"/><rect x="-4" y="13" width="8" height="6" rx="1.5" fill="#8a93b2"/></g>')

    # sparks + smoke from the laptop when the build crashes
    sp = vis([(8.6, 10.6)], .1)
    css.append(".spk { animation: spk .14s steps(1) infinite; } @keyframes spk { 50% { opacity: 0; } }"
               ".smk { animation: smk 1.6s ease-out infinite; opacity: 0; } @keyframes smk { 0% { opacity: .8; transform: translateY(0) scale(.6); } 100% { opacity: 0; transform: translateY(-34px) scale(1.4); } }")
    svg.append(f'<g class="{sp}"><g class="spk">'
               f'<path d="M303,164 l-6,-8 l5,0 l-5,-9" stroke="{AMBER}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
               f'<path d="M314,170 l8,-6 l-2,5 l8,-5" stroke="#ffe27a" stroke-width="2" fill="none" stroke-linecap="round"/>'
               f'<path d="M294,176 l-9,-2 l4,-3 l-8,-3" stroke="{ROSE}" stroke-width="2" fill="none" stroke-linecap="round"/></g></g>')
    sm = vis([(8.8, 12.8)], .4)
    svg.append(f'<g class="{sm}">' + "".join(
        f'<circle cx="{x}" cy="162" r="{r}" fill="#4a5578" class="smk" style="animation-delay:{d}s; transform-box: fill-box; transform-origin: center"/>'
        for x, r, d in ((300, 6, 0), (308, 5, .5), (296, 7, 1.0))) + '</g>')

    # Byte rolls in from the left
    bf = {"scan": vis([(0, 20.0)], .1), "happy": vis([(20.0, T)], .1)}
    c_, by = ch.byte("by", bf); css.append(c_)
    bym = move([(0, -70, FLOOR), (14.6, -70, FLOOR), (16.6, 110, FLOOR)], "ease-out")
    svg.append(f'<g class="{bym}"><g class="{bounce(32.4, 35.6, .5, 12)}">{by}</g></g>')

    # Ping naps on the window sill, wakes up when the tests pass, then celebrates
    pf = {"sleep": vis([(0, 23.0)], .1), "awake": vis([(23.0, T)], .1)}
    c_, pg = ch.ping("pg", pf); css.append(c_)
    pgm = move([(0, 120, 146), (23.0, 120, 146), (24.6, 455, 128), (29.6, 455, 128),
                (30.4, 520, 78), (31.2, 600, 108), (32.0, 520, 140), (32.8, 440, 108), (33.6, 520, 78),
                (34.4, 455, 128), (35.7, 120, 146)], "ease-in-out")
    svg.append(f'<g class="{pgm}">{pg}</g>')
    zz = vis([(0.5, 22.6)], .4)
    css.append(".zz { animation: zz 2.4s ease-out infinite; opacity: 0; } @keyframes zz { 0% { opacity: 0; transform: translate(0,0); } 30% { opacity: 1; } 100% { opacity: 0; transform: translate(10px,-22px); } }")
    svg.append(f'<g class="{zz}" font-family="{MONO}" font-weight="700" fill="#7dcfff">'
               + "".join(f'<text x="134" y="{118 - i*2}" font-size="{9 + i*2}" class="zz" style="animation-delay:{i*.8}s">z</text>' for i in range(3))
               + '</g>')

    # rocket
    rm = move([(0, 280, 196, "scale(0)"), (30.3, 280, 196, "scale(0)"), (30.8, 280, 186, "scale(1)"),
               (31.4, 282, 170, "scale(1)"), (34.0, 340, -70, "scale(1)")], "ease-in")
    svg.append(f'''<g class="{rm}"><g>
  <path d="M-5,12 Q0,{30} 5,12 Z" fill="{AMBER}" class="flame"/>
  <path d="M-3,12 Q0,22 3,12 Z" fill="#fff3c4" class="flame"/>
  <path d="M-7,6 L-13,14 L-7,12 Z M7,6 L13,14 L7,12 Z" fill="{ROSE}"/>
  <path d="M0,-20 C9,-12 9,6 7,12 L-7,12 C-9,6 -9,-12 0,-20 Z" fill="#e6e9f5"/>
  <circle cx="0" cy="-4" r="4" fill="{BLUE}" stroke="#9aa3c7" stroke-width="1.5"/>
</g></g>''')
    for i in range(6):
        pv = vis([(30.5 + i * .12, 32.4 + i * .12)], .3)
        svg.append(f'<circle cx="{270 + random.randint(-14, 24)}" cy="{196 + random.randint(-6, 6)}" r="{random.randint(4, 8)}" fill="#3a4566" class="{pv}"/>')

    # confetti
    for i in range(36):
        x = random.randint(30, W - 30); st = random.uniform(31.6, 33.2); col = random.choice([BLUE, GREEN, ROSE, AMBER, LILAC])
        c = uid("cf"); dur = random.uniform(2.2, 3.0); rot = random.randint(180, 720)
        css.append(f".{c} {{ opacity: 0; animation: {c} {T}s linear infinite; }} @keyframes {c} {{ 0% {{ opacity: 0; transform: translate({x}px,-12px); }} "
                   f"{pc(st)} {{ opacity: 0; transform: translate({x}px,-12px) rotate(0deg); }} {pc(st + .05)} {{ opacity: 1; }} "
                   f"{pc(min(st + dur, T - .05))} {{ opacity: 1; transform: translate({x + random.randint(-40, 40)}px,{FLOOR - 4}px) rotate({rot}deg); }} "
                   f"{pc(min(st + dur + .02, T))} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}")
        svg.append(f'<rect x="-3" y="-2" width="6" height="4" fill="{col}" class="{c}"/>')

    # speech bubbles
    bubble(415, 160, "one more feature?", [(1.2, 4.2)])
    bubble(205, 184, "sure, last one!", [(3.8, 7.6)])
    bubble(205, 184, "wait... what?!", [(9.6, 12.6)])
    bubble(415, 160, "uh-oh.", [(10.4, 13.6)])
    bubble(205, 184, "this loop is cursed", [(14.9, 16.7)])
    bubble(110, 204, "need a hand?", [(16.8, 18.4)])
    bubble(110, 204, "start at 0, not 1!", [(18.5, 19.9)])
    bubble(205, 184, "OH! off by one!", [(20.0, 22.0)])
    bubble(455, 90, "all green!", [(25.4, 28.4)])
    bubble(205, 184, "git push!", [(29.3, 31.3)])
    bubble(415, 160, "shipped!!", [(32.2, 35.6)])
    bubble(110, 204, "beep beep!", [(32.4, 35.6)])

    # caption bar + progress
    svg.append(f'<rect y="{H-52}" width="{W}" height="52" fill="#0a0e19"/><line x1="0" y1="{H-52}" x2="{W}" y2="{H-52}" stroke="{BORDER}"/>')
    pr = uid("pr")
    css.append(f".{pr} {{ transform-box: fill-box; transform-origin: 0 0; animation: {pr} {T}s linear infinite; }} @keyframes {pr} {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}")
    svg.append(f'<rect y="{H-52}" width="{W}" height="2" fill="url(#bar)" class="{pr}"/>')
    for i, (a, b, cap) in enumerate(SCENES):
        v = vis([(a, b)], .35)
        svg.append(f'<g class="{v}"><text x="24" y="{H-21}" font-family="{MONO}" font-size="11" font-weight="700" fill="{BLUE}">{i+1}/5</text>'
                   f'<text x="64" y="{H-20.5}" font-family="{SANS}" font-size="14.5" fill="{TEXT}">{esc(cap)}</text></g>')
        dx = W - 110 + i * 18
        svg.append(f'<circle cx="{dx}" cy="{H-26}" r="4" fill="#2a3552"/><circle cx="{dx}" cy="{H-26}" r="4" fill="{BLUE}" class="{v}"/>')

    out = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .tw {{ animation: tw 3s ease-in-out infinite; }} @keyframes tw {{ 50% {{ opacity: .2; }} }}
  .flame {{ transform-box: fill-box; transform-origin: 50% 0; animation: fl .12s linear infinite alternate; }} @keyframes fl {{ to {{ transform: scaleY(1.4); }} }}
  {chr(10).join(css)}
</style>
<defs>
  <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0f1a"/><stop offset="1" stop-color="#151d33"/></linearGradient>
  <linearGradient id="screen" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#7aa2f7" stop-opacity=".35"/><stop offset="1" stop-color="#7aa2f7" stop-opacity="0"/></linearGradient>
  <linearGradient id="screenRed" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#f7768e" stop-opacity=".45"/><stop offset="1" stop-color="#f7768e" stop-opacity="0"/></linearGradient>
  <linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="#7aa2f7"/><stop offset=".33" stop-color="#9ece6a"/><stop offset=".66" stop-color="#f7768e"/><stop offset="1" stop-color="#e0af68"/></linearGradient>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#clip)">
{chr(10).join(svg)}
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>
</svg>'''
    path = os.path.join(os.path.dirname(__file__), "..", "assets", "story.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote story.svg", len(out) // 1024, "KB")


if __name__ == "__main__":
    build()
