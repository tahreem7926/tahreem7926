"""The robots' story series: five-scene animated episodes, chained into one SVG.
Run: python tools/story.py  -> assets/story.svg
Episode 1 plays, a YouTube-style "Up next" screen shows for a couple of seconds, then episode 2, and so on.

Each episode is a short script built from the pieces below: room(), terminal(), desk(),
java_at(), bit_at(), byte_at(), ping_at(), bubble(), captions() ...
Timing helpers: vis(windows) shows something only inside (start, end) seconds,
move(stops) animates position, bounce() makes a character hop.
"""
import os, random, sys
from xml.sax.saxutils import escape as esc
sys.path.insert(0, os.path.dirname(__file__))
import characters as ch

T = 36.0  # length of one episode in seconds
# When the episodes are chained into one file (season()), each episode's timeline is shifted by OFF
# inside one long cycle of LOOP seconds. For a single episode OFF = 0 and LOOP = T.
LOOP, OFF = [T], [0.0]
W, H = 900, 350
FLOOR = 262
SANS = "'Segoe UI', -apple-system, 'Helvetica Neue', Ubuntu, Arial, sans-serif"
MONO = ch.MONO
BLUE, GREEN, ROSE, AMBER, LILAC = ch.BLUE, ch.GREEN, ch.ROSE, ch.AMBER, ch.LILAC
TEXT, MUTED, BORDER, PANEL = "#e6e9f5", "#8a93b2", "#1e2740", "#0f1524"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "episodes")

css, svg, n = [], [], [0]


def reset(seed):
    css.clear(); svg.clear()
    if LOOP[0] == T:  # chained episodes keep counting, so class names never repeat
        n[0] = 0
    random.seed(seed)


def uid(pfx="a"):
    n[0] += 1
    return f"{pfx}{n[0]}"


def pc(t):
    return f"{max(0, min(100, (OFF[0] + t) / LOOP[0] * 100)):.3f}%"


def vis(windows, fade=0.3):
    """Class name whose opacity is 1 only inside the given (start, end) windows."""
    c = uid("v")
    stops = [(0, 0)]
    for a, b in windows:
        stops += [(a, 0), (min(a + fade, b), 1), (max(b - fade, a), 1), (b, 0)]
    stops.append((T, 0))
    body = "0% { opacity: 0; } " + " ".join(f"{pc(t)} {{ opacity: {o}; }}" for t, o in stops) + " 100% { opacity: 0; }"
    css.append(f".{c} {{ opacity: 0; animation: {c} {LOOP[0]}s linear infinite; }} @keyframes {c} {{ {body} }}")
    return c


def move(stops, ease="ease-in-out"):
    """Class animating transform through (t, x, y, extra) stops."""
    c = uid("m")
    if stops[0][0] > 0:
        stops = [(0,) + tuple(stops[0][1:])] + stops
    if stops[-1][0] < T:
        stops = stops + [(T,) + tuple(stops[-1][1:])]
    frames = [(pc(t), x, y, r[0] if r else "") for t, x, y, *r in stops]
    frames = [("0%",) + frames[0][1:]] + frames + [("100%",) + frames[-1][1:]]
    body = " ".join(f"{p} {{ transform: translate({x}px, {y}px) {e}; }}" for p, x, y, e in frames)
    css.append(f".{c} {{ animation: {c} {LOOP[0]}s {ease} infinite; }} @keyframes {c} {{ {body} }}")
    return c


def bounce(start, end, period=0.5, h=14):
    stops, t = [(0, 0, 0)], start
    while t + period <= end:
        stops += [(t, 0, 0), (t + period / 2, 0, -h), (t + period, 0, 0)]
        t += period
    return move(stops, "ease-in-out")


def bubble(x, y, text, windows):
    """Speech bubble with its tail tip at (x, y)."""
    w = len(text) * 6.9 + 22
    fill = "#d3d9f5"
    c = vis(windows, 0.2)
    svg.append(f'<g class="{c}"><rect x="{x - w/2:.0f}" y="{y-30}" width="{w:.0f}" height="23" rx="11.5" fill="{fill}"/>'
               f'<path d="M{x-5},{y-8} L{x},{y} L{x+5},{y-8} Z" fill="{fill}"/>'
               f'<text x="{x}" y="{y-14.5}" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="600" fill="#0b0f1a">{esc(text)}</text></g>')


