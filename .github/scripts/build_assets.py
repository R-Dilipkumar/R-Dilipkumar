"""Builds the terminal-style profile banner, section headers and project cards
(dark + light) into assets/.

Edit the data below, then run:
    python .github/scripts/build_assets.py

Motion is plain CSS inside each SVG, which GitHub plays in <img> tags.
Visitors whose system asks for reduced motion lose only the sweeping scanlines.
"""

import os
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "live")

SANS = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"
CW = 0.602  # monospace character width, in em

THEMES = {
    "dark": {
        "bg": "#0b0f17", "panel": "#0d1117", "raise": "#111722", "border": "#1f2937",
        "grid": "#141b26", "text": "#e6edf3", "body": "#c9d1d9", "muted": "#7d8590",
        "cyan": "#22d3ee", "pink": "#f472b6", "amber": "#fbbf24", "green": "#4ade80",
    },
    "light": {
        "bg": "#f6f8fa", "panel": "#ffffff", "raise": "#f6f8fa", "border": "#d1d9e0",
        "grid": "#e8ecf0", "text": "#1f2328", "body": "#30363d", "muted": "#59636e",
        "cyan": "#0e7490", "pink": "#be185d", "amber": "#b45309", "green": "#15803d",
    },
}

FLAGSHIP = {
    "slug": "rodeai", "num": "01", "label": "FLAGSHIP // ON-DEVICE AGENT",
    "title": "Rodeai", "repo": "offline-android-harness", "accent": "cyan",
    "lines": [
        "An offline AI agent for Android that makes its own tools. Ask for something",
        "none of its 10 building blocks covers and it works the steps out on your phone,",
        "then saves what worked as a new tool.",
    ],
    "kicker": "No cloud, no API keys, no root.",
    "tags": ["Kotlin", "Jetpack Compose", "llama.cpp", "Gemma 4", "any GGUF", "Shizuku"],
}

PROJECTS = [
    {
        "slug": "livesub", "num": "02", "label": "LIVE SUBTITLES", "title": "LiveSub",
        "repo": "LiveSub-Offline-Translator", "accent": "pink",
        "lines": ["Live subtitles and translation over any", "Android app, in a floating overlay.",
                  "Speech and translation stay on the phone."],
        "tags": ["Sherpa-ONNX", "ML Kit", "Compose"],
    },
    {
        "slug": "reel-captions", "num": "03", "label": "AUTO CAPTIONS", "title": "Offline Reel Captions",
        "repo": "offline-reel-captions", "accent": "amber",
        "lines": ["Burns captions into Reels and Shorts.", "Tamil, Tanglish, Telugu, Kannada, Malayalam,",
                  "Hindi and English. No upload, no account."],
        "tags": ["Whisper", "IndicTrans2", "Sherpa-ONNX"],
    },
    {
        "slug": "artisan", "num": "04", "label": "PHOTO EDITOR", "title": "Artisan NPR Studio",
        "repo": "photo-art-filters-android", "accent": "green",
        "lines": ["1,011 film and digicam looks plus 134", "art styles (sketch, oil, watercolor, comic)",
                  "written as OpenGL shaders. Fully offline."],
        "tags": ["OpenGL ES 3.0", "GLSL", "Kotlin"],
    },
    {
        "slug": "wallpaper", "num": "05", "label": "LIVE WALLPAPER", "title": "Live Wallpaper Maker",
        "repo": "live-wallpaper-maker-android", "accent": "cyan",
        "lines": ["Layer videos, GIFs, photos, particles", "and text, add tilt and swipe parallax",
                  "and 3D scene transitions."],
        "tags": ["OpenGL ES", "MediaCodec", "Compose"],
    },
]

HEADERS = [
    ("apps", "ls -la ./offline-android-apps", "01 – 05", "cyan"),
    ("skills", "cat ./agent-skills/INDEX.md", "CLAUDE / CODEX / OPENCODE", "green"),
    ("tools", "ls -la ./small-tools", "ANDROID / WINDOWS / CHROME", "amber"),
    ("stack", "neofetch --stack", "SYSTEM STATUS", "pink"),
]

# Reduced motion stops only things that travel across the screen (scanline,
# sweeps). Blinking cursors, pulsing LEDs and typing stay on for everyone.
REDUCED = "@media (prefers-reduced-motion: reduce) { .scan, .sweep { animation: none !important; opacity: 0; } }"


