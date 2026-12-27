"""Builds every SVG on the profile README (dark + light) into assets/v6/.

    python .github/scripts/build_assets.py

With GITHUB_TOKEN set (the daily workflow), it first asks GitHub for each
project's latest release and last push, so the banner's project showcase
stays current. Without a token it uses the FALLBACK values below.

All text types itself out. A thin cursor rides each line while it types and
then disappears; only three cursors keep blinking (about, banner, the neofetch screen).
Motion is CSS inside each SVG, which GitHub plays in <img> tags. For visitors
who ask for reduced motion only the sweeping light lines stop.
"""

import json
import os
import urllib.request
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "v8")
USER = "R-Dilipkumar"

MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"
CW = 0.602  # monospace advance in em; textLength pins every font to this width

THEMES = {
    "dark": {
        "panel": "#0d1117", "raise": "#111722", "border": "#1f2937", "grid": "#141b26",
        "text": "#e6edf3", "body": "#c9d1d9", "muted": "#7d8590",
        "cyan": "#9fb4c7", "pink": "#f85149", "amber": "#d29922", "green": "#56d364", "violet": "#8b949e",
    },
    "light": {
        "panel": "#ffffff", "raise": "#f6f8fa", "border": "#d1d9e0", "grid": "#e8ecf0",
        "text": "#1f2328", "body": "#30363d", "muted": "#59636e",
        "cyan": "#3b5a7a", "pink": "#cf222e", "amber": "#9a6700", "green": "#1a7f37", "violet": "#59636e",
    },
}

REDUCED = "@media (prefers-reduced-motion: reduce) { .scan, .sweep { animation: none !important; opacity: 0; } }"
BASE_CSS = """@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.25; } }
    @keyframes blink { 0%, 55% { opacity: 1; } 56%, 100% { opacity: 0; } }
    @keyframes fadein { from { opacity: 0; } to { opacity: 1; } }
    .pulse { animation: pulse 1.8s ease-in-out infinite; }
    .slowblink { animation: blink 1.3s step-end infinite; }
    @keyframes tick { from { opacity: 0.01; } to { opacity: 0.02; } }
    .tick { animation: tick 1s linear infinite alternate; }"""
# Chrome stops repainting an SVG image once its last animation ends, which can
# freeze the final typing frame one character short. A near-invisible pixel
# that animates forever keeps the image painting.
TICK = '<rect class="tick" x="0" y="0" width="1" height="1" fill="#808080"/>'

ABOUT = [
    "Hey, I'm Dilip. I'm a mechatronics engineer who ended up writing a lot of code.",
    "Now I mostly build AI agents, apps and small desktop tools.",
    "I like keeping things local, so most of what I make runs on your own device.",
    "Most projects below have a release, so you can install one and try it.",
]

# The showcase on the banner cycles through all of these.
PROJECTS = [
    dict(repo="LiveSub-Offline-Translator", name="LiveSub", accent="cyan",
         desc=["Live subtitles over any app. Local:", "what is said stays on your phone."], stack="Sherpa-ONNX · ML Kit"),
    dict(repo="rodeai", name="Rodeai", accent="cyan",
         desc=["Local, privacy-first AI agent:", "builds and saves its own tools."], stack="llama.cpp · Gemma 4 · Kotlin"),
    dict(repo="offline-reel-captions", name="Offline Reel Captions", accent="cyan",
         desc=["Burns captions into Reels and Shorts:", "Tamil, Tanglish, Hindi and 4 more."], stack="Whisper · IndicTrans2"),
    dict(repo="photo-art-filters-android", name="Artisan NPR Studio", accent="cyan",
         desc=["1,011 film looks, 134 shader styles.", "Fully local, air-gapped by design."], stack="OpenGL ES 3.0 · GLSL"),
    dict(repo="live-wallpaper-maker-android", name="Live Wallpaper Maker", accent="cyan",
         desc=["Layered live wallpapers with tilt", "parallax and 3D scene transitions."], stack="OpenGL ES · MediaCodec"),
    dict(repo="shizuku-app-control", name="App Control", accent="cyan",
         desc=["Shows what fills your RAM and storage,", "keeps self-restarting apps closed."], stack="Shizuku · Compose"),
    dict(repo="one-tap-network-reset", name="Net One Tap", accent="cyan",
         desc=["Fixes stuck mobile data in one tap,", "no airplane mode. 5G status per SIM."], stack="Shizuku · root · Kotlin"),
    dict(repo="universal-mouse-config", name="Mouse Config", accent="cyan",
         desc=["Tests buttons and report rate, sets", "DPI and lighting stored on the mouse."], stack="C# · .NET 10 · USB HID"),
    dict(repo="job-form-autofill", name="Job Form Autofill", accent="cyan",
         desc=["Fills job forms from answers saved", "on your computer. Never submits."], stack="JavaScript · Chrome MV3"),
    dict(repo="drivemate-modbus", name="DriveMate Modbus", accent="cyan",
         desc=["Simulated factory devices over", "Modbus TCP. A learning project."], stack="C# · WPF · Modbus TCP"),
    dict(repo="insta-search", name="Insta Search", accent="cyan",
         desc=["Lets Claude read Instagram reels and", "write cited research notes."], stack="Python · MCP · Whisper"),
    dict(repo="preflight-agent-skill", name="Preflight", accent="cyan",
         desc=["Agent skill: read the docs first,", "save a lesson after every bug."], stack="SKILL.md"),
    dict(repo="agent-house-rules", name="Agent House Rules", accent="cyan",
         desc=["Lean, portable rules and a session.md", "handoff for AI coding agents."], stack="Markdown · AGENTS.md"),
]

