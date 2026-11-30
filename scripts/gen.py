"""Generates every animated SVG in /assets (monochrome, design-engineer style).

Needs fonttools + brotli:  pip install fonttools brotli
Run:                        python3 scripts/gen.py
"""
import base64
import io
import os
import random
import re

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
VENDOR = os.path.join(HERE, "vendor")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ palette
BG, PANEL, LINE, LINE2 = "#0F0E0E", "#151414", "#272727", "#1f1f1f"
TXT, SOFT, MUTED, DIM = "#f5f5f5", "#d4d4d4", "#a3a3a3", "#737373"
GREEN = "#22c55e"
W = 880          # section width
FX = 24          # frame x inset
CX0, CX1 = 44, W - 44  # content x range

FONTS = {
    "IS": ("InstrumentSerif.ttf", "normal", "400"),
    "GS": ("Geist.ttf", "normal", "100 900"),
    "GM": ("GeistMono.ttf", "normal", "100 900"),
}
_ttf = {k: TTFont(os.path.join(VENDOR, "fonts", v[0])) for k, v in FONTS.items()}

SERIF = "IS, 'Instrument Serif', Georgia, serif"
SANS = "GS, Geist, Inter, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "GM, 'Geist Mono', SFMono-Regular, Menlo, Consolas, monospace"


def measure(text, key, size):
    f = _ttf[key]
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in text) * size / upm


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def font_css(svg):
    """Embed only the fonts used, subset to the characters used."""
    chars = set(re.sub(r"<[^>]+>", "", re.sub(r"<style>.*?</style>", "", svg, flags=re.S)))
    chars = "".join(sorted(chars | set(" "))).replace("&amp;", "&")
    chars += "&<>"
    css = []
    for key, (fn, style, weight) in FONTS.items():
        if f"{key}," not in svg:
            continue
        font = TTFont(os.path.join(VENDOR, "fonts", fn))
        opts = Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga"]
        sub = Subsetter(opts)
        sub.populate(text=chars)
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = "woff2"
        font.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css.append(f"@font-face{{font-family:{key};src:url(data:font/woff2;base64,{b64}) format('woff2');"
                   f"font-style:{style};font-weight:{weight};}}")
    return "".join(css)


def write(name, w, h, body, extra_css=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<style>__FONTS__{extra_css}</style>{body}</svg>')
    svg = svg.replace("__FONTS__", font_css(svg))
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)
    print(f"{name:28s} {len(svg)/1024:6.1f} KB")


def frame(w, h, top=True, bottom=True):
    """The dashed 'blueprint' frame from the reference look."""
    d = 'stroke="%s" stroke-dasharray="4 4" stroke-width="1"' % LINE
    s = f'<rect width="{w}" height="{h}" fill="{BG}"/>'
    s += f'<line x1="{FX+.5}" y1="0" x2="{FX+.5}" y2="{h}" {d}/><line x1="{w-FX-.5}" y1="0" x2="{w-FX-.5}" y2="{h}" {d}/>'
    if top:
        s += f'<line x1="0" y1=".5" x2="{w}" y2=".5" {d}/>'
    if bottom:
        s += f'<line x1="0" y1="{h-.5}" x2="{w}" y2="{h-.5}" {d}/>'
    return s


def hline(y, w=W):
    return f'<line x1="0" y1="{y+.5}" x2="{w}" y2="{y+.5}" stroke="{LINE}" stroke-dasharray="4 4"/>'


def rise(delay, dy=10, dur=0.7):
    """Motion-style fade-up entrance. Wrap content in <g opacity="0">…</g>."""
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{delay}s" dur="{dur}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" begin="{delay}s" dur="{dur}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/>')


def g_rise(delay, inner, dy=10):
    return f'<g opacity="0">{rise(delay, dy)}{inner}</g>'


def icon(slug, x, y, size, color):
    raw = open(os.path.join(VENDOR, "icons", f"{slug}.svg")).read()
    d = re.search(r'<path d="([^"]+)"', raw).group(1)
    return f'<path transform="translate({x},{y}) scale({size/24})" d="{d}" fill="{color}"/>'