def mono_w(text, size):
    return len(text) * size * CW


def corners(x, y, w, h, color, n=12, sw=2):
    """HUD corner brackets."""
    p = []
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        p.append(f"M{cx} {cy + dy * n}V{cy}H{cx + dx * n}")
    return f'<path d="{" ".join(p)}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def chips(tags, x, y, c, size=12, max_x=None):
    out, cx = [], x
    for t in tags:
        w = mono_w(t, size) + 20
        if max_x and cx + w > max_x:
            break
        out.append(
            f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="24" rx="3" fill="{c["raise"]}" stroke="{c["border"]}"/>'
            f'<text x="{cx + w / 2:.1f}" y="{y + 16.5}" text-anchor="middle" fill="{c["muted"]}" '
            f'font-family="{MONO}" font-size="{size}">{escape(t)}</text>'
        )
        cx += w + 8
    return "\n  ".join(out)


def typed(cid, text, x, y, size, fill, start, dur, c, weight="400", cursor=False, cursor_color=None):
    """Monospace text revealed character by character by a sliding cover."""
    w = mono_w(text, size)
    n = max(len(text), 1)
    h = size * 1.35
    top = y - size * 1.05
    cur = ""
    if cursor:
        cur = (f'<g class="{cid}-blink"><rect x="{x + size * 0.12:.1f}" y="{top + 2:.1f}" width="{size * 0.5:.1f}" '
               f'height="{size * 1.05:.1f}" fill="{cursor_color or c["cyan"]}"/></g>')
    css = (
        f"@keyframes {cid}-type {{ from {{ transform: translateX(0); }} to {{ transform: translateX({w:.1f}px); }} }}\n"
        f"    .{cid}-cover {{ transform: translateX({w:.1f}px); animation: {cid}-type {dur}s steps({n}, end) {start}s both; }}\n"
        f"    .{cid}-blink {{ animation: blink 1s step-end infinite; }}"
    )
    svg = (
        f'<text x="{x}" y="{y}" fill="{fill}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
        f'textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(text)}</text>\n'
        f'  <g class="{cid}-cover"><rect x="{x - 1}" y="{top:.1f}" width="{w + 4:.1f}" height="{h:.1f}" fill="{c["_cover"]}"/>{cur}</g>'
    )
    return svg, css