FALLBACK = {
    "rodeai": ("v0.2.2", "2026-12-13"),
    "LiveSub-Offline-Translator": ("v1.3.3", "2026-12-13"),
    "offline-reel-captions": ("v0.3.0", "2026-10-20"),
    "photo-art-filters-android": ("v2.0.0", "2026-12-06"),
    "live-wallpaper-maker-android": ("v1.3.0", "2026-11-28"),
    "shizuku-app-control": ("v0.2.0", "2026-12-24"),
    "one-tap-network-reset": ("v0.1.0", "2026-10-15"),
    "universal-mouse-config": ("v0.1.0", "2026-11-28"),
    "job-form-autofill": ("v0.1.0", "2026-12-13"),
    "drivemate-modbus": ("v0.1.0", "2026-11-04"),
    "insta-search": ("v0.3.0", "2026-12-13"),
    "preflight-agent-skill": ("v1.2.0", "2026-12-09"),
    "agent-house-rules": (None, "2026-12-09"),
}

FLAGSHIP = dict(
    slug="livesub", repo="LiveSub-Offline-Translator", num="01", label="FLAGSHIP // LOCAL LIVE TRANSLATOR",
    title="LiveSub", accent="cyan",
    lines=["Shows live subtitles and translation on top of any app on your Android phone.",
           "Speech recognition (Sherpa-ONNX) and translation (ML Kit) both run on the",
           "phone, so what people say never leaves it."],
    kicker="Local and private. No cloud, no account, no API keys.",
    tags=["Kotlin", "Sherpa-ONNX", "ML Kit", "Jetpack Compose", "Overlay"],
)

APP_CARDS = [
    dict(slug="rodeai", repo="rodeai", num="02", label="LOCAL AI AGENT", title="Rodeai", accent="cyan",
         lines=["An AI agent that makes its own tools.", "Ask it something new and it works out", "the steps, then saves what worked."],
         tags=["llama.cpp", "Gemma 4", "Kotlin"]),
    dict(slug="reel-captions", repo="offline-reel-captions", num="03", label="AUTO CAPTIONS", title="Offline Reel Captions",
         accent="cyan", lines=["Burns captions into Reels and Shorts", "in Tamil, Tanglish, Telugu, Kannada,", "Malayalam, Hindi and English."],
         tags=["Whisper", "IndicTrans2", "Sherpa-ONNX"]),
    dict(slug="artisan", repo="photo-art-filters-android", num="04", label="PHOTO EDITOR", title="Artisan NPR Studio",
         accent="cyan", lines=["1,011 film and digicam looks plus", "134 art styles written as OpenGL", "shaders. Local and air-gapped."],
         tags=["OpenGL ES 3.0", "GLSL", "Kotlin"]),
    dict(slug="wallpaper", repo="live-wallpaper-maker-android", num="05", label="LIVE WALLPAPER", title="Live Wallpaper Maker",
         accent="cyan", lines=["Layer videos, GIFs, photos and", "particles, add tilt parallax and", "3D scene transitions."],
         tags=["OpenGL ES", "MediaCodec", "Compose"]),
    dict(slug="app-control", repo="shizuku-app-control", num="06", label="RAM AND STORAGE", title="App Control", accent="cyan",
         lines=["See what fills your RAM and storage,", "close paused apps and keep pushy", "ones closed. Offline, no root."],
         tags=["Shizuku", "Compose", "Kotlin"]),
    dict(slug="net-one-tap", repo="one-tap-network-reset", num="07", label="MOBILE NETWORK", title="Net One Tap", accent="cyan",
         lines=["Fixes stuck mobile data by restarting", "only the radio, no airplane mode.", "Shows a 5G status per SIM."],
         tags=["Shizuku", "Root", "Kotlin"]),
]

SKILL_CARDS = [
    dict(slug="preflight", repo="preflight-agent-skill", num="S1", label="AGENT SKILL", title="Preflight", accent="cyan",
         lines=["Reads the official docs before it", "builds; saves a lesson per bug."], tags=["SKILL.md"]),
    dict(slug="house-rules", repo="agent-house-rules", num="S2", label="AGENT SETUP", title="Agent House Rules", accent="cyan",
         lines=["One short rules file, one AGENTS.md", "and a session.md handoff."], tags=["Markdown"]),
    dict(slug="insta-search", repo="insta-search", num="S3", label="MCP SERVER", title="Insta Search", accent="cyan",
         lines=["Lets Claude read Instagram reels", "and write cited research notes."], tags=["Python", "MCP"]),
]

TOOL_CARDS = [
    dict(slug="mouse-config", repo="universal-mouse-config", num="T1", label="WINDOWS", title="Mouse Config", accent="cyan",
         lines=["Buttons, report rate, DPI", "and lighting for any mouse."], tags=[".NET 10"]),
    dict(slug="job-autofill", repo="job-form-autofill", num="T2", label="CHROME", title="Job Form Autofill", accent="cyan",
         lines=["Fills job forms from your", "saved answers. Never submits."], tags=["MV3"]),
    dict(slug="drivemate", repo="drivemate-modbus", num="T3", label="WINDOWS", title="DriveMate Modbus", accent="cyan",
         lines=["Simulated factory devices", "over Modbus TCP."], tags=["WPF"]),
]

HEADERS = [
    ("apps", "ls -la ./projects", "01 – 07", "cyan"),
    ("skills", "cat ./agent-skills/INDEX.md", "CLAUDE / CODEX / OPENCODE", "cyan"),
    ("tools", "ls ./more-tools", "WINDOWS / CHROME", "cyan"),
]

NEOFETCH = [
    ("Role", "software engineer · orchestrator"),
    ("Focus", "local-first private AI, AI agents, sovereign tools"),
    ("Languages", "Kotlin · Python · C# · TypeScript · C · SQL"),
    ("On-device", "llama.cpp · Sherpa-ONNX · Whisper · ONNX Runtime"),
    ("Robotics", "FANUC · Allen-Bradley PLCs · ESP32 · Arduino · LabVIEW"),
    ("Mobile", "Kotlin · Jetpack Compose · Media3 · Shizuku · JNI / NDK"),
    ("Graphics", "OpenGL ES 3.0 · GLSL · MediaCodec"),
    ("Agents", "MCP servers · Agent Skills (SKILL.md) · AGENTS.md"),
    ("Desktop", ".NET 10 · WPF · Raw Input / USB HID"),
    ("ERP", "SuiteScript 2.1 · NetSuite · Coupa"),
]

