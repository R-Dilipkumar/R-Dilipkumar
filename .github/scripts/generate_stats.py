import json
import os
import urllib.request
from datetime import datetime, timezone
from html import escape

USERNAME = "R-Dilipkumar"
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")


def gh_get(url: str, token: str | None) -> dict | list:
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", f"{USERNAME}-profile-stats")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_stats() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    user = gh_get(f"https://api.github.com/users/{USERNAME}", token)
    repos = gh_get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed",
        token,
    )
    own_public = [r for r in repos if not r.get("private") and not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in own_public)
    langs: dict[str, int] = {}
    for r in own_public:
        if r.get("language"):
            langs[r["language"]] = langs.get(r["language"], 0) + 1
    top_language = max(langs, key=langs.get) if langs else "n/a"
    latest_repo = next(
        (r["name"] for r in own_public if r["name"].lower() != USERNAME.lower() and not r["name"].lower().endswith(".github.io")),
        USERNAME,
    )
    return {
        "public_repos": user.get("public_repos", len(own_public)),
        "stars": stars,
        "top_language": top_language,
        "latest_repo": latest_repo,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def render_stats_svg(stats: dict, theme: str) -> str:
    if theme == "dark":
        panel, raise_, border, label, value, cyan, green = "#0d1117", "#111722", "#1f2937", "#7d8590", "#e6edf3", "#22d3ee", "#4ade80"
    else:
        panel, raise_, border, label, value, cyan, green = "#ffffff", "#f6f8fa", "#d1d9e0", "#59636e", "#1f2328", "#0e7490", "#15803d"

    mono = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"
    latest = escape(stats["latest_repo"])
    if len(latest) > 24:
        latest = latest[:23] + "…"

    def cell(x: int, name: str, val: str, size: int = 30) -> str:
        return (
            f'<text x="{x}" y="72" fill="{label}" font-family="{mono}" font-size="11.5">[{name}]</text>\n'
            f'  <text x="{x}" y="110" fill="{value}" font-family="{mono}" font-size="{size}" font-weight="800">{escape(str(val))}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 136" width="840" height="136" role="img" aria-label="{stats['public_repos']} public repos, {stats['stars']} stars, mostly {escape(stats['top_language'])}, latest project: {latest}">
  <style>
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
    .pulse {{ animation: pulse 2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <rect x="0.5" y="0.5" width="839" height="135" rx="4" fill="{panel}" stroke="{border}"/>
  <rect x="1" y="1" width="838" height="36" rx="3" fill="{raise_}"/>
  <path d="M1 37H839" stroke="{border}"/>
  <circle class="pulse" cx="22" cy="19" r="4" fill="{green}"/>
  <text x="34" y="23.5" fill="{green}" font-family="{mono}" font-size="11.5" font-weight="700">SYS.TELEMETRY // GITHUB_ACTIONS</text>
  <text x="820" y="23.5" text-anchor="end" fill="{label}" font-family="{mono}" font-size="11.5">SYNC {escape(stats["updated"])} UTC</text>
  <path d="M170 56V116M320 56V116M500 56V116" stroke="{border}"/>
  {cell(28, "REPOS", stats["public_repos"])}
  {cell(194, "STARS", stats["stars"])}
  {cell(344, "PRIMARY", stats["top_language"])}
  <text x="524" y="72" fill="{label}" font-family="{mono}" font-size="11.5">[LATEST_PROJECT]</text>
  <circle class="pulse" cx="530" cy="98" r="4.5" fill="{cyan}"/>
  <text x="544" y="104" fill="{value}" font-family="{mono}" font-size="17" font-weight="700">{latest}</text>
  <path d="M6 18V6H18M822 6H834V18M6 118V130H18M822 130H834V118" fill="none" stroke="{cyan}" stroke-width="1.6"/>
</svg>
"""


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    stats = fetch_stats()
    for theme in ("dark", "light"):
        path = os.path.join(OUT_DIR, f"stats-{theme}.svg")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(render_stats_svg(stats, theme))
    print(f"Updated stats SVGs: {stats}")


if __name__ == "__main__":
    main()