def banner(c):
    W, H = 840, 300
    c = dict(c, _cover=c["panel"])
    css = [
        "@keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }",
        "@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.25; } }",
        "@keyframes scan { from { transform: translateY(-60px); } to { transform: translateY(320px); } }",
        "@keyframes fadein { from { opacity: 0; } to { opacity: 1; } }",
        ".pulse { animation: pulse 2s ease-in-out infinite; }",
        ".scan { animation: scan 7s linear infinite; }",
    ]
    parts = []

    s, k = typed("who", "$ whoami", 40, 92, 15, c["green"], 0.3, 0.6, c)
    parts.append(s); css.append(k)
    s, k = typed("name", "DILIPKUMAR R", 38, 146, 42, c["text"], 1.1, 0.9, c, weight="800", cursor=True)
    parts.append(s); css.append(k)

    tag1 = f'<text class="t1" x="40" y="188" fill="{c["body"]}" font-family="{MONO}" font-size="15">&gt; Android apps &amp; AI tools that keep</text>'
    tag2 = (f'<text class="t2" x="40" y="212" fill="{c["body"]}" font-family="{MONO}" font-size="15">&gt; working with the '
            f'<tspan fill="{c["cyan"]}" font-weight="700">internet off</tspan>.</text>')
    css.append(".t1 { animation: fadein 0.4s ease 2.2s both; } .t2 { animation: fadein 0.4s ease 2.5s both; }")

    flags, fx = [], 40
    for i, (t, col) in enumerate((("--on-device-llm", "cyan"), ("--android", "pink"), ("--agent-tools", "amber"))):
        w = mono_w(t, 12.5) + 24
        flags.append(f'<g class="f{i}"><rect x="{fx:.1f}" y="236" width="{w:.1f}" height="28" rx="3" fill="{c["raise"]}" stroke="{c["border"]}"/>'
                     f'<text x="{fx + 12:.1f}" y="254.5" fill="{c[col]}" font-family="{MONO}" font-size="12.5" font-weight="600">{t}</text></g>')
        css.append(f".f{i} {{ animation: fadein 0.3s ease {2.9 + i * 0.15:.2f}s both; }}")
        fx += w + 10

    # Rodeai trace panel: each line types itself out, then the screen holds,
    # clears and runs again.
    trace = [
        ("muted", '$ rodeai "text dad I\'m on my way"'),
        ("body", "↳ read_data  contacts → number"),
        ("body", "↳ do  sendto smsto:<number>"),
        ("green", "✓ message open, text filled in"),
        ("cyan", "+ save_tool  text_contact"),
        ("muted", "# next time: 1 step · 0 B sent"),
    ]
    loop, first, size = 16.0, 3.2, 12.5
    pct = lambda t: t / loop * 100
    tl, t = [], first
    for i, (col, line) in enumerate(trace):
        w = mono_w(line, size)
        y = 78 + i * 24
        dur = 0.035 * len(line)
        on, done = pct(t), pct(t + dur)
        tl.append(
            f'<text x="20" y="{y}" fill="{c[col]}" font-family="{MONO}" font-size="{size}" textLength="{w:.1f}" '
            f'lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(line)}</text>'
            f'<g class="tc{i}"><rect x="19" y="{y - 14}" width="{w + 14:.1f}" height="19" fill="{c["raise"]}"/>'
            f'<rect class="tk{i}" x="20" y="{y - 11}" width="7" height="14" fill="{c["text"]}"/></g>'
        )
        css.append(
            f"@keyframes tk{i} {{ 0%, {on:.2f}% {{ visibility: hidden; }} {on + 0.01:.2f}%, {done + 1.2:.2f}% {{ visibility: visible; }} "
            f"{done + 1.21:.2f}%, 100% {{ visibility: hidden; }} }}"
        )
        css.append(f".tk{i} {{ animation: tk{i} {loop}s linear infinite; }}")
        css.append(
            f"@keyframes tc{i} {{ 0%, {on:.2f}% {{ transform: translateX(0); animation-timing-function: steps({len(line)}, end); }} "
            f"{done:.2f}%, 93% {{ transform: translateX({w + 2:.1f}px); }} 93.01%, 100% {{ transform: translateX(0); }} }}"
        )
        css.append(f".tc{i} {{ animation: tc{i} {loop}s linear infinite; }}")
        t += dur + 0.35
    end = pct(t)
    tcur_y = 78 + len(trace) * 24
    css.append(f"@keyframes tcur {{ 0%, {end:.2f}% {{ visibility: hidden; }} {end + 0.01:.2f}%, 93% {{ visibility: visible; }} 93.01%, 100% {{ visibility: hidden; }} }}")
    css.append(f".tcur {{ animation: tcur {loop}s linear infinite; }} .tcur rect {{ animation: blink 1s step-end infinite; }}")

    # Activity meter: five bars that bounce like a CPU graph.
    bars = []
    for i, (dur, delay) in enumerate(((0.9, 0), (1.3, 0.2), (0.7, 0.1), (1.1, 0.35), (0.8, 0.15))):
        bars.append(f'<rect class="bar" x="{230 + i * 6}" y="9" width="4" height="16" fill="{c["green"]}" '
                    f'style="animation-duration:{dur}s;animation-delay:-{delay}s"/>')
    css.append("@keyframes bar { 0%, 100% { transform: scaleY(0.25); } 50% { transform: scaleY(1); } }")
    css.append(".bar { transform-box: fill-box; transform-origin: bottom; animation: bar 1s ease-in-out infinite; }")

    panel = f"""<g transform="translate(486, 64)">
    <rect width="320" height="208" rx="6" fill="{c["raise"]}" stroke="{c["border"]}"/>
    <path d="M0 34H320" stroke="{c["border"]}"/>
    <circle class="rec" cx="20" cy="17" r="4" fill="{c["pink"]}"/>
    <text x="30" y="21.5" fill="{c["cyan"]}" font-family="{MONO}" font-size="11.5" font-weight="700">TTY1 · RODEAI TRACE</text>
    {"".join(bars)}
    <text x="304" y="21.5" text-anchor="end" fill="{c["muted"]}" font-family="{MONO}" font-size="11.5">LIVE</text>
    {"".join(tl)}
    <g class="tcur"><rect x="20" y="{tcur_y - 11}" width="7" height="14" fill="{c["text"]}"/></g>
  </g>"""
    css.append("@keyframes rec { 0%, 100% { opacity: 1; } 50% { opacity: 0.15; } }")
    css.append(".rec { animation: rec 1.2s ease-in-out infinite; }")

    leds = "".join(
        f'<circle class="led" cx="{W - 186 + i * 12}" cy="19" r="3" fill="{c[col]}" style="animation-duration:{d}s;animation-delay:-{dl}s"/>'
        for i, (col, d, dl) in enumerate((("green", 0.7, 0), ("amber", 1.9, 0.4), ("cyan", 1.1, 0.8)))
    )
    css.append("@keyframes led { 0%, 100% { opacity: 1; } 45% { opacity: 1; } 50% { opacity: 0.12; } 70% { opacity: 0.12; } 75% { opacity: 1; } }")
    css.append(".led { animation: led 1s step-end infinite; }")
    css.append("@keyframes warn { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }")
    css.append(".warn { animation: warn 2.4s ease-in-out infinite; }")

    titlebar = f"""<rect x="1" y="1" width="{W - 2}" height="36" rx="7" fill="{c["raise"]}"/>
  <path d="M1 37H{W - 1}" stroke="{c["border"]}"/>
  <circle class="pulse" cx="22" cy="19" r="4" fill="{c["green"]}"/>
  <text x="34" y="23.5" fill="{c["text"]}" font-family="{MONO}" font-size="12.5" font-weight="700">dilip@android:~</text>
  <text x="170" y="23.5" fill="{c["muted"]}" font-family="{MONO}" font-size="11.5">│  SESSION: LOCAL_OFFLINE  │  CLOUD: 0 B</text>
  {leds}
  <text class="warn" x="{W - 20}" y="23.5" text-anchor="end" fill="{c["amber"]}" font-family="{MONO}" font-size="11.5" font-weight="700">[AIRPLANE_MODE=ON]</text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Dilipkumar R. Android apps and AI tools that keep working with the internet off.">
  <style>
    {chr(10).join("    " + x for x in css).strip()}
    {REDUCED}
  </style>
  <defs>
    <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <path d="M20 0H0V20" fill="none" stroke="{c["grid"]}" stroke-width="1"/>
    </pattern>
    <linearGradient id="beam" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="{c["cyan"]}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{c["cyan"]}" stop-opacity="0.07"/>
      <stop offset="1" stop-color="{c["cyan"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="8"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{c["panel"]}"/>
    <rect x="460" y="38" width="{W - 460}" height="{H - 38}" fill="url(#grid)"/>
    {titlebar}
    {chr(10).join("    " + p for p in parts)}
    {tag1}
    {tag2}
    {"".join(flags)}
    {panel}
    <rect class="scan" x="0" y="0" width="{W}" height="60" fill="url(#beam)"/>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="none" stroke="{c["border"]}"/>
  {corners(6, 6, W - 12, H - 12, c["cyan"], n=14)}
</svg>
"""