# ASCII lettering made once with pyfiglet (name: font 'pagga', numbers: 'small') and pasted here,
# so the daily workflow needs nothing extra installed.
FIG_NAME = ['░█▀▄░▀█▀░█░░░▀█▀░█▀█░█░█░█░█░█▄█░█▀█░█▀▄░░░█▀▄', '░█░█░░█░░█░░░░█░░█▀▀░█▀▄░█░█░█░█░█▀█░█▀▄░░░█▀▄', '░▀▀░░▀▀▀░▀▀▀░▀▀▀░▀░░░▀░▀░▀▀▀░▀░▀░▀░▀░▀░▀░░░▀░▀']
FIG_NUM = {'01': ['  __  _ ', ' /  \\/ |', '| () | |', ' \\__/|_|'], '02': ['  __ ___ ', ' /  \\_  )', '| () / / ', ' \\__/___|'], '03': ['  __ ____', ' /  \\__ /', '| () |_ \\', ' \\__/___/'], '04': ['  __  _ _  ', ' /  \\| | | ', '| () |_  _|', ' \\__/  |_| '], '05': ['  __  ___ ', ' /  \\| __|', '| () |__ \\', ' \\__/|___/'], '06': ['  __   __ ', ' /  \\ / / ', '| () / _ \\', ' \\__/\\___/'], '07': ['  __ ____ ', ' /  \\__  |', '| () |/ / ', ' \\__//_/  ']}

ART = [
    " .------------------. ",
    " | >_               | ",
    " |                  | ",
    " |  dilip@devbox    | ",
    " |  engineer        | ",
    " |  orchestrator    | ",
    " '------------------' ",
    "        _|  |_        ",
    "    [____________]    ",
]


# --------------------------------------------------------------------------
def fetch_live():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    data = dict(FALLBACK)
    if not token:
        return data

    def get(url):
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}",
            "User-Agent": f"{USER}-profile-assets"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())

    for p in PROJECTS:
        repo = p["repo"]
        try:
            pushed = get(f"https://api.github.com/repos/{USER}/{repo}")["pushed_at"][:10]
        except Exception:
            continue
        try:
            tag = get(f"https://api.github.com/repos/{USER}/{repo}/releases/latest")["tag_name"]
        except Exception:
            tag = None
        data[repo] = (tag, pushed)
    return data


HOLD = 3600       # seconds a one-shot animation stays in its active interval
CLK = {"t": 0.3}   # one clock for the whole page: each panel types after the one above it
PAUSE = 0.06
TEMPO = 0.45       # scales every typing speed and gap; lower is faster


STAGGER = 1.0     # each box starts this long after the one above it starts


def begin():
    ty = Typer(CLK["t"])
    CLK["t"] += STAGGER
    return ty


def finish(ty):
    """Boxes overlap now, so a finished box no longer holds the next one back."""


LOOP = 24.0        # seconds before a panel clears and retypes
STEP = 1.0         # gap between neighbouring panels in the retype wave
STATS_PHASE = 22.0


def mw(text, size):
    return len(text) * size * CW


def tl(text, size):
    return f'textLength="{mw(text, size):.1f}" lengthAdjust="spacingAndGlyphs"'


def corners(x, y, w, h, color, n=12, sw=2):
    d = " ".join(f"M{cx} {cy + dy * n}V{cy}H{cx + dx * n}"
                 for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)))
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


class Typer:
    """Types text out one character at a time, one element after another."""

    def __init__(self, start=0.2, loop=None, phase=0.0):
        """loop: seconds per cycle; the panel clears and retypes itself every cycle.
        phase: when, after page load, this panel's first retype happens."""
        self.t = start
        self.css = []
        self.n = 0
        self.loop = loop
        self.delay = (phase % loop) - loop if loop else 0

    def _pct(self, t):
        return t / self.loop * 100

    def text(self, x, y, s, size, fill, bg, weight="400", speed=0.02, cursor="hide",
             cursor_color=None, gap=0.06, extra=""):
        if not s:
            return ""
        self.n += 1
        i = f"y{self.n}"
        speed, gap = speed * TEMPO, gap * TEMPO
        w = mw(s, size)
        st, dur = self.t, max(len(s) * speed, 0.05)
        end = st + dur
        top = y - size * 1.0
        if self.loop:
            a, b = self._pct(st), self._pct(end)
            self.css.append(
                f"@keyframes {i}t {{ 0%, {a:.3f}% {{ transform: translateX(0); animation-timing-function: steps({len(s)}, end); }}"
                f" {b:.3f}%, 99.4% {{ transform: translateX({w + 2:.1f}px); visibility: hidden; }} 100% {{ transform: translateX(0); visibility: visible; }} }}"
                f" .{i}c {{ animation: {i}t {self.loop:.1f}s linear {self.delay:.2f}s infinite both; }}")
        else:
            # One long animation that holds its end state inside the active
            # interval: Chrome's <img> SVGs don't reliably paint fill-forwards.
            a, b = st / HOLD * 100, end / HOLD * 100
            self.css.append(
                f"@keyframes {i}t {{ 0%, {a:.4f}% {{ transform: translateX(0); animation-timing-function: steps({len(s)}, end); }}"
                f" {b:.4f}%, 100% {{ transform: translateX({w + 2:.1f}px); visibility: hidden; }} }}"
                f" .{i}c {{ animation: {i}t {HOLD}s linear 0s 1 both; }}")
        cur = ""
        if cursor and self.loop:
            a, b = self._pct(st), self._pct(end + 0.05)
            self.css.append(
                f"@keyframes {i}v {{ 0%, {max(a - 0.01, 0):.3f}% {{ visibility: hidden; }} {a:.3f}%, {b - 0.01:.3f}% {{ visibility: visible; }}"
                f" {b:.3f}%, 100% {{ visibility: hidden; }} }} .{i}v {{ animation: {i}v {self.loop:.1f}s linear {self.delay:.2f}s infinite both; }}")
            cur = (f'<g class="{i}v"><rect x="{x + 1}" y="{top + 1:.1f}" width="2" height="{size * 1.1:.1f}" '
                   f'fill="{cursor_color or fill}"/></g>')
        elif cursor:
            after = "visible" if cursor == "stay" else "hidden"
            a, b = st / HOLD * 100, (end + 0.05) / HOLD * 100
            self.css.append(
                f"@keyframes {i}v {{ 0%, {a:.4f}% {{ visibility: hidden; }} {a + 0.0001:.4f}%, {b - 0.0001:.4f}% {{ visibility: visible; }}"
                f" {b:.4f}%, 100% {{ visibility: {after}; }} }} .{i}v {{ animation: {i}v {HOLD}s linear 0s 1 both; }}")
            inner = ' class="slowblink"' if cursor == "stay" else ""
            if cursor == "stay":
                self.css.append(f".{i}v .slowblink {{ animation-delay: {end + 0.3:.2f}s; }}")
            cur = (f'<g class="{i}v"><rect{inner} x="{x + 1}" y="{top + 1:.1f}" width="2" height="{size * 1.1:.1f}" '
                   f'fill="{cursor_color or fill}"/></g>')
        self.t = end + gap
        return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
                f'{tl(s, size)} xml:space="preserve"{extra}>{escape(s)}</text>'
                f'<g class="{i}c"><rect x="{x - 1}" y="{top:.1f}" width="{w + 5:.1f}" height="{size * 1.32:.1f}" fill="{bg}"/>{cur}</g>')

    def chips(self, tags, x, y, c, size=11.5, max_x=None):
        out, cx = [], x
        for t in tags:
            w = mw(t, size) + 18
            if max_x and cx + w > max_x:
                break
            out.append(f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="23" rx="3" fill="{c["raise"]}" stroke="{c["border"]}"/>'
                       + self.text(cx + 9, y + 15.5, t, size, c["muted"], c["raise"], speed=0.02, cursor=None, gap=0.02))
            cx += w + 7
        return "".join(out)

    def style(self):
        return "\n    ".join(self.css)