# ── set pieces ──────────────────────────────────────────────────────────
def room(title, skies=None):
    """Wall, window and floor. skies: [(kind, windows)] with kind night/sunset/day; default night all loop."""
    skies = skies or [("night", [(0, T)])]
    svg.append(f'<rect width="{W}" height="{H}" fill="url(#wall)"/>'
               f'<rect x="60" y="52" width="120" height="92" rx="6" fill="#0a0e19"/>')
    for kind, win in skies:
        cls = "" if win == [(0, T)] else vis(win, .8)
        if kind == "night":
            stars = "".join(f'<circle cx="{random.randint(72, 168)}" cy="{random.randint(64, 132)}" r="{random.choice([.7, 1, 1.2])}" fill="#c0caf5" class="tw" style="animation-delay:{random.uniform(0, 3):.1f}s"/>' for _ in range(14))
            inner = f'<rect x="62" y="54" width="116" height="88" fill="#0a0e19"/>{stars}<circle cx="150" cy="80" r="11" fill="#e6e9f5"/><circle cx="156" cy="76" r="10" fill="#0a0e19"/>'
        elif kind == "sunset":
            inner = '<rect x="62" y="54" width="116" height="88" fill="url(#sunset)"/><circle cx="140" cy="128" r="16" fill="#ffb86c"/>'
        else:  # day
            inner = ('<rect x="62" y="54" width="116" height="88" fill="url(#day)"/><circle cx="152" cy="74" r="11" fill="#ffe27a"/>'
                     '<g class="cloud"><ellipse cx="90" cy="112" rx="16" ry="7" fill="#fff" opacity=".9"/><ellipse cx="100" cy="107" rx="10" ry="7" fill="#fff" opacity=".9"/></g>')
        svg.append(f'<g class="{cls}">{inner}</g>')
    svg.append(f'<rect x="60" y="52" width="120" height="92" rx="6" fill="none" stroke="#2a3552" stroke-width="4"/>'
               f'<line x1="120" y1="52" x2="120" y2="144" stroke="#2a3552" stroke-width="3"/><line x1="60" y1="98" x2="180" y2="98" stroke="#2a3552" stroke-width="3"/>'
               f'<rect y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#0d1322"/>'
               f'<line x1="0" y1="{FLOOR}" x2="{W}" y2="{FLOOR}" stroke="#222c48" stroke-width="2"/>'
               f'<text x="24" y="30" font-family="{MONO}" font-size="11" font-weight="600" letter-spacing="2" fill="{MUTED}">{esc(title)}</text>')
    svg.append(f'<g transform="translate(492,{FLOOR})"><rect x="-11" y="-20" width="22" height="20" rx="3" fill="#3a4566"/>'
               f'<path d="M0,-20 C-4,-34 -14,-38 -16,-44 C-8,-44 -2,-36 0,-26 C2,-40 8,-48 14,-48 C12,-38 6,-30 0,-20 Z" fill="#4f7a3a"/></g>')


TX, TY, TW, TH = 525, 50, 350, 160


def terminal(lines, red=(), green=(), siren=()):
    """lines: (start, scene_end, text, colour). red/green: windows when the frame glows."""
    svg.append(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="10" fill="#070a12" stroke="#2a3552" stroke-width="2"/>'
               f'<rect x="{TX}" y="{TY}" width="{TW}" height="24" rx="10" fill="#161e33"/><rect x="{TX}" y="{TY+14}" width="{TW}" height="10" fill="#161e33"/>'
               f'<circle cx="{TX+16}" cy="{TY+12}" r="4" fill="{ROSE}"/><circle cx="{TX+30}" cy="{TY+12}" r="4" fill="{AMBER}"/><circle cx="{TX+44}" cy="{TY+12}" r="4" fill="{GREEN}"/>'
               f'<text x="{TX+TW/2}" y="{TY+16}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">bit@desk: ~/projects</text>')
    for col, win in ((ROSE, list(red)), (GREEN, list(green))):
        if win:
            svg.append(f'<rect x="{TX-1}" y="{TY-1}" width="{TW+2}" height="{TH+2}" rx="11" fill="none" stroke="{col}" stroke-width="2.5" class="{vis(win)}"/>')
    if siren:
        sx = TX + TW - 26
        base = TY - 4
        svg.append(f'<rect x="{sx-11}" y="{base}" width="22" height="5" rx="1.5" fill="#3a4566"/>'
                   f'<path d="M{sx-8},{base} A8,8 0 0 1 {sx+8},{base} Z" fill="#5a2a3a"/>'
                   f'<g class="{vis(list(siren), .15)}"><circle cx="{sx}" cy="{base-4}" r="15" fill="{ROSE}" opacity=".3" class="siren"/>'
                   f'<path d="M{sx-8},{base} A8,8 0 0 1 {sx+8},{base} Z" fill="{ROSE}" class="siren"/></g>')
    line_no = {}
    for start, end, text, col in lines:
        k = line_no.get(end, 0); line_no[end] = k + 1
        weight = "700" if text.startswith(("✗", "✓")) else "500"
        y = TY + 50 + k * 24
        if "█" in text:  # "label ████░░ suffix" -> label, a drawn progress bar that fills up, suffix
            label = text[:text.index("█")]
            bars = text[len(label):].split(" ")[0]
            suffix = text[len(label) + len(bars):]
            frac = bars.count("█") / len(bars)
            bx, bw = TX + 18 + len(label) * 7.8, 96
            g = uid("pb")
            css.append(f".{g} {{ transform-box: fill-box; transform-origin: 0 50%; animation: {g} {LOOP[0]}s linear infinite; }} "
                       f"@keyframes {g} {{ 0%, {pc(start)} {{ transform: scaleX(0); }} {pc(start + 1.3)}, 100% {{ transform: scaleX({frac}); }} }}")
            svg.append(f'<g class="{vis([(start, end)], .15)}">'
                       f'<text x="{TX+18}" y="{y}" font-family="{MONO}" font-size="13" font-weight="{weight}" fill="{col}" xml:space="preserve">{esc(label.rstrip())}</text>'
                       f'<rect x="{bx:.0f}" y="{y - 9}" width="{bw}" height="8" rx="4" fill="#1e2740"/>'
                       f'<rect x="{bx:.0f}" y="{y - 9}" width="{bw}" height="8" rx="4" fill="url(#bar)" class="{g}"/>'
                       + (f'<text x="{bx + bw + 10:.0f}" y="{y}" font-family="{MONO}" font-size="13" fill="{col}">{esc(suffix.strip())}</text>' if suffix.strip() else "")
                       + '</g>')
            continue
        svg.append(f'<text x="{TX+18}" y="{TY + 50 + k*24}" font-family="{MONO}" font-size="13" font-weight="{weight}" fill="{col}" '
                   f'class="{vis([(start, end)], .15)}" xml:space="preserve">{esc(text)}</text>')


