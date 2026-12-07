"""Original animated characters for the profile SVGs.
Every function returns (css, svg). Characters are drawn around their feet at (0, 0).
  Bit  - robot with a terminal-window head
  Byte - dome-headed helper robot on treads, scanning visor eye
  Ping - tiny hover-drone robot with a spinning propeller
  Java - a coffee mug
"""
BLUE, GREEN, ROSE, AMBER, LILAC = "#7aa2f7", "#9ece6a", "#f7768e", "#e0af68", "#bb9af7"
INK, BODY, STEEL = "#0b0f1a", "#d3d9f5", "#565f89"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


def _walk_kf(name, a, b, flip=True):
    s1, s2 = ("scaleX(1)", "scaleX(-1)") if flip else ("", "")
    return (f"@keyframes {name} {{ 0% {{ transform: translateX({a}px) {s1}; }} 47% {{ transform: translateX({b}px) {s1}; }} "
            f"50% {{ transform: translateX({b}px) {s2}; }} 97% {{ transform: translateX({a}px) {s2}; }} "
            f"100% {{ transform: translateX({a}px) {s1}; }} }}")


def bit_body(p, box=True, wave=False, faces=None, typing=False):
    """Bit: a little robot whose head is a terminal window. Drawn at feet origin.
    faces: optional {face_name: css_class}; face_name in normal/error/think/happy.
    """
    css = f"""
  .{p}-legL {{ animation: {p}-step .5s ease-in-out infinite alternate; }}
  .{p}-legR {{ animation: {p}-step .5s .25s ease-in-out infinite alternate; }}
  .{p}-bob {{ animation: {p}-bob .5s ease-in-out infinite alternate; }}
  .{p}-eyes {{ transform-box: fill-box; transform-origin: center; animation: {p}-blink 4s infinite; }}
  .{p}-cur {{ animation: {p}-cur 1s steps(1) infinite; }}
  .{p}-dots circle {{ animation: {p}-dot 1s ease-in-out infinite; }}
  .{p}-arm {{ transform-box: fill-box; transform-origin: 0% 100%; animation: {p}-wave .6s ease-in-out infinite alternate; }}
  .{p}-type {{ animation: {p}-type .18s ease-in-out infinite alternate; }}
  @keyframes {p}-step {{ to {{ transform: translateY(-3px); }} }}
  @keyframes {p}-bob {{ to {{ transform: translateY(-2px); }} }}
  @keyframes {p}-blink {{ 0%, 90%, 100% {{ transform: scaleY(1); }} 94% {{ transform: scaleY(.1); }} }}
  @keyframes {p}-cur {{ 50% {{ opacity: 0; }} }}
  @keyframes {p}-dot {{ 50% {{ transform: translateY(-3px); }} }}
  @keyframes {p}-wave {{ from {{ transform: rotate(-25deg); }} to {{ transform: rotate(25deg); }} }}
  @keyframes {p}-type {{ to {{ transform: translateY(-3px); }} }}"""
    faces = faces or {"normal": ""}
    face_svg = ""
    for name, cls in faces.items():
        if name == "normal":
            inner = (f'<g class="{p}-eyes"><rect x="-11" y="-52" width="6" height="10" rx="3" fill="{GREEN}"/>'
                     f'<rect x="5" y="-52" width="6" height="10" rx="3" fill="{GREEN}"/></g>')
        elif name == "error":
            inner = "".join(f'<path d="M{cx-4},-51 L{cx+4},-43 M{cx+4},-51 L{cx-4},-43" stroke="{ROSE}" stroke-width="2.6" stroke-linecap="round"/>' for cx in (-8, 8))
        elif name == "think":
            inner = f'<g class="{p}-dots">' + "".join(f'<circle cx="{cx}" cy="-46" r="2.4" fill="{AMBER}" style="animation-delay:{i*.15}s"/>' for i, cx in enumerate((-8, 0, 8))) + '</g>'
        elif name == "happy":
            inner = "".join(f'<path d="M{cx-5},-44 Q{cx},-53 {cx+5},-44" stroke="{GREEN}" stroke-width="2.8" fill="none" stroke-linecap="round"/>' for cx in (-8, 8))
        face_svg += f'<g class="{cls}">{inner}</g>'
    box_svg = ""
    if box:
        box_svg = (f'<rect x="15" y="-30" width="15" height="13" rx="2.5" fill="{BLUE}">'
                   f'<animate attributeName="fill" values="{BLUE};{GREEN};{ROSE};{AMBER}" dur="40s" calcMode="discrete" repeatCount="indefinite"/></rect>'
                   f'<rect x="15" y="-26" width="15" height="2" fill="{INK}" opacity=".25"/>'
                   f'<rect x="11" y="-23" width="7" height="4" rx="2" fill="{BODY}"/>')
    arm_svg = ""
    if wave:
        arm_svg = f'<g class="{p}-arm"><rect x="14" y="-40" width="5" height="16" rx="2.5" fill="{BODY}"/><circle cx="16.5" cy="-41" r="3.6" fill="{BODY}"/></g>'
    if typing:
        arm_svg += f'<g class="{typing if isinstance(typing, str) else ""}"><g class="{p}-type"><rect x="12" y="-24" width="16" height="5" rx="2.5" fill="{BODY}"/></g></g>'
    svg = f'''<g>
  <ellipse cx="0" cy="1" rx="18" ry="3" fill="#000" opacity=".35"/>
  <rect class="{p}-legL" x="-10" y="-12" width="7" height="12" rx="3" fill="{STEEL}"/>
  <rect class="{p}-legR" x="3" y="-12" width="7" height="12" rx="3" fill="{STEEL}"/>
  <g class="{p}-bob">
    <rect x="-14" y="-30" width="28" height="20" rx="6" fill="{BODY}"/>
    <circle cx="0" cy="-20" r="3" fill="{BLUE}"/>
    <rect x="-25" y="-70" width="50" height="38" rx="8" fill="{INK}" stroke="{BODY}" stroke-width="3"/>
    <path d="M-25,-62 L-25,-63 Q-25,-70 -18,-70 L18,-70 Q25,-70 25,-63 L25,-62 Z" fill="{BODY}"/>
    <circle cx="-18" cy="-65.5" r="1.7" fill="{ROSE}"/><circle cx="-13" cy="-65.5" r="1.7" fill="{AMBER}"/><circle cx="-8" cy="-65.5" r="1.7" fill="{GREEN}"/>
    {face_svg}
    <text x="-20" y="-35.5" font-family="{MONO}" font-size="7" fill="{STEEL}">&gt;<tspan class="{p}-cur">_</tspan></text>
    {box_svg}{arm_svg}
  </g>
</g>'''
    return css, svg