def heading(text, x, y, size=32):
    return f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" fill="{TXT}">{esc(text)}</text>'


# ================================================================== HEADER
def header():
    H = 440
    b = frame(W, H)
    # nav
    b += g_rise(0, heading("Shashvat", CX0, 37, 30))
    items = [("Home", True), ("Projects", False), ("Stack", False), ("Activity", False)]
    x = W - 92
    nav = ""
    for name, active in reversed(items):
        wd = measure(name, "GS", 14)
        x -= wd
        col, wt = (TXT, 600) if active else (MUTED, 400)
        nav += f'<text x="{x:.1f}" y="33" font-family="{SANS}" font-size="14" font-weight="{wt}" fill="{col}">{name}</text>'
        if active:
            nav += f'<circle cx="{x+wd/2:.1f}" cy="42" r="2" fill="{TXT}"/>'
        x -= 22
    sun = f'<g transform="translate({W-62},28)"><circle r="4" fill="none" stroke="{TXT}" stroke-width="1.6"/>'
    sun += "".join(f'<line x1="0" y1="-7" x2="0" y2="-9" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" transform="rotate({a})"/>' for a in range(0, 360, 45))
    sun += f'<animateTransform attributeName="transform" type="rotate" additive="sum" from="0" to="360" dur="18s" repeatCount="indefinite"/></g>'
    b += g_rise(0.1, nav + sun)
    b += hline(56)

    # banner: contribution-grid wave
    bx, by, bw, bh = FX + 8, 64, W - 2 * FX - 16, 200
    cell, gap = 12, 4
    cols, rows = (bw - 16) // (cell + gap), (bh - 16) // (cell + gap)
    ox = bx + (bw - (cols * (cell + gap) - gap)) / 2
    oy = by + (bh - (rows * (cell + gap) - gap)) / 2
    levels = ["#1c1c1c", "#2e2e2e", "#4d4d4d", "#8a8a8a", "#e5e5e5"]
    cells = ""
    for r in range(rows):
        for c in range(cols):
            lvl = random.choices(range(5), weights=[34, 26, 20, 13, 7])[0]
            phase = -((c * 0.09 + r * 0.06) % 5.4)
            cells += (f'<rect x="{ox + c*(cell+gap):.1f}" y="{oy + r*(cell+gap):.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{levels[lvl]}">'
                      f'<animate attributeName="opacity" values=".35;1;.35" dur="5.4s" begin="{phase:.2f}s" repeatCount="indefinite"/></rect>')
    b += f'''<defs>
      <clipPath id="bc"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8"/></clipPath>
      <filter id="soft" x="-50%" y="-80%" width="200%" height="260%"><feGaussianBlur stdDeviation="22"/></filter>
      <radialGradient id="vg" cx=".5" cy=".5" r=".75"><stop offset=".35" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}" stop-opacity=".95"/></radialGradient>
      <linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    </defs>'''
    b += g_rise(0.15, f'''<g clip-path="url(#bc)">
      <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#111010"/>{cells}
      <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="url(#vg)"/>
      <rect x="{bx-260}" y="{by}" width="240" height="{bh}" fill="url(#sweep)">
        <animate attributeName="x" values="{bx-260};{bx+bw+20};{bx+bw+20}" keyTimes="0;.45;1" dur="7s" repeatCount="indefinite"/></rect>
      <ellipse cx="{W/2}" cy="{by+bh/2}" rx="230" ry="52" fill="{BG}" opacity=".92" filter="url(#soft)"/>
      <text x="{W/2}" y="{by+bh/2+14}" text-anchor="middle" font-family="{SERIF}" font-size="46" fill="{TXT}">ship. learn. <tspan font-style="italic">repeat.</tspan></text>
      <text x="{bx+16}" y="{by+bh-16}" font-family="{MONO}" font-size="11" fill="{DIM}">~/shashvat $ git commit -m "one more thing"</text>
      <rect x="{bx+16+measure('~/shashvat $ git commit -m &quot;one more thing&quot;'.replace('&quot;','"'), 'GM', 11)+4:.1f}" y="{by+bh-26}" width="6" height="12" fill="{MUTED}">
        <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect>
    </g>
    <rect x="{bx+.5}" y="{by+.5}" width="{bw-1}" height="{bh-1}" rx="8" fill="none" stroke="{LINE}"/>''', dy=6)
    b += hline(272)

    # profile row
    ax, ay, asz = CX0, 292, 104
    pattern = ["11111", "10101", "01010", "00000", "00100"]
    pc = (asz - 24) / 5
    px = "".join(f'<rect x="{ax+12+c*pc:.1f}" y="{ay+12+r*pc:.1f}" width="{pc+.4:.1f}" height="{pc+.4:.1f}" fill="#0F0E0E"/>'
                 for r, row in enumerate(pattern) for c, v in enumerate(row) if v == "1")
    avatar = (f'<rect x="{ax-3}" y="{ay-3}" width="{asz+6}" height="{asz+6}" rx="14" fill="none" stroke="#3a3a3a"/>'
              f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="11" fill="#f2f2f2"/>{px}')
    nx = ax + asz + 24
    half = (f'<g transform="translate({nx+6},{ay+10})"><circle r="5.5" fill="none" stroke="{TXT}" stroke-width="1.3"/>'
            f'<path d="M0 -5.5 A5.5 5.5 0 0 1 0 5.5Z" fill="{TXT}"/>'
            f'<animateTransform attributeName="transform" type="rotate" additive="sum" from="0" to="360" dur="10s" repeatCount="indefinite"/></g>')
    info = (half + heading("Shashvat", nx, ay + 56, 44)
            + f'<text x="{nx}" y="{ay+84}" font-family="{SANS}" font-size="18" font-weight="500" letter-spacing=".6" fill="{MUTED}">Full-Stack &amp; AI Engineer.</text>'
            + f'<text x="{nx}" y="{ay+104}" font-family="{MONO}" font-size="11.5" fill="{DIM}">python · fastapi · next.js · flutter · llm agents</text>')
    status_txt = "open to build"
    sw = measure(status_txt, "GS", 12.5)
    status = (f'<circle cx="{CX1-sw-14}" cy="{ay+6}" r="3.5" fill="{GREEN}"/>'
              f'<circle cx="{CX1-sw-14}" cy="{ay+6}" r="3.5" fill="none" stroke="{GREEN}">'
              f'<animate attributeName="r" values="3.5;9" dur="1.8s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values=".8;0" dur="1.8s" repeatCount="indefinite"/></circle>'
              f'<text x="{CX1}" y="{ay+10}" text-anchor="end" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{status_txt}</text>')
    b += g_rise(0.35, avatar) + g_rise(0.5, info) + g_rise(0.7, status)
    write("header.svg", W, H, b)


# ================================================================== ABOUT
ABOUT = [
    [[("I'm a ", 0), ("Full-Stack & AI Engineer", 1), (" who loves turning messy ideas into clean,", 0)],
     [("shipped products.", 0)]],
    [[("I build with ", 0), ("Python, FastAPI, Next.js, Flutter", 1), (" — APIs, scrapers, mobile apps", 0)],
     [("and full SaaS products, end to end.", 0)]],
    [[("Currently deep into ", 0), ("AI agents & automation", 1), (", building tools that actually save", 0)],
     [("people time.", 0)]],
]


def about():
    y, LH = 104, 25
    body = ""
    for i, para in enumerate(ABOUT):
        g = f'<circle cx="{CX0+4}" cy="{y-5}" r="2.2" fill="{DIM}"/>'
        for j, line in enumerate(para):
            spans = ""
            for txt, strong in line:
                if strong:
                    spans += f'<tspan font-weight="650" fill="{TXT}" text-decoration="underline">{esc(txt)}</tspan>'
                else:
                    spans += esc(txt)
            g += f'<text x="{CX0+18}" y="{y + j*LH}" font-family="{SANS}" font-size="15.5" fill="{SOFT}">{spans}</text>'
        body += g_rise(0.2 + i * 0.18, g)
        y += len(para) * LH + 18
    H = y + 10
    b = frame(W, H) + g_rise(0, heading("About", CX0, 46)) + hline(66) + body
    write("about.svg", W, H, b)


# ================================================================== SECTION HEADINGS
def section_heading(slug, title, right=None, note=None):
    H = 72
    b = frame(W, H) + g_rise(0, heading(title, CX0, 48))
    if note:
        tw = measure(title, "IS", 32)
        b += f'<text x="{CX0+tw+12:.1f}" y="47" font-family="{MONO}" font-size="11" fill="{DIM}">{esc(note)}</text>'
    if right:
        b += g_rise(0.15, f'<text x="{CX1}" y="45" text-anchor="end" font-family="{SANS}" font-size="13.5" fill="{MUTED}">{esc(right)}</text>')
    write(f"h-{slug}.svg", W, H, b)


# ================================================================== PROJECT CARDS
CW, CH = 430, 318
PX, PY, PW, PH = 14, 14, CW - 28, 160


def prev_social():
    s = ""
    colw = (PW - 40) / 3
    for c in range(3):
        tiles = ""
        for k in range(6):
            ty = k * 74
            tiles += (f'<g transform="translate(0,{ty})"><rect width="{colw:.1f}" height="64" rx="7" fill="#1d1d1d" stroke="#2a2a2a"/>'
                      f'<circle cx="16" cy="16" r="7" fill="#3d3d3d"/><rect x="28" y="12" width="{colw*0.45:.0f}" height="7" rx="3" fill="#3d3d3d"/>'
                      f'<rect x="10" y="32" width="{colw-20:.0f}" height="5" rx="2.5" fill="#2e2e2e"/><rect x="10" y="43" width="{colw*0.55:.0f}" height="5" rx="2.5" fill="#2e2e2e"/>'
                      f'<path transform="translate({colw-22:.0f},45) scale(.5)" d="M12 21s-7-4.6-9.5-8.6C.5 9 2.3 5 6 5c2.2 0 3.6 1.3 4.5 2.6l1.5 2 1.5-2C14.4 6.3 15.8 5 18 5c3.7 0 5.5 4 3.5 7.4C19 16.4 12 21 12 21z" fill="{"#e5e5e5" if (k+c) % 3 == 0 else "#3d3d3d"}"/></g>')
        d = 9 + c * 2
        dirn = ("0 0", "0 -444") if c != 1 else ("0 -444", "0 0")
        s += (f'<g transform="translate({16 + c*(colw+4):.1f},0)"><g>'
              f'<animateTransform attributeName="transform" type="translate" from="{dirn[0]}" to="{dirn[1]}" dur="{d}s" repeatCount="indefinite"/>'
              f'{tiles}<g transform="translate(0,444)">{tiles}</g></g></g>')
    return s


def prev_erp():
    msgs = [("l", "show unpaid invoices from march"), ("r", "Found 12 invoices · 4.2L due"),
            ("l", "draft reminders for all of them"), ("r", "Done — 12 emails queued")]
    s, y = "", 22
    T = 8.0
    for i, (side, txt) in enumerate(msgs):
        tw = measure(txt, "GS", 12) + 26
        x = 18 if side == "l" else PW - 18 - tw
        fill, col = ("#222", SOFT) if side == "l" else ("#ededed", "#111")
        t0 = 0.08 + i * 0.18
        s += (f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t0:.2f};{t0+.04:.2f};.92;1" dur="{T}s" repeatCount="indefinite"/>'
              f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="26" rx="13" fill="{fill}"/>'
              f'<text x="{x+13:.1f}" y="{y+17}" font-family="{SANS}" font-size="12" fill="{col}">{esc(txt)}</text></g>')
        y += 32
    return s