def desk(glow, red=()):
    svg.append(f'<rect x="232" y="210" width="240" height="9" rx="3" fill="#3a2f45"/>'
               f'<rect x="246" y="219" width="8" height="{FLOOR-219}" fill="#2c2436"/><rect x="450" y="219" width="8" height="{FLOOR-219}" fill="#2c2436"/>'
               f'<rect x="250" y="205" width="64" height="5" rx="2" fill="#9aa3c7"/>'
               f'<path d="M311,207 L300,166 L306,165 L317,206 Z" fill="#b8c0e0"/>'
               f'<circle cx="306" cy="184" r="4" fill="{ROSE}"/><text x="300" y="196" font-family="{MONO}" font-size="6" font-weight="700" fill="{BLUE}">{{}}</text>')
    beam = "M300,168 L236,150 L236,212 L312,206 Z"
    svg.append(f'<path d="{beam}" fill="url(#screen)" class="{vis(list(glow))}"/>')
    if red:
        svg.append(f'<path d="{beam}" fill="url(#screenRed)" class="{vis(list(red))}"/>')


def java_at(happy, worried, party=None):
    c_, j = ch.java("jv", {"happy": vis(happy, .2), "worried": vis(worried, .2)}); css.append(c_)
    hop = f' class="{bounce(*party, .55, 10)}"' if party else ""
    svg.append(f'<g transform="translate(415,210)"><g{hop}>{j}</g></g>')


def bit_at(faces, typing, party=None, stops=None):
    """faces: {normal|error|think|happy: windows}."""
    c_, b = ch.bit_body("bt", box=False, faces={k: vis(v, .1) for k, v in faces.items()}, typing=vis(typing, .1)); css.append(c_)
    hop = f' class="{bounce(*party, .6, 16)}"' if party else ""
    pos = f'class="{move(stops)}"' if stops else f'transform="translate(205,{FLOOR})"'
    svg.append(f'<g {pos}><g{hop}>{b}</g></g>')


def byte_at(stops, scan, happy, party=None):
    c_, by = ch.byte("by", {"scan": vis(scan, .1), "happy": vis(happy, .1)}); css.append(c_)
    hop = f' class="{bounce(*party, .5, 12)}"' if party else ""
    svg.append(f'<g class="{move(stops, "ease-out")}"><g{hop}>{by}</g></g>')


def ping_at(stops, sleep, awake, zz=None):
    c_, pg = ch.ping("pg", {"sleep": vis(sleep, .1), "awake": vis(awake, .1)}); css.append(c_)
    svg.append(f'<g class="{move(stops)}">{pg}</g>')
    if zz:
        css.append(".zz { animation: zz 2.4s ease-out infinite; opacity: 0; } @keyframes zz { 0% { opacity: 0; transform: translate(0,0); } 30% { opacity: 1; } 100% { opacity: 0; transform: translate(10px,-22px); } }")
        svg.append(f'<g class="{vis(zz, .4)}" font-family="{MONO}" font-weight="700" fill="#7dcfff">'
                   + "".join(f'<text x="134" y="{118 - i*2}" font-size="{9 + i*2}" class="zz" style="animation-delay:{i*.8}s">z</text>' for i in range(3))
                   + '</g>')


PING_SILL = (120, 146)


