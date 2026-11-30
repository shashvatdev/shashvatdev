"""Generates the animated SVGs in /assets. Run: python3 scripts/gen.py"""
import os
import random

random.seed(7)
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
MONO = "SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
PURPLE, PINK, CYAN = "#a855f7", "#ec4899", "#22d3ee"


def write(name, body):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(body)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------- HERO
def hero():
    W, H, HZ = 1200, 420, 300
    stars = "".join(
        f'<circle cx="{random.randint(0, W)}" cy="{random.randint(0, HZ - 20)}" r="{random.choice([0.8, 1, 1.3, 1.8])}" fill="#fff">'
        f'<animate attributeName="opacity" values="0.1;1;0.1" dur="{random.uniform(2, 5):.1f}s" begin="-{random.uniform(0, 5):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(90)
    )
    # perspective grid: vertical lines to vanishing point
    vlines = "".join(
        f'<line x1="{W/2}" y1="{HZ}" x2="{W/2 + i * 120}" y2="{H}" />' for i in range(-14, 15)
    )
    # horizontal lines sliding toward viewer (ease-in = perspective)
    hlines = "".join(
        f'<line x1="0" x2="{W}" y1="{HZ}" y2="{HZ}">'
        f'<animate attributeName="y1" values="{HZ};{H}" dur="3s" begin="-{i*0.5}s" repeatCount="indefinite" calcMode="spline" keySplines="0.55 0 1 1" keyTimes="0;1"/>'
        f'<animate attributeName="y2" values="{HZ};{H}" dur="3s" begin="-{i*0.5}s" repeatCount="indefinite" calcMode="spline" keySplines="0.55 0 1 1" keyTimes="0;1"/>'
        f'</line>'
        for i in range(6)
    )
    sun_stripes = "".join(
        f'<rect x="0" y="{HZ - 60 + i*12}" width="{W}" height="{2 + i*1.2}" fill="#000"/>' for i in range(6)
    )
    glitch = lambda color, dx: (
        f'<text x="600" y="138" text-anchor="middle" class="name" fill="{color}" opacity="0.75">SHASHVAT'
        f'<animateTransform attributeName="transform" type="translate" dur="4s" repeatCount="indefinite" '
        f'values="0 0;0 0;{dx} 0;{-dx} 2;0 0;0 0" keyTimes="0;0.86;0.88;0.9;0.92;1"/></text>'
    )
    write("hero.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <style>
    .name {{ font: 900 104px {SANS}; letter-spacing: 14px; }}
    .sub {{ font: 600 19px {MONO}; letter-spacing: 6px; }}
  </style>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#05030d"/><stop offset="0.7" stop-color="#140a2e"/><stop offset="1" stop-color="#05030d"/>
  </linearGradient>
  <linearGradient id="txt" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PINK}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0;0 0" dur="6s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fde047"/><stop offset="0.5" stop-color="{PINK}"/><stop offset="1" stop-color="#7c3aed"/>
  </linearGradient>
  <linearGradient id="gridfade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/>
  </linearGradient>
  <mask id="gm"><rect y="{HZ}" width="{W}" height="{H-HZ}" fill="url(#gridfade)"/></mask>
  <mask id="sunmask"><rect width="{W}" height="{HZ}" fill="#fff"/>{sun_stripes}</mask>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="sky"><rect width="{W}" height="{HZ}"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
<g filter="url(#blur)" opacity="0.55">
  <circle cx="250" cy="120" r="170" fill="#7c3aed"><animateTransform attributeName="transform" type="translate" values="0 0;120 40;0 0" dur="14s" repeatCount="indefinite"/></circle>
  <circle cx="950" cy="140" r="160" fill="{PINK}"><animateTransform attributeName="transform" type="translate" values="0 0;-140 30;0 0" dur="12s" repeatCount="indefinite"/></circle>
  <circle cx="600" cy="60" r="130" fill="#0891b2"><animateTransform attributeName="transform" type="translate" values="0 0;60 50;0 0" dur="10s" repeatCount="indefinite"/></circle>
</g>
<g clip-path="url(#sky)">{stars}</g>
<g clip-path="url(#sky)">
  <circle cx="600" cy="{HZ}" r="80" fill="url(#sun)" mask="url(#sunmask)" filter="url(#glow)">
    <animate attributeName="r" values="78;84;78" dur="4s" repeatCount="indefinite"/>
  </circle>