def prev_intra():
    bars, n = "", 46
    bw = (PW - 60) / n
    for i in range(n):
        x = 30 + i * bw
        hs = [random.uniform(4, 52) * (1 - abs(i - n / 2) / (n * 0.75)) for _ in range(4)]
        vals = ";".join(f"{h:.0f}" for h in hs + hs[:1])
        ys = ";".join(f"{PH/2+6 - h/2:.0f}" for h in hs + hs[:1])
        bars += (f'<rect x="{x:.1f}" width="{bw*0.55:.1f}" rx="1.5" fill="{SOFT if abs(i-n/2) < 8 else "#4d4d4d"}">'
                 f'<animate attributeName="height" values="{vals}" dur="1.6s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{ys}" dur="1.6s" repeatCount="indefinite"/></rect>')
    top = (f'<circle cx="24" cy="22" r="4" fill="#ef4444"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></circle>'
           f'<text x="34" y="26" font-family="{MONO}" font-size="10.5" fill="{MUTED}">REC 00:42</text>'
           f'<text x="{PW/2}" y="{PH-18}" text-anchor="middle" font-family="{SERIF}" font-size="17" font-style="italic" fill="{SOFT}">“Walk me through a system you designed.”</text>')
    return bars + top


def prev_zelo():
    s = (f'<rect x="0" y="0" width="{PW}" height="26" fill="#1b1b1b"/>'
         + "".join(f'<circle cx="{14+i*12}" cy="13" r="3.5" fill="#3a3a3a"/>' for i in range(3))
         + f'<rect x="{PW/2-70}" y="6" width="140" height="14" rx="7" fill="#262626"/>'
         + f'<text x="{PW/2}" y="16.5" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{DIM}">zelo.app</text>')
    blocks = [(18, 40, 140, 14), (18, 62, 220, 8), (18, 76, 180, 8), (18, 98, 70, 22),
              (96, 98, 70, 22), (250, 40, PW - 268, 98)]
    for x, y, w, h in blocks:
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#242424"/>'
    s += (f'<rect x="{PW-250}" y="120" width="0" height="0"/>'
          f'<g><rect x="-120" y="26" width="100" height="{PH-26}" fill="url(#shimmer)" transform="skewX(-15)">'
          f'<animate attributeName="x" values="-140;{PW+60}" dur="2.2s" repeatCount="indefinite"/></rect></g>')
    return s