def lightbulb(windows, x=205, y=118):
    svg.append(f'<g class="{vis(windows, .15)}" transform="translate({x},{y})">'
               + "".join(f'<line x1="0" y1="-8" x2="0" y2="-15" stroke="{AMBER}" stroke-width="2" stroke-linecap="round" transform="rotate({a})"/>' for a in (-60, -30, 0, 30, 60))
               + f'<circle cx="0" cy="6" r="8" fill="#ffe27a"/><rect x="-4" y="13" width="8" height="6" rx="1.5" fill="#8a93b2"/></g>')


def sparks(windows, smoke):
    css.append(".spk { animation: spk .14s steps(1) infinite; } @keyframes spk { 50% { opacity: 0; } }"
               ".smk { animation: smk 1.6s ease-out infinite; opacity: 0; } @keyframes smk { 0% { opacity: .8; transform: translateY(0) scale(.6); } 100% { opacity: 0; transform: translateY(-34px) scale(1.4); } }")
    svg.append(f'<g class="{vis(windows, .1)}"><g class="spk">'
               f'<path d="M303,164 l-6,-8 l5,0 l-5,-9" stroke="{AMBER}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
               f'<path d="M314,170 l8,-6 l-2,5 l8,-5" stroke="#ffe27a" stroke-width="2" fill="none" stroke-linecap="round"/>'
               f'<path d="M294,176 l-9,-2 l4,-3 l-8,-3" stroke="{ROSE}" stroke-width="2" fill="none" stroke-linecap="round"/></g></g>')
    svg.append(f'<g class="{vis(smoke, .4)}">' + "".join(
        f'<circle cx="{x}" cy="162" r="{r}" fill="#4a5578" class="smk" style="animation-delay:{d}s; transform-box: fill-box; transform-origin: center"/>'
        for x, r, d in ((300, 6, 0), (308, 5, .5), (296, 7, 1.0))) + '</g>')


def rocket(t0):
    rm = move([(0, 280, 196, "scale(0)"), (t0, 280, 196, "scale(0)"), (t0 + .5, 280, 186, "scale(1)"),
               (t0 + 1.1, 282, 170, "scale(1)"), (t0 + 3.7, 340, -70, "scale(1)")], "ease-in")
    svg.append(f'''<g class="{rm}"><g>
  <path d="M-5,12 Q0,30 5,12 Z" fill="{AMBER}" class="flame"/>
  <path d="M-3,12 Q0,22 3,12 Z" fill="#fff3c4" class="flame"/>
  <path d="M-7,6 L-13,14 L-7,12 Z M7,6 L13,14 L7,12 Z" fill="{ROSE}"/>
  <path d="M0,-20 C9,-12 9,6 7,12 L-7,12 C-9,6 -9,-12 0,-20 Z" fill="#e6e9f5"/>
  <circle cx="0" cy="-4" r="4" fill="{BLUE}" stroke="#9aa3c7" stroke-width="1.5"/>
</g></g>''')
    for i in range(6):
        svg.append(f'<circle cx="{270 + random.randint(-14, 24)}" cy="{196 + random.randint(-6, 6)}" r="{random.randint(4, 8)}" fill="#3a4566" class="{vis([(t0 + .2 + i*.12, t0 + 2.1 + i*.12)])}"/>')


def confetti(t_from, t_to, count=36):
    for _ in range(count):
        x = random.randint(30, W - 30); st = random.uniform(t_from, t_to); col = random.choice([BLUE, GREEN, ROSE, AMBER, LILAC])
        c = uid("cf"); dur = random.uniform(2.2, 3.0); rot = random.randint(180, 720)
        css.append(f".{c} {{ opacity: 0; animation: {c} {LOOP[0]}s linear infinite; }} @keyframes {c} {{ 0% {{ opacity: 0; transform: translate({x}px,-12px); }} "
                   f"{pc(st)} {{ opacity: 0; transform: translate({x}px,-12px) rotate(0deg); }} {pc(st + .05)} {{ opacity: 1; }} "
                   f"{pc(min(st + dur, T - .05))} {{ opacity: 1; transform: translate({x + random.randint(-40, 40)}px,{FLOOR - 4}px) rotate({rot}deg); }} "
                   f"{pc(min(st + dur + .02, T))} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}")
        svg.append(f'<rect x="-3" y="-2" width="6" height="4" fill="{col}" class="{c}"/>')


def sparkle(x, y, windows, col=AMBER):
    svg.append(f'<g class="{vis(windows, .2)}" transform="translate({x},{y})">' + "".join(
        f'<path d="M0,-9 L2,-2 L9,0 L2,2 L0,9 L-2,2 L-9,0 L-2,-2 Z" fill="{col}" transform="translate({dx},{dy}) scale({s})"/>'
        for dx, dy, s in ((0, 0, 1.2), (-14, -10, .6), (13, -14, .7))) + '</g>')