def header(c, cmd, meta, accent):
    W, H = 840, 44
    c = dict(c, _cover=c["panel"])
    s, k = typed("cmd", cmd, 40, 27.5, 14, c[accent], 0.2, 0.05 * len(cmd), c, weight="700", cursor=True, cursor_color=c[accent])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="$ {escape(cmd)}">
  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    {k}
    @keyframes sweep {{ from {{ transform: translateX(-140px); }} to {{ transform: translateX({W + 140}px); }} }}
    .sweep {{ animation: sweep 5s linear infinite; }}
    {REDUCED}
  </style>
  <defs><linearGradient id="hs" x1="0" x2="1"><stop offset="0" stop-color="{c[accent]}" stop-opacity="0"/><stop offset="0.5" stop-color="{c[accent]}"/><stop offset="1" stop-color="{c[accent]}" stop-opacity="0"/></linearGradient></defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="4" fill="{c["panel"]}" stroke="{c["border"]}"/>
  <rect x="0" y="0" width="3" height="{H}" rx="1.5" fill="{c[accent]}"/>
  <rect class="sweep" x="0" y="{H - 2}" width="140" height="2" fill="url(#hs)"/>
  <text x="18" y="27.5" fill="{c[accent]}" font-family="{MONO}" font-size="14" font-weight="700">$</text>
  {s}
  <text x="{W - 18}" y="26.5" text-anchor="end" fill="{c["muted"]}" font-family="{MONO}" font-size="11.5" letter-spacing="0.5">{escape(meta)}</text>