def prev_scrape():
    rows, s = 7, ""
    cols = [(18, 110), (138, 70), (218, 90), (318, PW - 336)]
    T = 3.5
    for r in range(rows):
        y = 18 + r * 19
        t = r / rows
        for x, w in cols:
            s += (f'<rect x="{x}" y="{y}" width="{w}" height="11" rx="3" fill="#2a2a2a">'
                  f'<animate attributeName="fill" values="#2a2a2a;#2a2a2a;#d4d4d4;#5a5a5a;#2a2a2a" keyTimes="0;{max(t-.001,0):.3f};{t+.04:.3f};{min(t+.2,.98):.3f};1" dur="{T}s" repeatCount="indefinite"/></rect>')
    s += (f'<rect x="10" y="12" width="{PW-20}" height="1.5" fill="{TXT}">'
          f'<animate attributeName="y" values="12;{18+rows*19};12" keyTimes="0;.97;1" dur="{T}s" repeatCount="indefinite"/></rect>')
    return s


def prev_tasks():
    items = ["Design REST endpoints", "JWT auth + refresh", "Log today's work", "Ship v1"]
    s, T = "", 6.0
    for i, it in enumerate(items):
        y = 26 + i * 30
        t0 = 0.1 + i * 0.17
        tw = measure(it, "GS", 13)
        kt = f"0;{t0:.2f};{t0+.03:.2f};.93;1"
        s += (f'<rect x="22" y="{y-12}" width="16" height="16" rx="4" fill="none" stroke="#4d4d4d"/>'
              f'<rect x="22" y="{y-12}" width="16" height="16" rx="4" fill="{TXT}" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/></rect>'
              f'<path d="M26 {y-4} l3 3 l6 -6" fill="none" stroke="#111" stroke-width="2" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/></path>'
              f'<text x="50" y="{y+1}" font-family="{SANS}" font-size="13" fill="{SOFT}">{esc(it)}'
              f'<animate attributeName="fill" values="{SOFT};{SOFT};{DIM};{DIM};{SOFT}" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/></text>'
              f'<rect x="50" y="{y-4}" width="0" height="1.3" fill="{DIM}"><animate attributeName="width" values="0;0;{tw:.0f};{tw:.0f};0" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/></rect>')
    pct = (f'<text x="{PW-20}" y="26" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{DIM}">sprint · today</text>')
    return s + pct


