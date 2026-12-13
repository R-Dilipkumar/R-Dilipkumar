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
        (r["name"] for r in own_public if r["name"].lower() != USERNAME.lower()),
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
        surface, border, divider, label, value, accent = "#161b22", "#30363d", "#21262d", "#9198a1", "#e6edf3", "#22d3ee"
    else:
        surface, border, divider, label, value, accent = "#f6f8fa", "#d1d9e0", "#e6eaef", "#59636e", "#1f2328", "#0e7490"

    mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    sans = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
    latest = escape(stats["latest_repo"])
    if len(latest) > 26:
        latest = latest[:25] + "…"

    def cell(x: int, name: str, val: str, size: int = 32) -> str:
        return (
            f'<text x="{x}" y="42" fill="{label}" font-family="{mono}" font-size="12" letter-spacing="1.2">{name}</text>\n'
            f'  <text x="{x}" y="84" fill="{value}" font-family="{sans}" font-size="{size}" font-weight="700">{escape(str(val))}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 112" width="840" height="112" role="img" aria-label="{stats['public_repos']} public repos, {stats['stars']} stars, mostly {escape(stats['top_language'])}, latest: {latest}">
  <rect x="0.5" y="0.5" width="839" height="111" rx="12" fill="{surface}" stroke="{border}"/>
  <line x1="150" y1="24" x2="150" y2="88" stroke="{divider}"/>
  <line x1="290" y1="24" x2="290" y2="88" stroke="{divider}"/>
  <line x1="470" y1="24" x2="470" y2="88" stroke="{divider}"/>
  {cell(28, "PUBLIC REPOS", stats["public_repos"])}
  {cell(174, "STARS", stats["stars"])}
  {cell(314, "MOSTLY", stats["top_language"])}
  <text x="494" y="42" fill="{label}" font-family="{mono}" font-size="12" letter-spacing="1.2">LATEST PUSH · {escape(stats["updated"])}</text>
  <circle cx="500" cy="73" r="4.5" fill="{accent}"/>
  <text x="514" y="79" fill="{value}" font-family="{mono}" font-size="18" font-weight="600">{latest}</text>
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