def captions(scenes):
    svg.append(f'<rect y="{H-52}" width="{W}" height="52" fill="#0a0e19"/><line x1="0" y1="{H-52}" x2="{W}" y2="{H-52}" stroke="{BORDER}"/>')
    pr = uid("pr")
    css.append(f".{pr} {{ transform-box: fill-box; transform-origin: 0 0; animation: {pr} {LOOP[0]}s linear infinite; }} @keyframes {pr} {{ 0%, {pc(0)} {{ transform: scaleX(0); }} {pc(T)}, 100% {{ transform: scaleX(1); }} }}")
    svg.append(f'<rect y="{H-52}" width="{W}" height="2" fill="url(#bar)" class="{pr}"/>')
    for i, (a, b, cap) in enumerate(scenes):
        v = vis([(a, b)], .35)
        svg.append(f'<g class="{v}"><text x="24" y="{H-21}" font-family="{MONO}" font-size="11" font-weight="700" fill="{BLUE}">{i+1}/{len(scenes)}</text>'
                   f'<text x="64" y="{H-20.5}" font-family="{SANS}" font-size="14.5" fill="{TEXT}">{esc(cap)}</text></g>')
        dx = W - 110 + i * 18
        svg.append(f'<circle cx="{dx}" cy="{H-26}" r="4" fill="#2a3552"/><circle cx="{dx}" cy="{H-26}" r="4" fill="{BLUE}" class="{v}"/>')


def finish(name):
    if GRAB is not None:  # season(): hand the pieces back instead of writing a file
        GRAB.append(("\n".join(css), "\n".join(svg)))
        return
    write(name, page("\n".join(css), "\n".join(svg)))


GRAB = None