PROJECTS = [
    ("ai-social", "AI Social Media Manager", "AI-powered social media SaaS.",
     ["Plan, generate and schedule content across", "platforms — with AI doing the heavy lifting."],
     ["Flutter", "Dart", "AI"], "Dart", prev_social),
    ("erp", "Conversational ERP Engine", "Talk to your ERP in plain English.",
     ["A conversational layer that turns natural-language", "requests into real ERP queries and actions."],
     ["JavaScript", "LLM", "ERP"], "JavaScript", prev_erp),
    ("intraviewer", "Intraviewer", "AI interviewer.",
     ["Practice or run interviews with an AI that asks,", "listens and follows up like a real interviewer."],
     ["Python", "AI", "Voice"], "Python", prev_intra),
    ("zelo", "Zelo", "TypeScript web app.",
     ["A modern web app built with TypeScript —", "fast, typed and production-minded."],
     ["TypeScript"], "TypeScript", prev_zelo),
    ("scrapers", "E-commerce Scrapers", "Product & seller data extraction.",
     ["Scrapers that pull product and seller data from", "e-commerce sites into clean, usable datasets."],
     ["Python", "Scraping"], "Python", prev_scrape),
    ("tasks", "Task Manager + Work Logger", "FastAPI backend + Flutter app.",
     ["A FastAPI task-management API paired with a", "Flutter app to log daily work."],
     ["FastAPI", "Flutter", "Dart"], "Python", prev_tasks),
]