FR = {"n": 0}


def ascii_frames(x, y, frames, size, fill, dur, anchor="start", weight="400", fit=False):
    """Flip-book of text frames: one <text> per frame, each shown for dur/len(frames)."""
    FR["n"] += 1
    k = f"fr{FR['n']}"
    n = len(frames)
    css = (f"@keyframes {k} {{ 0% {{ visibility: visible; }} {100 / n:.3f}%, 100% {{ visibility: hidden; }} }}"
           f" .{k} {{ visibility: hidden; animation: {k} {dur:.2f}s step-end infinite; }}")
    out = []
    for i, f in enumerate(frames):
        delay = -((n - i) % n) / n * dur
        out.append(f'<text class="{k}" style="animation-delay:{delay:.3f}s" x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" '
                   f'font-family="{MONO}" font-size="{size}" font-weight="{weight}" {tl(f, size) if fit else ""} xml:space="preserve">{escape(f)}</text>')
    return "".join(out), css


SPIN = ["|", "/", "-", "\\"]
METER = ["▁▃▅▇▅▃", "▃▅▇▅▃▁", "▅▇▅▃▁▃", "▇▅▃▁▃▅", "▅▃▁▃▅▇", "▃▁▃▅▇▅"]
DOTS = ["·  ", "·· ", "···", " ··", "  ·", "   "]


def svg_doc(W, H, label, css, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{escape(label)}">\n  <style>\n    {BASE_CSS}\n    {css}\n    {REDUCED}\n  </style>\n'
            f'  <defs>{defs}</defs>\n  {body}\n  {TICK}\n</svg>\n')


