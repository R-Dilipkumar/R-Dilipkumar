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
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def render_stats_svg(stats: dict, theme: str) -> str:
    if theme == "dark":
        bg = "#07090d"
        border = "#1e2430"
        divider = "#181d27"
        label = "#64748b"
        value = "#f1f5f9"
        accent = "#00f3ff"
        muted = "#475569"
    else:
        bg = "#fafafa"
        border = "#d4d4d8"
        divider = "#e4e4e7"
        label = "#71717a"
        value = "#09090b"
        accent = "#0284c7"
        muted = "#71717a"

    latest = escape(stats["latest_repo"])
    if len(latest) > 24:
        latest = latest[:23] + "…"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 104" width="1200" height="104" role="img" aria-label="GitHub Telemetry">
  <rect x="0.5" y="0.5" width="1199" height="103" rx="10" fill="{bg}" stroke="{border}"/>

  <!-- Column dividers -->
  <line x1="250" y1="20" x2="250" y2="84" stroke="{divider}" stroke-width="1"/>
  <line x1="500" y1="20" x2="500" y2="84" stroke="{divider}" stroke-width="1"/>
  <line x1="750" y1="20" x2="750" y2="84" stroke="{divider}" stroke-width="1"/>

  <text x="36" y="38" fill="{label}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="1.4">PUBLIC REPOS</text>
  <text x="36" y="72" fill="{value}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="28" font-weight="700">{stats["public_repos"]}</text>

  <text x="286" y="38" fill="{label}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="1.4">TOTAL STARS</text>
  <text x="286" y="72" fill="{value}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="28" font-weight="700">{stats["stars"]}</text>

  <text x="536" y="38" fill="{label}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="1.4">FOLLOWERS</text>
  <text x="536" y="72" fill="{value}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="28" font-weight="700">{stats["followers"]}</text>

  <text x="786" y="38" fill="{label}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="1.4">LATEST PUSH · {escape(stats["updated"])}</text>
  <circle cx="792" cy="64" r="3.5" fill="{accent}"/>
  <text x="806" y="70" fill="{value}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="18" font-weight="600">{latest}</text>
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