def java(p, faces=None):
    """Java: a coffee mug. faces: {'happy'|'worried': css_class}"""
    faces = faces or {"happy": ""}
    css = f"""
  .{p}-steam path {{ animation: {p}-steam 2.4s ease-in-out infinite; opacity: 0; }}
  @keyframes {p}-steam {{ 0% {{ opacity: 0; transform: translateY(4px); }} 40% {{ opacity: .7; }} 100% {{ opacity: 0; transform: translateY(-10px); }} }}"""
    mouths = {"happy": '<path d="M-4,-12 Q0,-8 4,-12" stroke="#0b0f1a" stroke-width="1.6" fill="none" stroke-linecap="round"/>',
              "worried": '<path d="M-4,-9 Q0,-13 4,-9" stroke="#0b0f1a" stroke-width="1.6" fill="none" stroke-linecap="round"/>'}
    m = "".join(f'<g class="{c}">{mouths[k]}</g>' for k, c in faces.items())
    steam = "".join(f'<path d="M{x},-36 q-3,-5 0,-10 q3,-5 0,-10" stroke="#c0caf5" stroke-width="1.6" fill="none" stroke-linecap="round" style="animation-delay:{i*.8}s"/>' for i, x in enumerate((-6, 0, 6)))
    svg = f'''<g>
  <ellipse cx="0" cy="1" rx="17" ry="2.5" fill="#000" opacity=".35"/>
  <g class="{p}-steam">{steam}</g>
  <path d="M14,-24 q11,0 11,9 q0,9 -11,9" stroke="#e6e9f5" stroke-width="4" fill="none"/>
  <rect x="-15" y="-32" width="30" height="32" rx="6" fill="#e6e9f5"/>
  <ellipse cx="0" cy="-31" rx="13" ry="2.6" fill="#7a5233"/>
  <rect x="-15" y="-8" width="30" height="5" fill="{BLUE}" opacity=".5"/>
  <circle cx="-5" cy="-19" r="1.8" fill="#0b0f1a"/><circle cx="5" cy="-19" r="1.8" fill="#0b0f1a"/>
  <circle cx="-9" cy="-14" r="2" fill="{ROSE}" opacity=".5"/><circle cx="9" cy="-14" r="2" fill="{ROSE}" opacity=".5"/>
  {m}
</g>'''
    return css, svg