def sweep_defs(gid, color):
    return (f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset="0.5" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>')


def sweep_css(W, length=160, dur=4.5):
    return (f"@keyframes sweep {{ from {{ transform: translateX(-{length}px); }} to {{ transform: translateX({W + length}px); }} }}"
            f" .sweep {{ animation: sweep {dur}s linear infinite; }}")


# --------------------------------------------------------------------------
def loop_cover(i, x, y, s, size, bg, start, loop, speed=0.02):
    """Cover that types `s` at `start` seconds into a repeating loop."""
    w = mw(s, size)
    a = start / loop * 100
    b = (start + max(len(s) * speed, 0.1)) / loop * 100
    css = (f"@keyframes {i} {{ 0%, {a:.3f}% {{ transform: translateX(0); animation-timing-function: steps({len(s)}, end); }} "
           f"{b:.3f}%, 100% {{ transform: translateX({w + 2:.1f}px); visibility: hidden; }} }} .{i} {{ animation: {i} {loop:.1f}s linear infinite; }}")
    svg = f'<rect class="{i}" x="{x - 1}" y="{y - size:.1f}" width="{w + 5:.1f}" height="{size * 1.32:.1f}" fill="{bg}"/>'
    return svg, css, start + max(len(s) * speed, 0.1)


def showcase(c, live, x0, y0, PW, PH):
    slot, n = 9.0, len(PROJECTS)
    loop = slot * n
    css, parts = [], []
    bg = c["raise"]
    for i, p in enumerate(PROJECTS):
        a = c[p["accent"]]
        tag, pushed = live.get(p["repo"], (None, None))
        t0 = i * slot
        s0, s1 = t0 / loop * 100, (t0 + slot) / loop * 100
        css.append(f"@keyframes sv{i} {{ 0%, {s0:.3f}% {{ visibility: hidden; }} {s0 + 0.001:.3f}%, {s1:.3f}% {{ visibility: visible; }} "
                   f"{s1 + 0.001:.3f}%, 100% {{ visibility: hidden; }} }} .sv{i} {{ animation: sv{i} {loop:.1f}s linear infinite; }}")
        status = f"✓ {tag} released" if tag else "✓ shipped as Markdown"
        cmd = f"open ./{p['repo']}"
        if len(cmd) > 38:
            cmd = cmd[:37] + "…"
        rows = [
            (28, 64, cmd, 12, c["body"], "400"),
            (16, 94, p["name"], 16, a, "800"),
            (16, 118, p["desc"][0], 12, c["body"], "400"),
            (16, 136, p["desc"][1], 12, c["body"], "400"),
            (70, 166, p["stack"], 11.5, c["body"], "400"),
            (70, 184, status, 11.5, c["green"], "400"),
            (70, 202, pushed or "", 11.5, c["body"], "400"),
        ]
        svg, t = [], t0 + 0.15
        for j, (x, y, s, size, fill, wt) in enumerate(rows):
            svg.append(f'<text x="{x}" y="{y}" fill="{fill}" font-family="{MONO}" font-size="{size}" font-weight="{wt}" '
                       f'{tl(s, size)} xml:space="preserve">{escape(s)}</text>')
            cov, k, t = loop_cover(f"s{i}r{j}", x, y, s, size, bg, t, loop, speed=0.03 if j == 0 else 0.016)
            svg.append(cov)
            css.append(k)
            t += 0.05
        # cursor that rides the command line while it types
        cw_ = mw(cmd, 12)
        ca, cb = (t0 + 0.15) / loop * 100, (t0 + 0.15 + len(cmd) * 0.03) / loop * 100
        css.append(f"@keyframes s{i}k {{ 0%, {ca:.3f}% {{ transform: translateX(0); animation-timing-function: steps({len(cmd)}, end); }} "
                   f"{cb:.3f}%, 100% {{ transform: translateX({cw_ + 2:.1f}px); }} }} .s{i}k {{ animation: s{i}k {loop:.1f}s linear infinite; }}"
                   f" @keyframes s{i}h {{ 0%, {cb + 0.2:.3f}% {{ opacity: 1; }} {cb + 0.201:.3f}%, 100% {{ opacity: 0; }} }}"
                   f" .s{i}h {{ animation: s{i}h {loop:.1f}s linear infinite; }}")
        svg.append(f'<g class="s{i}k"><rect class="s{i}h" x="29" y="53" width="2" height="13" fill="{c["text"]}"/></g>')
        labels = "".join(f'<text x="16" y="{y}" fill="{c["muted"]}" font-family="{MONO}" font-size="11.5">{k}</text>'
                         for k, y in (("stack", 166), ("build", 184), ("push", 202)))
        parts.append(f'<g class="sv{i}"><text x="16" y="64" fill="{c["muted"]}" font-family="{MONO}" font-size="12">$</text>'
                     f'<text x="{PW - 14}" y="64" text-anchor="end" fill="{c["muted"]}" font-family="{MONO}" font-size="11">[{i + 1:02d}/{n:02d}]</text>'
                     f'{labels}{"".join(svg)}</g>')
    css.append(f"@keyframes prog {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}"
               f" .prog {{ transform-box: fill-box; transform-origin: left; animation: prog {slot}s linear infinite; }}")
    bars, bcss = ascii_frames(PW - 48, 23, METER, 12, c["green"], 1.2, anchor="end")
    css.append(bcss)
    spin, scss = ascii_frames(12, 22.5, ["[|]", "[/]", "[-]", "[\\]"], 11.5, c["green"], 0.8, weight="700")
    css.append(scss)
    panel = (f'<g transform="translate({x0}, {y0})">'
             f'<rect width="{PW}" height="{PH}" rx="6" fill="{bg}" stroke="{c["border"]}"/><path d="M0 36H{PW}" stroke="{c["border"]}"/>'
             f'{spin}'
             f'<text x="40" y="22.5" fill="{c["cyan"]}" font-family="{MONO}" font-size="11.5" font-weight="700">TTY1 · ~/projects</text>'
             f'{bars}<text x="{PW - 14}" y="22.5" text-anchor="end" fill="{c["muted"]}" font-family="{MONO}" font-size="11">LIVE</text>'
             f'{"".join(parts)}'
             f'<rect x="16" y="{PH - 16}" width="{PW - 32}" height="3" rx="1.5" fill="{c["border"]}"/>'
             f'<rect class="prog" x="16" y="{PH - 16}" width="{PW - 32}" height="3" rx="1.5" fill="{c["cyan"]}"/></g>')
    return panel, "\n    ".join(css)


def banner(c, live):
    W, H = 840, 320
    ty = begin()
    bg = c["panel"]
    left = [
        ty.text(40, 96, "$ whoami", 15, c["cyan"], bg, speed=0.05, gap=0.15),
        *[ty.text(38, 124 + i * 15, l, 15, c["text"], bg, weight="400", speed=0.008, cursor=None, gap=0.02)
          for i, l in enumerate(FIG_NAME)],
        ty.text(40, 194, "> software engineer · orchestrator", 14.5, c["body"], bg, speed=0.025),
        ty.text(40, 218, "> robots → local private AI → agents.", 14.5, c["body"], bg, speed=0.025, cursor="stay",
                cursor_color=c["cyan"], gap=0.2),
    ]
    flags, fx = [], 40
    for t, col in (("--ai-agents", "body"), ("--privacy-first", "body"), ("--mechatronics", "body")):
        w = mw(t, 12.5) + 24
        flags.append(f'<rect x="{fx:.1f}" y="244" width="{w:.1f}" height="28" rx="3" fill="{c["raise"]}" stroke="{c["border"]}"/>'
                     + ty.text(fx + 12, 262.5, t, 12.5, c[col], c["raise"], weight="600", speed=0.03, cursor=None, gap=0.05))
        fx += w + 10
    finish(ty)
    panel, pcss = showcase(c, live, 468, 60, 348, 236)
    leds, lcss = ascii_frames(W - 150, 23.5, ["[|]", "[/]", "[-]", "[\\]"], 11.5, c["green"], 0.8, weight="700")
    css = "\n    ".join([
        ty.style(), pcss,
        lcss,
        "@keyframes scan { from { transform: translateY(-60px); } to { transform: translateY(340px); } } .scan { animation: scan 7s linear infinite; }",
    ])
    defs = (f'<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{c["grid"]}"/></pattern>'
            f'<linearGradient id="beam" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{c["cyan"]}" stop-opacity="0"/>'
            f'<stop offset="0.5" stop-color="{c["cyan"]}" stop-opacity="0.07"/><stop offset="1" stop-color="{c["cyan"]}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="8"/></clipPath>')
    body = (f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="{bg}"/>'
            f'<rect x="440" y="38" width="{W - 440}" height="{H - 38}" fill="url(#grid)"/>'
            f'<rect x="1" y="1" width="{W - 2}" height="36" rx="7" fill="{c["raise"]}"/><path d="M1 37H{W - 1}" stroke="{c["border"]}"/>'
            f'<circle cx="22" cy="19" r="4" fill="{c["green"]}"/>'
            f'<text x="34" y="23.5" fill="{c["text"]}" font-family="{MONO}" font-size="12.5" font-weight="700">dilip@devbox:~</text>'
            f'<text x="170" y="23.5" fill="{c["muted"]}" font-family="{MONO}" font-size="11.5">│  SESSION: LOCAL + SECURE  │  ROLE: ENGINEER + ORCHESTRATOR</text>'
            f'{leds}<text x="{W - 20}" y="23.5" text-anchor="end" fill="{c["amber"]}" font-family="{MONO}" font-size="11.5" font-weight="700">[BUILD=RUNNING]</text>'
            f'{"".join(left)}{"".join(flags)}{panel}'
            f'<rect class="scan" x="0" y="0" width="{W}" height="60" fill="url(#beam)"/></g>'
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="none" stroke="{c["border"]}"/>'
            f'{corners(6, 6, W - 12, H - 12, c["cyan"], n=14)}')
    return svg_doc(W, H, "Dilipkumar R. Software engineer and orchestrator: robots, local private AI and agents.", css, body, defs)


def about(c):
    W = 840
    H = 64 + len(ABOUT) * 22 + 10
    ty = begin()
    bg = c["panel"]
    lines = [ty.text(44, 30, "cat about.txt", 13, c["cyan"], bg, weight="700", speed=0.03, gap=0.1)]
    for i, l in enumerate(ABOUT):
        last = i == len(ABOUT) - 1
        lines.append(ty.text(24, 62 + i * 22, l, 13, c["body"], bg, speed=0.008,
                             cursor="stay" if last else "hide", cursor_color=c["cyan"], gap=0.05))
    finish(ty)
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="4" fill="{bg}" stroke="{c["border"]}"/>'
            f'<rect x="0" y="0" width="3" height="{H}" rx="1.5" fill="{c["cyan"]}"/>'
            f'<text x="24" y="30" fill="{c["cyan"]}" font-family="{MONO}" font-size="13" font-weight="700">$</text>'
            f'<path d="M1 42H{W - 1}" stroke="{c["border"]}"/>{"".join(lines)}')
    return svg_doc(W, H, " ".join(ABOUT), ty.style(), body)