def card(i, slug, title, sub, desc, tags, lang, preview):
    b = f'<rect width="{CW}" height="{CH}" fill="{BG}"/>'
    b += f'<rect x=".5" y=".5" width="{CW-1}" height="{CH-1}" rx="12" fill="{BG}" stroke="{LINE}" stroke-dasharray="4 4"/>'
    b += f'''<defs><clipPath id="pc"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="9"/></clipPath>
      <linearGradient id="shimmer" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <linearGradient id="fadeb" x1="0" y1="0" x2="0" y2="1"><stop offset=".7" stop-color="{PANEL}" stop-opacity="0"/><stop offset="1" stop-color="{PANEL}" stop-opacity=".9"/></linearGradient></defs>'''
    b += (f'<g clip-path="url(#pc)"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="{PANEL}"/>'
          f'<g transform="translate({PX},{PY})">{preview()}</g>'
          f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#fadeb)"/></g>'
          f'<rect x="{PX+.5}" y="{PY+.5}" width="{PW-1}" height="{PH-1}" rx="9" fill="none" stroke="#262626"/>')
    ty = PY + PH + 30
    lw = measure(lang, "GS", 12)
    info = (f'<text x="{PX+2}" y="{ty}" font-family="{SANS}" font-size="18" font-weight="600" fill="{TXT}">{esc(title)}</text>'
            f'<circle cx="{CW-PX-lw-12:.1f}" cy="{ty-5}" r="3" fill="{GREEN}"/>'
            f'<text x="{CW-PX-2}" y="{ty-1}" text-anchor="end" font-family="{SANS}" font-size="12" fill="{GREEN}">{esc(lang)}</text>'
            f'<text x="{PX+2}" y="{ty+19}" font-family="{SANS}" font-size="12" fill="{DIM}">{esc(sub)}</text>')
    info += "".join(f'<text x="{PX+2}" y="{ty+44+k*18}" font-family="{SANS}" font-size="13" fill="{MUTED}">{esc(l)}</text>' for k, l in enumerate(desc))
    tx, cy = PX + 2, CH - 36
    chips = ""
    for t in tags:
        w = measure(t, "GS", 11.5) + 16
        chips += (f'<rect x="{tx:.1f}" y="{cy}" width="{w:.1f}" height="22" rx="5" fill="#1a1a1a" stroke="#2b2b2b"/>'
                  f'<text x="{tx+8:.1f}" y="{cy+15}" font-family="{SANS}" font-size="11.5" fill="{SOFT}">{esc(t)}</text>')
        tx += w + 6
    gh = icon("github", CW - PX - 20, cy + 2, 18, DIM)
    arrow = f'<text x="{CW-PX-30}" y="{cy+17}" text-anchor="end" font-family="{SANS}" font-size="14" fill="{DIM}">↗</text>'
    b += g_rise(0.1 + (i % 2) * 0.12, info + chips + gh + arrow, dy=8)
    write(f"card-{slug}.svg", CW, CH, b)