</g>
<g stroke="{PURPLE}" stroke-width="1.4" mask="url(#gm)">{vlines}{hlines}</g>
<line x1="0" x2="{W}" y1="{HZ}" y2="{HZ}" stroke="{PINK}" stroke-width="2" filter="url(#glow)"/>
{glitch(CYAN, 6)}
{glitch(PINK, -6)}
<text x="600" y="138" text-anchor="middle" class="name" fill="url(#txt)" filter="url(#glow)">SHASHVAT</text>
<text x="600" y="190" text-anchor="middle" class="sub" fill="#e9d5ff" opacity="0">
  FULL-STACK  ·  AI ENGINEER  ·  AUTOMATION
  <animate attributeName="opacity" values="0;1" dur="1.2s" begin="0.4s" fill="freeze"/>
</text>
<rect width="{W}" height="{H}" rx="18" fill="none" stroke="{PURPLE}" stroke-opacity="0.35"/>
</svg>''')


# ---------------------------------------------------------------- TERMINAL
def terminal():
    W, LH, X0, Y0 = 1000, 32, 40, 100
    lines = [
        ("$ ", "whoami", "cmd"),
        ("→ ", "Shashvat — Full-Stack & AI Developer", "out"),
        ("$ ", "cat stack.json", "cmd"),
        ("→ ", '{ "backend": ["Python", "FastAPI", "Node.js"],', "out"),
        ("  ", '  "frontend": ["TypeScript", "React / Next.js", "Flutter"],', "out"),
        ("  ", '  "into": ["AI agents", "Automation", "Scraping", "SaaS"] }', "out"),
        ("$ ", "./currently --status", "cmd"),
        ("→ ", "building AI tools that actually save people time ⚡", "out"),
        ("$ ", 'echo "$MOTTO"', "cmd"),
        ("→ ", "Ship fast. Learn faster.", "motto"),
    ]
    H = Y0 + len(lines) * LH + 50
    t, body, clips = 0.6, [], []
    for i, (pfx, txt, kind) in enumerate(lines):
        y = Y0 + i * LH
        full = len(pfx + txt) * 11.2 + 20
        dur = max(0.4, len(txt) * 0.035) if kind == "cmd" else 0.25
        clips.append(
            f'<clipPath id="c{i}"><rect x="{X0}" y="{y-24}" height="{LH}" width="0">'
            f'<animate attributeName="width" from="0" to="{full}" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
        )
        pcol = "#22d3ee" if pfx.strip() == "$" else "#a855f7"
        tcol = {"cmd": "#f5f3ff", "out": "#c4b5fd", "motto": "#f472b6"}[kind]
        weight = "700" if kind != "out" else "400"
        body.append(
            f'<g clip-path="url(#c{i})"><text x="{X0}" y="{y}" class="t">'
            f'<tspan fill="{pcol}" font-weight="700">{esc(pfx)}</tspan><tspan fill="{tcol}" font-weight="{weight}">{esc(txt)}</tspan></text></g>'
        )
        t += dur + (0.35 if kind == "cmd" else 0.12)
    cy = Y0 + len(lines) * LH
    write("terminal.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <style>.t {{ font: 17px {MONO}; white-space: pre; }} .ttl {{ font: 600 14px {MONO}; }}</style>
  {"".join(clips)}
  <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PINK}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="6s" repeatCount="indefinite"/>
  </linearGradient>
  <filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="0" stdDeviation="10" flood-color="{PURPLE}" flood-opacity="0.45"/></filter>
</defs>
<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="14" fill="#0b0816" stroke="url(#bd)" stroke-width="2" filter="url(#sh)"/>
<path d="M8 22 a14 14 0 0 1 14 -14 H{W-22} a14 14 0 0 1 14 14 V52 H8 Z" fill="#151026"/>
<circle cx="36" cy="30" r="7" fill="#ff5f56"/><circle cx="60" cy="30" r="7" fill="#ffbd2e"/><circle cx="84" cy="30" r="7" fill="#27c93f"/>
<text x="{W/2}" y="35" text-anchor="middle" class="ttl" fill="#8b7fb0">shashvat@dev: ~</text>
{"".join(body)}
<rect x="{X0}" y="{cy-18}" width="11" height="22" fill="{CYAN}" opacity="0">
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" begin="{t:.2f}s" repeatCount="indefinite"/>
</rect>
</svg>''')