def header(c, cmd, meta, accent, phase=0.0):
    W, H = 840, 44
    a = c[accent]
    ty = begin()
    dots, dcss = ascii_frames(W - 14, 27, DOTS, 14, a, 1.2, anchor="end", weight="700")
    s = ty.text(40, 27.5, cmd, 14, a, c["panel"], weight="700", speed=0.03)
    m = ty.text(W - 50 - mw(meta, 11.5), 26.5, meta, 11.5, c["muted"], c["panel"], speed=0.01, cursor=None)
    finish(ty)
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="4" fill="{c["panel"]}" stroke="{c["border"]}"/>'
            f'<rect x="0" y="0" width="3" height="{H}" rx="1.5" fill="{a}"/>'
            f'<text x="18" y="27.5" fill="{a}" font-family="{MONO}" font-size="14" font-weight="700">$</text>{s}{m}'
            f'{dots}')
    return svg_doc(W, H, f"$ {cmd}", ty.style() + "\n    " + dcss, body)


def card_body(p, c, live, ty, W, H, title_size, body_size, body_y, line_h, x0=24, title_dy=33):
    a, bg = c["cyan"], c["panel"]
    tag, _ = live.get(p["repo"], (None, None))
    out = []
    out.append(ty.text(x0, body_y - title_dy, p["title"], title_size, c["text"], bg, weight="800", speed=0.03, cursor_color=a, gap=0.04))
    path = f"~/{p['repo']}"
    tw = mw(p["title"], title_size)
    if x0 + tw + 14 + mw(path, 11) < W - 20:
        out.append(ty.text(x0 + tw + 14, body_y - title_dy - 2, path, 11, a, bg, speed=0.006, cursor=None, gap=0.04))
    for i, l in enumerate(p["lines"]):
        out.append(ty.text(x0, body_y + i * line_h, l, body_size, c["body"], bg, speed=0.008, gap=0.03))
    if p.get("kicker"):
        out.append(ty.text(x0, body_y + len(p["lines"]) * line_h, p["kicker"], body_size, a, bg, weight="700", speed=0.012))
    out.append(ty.chips(p["tags"], x0, H - 38, c, max_x=W - 16))
    return "".join(out), tag


def window_card(p, c, live):
    """The flagship: a full terminal window with a title bar."""
    W, H = 840, 250
    bg = c["panel"]
    ty = begin()
    title = f"{p['repo']} — {p['label'].lower()}"
    bar = ty.text(W / 2 - mw(title, 11.5) / 2, 24, title, 11.5, c["muted"], c["raise"], speed=0.006, cursor=None)
    inner, tag = card_body(p, c, live, ty, W, H, 26, 13.5, 132, 21)
    finish(ty)
    # a little ASCII "now listening" box: a moving waveform over cycling translations
    bx, by, fs = 652, 66, 11
    box = [".--------------------.", "| mic · live         |", "|                    |", "|                    |", "'--------------------'"]
    frame = "".join(f'<text x="{bx}" y="{by + i * 14}" fill="{c["muted"]}" font-family="{MONO}" font-size="{fs}" '
                    f'{tl(l, fs)} xml:space="preserve">{escape(l)}</text>' for i, l in enumerate(box))
    pat = "▁▂▃▅▇▅▃▂▁▂▃▅▃▂" * 3
    wave, wcss = ascii_frames(bx + mw("| ", fs), by + 2 * 14, [pat[k:k + 18] for k in range(14)], fs, c["green"], 1.4, fit=True)
    words = ["vanakkam  > hello", "namaste   > hello", "hola      > hello", "bonjour   > hello"]
    subs, scss = ascii_frames(bx + mw("| ", fs), by + 3 * 14, [w.ljust(18) for w in words], fs, c["text"], 6.0, fit=True)
    dots = "".join(f'<circle cx="{20 + i * 16}" cy="19" r="5" fill="{c["border"]}"/>' for i in range(3))
    right = f"{tag}" if tag else ""
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{bg}" stroke="{c["border"]}"/>'
            f'<path d="M1 37H{W - 1}" stroke="{c["border"]}"/><rect x="1" y="1" width="{W - 2}" height="36" rx="7" fill="{c["raise"]}"/>'
            f'<path d="M1 37H{W - 1}" stroke="{c["border"]}"/>{dots}{bar}'
            f'<text x="{W - 18}" y="24" text-anchor="end" fill="{c["cyan"]}" font-family="{MONO}" font-size="11.5" font-weight="700">{right}</text>'
            f'{inner}{frame}{wave}{subs}')
    return svg_doc(W, H, f"{p['title']}: {' '.join(p['lines'])}", ty.style() + "\n    " + wcss + "\n    " + scss, body)