# ================================================================== TECH STACK
CATS = ["All", "Frontend", "Backend", "AI & Data", "Tools"]
STACK = [
    ("python", "Python", "BA"), ("fastapi", "FastAPI", "B"), ("nodedotjs", "Node.js", "B"),
    ("typescript", "TypeScript", "F"), ("javascript", "JavaScript", "F"), ("react", "React", "F"),
    ("nextdotjs", "Next.js", "F"), ("tailwindcss", "Tailwind CSS", "F"), ("flutter", "Flutter", "F"),
    ("dart", "Dart", "F"), ("postgresql", "PostgreSQL", "B"), ("mongodb", "MongoDB", "B"),
    ("firebase", "Firebase", "B"), ("openai", "LLM APIs", "A"), (None, "AI Agents", "A"),
    ("selenium", "Selenium", "A"), (None, "Web Scraping", "A"), ("docker", "Docker", "T"),
    ("git", "Git", "T"), ("github", "GitHub", "T"), ("vercel", "Vercel", "T"), ("linux", "Linux", "T"),
]
CATKEY = {"Frontend": "F", "Backend": "B", "AI & Data": "A", "Tools": "T"}
SPARK = "M12 0l2.6 8.2L23 11l-8.4 2.8L12 22l-2.6-8.2L1 11l8.4-2.8z"


def stack():
    STEP, T = 2.6, 2.6 * len(CATS)
    kt = ";".join(f"{i/len(CATS):.4f}" for i in range(len(CATS))) + ";1"

    # filter tabs (right side of heading)
    tabs, tab_pos = "", []
    x = CX1
    for c in reversed(CATS):
        w = measure(c, "GS", 12.5) + 20
        x -= w
        tab_pos.insert(0, (x, w))
        x -= 4
    pill_x = ";".join(f"{p[0]:.1f}" for p in tab_pos) + f";{tab_pos[0][0]:.1f}"
    pill_w = ";".join(f"{p[1]:.1f}" for p in tab_pos) + f";{tab_pos[0][1]:.1f}"
    tabs += (f'<rect y="28" height="26" rx="6" fill="#1f1f1f" stroke="#333" x="{tab_pos[0][0]:.1f}" width="{tab_pos[0][1]:.1f}">'
             f'<animate attributeName="x" values="{pill_x}" keyTimes="{kt}" dur="{T}s" calcMode="spline" keySplines="{";".join([".4 0 .2 1"]*len(CATS))}" repeatCount="indefinite"/>'
             f'<animate attributeName="width" values="{pill_w}" keyTimes="{kt}" dur="{T}s" calcMode="spline" keySplines="{";".join([".4 0 .2 1"]*len(CATS))}" repeatCount="indefinite"/></rect>')
    for k, (c, (px, pw)) in enumerate(zip(CATS, tab_pos)):
        vals = ";".join(TXT if j == k else DIM for j in range(len(CATS))) + f";{TXT if k == 0 else DIM}"
        tabs += (f'<text x="{px+pw/2:.1f}" y="45.5" text-anchor="middle" font-family="{SANS}" font-size="12.5" font-weight="500" fill="{DIM}">{esc(c)}'
                 f'<animate attributeName="fill" values="{vals}" keyTimes="{kt}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/></text>')

    # chips
    x, y, chips = CX0, 96, ""
    for n, (slug, label, cats) in enumerate(STACK):
        w = measure(label, "GS", 13) + 44
        if x + w > CX1:
            x, y = CX0, y + 40
        ops = ";".join("1" if (c == "All" or CATKEY[c] in cats) else ".18" for c in CATS) + ";1"
        ic = icon(slug, x + 11, y + 8, 15, MUTED) if slug else f'<path transform="translate({x+11},{y+8}) scale({15/24})" d="{SPARK}" fill="{MUTED}"/>'
        chips += (f'<g opacity="0">{rise(0.15 + n*0.035, 6, 0.5)}<g>'
                  f'<animate attributeName="opacity" values="{ops}" keyTimes="{kt}" dur="{T}s" calcMode="spline" keySplines="{";".join([".4 0 .2 1"]*len(CATS))}" repeatCount="indefinite"/>'
                  f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="31" rx="7" fill="#161515" stroke="#2a2a2a"/>{ic}'
                  f'<text x="{x+33:.1f}" y="{y+20.5}" font-family="{SANS}" font-size="13" fill="{SOFT}">{esc(label)}</text></g></g>')
        x += w + 8
    H = y + 60
    tw = measure("Tech Stack", "IS", 32)
    b = (frame(W, H) + g_rise(0, heading("Tech Stack", CX0, 48))
         + f'<text x="{CX0+tw+12:.1f}" y="47" font-family="{MONO}" font-size="11" fill="{DIM}">( always shipping )</text>'
         + g_rise(0.1, tabs) + hline(70) + chips)
    write("stack.svg", W, H, b)


