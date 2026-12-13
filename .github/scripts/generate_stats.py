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
    latest_repo = next(
        (r["name"] for r in own_public if r["name"].lower() != USERNAME.lower()),
        USERNAME,
    )
    return {
        "public_repos": user.get("public_repos", len(own_public)),
        "stars": stars,
        "followers": user.get("followers", 0),
        "latest_repo": latest_repo,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d UTC"),
    }


def render_stats_svg(stats: dict, theme: str) -> str:
    if theme == "dark":
        bg = "#0f172a"
        card = "#1e293b"
        border = "#334155"
        title = "#94a3b8"
        value = "#f8fafc"
        accent1 = "#22d3ee"
        accent2 = "#818cf8"
        accent3 = "#f472b6"
        accent4 = "#34d399"
        muted = "#64748b"
    else:
        bg = "#f8fafc"
        card = "#ffffff"
        border = "#e2e8f0"
        title = "#475569"
        value = "#0f172a"
        accent1 = "#0891b2"
        accent2 = "#4f46e5"
        accent3 = "#db2777"
        accent4 = "#059669"
        muted = "#94a3b8"

    latest = escape(stats["latest_repo"])
    if len(latest) > 22:
        latest = latest[:21] + "…"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 132" width="1200" height="132" role="img" aria-label="GitHub Activity Snapshot">
  <style>
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}
    .dot {{ animation: pulse 2.4s ease-in-out infinite; }}
  </style>
  <rect width="1200" height="132" rx="14" fill="{bg}" stroke="{border}"/>

  <g transform="translate(24, 20)">
    <rect width="268" height="76" rx="10" fill="{card}" stroke="{border}"/>
    <rect x="0" y="16" width="4" height="44" rx="2" fill="{accent1}"/>
    <text x="20" y="32" fill="{title}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="13" font-weight="600">PUBLIC REPOS</text>
    <text x="20" y="60" fill="{value}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="26" font-weight="700">{stats["public_repos"]}</text>
  </g>

  <g transform="translate(314, 20)">
    <rect width="268" height="76" rx="10" fill="{card}" stroke="{border}"/>
    <rect x="0" y="16" width="4" height="44" rx="2" fill="{accent2}"/>
    <text x="20" y="32" fill="{title}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="13" font-weight="600">TOTAL STARS</text>
    <text x="20" y="60" fill="{value}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="26" font-weight="700">{stats["stars"]}</text>
  </g>

  <g transform="translate(604, 20)">
    <rect width="268" height="76" rx="10" fill="{card}" stroke="{border}"/>
    <rect x="0" y="16" width="4" height="44" rx="2" fill="{accent3}"/>
    <text x="20" y="32" fill="{title}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="13" font-weight="600">FOLLOWERS</text>
    <text x="20" y="60" fill="{value}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="26" font-weight="700">{stats["followers"]}</text>
  </g>

  <g transform="translate(894, 20)">
    <rect width="282" height="76" rx="10" fill="{card}" stroke="{border}"/>
    <rect x="0" y="16" width="4" height="44" rx="2" fill="{accent4}"/>
    <text x="20" y="32" fill="{title}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="13" font-weight="600">LATEST PUSH</text>
    <text x="20" y="58" fill="{value}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="17" font-weight="600">{latest}</text>
  </g>

  <circle class="dot" cx="30" cy="114" r="4" fill="{accent4}"/>
  <text x="42" y="118" fill="{muted}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11">Auto-updated via GitHub Actions · {escape(stats["updated"])}</text>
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