</svg>
"""


def card(p, c, W, H, title_size):
    a = c[p["accent"]]
    body = [
        f'<text x="28" y="{118 + i * 23}" fill="{c["body"]}" font-family="{SANS}" font-size="14.5">{escape(l)}</text>'
        for i, l in enumerate(p["lines"])
    ]
    if p.get("kicker"):
        body.append(f'<text x="28" y="{118 + len(p["lines"]) * 23}" fill="{a}" font-family="{SANS}" font-size="14.5" font-weight="700">{escape(p["kicker"])}</text>')
    title_w = len(p["title"]) * title_size * 0.58
    path = f"~/{p['repo']}"
    show_path = 28 + title_w + 16 + mono_w(path, 12) < W - 24
    px = 28 + title_w + 16
    pw = mono_w(path, 12)
    path_svg = (f'<text x="{px:.1f}" y="83" fill="{a}" font-family="{MONO}" font-size="12" textLength="{pw:.1f}" '
                f'lengthAdjust="spacingAndGlyphs">{escape(path)}</text>'
                f'<rect class="blink" x="{px + pw + 3:.1f}" y="72" width="7" height="13" fill="{a}"/>'
                if show_path else
                f'<rect class="blink" x="{28 + title_w + 6:.1f}" y="66" width="10" height="21" fill="{a}"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(p['title'])}: {escape(' '.join(p['lines']))}">
  <style>
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
    .pulse {{ animation: pulse 1.6s ease-in-out infinite; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .blink {{ animation: blink 1s step-end infinite; }}
    @keyframes sweep {{ from {{ transform: translateX(-160px); }} to {{ transform: translateX({W + 160}px); }} }}
    .sweep {{ animation: sweep 4.5s linear infinite; }}
    {REDUCED}
  </style>
  <defs><linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset="0.5" stop-color="{a}"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient></defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="4" fill="{c["panel"]}" stroke="{c["border"]}"/>
  <path d="M1 44H{W - 1}" stroke="{c["border"]}"/>
  <rect class="sweep" x="0" y="43" width="160" height="2" fill="url(#sw)"/>
  <circle class="pulse" cx="22" cy="23" r="3.5" fill="{a}"/>
  <text x="34" y="27" fill="{a}" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="0.6">[{p["num"]}] {escape(p["label"])}</text>
  <text x="{W - 20}" y="27" text-anchor="end" fill="{c["muted"]}" font-family="{MONO}" font-size="11">OPEN ↗</text>
  <text x="28" y="85" fill="{c["text"]}" font-family="{MONO}" font-size="{title_size}" font-weight="800" textLength="{title_w:.1f}" lengthAdjust="spacingAndGlyphs">{escape(p["title"])}</text>
  {path_svg}
  {chr(10).join("  " + b for b in body).strip()}
  {chips(p["tags"], 28, H - 44, c, max_x=W - 20)}
  {corners(5, 5, W - 10, H - 10, a, n=10, sw=1.6)}
</svg>
"""


def write(name, svg):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def main():
    for theme, c in THEMES.items():
        write(f"banner-{theme}.svg", banner(c))
        for slug, cmd, meta, accent in HEADERS:
            write(f"headers/{slug}-{theme}.svg", header(c, cmd, meta, accent))
        write(f"cards/{FLAGSHIP['slug']}-{theme}.svg", card(FLAGSHIP, c, 840, 248, 26))
        for p in PROJECTS:
            write(f"cards/{p['slug']}-{theme}.svg", card(p, c, 414, 232, 19))
    for t in THEMES:
        f = os.path.join(ROOT, "assets", f"divider-{t}.svg")
        if os.path.exists(f):
            os.remove(f)
    print("Built banner, headers and cards in", OUT)


if __name__ == "__main__":
    main()
