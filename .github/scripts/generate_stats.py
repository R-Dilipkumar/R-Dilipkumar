import json
import os
import urllib.request
from datetime import datetime, timezone
from html import escape

USERNAME = "R-Dilipkumar"
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "shell")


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
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from build_assets import THEMES, Typer, corners, svg_doc, mw
    tl_path = os.path.join(OUT_DIR, "timeline.json")
    start = json.load(open(tl_path))["stats_start"] if os.path.exists(tl_path) else 0.3

    c = THEMES[theme]
    bg = c["panel"]
    ty = Typer(start)
    latest = stats["latest_repo"]
    if len(latest) > 24:
        latest = latest[:23] + "…"
    head = ty.text(34, 23.5, "SYS.TELEMETRY // GITHUB_ACTIONS", 11.5, c["green"], c["raise"], weight="700", speed=0.02, cursor=None)
    sync = f"SYNC {stats['updated']} UTC"
    right = ty.text(820 - mw(sync, 11.5), 23.5, sync, 11.5, c["muted"], c["raise"], speed=0.02, cursor=None)
    cells = []
    for x, name, val, size in ((28, "[REPOS]", str(stats["public_repos"]), 30), (194, "[STARS]", str(stats["stars"]), 30),
                               (344, "[PRIMARY]", stats["top_language"], 30), (524, "[LATEST_PROJECT]", "", 0)):
        cells.append(ty.text(x, 72, name, 11.5, c["muted"], bg, speed=0.02, cursor=None, gap=0.03))
        if val:
            cells.append(ty.text(x, 110, val, size, c["text"], bg, weight="800", speed=0.06, gap=0.05))
    cells.append(ty.text(544, 104, latest, 17, c["text"], bg, weight="700", speed=0.03))
    body = (f'<rect x="0.5" y="0.5" width="839" height="135" rx="4" fill="{bg}" stroke="{c["border"]}"/>'
            f'<rect x="1" y="1" width="838" height="36" rx="3" fill="{c["raise"]}"/><path d="M1 37H839" stroke="{c["border"]}"/>'
            f'<circle class="pulse" cx="22" cy="19" r="4" fill="{c["green"]}"/>{head}{right}'
            f'<path d="M170 56V116M320 56V116M500 56V116" stroke="{c["border"]}"/>'
            f'<circle class="pulse" cx="530" cy="98" r="4.5" fill="{c["cyan"]}"/>{"".join(cells)}'
            '')
    label = f"{stats['public_repos']} public repos, {stats['stars']} stars, mostly {stats['top_language']}, latest project: {latest}"
    return svg_doc(840, 136, label, ty.style(), body)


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