# ---------------------------------------------------------------- STACK MARQUEE
STACK1 = [("Python", "#3776AB"), ("FastAPI", "#009688"), ("Node.js", "#5FA04E"), ("TypeScript", "#3178C6"),
          ("JavaScript", "#F7DF1E"), ("React", "#61DAFB"), ("Next.js", "#ffffff"), ("Tailwind", "#38BDF8")]
STACK2 = [("Flutter", "#02569B"), ("Dart", "#0175C2"), ("PostgreSQL", "#4169E1"), ("MongoDB", "#47A248"),
          ("Firebase", "#FFCA28"), ("Docker", "#2496ED"), ("LLMs / AI Agents", "#a855f7"), ("Selenium", "#43B02A"), ("Git", "#F05032")]


def stack():
    W, H = 1200, 170

    def row(items, y, direction, dur):
        x, pills = 0, []
        for name, col in items:
            w = len(name) * 10.5 + 56
            pills.append(
                f'<g transform="translate({x},{y})"><rect width="{w}" height="46" rx="23" fill="#120d22" stroke="{col}" stroke-opacity="0.8" stroke-width="1.5"/>'
                f'<circle cx="24" cy="23" r="6" fill="{col}"><animate attributeName="r" values="5;7;5" dur="2s" begin="-{random.uniform(0,2):.1f}s" repeatCount="indefinite"/></circle>'
                f'<text x="40" y="29" class="p">{esc(name)}</text></g>'
            )
            x += w + 18
        seq = "".join(pills)
        frm, to = (0, -x) if direction < 0 else (-x, 0)
        return (f'<g><animateTransform attributeName="transform" type="translate" from="{frm} 0" to="{to} 0" dur="{dur}s" repeatCount="indefinite"/>'
                f'{seq}<g transform="translate({x},0)">{seq}</g><g transform="translate({2*x},0)">{seq}</g></g>')

    write("stack.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <style>.p {{ font: 600 17px {SANS}; fill: #f5f3ff; }}</style>
  <linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset="0.12" stop-color="#fff"/><stop offset="0.88" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
  <mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
</defs>
<g mask="url(#m)">
{row(STACK1, 22, -1, 22)}
{row(STACK2, 98, 1, 26)}
</g>
</svg>''')


# ---------------------------------------------------------------- PROJECT CARDS
PROJECTS = [
    ("ai-social", "AI Social Media Manager", ["AI-powered SaaS to plan, generate", "and schedule social content."], ["Dart", "Flutter", "AI"], CYAN, PURPLE),
    ("erp", "Conversational ERP Engine", ["Talk to your ERP in plain language —", "a conversational integration layer."], ["JavaScript", "LLM", "ERP"], PURPLE, PINK),
    ("intraviewer", "Intraviewer", ["AI interviewer for practising", "and running interviews."], ["Python", "AI"], PINK, "#f97316"),
    ("zelo", "Zelo", ["TypeScript web app."], ["TypeScript"], "#3b82f6", CYAN),
    ("scrapers", "E-commerce Scrapers", ["Product & seller data extraction", "from e-commerce sites at scale."], ["Python", "Scraping"], "#f97316", PINK),
    ("tasks", "Task Manager + Work Logger", ["FastAPI task backend paired with", "a Flutter work-logging app."], ["FastAPI", "Flutter"], "#10b981", CYAN),
]


def card(i, slug, title, desc, tags, c1, c2):
    W, H = 580, 210
    tag_x, tags_svg = 28, []
    for t in tags:
        w = len(t) * 8.4 + 26
        tags_svg.append(f'<g transform="translate({tag_x},162)"><rect width="{w}" height="28" rx="14" fill="{c1}" fill-opacity="0.12" stroke="{c1}" stroke-opacity="0.6"/>'
                        f'<text x="{w/2}" y="19" text-anchor="middle" class="tag" fill="{c1}">{esc(t)}</text></g>')
        tag_x += w + 10
    desc_svg = "".join(f'<text x="28" y="{104 + j*24}" class="d">{esc(l)}</text>' for j, l in enumerate(desc))
    write(f"card-{slug}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <style>
    .ti {{ font: 800 25px {SANS}; }} .d {{ font: 15.5px {SANS}; fill: #c4b5fd; }}
    .tag {{ font: 600 13px {MONO}; }} .n {{ font: 900 92px {SANS}; }}
  </style>
  <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{c1}"/><stop offset="0.5" stop-color="#1e1535"/><stop offset="1" stop-color="{c2}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="5s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="tt" x1="0" x2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
  <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="glow" cx="1" cy="0" r="0.9"><stop offset="0" stop-color="{c2}" stop-opacity="0.35"/><stop offset="1" stop-color="{c2}" stop-opacity="0"/></radialGradient>
  <clipPath id="cl"><rect x="4" y="4" width="{W-8}" height="{H-8}" rx="16"/></clipPath>
</defs>
<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="16" fill="#0d0919"/>
<g clip-path="url(#cl)">
  <rect width="{W}" height="{H}" fill="url(#glow)"><animate attributeName="opacity" values="0.6;1;0.6" dur="4s" repeatCount="indefinite"/></rect>
  <text x="{W-24}" y="{H-24}" text-anchor="end" class="n" fill="{c1}" fill-opacity="0.07">0{i+1}</text>
  <rect x="-200" y="-20" width="140" height="{H+40}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-200;{W+200};{W+200}" keyTimes="0;0.4;1" dur="5s" begin="{i*0.6}s" repeatCount="indefinite"/>
  </rect>
</g>
<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="16" fill="none" stroke="url(#bd)" stroke-width="2.5"/>
<circle cx="34" cy="44" r="6" fill="{c1}"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="50" y="53" class="ti" fill="url(#tt)">{esc(title)}</text>
{desc_svg}
{"".join(tags_svg)}
<text x="{W-28}" y="52" text-anchor="end" font-size="20" fill="{c1}" font-family="{SANS}">↗</text>
</svg>''')


