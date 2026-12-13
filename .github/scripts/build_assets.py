"""Builds the profile banner and project cards (dark + light) into assets/.

Edit PROJECTS or the banner text below, then run:
    python .github/scripts/build_assets.py
"""

import os
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets")

SANS = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "bg": "#0d1117", "surface": "#161b22", "inset": "#0d1117", "border": "#30363d",
        "text": "#e6edf3", "muted": "#9198a1", "faint": "#21262d",
        "cyan": "#22d3ee", "pink": "#f472b6", "amber": "#fbbf24", "green": "#4ade80",
    },
    "light": {
        "bg": "#ffffff", "surface": "#f6f8fa", "inset": "#ffffff", "border": "#d1d9e0",
        "text": "#1f2328", "muted": "#59636e", "faint": "#e6eaef",
        "cyan": "#0e7490", "pink": "#be185d", "amber": "#b45309", "green": "#15803d",
    },
}

# Card copy comes from each repo's own description and the previous README.
FLAGSHIP = {
    "slug": "rodeai",
    "label": "FLAGSHIP · ON-DEVICE AGENT",
    "title": "Rodeai",
    "version": None,
    "accent": "cyan",
    "lines": [
        "An offline AI agent for Android that makes its own tools. Ask for something",
        "none of its 10 building blocks covers and it works the steps out on your phone,",
        "then saves what worked as a new tool. No cloud, no API keys, no root.",
    ],
    "tags": ["Kotlin", "Jetpack Compose", "llama.cpp", "Gemma 4", "any GGUF", "Shizuku"],
}

PROJECTS = [
    {
        "slug": "livesub",
        "label": "LIVE SUBTITLES",
        "title": "LiveSub",
        "version": None,
        "accent": "pink",
        "lines": [
            "Live subtitles and translation over any",
            "Android app, in a floating overlay.",
            "Speech and translation stay on the phone.",
        ],
        "tags": ["Sherpa-ONNX", "ML Kit", "Compose"],
    },
    {
        "slug": "reel-captions",
        "label": "AUTO CAPTIONS",
        "title": "Offline Reel Captions",
        "version": None,
        "accent": "amber",
        "lines": [
            "Burns captions into Reels and Shorts.",
            "Tamil, Tanglish, Telugu, Kannada, Malayalam,",
            "Hindi and English. No upload, no account.",
        ],
        "tags": ["Whisper", "IndicTrans2", "Sherpa-ONNX"],
    },
    {
        "slug": "artisan",
        "label": "PHOTO EDITOR",
        "title": "Artisan NPR Studio",
        "version": None,
        "accent": "green",
        "lines": [
            "1,011 film and digicam looks plus 134",
            "art styles (sketch, oil, watercolor, comic)",
            "written as OpenGL shaders. Fully offline.",
        ],
        "tags": ["OpenGL ES 3.0", "GLSL", "Kotlin"],
    },
    {
        "slug": "wallpaper",
        "label": "LIVE WALLPAPER",
        "title": "Live Wallpaper Maker",
        "version": None,
        "accent": "cyan",
        "lines": [
            "Layer videos, GIFs, photos, particles",
            "and text, add tilt and swipe parallax",
            "and 3D scene transitions.",
        ],
        "tags": ["OpenGL ES", "MediaCodec", "Compose"],
    },
]


def tag_row(tags, x, y, c, size=12, pad=10, gap=8, max_x=None):
    out, cx = [], x
    for t in tags:
        w = int(len(t) * size * 0.62) + pad * 2
        if max_x and cx + w > max_x:
            break
        out.append(
            f'<rect x="{cx}" y="{y}" width="{w}" height="24" rx="12" fill="{c["inset"]}" stroke="{c["border"]}"/>'
            f'<text x="{cx + w / 2}" y="{y + 16.5}" text-anchor="middle" fill="{c["muted"]}" '
            f'font-family="{MONO}" font-size="{size}">{escape(t)}</text>'
        )
        cx += w + gap
    return "\n  ".join(out)