# ================================================================== FOOTER
def footer():
    H = 330
    b = frame(W, H)
    b += g_rise(0, heading("Scrolled Too Far", CX0, 62, 40))
    b += g_rise(0.12, f'<text x="{CX0}" y="96" font-family="{SANS}" font-size="15" fill="{MUTED}">If you\'ve read this far, you might be interested in what I build.</text>')
    bw = measure("Let's Talk", "GS", 14) + 76
    btn = (f'<rect x="{CX0}" y="120" width="{bw:.0f}" height="40" rx="20" fill="none" stroke="#e5e5e5">'
           f'<animate attributeName="stroke-opacity" values=".6;0" dur="2s" repeatCount="indefinite"/>'
           f'<animate attributeName="x" values="{CX0};{CX0-6}" dur="2s" repeatCount="indefinite"/><animate attributeName="y" values="120;114" dur="2s" repeatCount="indefinite"/>'
           f'<animate attributeName="width" values="{bw:.0f};{bw+12:.0f}" dur="2s" repeatCount="indefinite"/><animate attributeName="height" values="40;52" dur="2s" repeatCount="indefinite"/>'
           f'<animate attributeName="rx" values="20;26" dur="2s" repeatCount="indefinite"/></rect>'
           f'<rect x="{CX0}" y="120" width="{bw:.0f}" height="40" rx="20" fill="{TXT}"/>'
           f'<text x="{CX0+22}" y="145" font-family="{SANS}" font-size="14" font-weight="600" fill="#0F0E0E">Let\'s Talk</text>'
           f'<text x="{CX0+bw-22:.0f}" y="145.5" text-anchor="end" font-family="{SANS}" font-size="14" fill="#0F0E0E">→</text>')
    b += g_rise(0.24, btn)
    b += hline(194)
    b += g_rise(0.36, f'<text x="{W/2}" y="240" text-anchor="middle" font-family="{SERIF}" font-size="24" font-style="italic" fill="{SOFT}">“Ship it first. Make it beautiful after.”</text>')
    b += hline(272)
    b += (f'<text x="{CX0}" y="306" font-family="{SANS}" font-size="12.5" fill="{DIM}">Designed &amp; Developed by <tspan fill="{SOFT}">Shashvat</tspan></text>'
          f'<text x="{CX1}" y="306" text-anchor="end" font-family="{SANS}" font-size="12.5" fill="{DIM}">© 2026 · built with SVG + SMIL</text>')
    write("footer.svg", W, H, b)


if __name__ == "__main__":
    for f in os.listdir(OUT):
        if f.endswith(".svg"):
            os.remove(os.path.join(OUT, f))
    header()
    about()
    section_heading("projects", "Projects", right="View all ↗")
    section_heading("activity", "GitHub Activity", note="( updates every 12h )")
    section_heading("stats", "Numbers", note="( live )")
    stack()
    for i, p in enumerate(PROJECTS):
        card(i, *p)
    footer()