def bit_walker(p, y, a, b, dur, scale=1.0, bubble_lines=None, bubble_dur=None):
    """Bit walking back and forth between x=a and x=b on the ground line y."""
    css, body = bit_body(p)
    sa, sb = a / scale, b / scale
    css += "\n  " + _walk_kf(f"{p}-walk", sa, sb)
    css += f"\n  .{p}-walk {{ animation: {p}-walk {dur}s linear infinite; }}"
    bubble = ""
    if bubble_lines:
        n = len(bubble_lines)
        bd = bubble_dur or dur
        css += "\n  " + _walk_kf(f"{p}-walkb", sa, sb, flip=False)
        css += f"\n  .{p}-bub {{ animation: {p}-walkb {dur}s linear infinite; }}"
        css += (f"\n  .{p}-say {{ font: 600 11px {MONO}; fill: {INK}; opacity: 0; animation: {p}-say {bd}s infinite; }}"
                f"\n  @keyframes {p}-say {{ 0% {{ opacity: 0; }} 2% {{ opacity: 1; }} {100/n - 2:.1f}% {{ opacity: 1; }} {100/n:.1f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}")
        w = max(len(l) for l in bubble_lines) * 6.9 + 22
        texts = "".join(f'<text x="0" y="-89" text-anchor="middle" class="{p}-say" style="animation-delay:{i*bd/n:.2f}s">{l}</text>'
                        for i, l in enumerate(bubble_lines))
        bubble = (f'<g class="{p}-bub"><rect x="{-w/2:.0f}" y="-104" width="{w:.0f}" height="22" rx="11" fill="{BODY}"/>'
                  f'<path d="M-5,-82.5 L0,-76 L5,-82.5 Z" fill="{BODY}"/>{texts}</g>')
    svg = (f'<g transform="translate(0,{y}) scale({scale})">'
           f'<g class="{p}-walk">{body}</g>{bubble}</g>')
    return css, svg




def byte(p, faces=None, rolling=True):
    """Byte: dome-headed robot on treads. faces: {'scan'|'happy': css_class}"""
    faces = faces or {"scan": ""}
    css = f"""
  .{p}-wh {{ transform-box: fill-box; transform-origin: center; animation: {p}-spin {'.7s' if rolling else '0s'} linear infinite; }}
  .{p}-scan {{ animation: {p}-scan 2.4s ease-in-out infinite; }}
  .{p}-bob {{ animation: {p}-bob .6s ease-in-out infinite alternate; }}
  .{p}-ant {{ animation: {p}-glow 1.4s ease-in-out infinite; }}
  @keyframes {p}-spin {{ to {{ transform: rotate(360deg); }} }}
  @keyframes {p}-scan {{ 0%, 100% {{ transform: translateX(-6px); }} 50% {{ transform: translateX(6px); }} }}
  @keyframes {p}-bob {{ to {{ transform: translateY(-1.5px); }} }}
  @keyframes {p}-glow {{ 50% {{ opacity: .35; }} }}"""
    fs = ""
    for name, cls in faces.items():
        if name == "scan":
            inner = f'<g class="{p}-scan"><circle cx="0" cy="-41" r="4.2" fill="{AMBER}"/><circle cx="0" cy="-41" r="7" fill="{AMBER}" opacity=".18"/></g>'
        else:
            inner = f'<path d="M-6,-39 Q0,-46 6,-39" stroke="{AMBER}" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
        fs += f'<g class="{cls}">{inner}</g>'
    wheels = "".join(f'<g class="{p}-wh"><circle cx="{x}" cy="-6" r="4" fill="{INK}"/><line x1="{x-3}" y1="-6" x2="{x+3}" y2="-6" stroke="{STEEL}" stroke-width="1.4"/></g>' for x in (-12, 0, 12))
    svg = f'''<g>
  <ellipse cx="0" cy="1" rx="22" ry="3" fill="#000" opacity=".35"/>
  <rect x="-20" y="-12" width="40" height="12" rx="6" fill="{STEEL}"/>
  {wheels}
  <g class="{p}-bob">
    <rect x="-3" y="-17" width="6" height="6" fill="{STEEL}"/>
    <line x1="10" y1="-54" x2="14" y2="-64" stroke="#cdbdf7" stroke-width="2"/>
    <circle class="{p}-ant" cx="14.5" cy="-65" r="3" fill="{AMBER}"/>
    <path d="M-20,-16 L-20,-38 A20,20 0 0 1 20,-38 L20,-16 Z" fill="#cdbdf7"/>
    <path d="M-20,-24 L20,-24 L20,-16 L-20,-16 Z" fill="#b19ce8"/>
    <rect x="-16" y="-48" width="32" height="14" rx="7" fill="{INK}"/>
    {fs}
    <rect x="-27" y="-30" width="7" height="12" rx="3.5" fill="#b19ce8"/><rect x="20" y="-30" width="7" height="12" rx="3.5" fill="#b19ce8"/>
    <circle cx="-8" cy="-20" r="1.6" fill="{INK}" opacity=".4"/><circle cx="0" cy="-20" r="1.6" fill="{INK}" opacity=".4"/><circle cx="8" cy="-20" r="1.6" fill="{INK}" opacity=".4"/>
  </g>
</g>'''
    return css, svg