def card(p, c, w, h, title_size, line_gap):
    accent = c[p["accent"]]
    ver = ""
    if p.get("version"):
        tx = 28 + int(len(p["title"]) * title_size * 0.56) + 12
        ver = (
            f'<text x="{tx}" y="78" fill="{c["muted"]}" font-family="{MONO}" font-size="12.5">'
            f'{escape(p["version"])}</text>'
        )
    body = "\n  ".join(
        f'<text x="28" y="{108 + i * line_gap}" fill="{c["text"]}" fill-opacity="0.86" '
        f'font-family="{SANS}" font-size="14.5">{escape(l)}</text>'
        for i, l in enumerate(p["lines"])
    )
    title = escape(p["title"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}: {escape(' '.join(p['lines']))}">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{c["surface"]}" stroke="{c["border"]}"/>
  <rect x="0" y="22" width="3" height="28" rx="1.5" fill="{accent}"/>
  <text x="28" y="42" fill="{accent}" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="1.2">{escape(p["label"])}</text>
  <text x="28" y="78" fill="{c["text"]}" font-family="{SANS}" font-size="{title_size}" font-weight="700" letter-spacing="-0.3">{title}</text>
  {ver}
  {body}
  {tag_row(p["tags"], 28, h - 44, c, max_x=w - 20)}
  <text x="{w - 26}" y="42" text-anchor="end" fill="{c["muted"]}" font-family="{SANS}" font-size="16">↗</text>
</svg>
"""


def banner(c):
    w, h = 840, 260
    log = [
        ("muted", "you  text dad I'm on my way"),
        ("text", " ↳ read_data  contacts → number"),
        ("text", " ↳ do  sendto smsto:<number>"),
        ("green", "   ✓ message open, text filled in"),
        ("cyan", " + save_tool  text_contact"),
        ("muted", "next time: one step"),
    ]
    log_svg = "\n    ".join(
        f'<text x="20" y="{70 + i * 22}" fill="{c[k]}" font-family="{MONO}" font-size="13">{escape(t)}</text>'
        for i, (k, t) in enumerate(log)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Dilipkumar R. I build Android apps and AI tools that keep working with the internet off.">
  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  </style>
  <defs>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0H0V24" fill="none" stroke="{c["faint"]}" stroke-width="1"/>
    </pattern>
    <linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="{c["bg"]}" stop-opacity="1"/>
      <stop offset="0.55" stop-color="{c["bg"]}" stop-opacity="0.6"/>
      <stop offset="1" stop-color="{c["bg"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect width="{w}" height="{h}" rx="14" fill="{c["bg"]}"/>
  <rect width="{w}" height="{h}" rx="14" fill="url(#grid)"/>
  <rect width="{w}" height="{h}" rx="14" fill="url(#fade)"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{c["border"]}"/>

  <text x="40" y="58" fill="{c["muted"]}" font-family="{MONO}" font-size="13" letter-spacing="1.5">HI, I'M</text>
  <text x="38" y="108" fill="{c["text"]}" font-family="{SANS}" font-size="48" font-weight="800" letter-spacing="-1.5">Dilipkumar R</text>
  <text x="40" y="148" fill="{c["text"]}" fill-opacity="0.88" font-family="{SANS}" font-size="19">I build Android apps and AI tools</text>
  <text x="40" y="174" fill="{c["text"]}" fill-opacity="0.88" font-family="{SANS}" font-size="19">that keep working with the <tspan fill="{c["cyan"]}" font-weight="700">internet off</tspan>.</text>

  <g font-family="{MONO}" font-size="12.5" fill="{c["muted"]}">
    <circle cx="45" cy="214" r="4" fill="{c["cyan"]}"/><text x="56" y="218">on-device LLMs</text>
    <circle cx="185" cy="214" r="4" fill="{c["pink"]}"/><text x="196" y="218">Android</text>
    <circle cx="276" cy="214" r="4" fill="{c["amber"]}"/><text x="287" y="218">agent tooling</text>
  </g>

  <!-- Phone: airplane-mode status bar and an agent trace -->
  <g transform="translate(500, 26)">
    <rect x="0" y="0" width="304" height="208" rx="18" fill="{c["surface"]}" stroke="{c["border"]}"/>
    <rect x="122" y="10" width="60" height="6" rx="3" fill="{c["faint"]}"/>
    <text x="20" y="40" fill="{c["muted"]}" font-family="{MONO}" font-size="12">21:42</text>
    <text x="284" y="40" text-anchor="end" fill="{c["amber"]}" font-family="{MONO}" font-size="12" font-weight="700">✈ AIRPLANE MODE</text>
    <line x1="16" y1="50" x2="288" y2="50" stroke="{c["border"]}"/>
    {log_svg}
    <rect class="cursor" x="20" y="194" width="8" height="2" fill="{c["text"]}"/>
    <text x="284" y="198" text-anchor="end" fill="{c["muted"]}" font-family="{MONO}" font-size="11">0 B sent</text>
  </g>
</svg>
"""


def divider(c):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 12" width="840" height="12" role="presentation">
  <line x1="0" y1="6" x2="840" y2="6" stroke="{c["border"]}"/>
  <rect x="0" y="5" width="40" height="2" fill="{c["cyan"]}"/>
  <rect x="44" y="5" width="14" height="2" fill="{c["pink"]}"/>
  <rect x="62" y="5" width="6" height="2" fill="{c["amber"]}"/>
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
        write(f"divider-{theme}.svg", divider(c))
        write(f"cards/{FLAGSHIP['slug']}-{theme}.svg", card(FLAGSHIP, c, 840, 230, 30, 24))
        for p in PROJECTS:
            write(f"cards/{p['slug']}-{theme}.svg", card(p, c, 410, 230, 22, 22))
    print("Built banner, divider and cards in", OUT)


if __name__ == "__main__":
    main()