ROBOT = [
    ["  [o_o]  ", "  /|_|\\  ", "   / \\   "],
    [" \\[o_o]/ ", "   |_|   ", "   / \\   "],
    ["  [-_-]  ", "  /|_|\\  ", "   / \\   "],
    [" \\[o_o]/ ", "   |_|   ", "   / \\   "],
]


def footer(c):
    """Sign-off: a small ASCII robot that waves, and a typed goodbye."""
    W, H = 840, 92
    bg = c["panel"]
    ty = begin()
    l1 = ty.text(150, 38, "exit", 13, c["cyan"], bg, weight="700", speed=0.05, gap=0.1)
    l2 = ty.text(130, 62, "That's all for now. If you want to build something together, let me know.", 12.5, c["body"], bg, speed=0.02,
                 cursor="stay", cursor_color=c["cyan"])
    finish(ty)
    css = [ty.style()]
    bot = []
    for row in range(3):
        g, k = ascii_frames(30, 30 + row * 16, [f[row] for f in ROBOT], 14, c["cyan"], 2.4, weight="700", fit=True)
        bot.append(g)
        css.append(k)
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="4" fill="{bg}" stroke="{c["border"]}" stroke-dasharray="2 6"/>'
            f'<text x="130" y="38" fill="{c["cyan"]}" font-family="{MONO}" font-size="13" font-weight="700">$</text>'
            f'{"".join(bot)}{l1}{l2}')
    return svg_doc(W, H, "exit. That's all for now. If you want to build something together, let me know.", "\n    ".join(css), body)


def fig_num(num, right, top, fill, size=10.5):
    rows = FIG_NUM[num]
    x = right - mw(rows[0], size)
    return "".join(f'<text x="{x:.1f}" y="{top + 11 + i * 11.5:.1f}" fill="{fill}" fill-opacity="0.55" font-family="{MONO}" '
                   f'font-size="{size}" {tl(r, size)} xml:space="preserve">{escape(r)}</text>' for i, r in enumerate(rows))


def app_card(p, c, live):
    """Project cards: quiet panels, a big faint index number, no brackets."""
    W, H = 414, 216
    bg = c["panel"]
    ty = begin()
    head = ty.text(24, 30, p["label"], 11, c["muted"], bg, weight="700", speed=0.008, cursor=None, gap=0.04)
    inner, tag = card_body(p, c, live, ty, W, H, 19, 13, 104, 21, title_dy=26)
    finish(ty)
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="6" fill="{bg}" stroke="{c["border"]}"/>'
            f'{fig_num(p["num"], W - 20, 20, c["muted"])}'
            f'<text x="{W - 20}" y="{H - 21}" text-anchor="end" fill="{c["muted"]}" font-family="{MONO}" font-size="11">{tag or ""}</text>'
            f'{head}{inner}')
    return svg_doc(W, H, f"{p['title']}: {' '.join(p['lines'])}", ty.style(), body)


def skill_row(p, c, live):
    """Agent skills as rows of a file listing."""
    W, H = 840, 64
    bg = c["panel"]
    tag, _ = live.get(p["repo"], (None, None))
    ty = begin()
    perms = ty.text(20, 27, "-rw-r--r--", 12.5, c["muted"], bg, speed=0.004, cursor=None, gap=0.02)
    name = ty.text(126, 27, p["title"], 14, c["text"], bg, weight="800", speed=0.025, cursor_color=c["cyan"], gap=0.03)
    kind = ty.text(126 + mw(p["title"], 14) + 12, 27, p["label"].lower(), 11.5, c["cyan"], bg, speed=0.006, cursor=None, gap=0.03)
    desc = ty.text(126, 48, " ".join(p["lines"]), 12.5, c["body"], bg, speed=0.006, gap=0.03)
    right = " · ".join(p["tags"] + ([tag] if tag else []))
    rt = ty.text(W - 20 - mw(right, 11.5), 27, right, 11.5, c["muted"], bg, speed=0.006, cursor=None)
    finish(ty)
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="4" fill="{bg}" stroke="{c["border"]}" stroke-dasharray="0"/>'
            f'{perms}{name}{kind}{desc}{rt}')
    return svg_doc(W, H, f"{p['title']}: {' '.join(p['lines'])}", ty.style(), body)


def tool_tile(p, c, live):
    """Small tools: dashed tiles, title and one line."""
    W, H = 272, 128
    bg = c["panel"]
    ty = begin()
    head = ty.text(18, 28, f"{p['label'].lower()} · {p['tags'][0]}", 11, c["muted"], bg, speed=0.008, cursor=None, gap=0.03)
    title = ty.text(18, 60, p["title"], 15, c["text"], bg, weight="800", speed=0.03, cursor_color=c["cyan"], gap=0.03)
    lines = [ty.text(18, 86 + i * 19, l, 12, c["body"], bg, speed=0.008, gap=0.03) for i, l in enumerate(p["lines"])]
    finish(ty)
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="6" fill="{bg}" stroke="{c["muted"]}" stroke-dasharray="4 4" stroke-opacity="0.6"/>'
            f'<text x="{W - 18}" y="28" text-anchor="end" fill="{c["cyan"]}" font-family="{MONO}" font-size="13" font-weight="700">↗</text>'
            f'{head}{title}{"".join(lines)}')
    return svg_doc(W, H, f"{p['title']}: {' '.join(p['lines'])}", ty.style(), body)