# ---------------------------------------------------------------- DIVIDER + HEADINGS
def divider():
    W = 1200
    write("divider.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="24" viewBox="0 0 {W} 24">
<defs>
  <linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{PURPLE}" stop-opacity="0"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></linearGradient>
  <radialGradient id="dot"><stop offset="0" stop-color="#fff"/><stop offset="0.3" stop-color="{PINK}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
</defs>
<rect y="11" width="{W}" height="2" fill="url(#l)"/>
<ellipse cy="12" rx="60" ry="8" fill="url(#dot)"><animate attributeName="cx" values="-60;{W+60}" dur="3.5s" repeatCount="indefinite"/></ellipse>
</svg>''')


def heading(slug, text):
    W = 1200
    write(f"h-{slug}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="70" viewBox="0 0 {W} 70">
<defs>
  <linearGradient id="g" x1="0" x2="1" spreadMethod="reflect">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PINK}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0;0 0" dur="5s" repeatCount="indefinite"/>
  </linearGradient>
  <filter id="gl"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<text x="600" y="46" text-anchor="middle" font-family="{SANS}" font-size="32" font-weight="800" letter-spacing="6" fill="url(#g)" filter="url(#gl)">{esc(text)}</text>
</svg>''')


# ---------------------------------------------------------------- FOOTER
def footer():
    W, H = 1200, 220

    def wave(y, amp, col, op, dur, rev):
        a = f"M0 {y} C300 {y-amp} 600 {y+amp} 900 {y} S1200 {y-amp} 1200 {y} V{H} H0Z"
        b = f"M0 {y} C300 {y+amp} 600 {y-amp} 900 {y} S1200 {y+amp} 1200 {y} V{H} H0Z"
        vals = f"{a};{b};{a}" if not rev else f"{b};{a};{b}"
        return f'<path fill="{col}" fill-opacity="{op}" d="{a}"><animate attributeName="d" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></path>'

    write("footer.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="g" x1="0" x2="1" spreadMethod="reflect">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PINK}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0;0 0" dur="5s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
{wave(120, 30, "#7c3aed", 0.35, 8, False)}
{wave(140, 25, PINK, 0.3, 10, True)}
{wave(160, 20, "#0e0a1f", 1, 7, False)}
<text x="600" y="60" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="800" fill="url(#g)">Thanks for dropping by — let's build something wild.</text>
<text x="600" y="200" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#a78bfa" letter-spacing="4">✦ SHASHVAT ✦</text>
</svg>''')


hero()
terminal()
stack()
for i, p in enumerate(PROJECTS):
    card(i, *p)
divider()
for slug, text in [("about", "// ABOUT ME"), ("stack", "// TECH ARSENAL"), ("projects", "// FEATURED BUILDS"),
                   ("stats", "// GITHUB POWER LEVEL"), ("snake", "// CONTRIBUTION SNAKE")]:
    heading(slug, text)
footer()
print("ok")