def page(css_text, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .tw {{ animation: tw 3s ease-in-out infinite; }} @keyframes tw {{ 50% {{ opacity: .2; }} }}
  .flame {{ transform-box: fill-box; transform-origin: 50% 0; animation: fl .12s linear infinite alternate; }} @keyframes fl {{ to {{ transform: scaleY(1.4); }} }}
  .siren {{ animation: siren .5s steps(1) infinite; }} @keyframes siren {{ 50% {{ opacity: .15; }} }}
  .cloud {{ animation: cloud 8s ease-in-out infinite alternate; }} @keyframes cloud {{ to {{ transform: translateX(14px); }} }}
  {css_text}
</style>
<defs>
  <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0f1a"/><stop offset="1" stop-color="#151d33"/></linearGradient>
  <linearGradient id="sunset" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b2a5c"/><stop offset=".6" stop-color="#c0566b"/><stop offset="1" stop-color="#f2a65a"/></linearGradient>
  <linearGradient id="day" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5aa0e6"/><stop offset="1" stop-color="#a8d4f5"/></linearGradient>
  <linearGradient id="screen" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#7aa2f7" stop-opacity=".35"/><stop offset="1" stop-color="#7aa2f7" stop-opacity="0"/></linearGradient>
  <linearGradient id="screenRed" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#f7768e" stop-opacity=".45"/><stop offset="1" stop-color="#f7768e" stop-opacity="0"/></linearGradient>
  <linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="#7aa2f7"/><stop offset=".33" stop-color="#9ece6a"/><stop offset=".66" stop-color="#f7768e"/><stop offset="1" stop-color="#e0af68"/></linearGradient>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#clip)">
{body}
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>
</svg>'''


def write(name, out):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote", name, len(out) // 1024, "KB")


# ── Episode 01 · The Midnight Bug ───────────────────────────────────────
def ep1():
    reset(11)
    room("EPISODE 01 · THE MIDNIGHT BUG")
    terminal([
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
    ], red=[(8.6, 14.6)], green=[(25.3, 29.0), (32.0, T)])
    desk(glow=[(0, 8.6), (22, T)], red=[(8.6, 14.6)])
    java_at(happy=[(0, 8.9), (13.8, T)], worried=[(8.9, 13.8)], party=(32, 35.5))
    bit_at({"normal": [(0, 8.8)], "error": [(8.8, 15.0)], "think": [(15.0, 19.9)], "happy": [(19.9, T)]},
           typing=[(0, 8.6), (22.2, 29.0)], party=(31.5, 35.5))
    lightbulb([(19.8, 22.2)])
    sparks([(8.6, 10.6)], smoke=[(8.8, 12.8)])
    byte_at([(0, -70, FLOOR), (14.6, -70, FLOOR), (16.6, 110, FLOOR)], scan=[(0, 20.0)], happy=[(20.0, T)], party=(32.4, 35.6))
    ping_at([(0, *PING_SILL), (23.0, *PING_SILL), (24.6, 455, 128), (29.6, 455, 128),
             (30.4, 520, 78), (31.2, 600, 108), (32.0, 520, 140), (32.8, 440, 108), (33.6, 520, 78),
             (34.4, 455, 128), (35.7, *PING_SILL)], sleep=[(0, 23.0)], awake=[(23.0, T)], zz=[(0.5, 22.6)])
    rocket(30.3)
    confetti(31.6, 33.2)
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
    captions([
        (0.0, 8.6, "11:58 PM. Bit is shipping one last feature before bed."),
        (8.6, 14.6, "Uh-oh. The build crashes with an error."),
        (14.6, 22.0, "Byte rolls in. Pair programming: two robots, one bug."),
        (22.0, 29.0, "Fixed! Tests are green, and Ping wakes up to cheer."),
        (29.0, T, "git push. Shipped! On to the next idea..."),
    ])
    finish("ep1.svg")


# ── Episode 02 · The Merge Conflict ─────────────────────────────────────
def ep2():
    reset(22)
    room("EPISODE 02 · THE MERGE CONFLICT")
    terminal([
        (0.3, 7.6, "$ git commit -am 'new header'", TEXT), (2.0, 7.6, "$ git pull", TEXT),
        (3.4, 7.6, "  Auto-merging README.md", MUTED),
        (7.7, 14.0, "✗ CONFLICT (content): README.md", ROSE), (8.6, 14.0, "<<<<<<< HEAD        (bit)", ROSE),
        (9.4, 14.0, "=======", MUTED), (10.2, 14.0, ">>>>>>> origin/main (byte)", BLUE),
        (14.1, 21.0, "$ git diff README.md", TEXT), (15.4, 21.0, "  bit:  new header", ROSE),
        (16.4, 21.0, "  byte: new header too", BLUE), (19.4, 21.0, "  idea: keep both!", AMBER),
        (21.1, 28.0, "  merging both versions...", MUTED), (22.8, 28.0, "$ git add README.md", TEXT),
        (24.2, 28.0, "$ git commit --no-edit", TEXT), (25.6, 28.0, "✓ conflict resolved", GREEN),
        (28.1, T, "$ git push -u origin main", TEXT), (29.6, T, "  main -> origin/main", MUTED),
        (31.0, T, "✓ up to date. teamwork!", GREEN),
    ], red=[(7.7, 14.0)], green=[(25.6, 28.0), (31.0, T)])
    desk(glow=[(0, 7.7), (14.0, T)], red=[(7.7, 14.0)])
    java_at(happy=[(0, 9.0), (14.5, T)], worried=[(9.0, 14.5)], party=(31.8, 35.5))
    bit_at({"normal": [(0, 8.0)], "error": [(8.0, 15.5)], "think": [(15.5, 19.2)], "happy": [(19.2, T)]},
           typing=[(0, 7.4), (21.0, 27.6)], party=(32.0, 35.4))
    lightbulb([(19.1, 21.4)])
    # Byte is already here working too; rolls in for a high five at the end
    byte_at([(0, 110, FLOOR), (29.0, 110, FLOOR), (30.4, 152, FLOOR), (33.2, 152, FLOOR), (35.2, 110, FLOOR)],
            scan=[(0, 21.5)], happy=[(21.5, T)], party=(32.0, 35.0))
    sparkle(180, 218, [(30.4, 32.2)])
    # Ping wakes up to referee between them
    ping_at([(0, *PING_SILL), (13.8, *PING_SILL), (15.2, 158, 188), (21.5, 158, 188), (22.8, 455, 128),
             (31.0, 455, 128), (31.8, 520, 78), (32.6, 600, 108), (33.4, 520, 140), (34.2, 455, 128), (35.7, *PING_SILL)],
            sleep=[(0, 13.8)], awake=[(13.8, T)], zz=[(0.5, 13.4)])
    confetti(31.2, 32.8, 30)
    bubble(110, 204, "i'll polish the header!", [(0.8, 3.6)])
    bubble(205, 184, "me too, actually...", [(3.9, 7.2)])
    bubble(205, 184, "my version!", [(8.6, 10.6)])
    bubble(110, 204, "no, MY version!", [(10.8, 12.9)])
    bubble(415, 160, "not again...", [(11.2, 13.8)])
    bubble(415, 160, "deep breath.", [(14.4, 16.2)])
    bubble(158, 148, "why not keep both?", [(16.4, 19.0)])
    bubble(205, 184, "...oh. yes!", [(19.3, 21.2)])
    bubble(205, 184, "teamwork!", [(24.0, 26.4)])
    bubble(110, 204, "beep boop :)", [(26.4, 28.2)])
    bubble(205, 184, "high five!", [(30.0, 32.0)])
    bubble(415, 160, "finally!", [(32.4, 35.5)])
    captions([
        (0.0, 7.6, "Saturday, 3 PM. Bit and Byte are improving the same README."),
        (7.6, 14.0, "Uh-oh: they both changed the same lines."),
        (14.0, 21.0, "Ping wakes up and plays referee."),
        (21.0, 28.0, "They merge both ideas into one."),
        (28.0, T, "git push. One README, two happy robots."),
    ])
    finish("ep2.svg")


# ── Episode 03 · The Friday Deploy ──────────────────────────────────────
def ep3():
    reset(33)
    room("EPISODE 03 · THE FRIDAY DEPLOY", skies=[("sunset", [(0, 28.2)]), ("day", [(28.0, T)])])
    terminal([
        (0.3, 7.6, "$ git push origin main", TEXT), (2.2, 7.6, "$ ./deploy.sh --prod", TEXT),
        (4.0, 7.6, "  deploying ██████░░", MUTED),
        (7.7, 14.2, "✗ 500 Internal Server Error", ROSE), (8.6, 14.2, "  users online: 0", MUTED),
        (9.6, 14.2, "  pager: BEEP BEEP BEEP", AMBER),
        (14.3, 21.0, "$ git revert HEAD", TEXT), (16.6, 21.0, "$ ./deploy.sh --prod", TEXT),
        (18.8, 21.0, "✓ rollback complete", GREEN),
        (21.1, 28.0, "$ vim tests/test_deploy.py", TEXT), (23.0, 28.0, "$ make test", TEXT),
        (24.6, 28.0, "✓ 43 passed (1 new)", GREEN),
        (28.1, T, "$ ./deploy.sh --prod", TEXT), (29.8, T, "✓ deployed · 0 errors", GREEN),
        (31.4, T, "✓ have a great week!", GREEN),
    ], red=[(7.7, 14.2)], green=[(18.8, 21.0), (24.6, 28.0), (29.8, T)], siren=[(7.7, 18.8)])
    desk(glow=[(0, 7.7), (14.2, T)], red=[(7.7, 14.2)])
    java_at(happy=[(0, 1.0), (19.0, T)], worried=[(1.0, 19.0)], party=(32.4, 35.4))
    bit_at({"normal": [(0, 7.9), (21.0, 23.6)], "error": [(7.9, 18.9)], "think": [(18.9, 21.0)], "happy": [(23.6, T)]},
           typing=[(0, 4.2), (14.4, 18.6), (21.0, 26.0)], party=(33.0, 35.4))
    sparks([(7.7, 9.6)], smoke=[(7.9, 12.0)])
    byte_at([(0, -70, FLOOR), (14.0, -70, FLOOR), (15.8, 110, FLOOR)], scan=[(0, 19.0)], happy=[(19.0, T)], party=(32.6, 35.2))
    # Ping is woken by the alarm and zooms around in a panic
    ping_at([(0, *PING_SILL), (8.0, *PING_SILL), (8.6, 260, 110), (9.2, 380, 80), (9.8, 470, 130), (10.4, 340, 100),
             (11.0, 230, 70), (11.6, 400, 110), (12.6, 455, 128), (31.0, 455, 128), (35.7, *PING_SILL)],
            sleep=[(0, 8.0)], awake=[(8.0, T)], zz=[(0.5, 7.6)])
    bubble(415, 160, "it's friday...", [(1.2, 4.0)])
    bubble(205, 184, "what could go wrong?", [(4.2, 7.4)])
    bubble(455, 90, "ALERT! ALERT!", [(12.8, 14.6)])
    bubble(205, 184, "oh no oh no", [(9.2, 12.4)])
    bubble(110, 204, "roll it back. now.", [(16.2, 18.6)])
    bubble(205, 184, "phew...", [(19.0, 21.0)])
    bubble(455, 90, "tests > vibes", [(25.0, 27.8)])
    bubble(415, 160, "good morning!", [(29.6, 32.2)])
    bubble(205, 184, "mondays > fridays", [(32.6, 35.6)])
    captions([
        (0.0, 7.6, "Friday, 4:59 PM. One tiny deploy before the weekend..."),
        (7.6, 14.2, "5:00 PM. The server disagrees."),
        (14.2, 21.0, "Byte rolls in with the oldest trick: roll it back."),
        (21.0, 28.0, "Then the real fix: find the bug, write a test."),
        (28.0, T, "Monday morning: deploy calmly. Lesson learned."),
    ])
    finish("ep3.svg")


EPISODES = [
    (ep1, "The Midnight Bug", "A midnight build breaks. The whole team debugs it."),
    (ep2, "The Merge Conflict", "Two robots, one README. Ping referees."),
    (ep3, "The Friday Deploy", "A Friday deploy goes wrong. Byte has a rule."),
]
GAP = 2.0  # seconds the "Up next" screen stays up between episodes


def up_next(i, start):
    """YouTube-style autoplay screen for episode i (0-based), shown from `start` for GAP seconds."""
    _, title, line = EPISODES[i]
    tx, ty, tw, th = 150, 92, 290, 163
    cx, cy, r = tx + tw / 2, ty + th / 2, 26
    ring = 2 * 3.14159 * r
    c = uid("rg")
    css.append(f".{c} {{ stroke-dasharray: {ring:.1f}; animation: {c} {LOOP[0]}s linear infinite; }} "
               f"@keyframes {c} {{ 0%, {pc(start)} {{ stroke-dashoffset: {ring:.1f}; }} {pc(start + GAP)}, 100% {{ stroke-dashoffset: 0; }} }}")
    bcss, bit = ch.bit_body(f"un{i}", box=False, faces={"happy": ""})
    css.append(bcss)
    half = GAP / 2
    count = "".join(f'<text x="470" y="292" font-family="{MONO}" font-size="12" fill="{MUTED}" class="{vis([(start + k * half, start + (k + 1) * half)], .05)}">'
                    f'playing in {2 - k}…</text>' for k in range(2))
    svg.append(f'''<g class="{vis([(start, start + GAP)], .15)}">
  <rect width="{W}" height="{H}" fill="#070a12"/>
  <text x="470" y="{ty + 14}" font-family="{SANS}" font-size="14" fill="{MUTED}">Up next</text>
  <text x="{W - 120}" y="34" font-family="{MONO}" font-size="11" fill="{MUTED}">autoplay</text>
  <rect x="{W - 56}" y="22" width="32" height="16" rx="8" fill="{BLUE}"/><circle cx="{W - 32}" cy="30" r="6" fill="#fff"/>
  <svg x="{tx}" y="{ty}" width="{tw}" height="{th}" viewBox="0 0 {W} {H - 52}" preserveAspectRatio="xMidYMid slice">
    <rect width="{W}" height="{H}" fill="url(#wall)"/>
    <rect x="60" y="52" width="120" height="92" rx="6" fill="#0a0e19" stroke="#2a3552" stroke-width="4"/>
    <rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="10" fill="#070a12" stroke="#2a3552" stroke-width="2"/>
    <rect y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#0d1322"/>
    <g transform="translate(300,{FLOOR}) scale(2)">{bit}</g>
  </svg>
  <rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="#000" opacity=".35"/>
  <rect x="{tx + .5}" y="{ty + .5}" width="{tw - 1}" height="{th - 1}" rx="12" fill="none" stroke="{BORDER}"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="#000" opacity=".55"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="4"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" class="{c}" transform="rotate(-90 {cx} {cy})"/>
  <path d="M{cx - 7},{cy - 11} L{cx + 12},{cy} L{cx - 7},{cy + 11} Z" fill="#fff"/>
  <rect x="{tx + tw - 46}" y="{ty + th - 26}" width="38" height="18" rx="4" fill="#000" opacity=".75"/>
  <text x="{tx + tw - 27}" y="{ty + th - 13}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="#fff">0:{int(T)}</text>
  <text x="470" y="{ty + 46}" font-family="{MONO}" font-size="11" font-weight="600" letter-spacing="2" fill="{LILAC}">EPISODE {i + 1:02d}</text>
  <text x="470" y="{ty + 76}" font-family="{SANS}" font-size="26" font-weight="700" fill="{TEXT}">{esc(title)}</text>
  <text x="470" y="{ty + 100}" font-family="{SANS}" font-size="14" fill="{MUTED}">{esc(line)}</text>
  <text x="470" y="{ty + 118}" font-family="{SANS}" font-size="12.5" fill="#5a6488">Bit · Byte · Ping · Java</text>
  <rect x="470" y="{ty + th - 30}" width="92" height="30" rx="15" fill="none" stroke="#3a4566"/>
  <text x="516" y="{ty + th - 10.5}" text-anchor="middle" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{TEXT}">CANCEL</text>
  <rect x="572" y="{ty + th - 30}" width="112" height="30" rx="15" fill="{TEXT}"/>
  <text x="628" y="{ty + th - 10.5}" text-anchor="middle" font-family="{SANS}" font-size="12.5" font-weight="700" fill="#0b0f1a">PLAY NOW</text>
  {count}
</g>''')


def season():
    """All episodes in one file: ep1, up next, ep2, up next, ep3, up next (ep1 again), and loop."""
    global GRAB
    GRAB = []
    LOOP[0] = len(EPISODES) * (T + GAP)
    for k, (ep, _, _) in enumerate(EPISODES):
        OFF[0] = k * (T + GAP)
        ep()
    css.clear(); svg.clear(); OFF[0] = 0.0
    parts = []
    for k, (ep_css, ep_svg) in enumerate(GRAB):
        start = k * (T + GAP)
        css.append(ep_css)
        parts.append(f'<g class="{vis([(start, start + T)], .12)}">{ep_svg}</g>')
    css_eps = list(css); css.clear()
    for k in range(len(EPISODES)):
        up_next((k + 1) % len(EPISODES), k * (T + GAP) + T)
    out = page("\n".join(css_eps + css), "\n".join(parts + svg))
    GRAB, LOOP[0] = None, T
    return out


if __name__ == "__main__":
    # one file that plays every episode in a row with an "Up next" screen between them
    with open(os.path.join(os.path.dirname(__file__), "..", "assets", "story.svg"), "w", encoding="utf-8") as f:
        f.write(season())
    print("wrote assets/story.svg")