def neofetch(c):
    W = 840
    rows = len(NEOFETCH)
    H = 112 + rows * 22 + 36
    bg = c["panel"]
    ty = begin()
    cmd = ty.text(40, 30, "neofetch", 13, c["cyan"], bg, weight="700", speed=0.03, gap=0.1)
    oy = 26
    art = "".join(f'<text x="34" y="{oy + 70 + i * 20}" fill="{c["cyan"]}" font-family="{MONO}" font-size="15" font-weight="700" '
                  f'{tl(l, 15)} xml:space="preserve">{escape(l)}</text>' for i, l in enumerate(ART))
    prompt_x = 34 + mw(" | >_", 15) + 2
    info = [ty.text(300, oy + 62, "dilip@devbox", 15, c["text"], bg, weight="800", speed=0.02, cursor=None, gap=0.04),
            ty.text(300, oy + 80, "------------", 13, c["muted"], bg, speed=0.01, cursor=None, gap=0.04)]
    for i, (k, v) in enumerate(NEOFETCH):
        y = oy + 106 + i * 22
        info.append(ty.text(300, y, k, 13, c["cyan"], bg, weight="700", speed=0.008, cursor=None, gap=0.01))
        info.append(ty.text(400, y, v, 13, c["body"], bg, speed=0.006, cursor="hide", gap=0.03))
    yb = oy + 106 + rows * 22 + 2
    cols = ["border", "muted", "violet", "body", "text", "green", "cyan"]
    t_blk = ty.t
    finish(ty)
    blocks = "".join(f'<rect class="blk" x="{300 + i * 26}" y="{yb}" width="22" height="14" fill="{c[k]}" style="animation-delay:{t_blk + i * 0.08:.2f}s"/>'
                     for i, k in enumerate(cols))
    eyes = f'<rect class="slowblink" x="{prompt_x:.1f}" y="{oy + 70 + 20 - 13}" width="9" height="15" fill="{c["cyan"]}"/>'
    pat = "_.-~'^'~-." * 4
    wave, wcss = ascii_frames(34 + mw(" | ", 15), oy + 70 + 2 * 20, [pat[k:k + 16] for k in range(10)], 15, c["muted"], 1.6, weight="700", fit=True)
    css = "\n    ".join([
        ty.style(),
        "@keyframes blk { from { opacity: 0; } to { opacity: 1; } } .blk { animation: blk 0.25s ease both; }",
        wcss,
        f"@keyframes boot {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }} .boot {{ animation: boot 0.4s ease {t_blk - 1:.2f}s both; }}",
    ])
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="4" fill="{bg}" stroke="{c["border"]}"/>'
            f'<rect x="0" y="0" width="3" height="{H}" rx="1.5" fill="{c["cyan"]}"/>'
            f'<text x="24" y="30" fill="{c["cyan"]}" font-family="{MONO}" font-size="13" font-weight="700">$</text>{cmd}'
            f'<path d="M1 42H{W - 1}" stroke="{c["border"]}"/>'
            f'{art}{eyes}{wave}{"".join(info)}{blocks}')
    return svg_doc(W, H, "Stack. " + "; ".join(f"{k}: {v}" for k, v in NEOFETCH), css, body)


LINKS = [
    ("portfolio", "open portfolio", "r-dilipkumar.github.io"),
    ("linkedin", "open linkedin", "in/r-dilipkumar"),
    ("email", "send an email", "gmail · opens your mail app"),
]


def link_button(c, cmd, hint):
    W, H = 272, 56
    a = c["cyan"]
    bg = c["panel"]
    ty = begin()
    t1 = ty.text(38, 24, cmd, 13.5, c["text"], bg, weight="700", speed=0.02, cursor_color=a, gap=0.03)
    t2 = ty.text(38, 43, hint, 11, c["muted"], bg, speed=0.008, cursor=None)
    finish(ty)
    body = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="28" fill="{c["raise"]}" stroke="{c["border"]}"/>'
            f'<text x="20" y="24" fill="{a}" font-family="{MONO}" font-size="13.5" font-weight="700">$</text>'
            f'<text x="{W - 26}" y="34" fill="{a}" font-family="{MONO}" font-size="16" font-weight="700">↗</text>'
            f'{t1}{t2}')
    return svg_doc(W, H, f"{cmd}: {hint}", ty.style(), body)


def write(name, svg):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def main():
    live = fetch_live()
    hdr = {h[0]: h for h in HEADERS}
    for theme, c in THEMES.items():
        CLK["t"] = 0.3
        write(f"banner-{theme}.svg", banner(c, live))
        write(f"about-{theme}.svg", about(c))
        for slug, cmd, hint in LINKS:
            write(f"links/{slug}-{theme}.svg", link_button(c, cmd, hint))
        write(f"neofetch-{theme}.svg", neofetch(c))

        def head(slug):
            _, cmd, meta, accent = hdr[slug]
            write(f"headers/{slug}-{theme}.svg", header(c, cmd, meta, accent))
        head("apps")
        # All project cards start typing together, when LiveSub starts.
        t0 = CLK["t"]
        write(f"cards/{FLAGSHIP['slug']}-{theme}.svg", window_card(FLAGSHIP, c, live))
        for p in APP_CARDS:
            CLK["t"] = t0
            write(f"cards/{p['slug']}-{theme}.svg", app_card(p, c, live))
        CLK["t"] = t0 + STAGGER
        head("skills")
        for p in SKILL_CARDS:
            write(f"cards/{p['slug']}-{theme}.svg", skill_row(p, c, live))
        head("tools")
        for p in TOOL_CARDS:
            write(f"cards/{p['slug']}-{theme}.svg", tool_tile(p, c, live))
        write(f"footer-{theme}.svg", footer(c))
        with open(os.path.join(OUT, "timeline.json"), "w") as f:
            json.dump({"stats_start": round(CLK["t"], 2)}, f)
    print("Built assets in", OUT, "- page finishes typing at", round(CLK["t"], 1), "s")


if __name__ == "__main__":
    main()