def ping(p, faces=None):
    """Ping: a tiny hover-drone robot. faces: {'awake'|'sleep': css_class}"""
    faces = faces or {"awake": ""}
    CYAN = "#7dcfff"
    css = f"""
  .{p}-prop {{ transform-box: fill-box; transform-origin: center; animation: {p}-prop .16s linear infinite alternate; }}
  .{p}-hov {{ animation: {p}-hov 1.1s ease-in-out infinite alternate; }}
  .{p}-jet {{ animation: {p}-jet .2s linear infinite alternate; }}
  .{p}-eye {{ transform-box: fill-box; transform-origin: center; animation: {p}-blink 3.6s infinite; }}
  @keyframes {p}-prop {{ from {{ transform: scaleX(1); }} to {{ transform: scaleX(.2); }} }}
  @keyframes {p}-hov {{ to {{ transform: translateY(-4px); }} }}
  @keyframes {p}-jet {{ to {{ opacity: .3; }} }}
  @keyframes {p}-blink {{ 0%, 92%, 100% {{ transform: scaleY(1); }} 96% {{ transform: scaleY(.1); }} }}"""
    fs = ""
    for name, cls in faces.items():
        if name == "awake":
            inner = f'<g class="{p}-eye"><circle cx="0" cy="-15" r="3.4" fill="{CYAN}"/><circle cx="1.2" cy="-16.2" r="1" fill="#fff"/></g>'
        else:
            inner = f'<path d="M-4,-15 Q0,-12 4,-15" stroke="{CYAN}" stroke-width="2" fill="none" stroke-linecap="round"/>'
        fs += f'<g class="{cls}">{inner}</g>'
    svg = f'''<g class="{p}-hov">
  <ellipse class="{p}-jet" cx="0" cy="0" rx="5" ry="3" fill="{CYAN}" opacity=".7"/>
  <line x1="0" y1="-26" x2="0" y2="-32" stroke="{STEEL}" stroke-width="2"/>
  <ellipse class="{p}-prop" cx="0" cy="-33" rx="13" ry="2.2" fill="{STEEL}"/>
  <circle cx="0" cy="-14" r="12" fill="{BODY}"/>
  <path d="M-12,-11 A12,12 0 0 0 12,-11 Z" fill="{CYAN}" opacity=".55"/>
  <circle cx="0" cy="-15" r="6.5" fill="{INK}"/>
  {fs}
  <rect x="-17" y="-16" width="5" height="3" rx="1.5" fill="{STEEL}"/><rect x="12" y="-16" width="5" height="3" rx="1.5" fill="{STEEL}"/>
</g>'''
    return css, svg
