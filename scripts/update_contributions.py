#!/usr/bin/env python3
"""Generate transparent-canvas contribution heatmaps and Markdown contribution summaries."""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DARK_OUT = ROOT / "assets" / "contributions-dark.svg"
LIGHT_OUT = ROOT / "assets" / "contributions-light.svg"
README_PATH = ROOT / "README.md"

CONTRIB_START = "<!-- CONTRIB:START -->"
CONTRIB_END = "<!-- CONTRIB:END -->"
CONTRIB_IMG_START = "<!-- CONTRIB_IMG:START -->"
CONTRIB_IMG_END = "<!-- CONTRIB_IMG:END -->"
OSS_START = "<!-- OSS:START -->"
OSS_END = "<!-- OSS:END -->"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
            weekday
          }
        }
      }
    }
    pullRequests(first: 40, orderBy: {field: CREATED_AT, direction: DESC}) {
      nodes {
        title
        url
        state
        mergedAt
        createdAt
        repository {
          nameWithOwner
          owner {
            login
          }
          isPrivate
        }
      }
    }
  }
}
"""

PALETTES = {
    "dark": {
        "levels": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "empty_stroke": "#30363d",
        "text": "#8b949e",
    },
    "light": {
        "levels": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "empty_stroke": "#d0d7de",
        "text": "#57606a",
    },
}


def fetch_github_graphql(username: str, token: str) -> dict[str, Any]:
    """Fetch live user contributions and PRs from GitHub GraphQL API."""
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{username}-profile-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def map_level(count: int, max_count: int) -> int:
    """Map contribution count to GitHub intensity bucket 0..4."""
    if count <= 0:
        return 0
    if max_count <= 4:
        return min(4, count)
    ratio = count / max_count
    if ratio <= 0.25:
        return 1
    if ratio <= 0.50:
        return 2
    if ratio <= 0.75:
        return 3
    return 4


def compute_calendar_stats(weeks: list[dict[str, Any]]) -> dict[str, int]:
    """Compute active days, best streak, and peak day count."""
    days = [d for w in weeks for d in w.get("contributionDays", [])]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    peak_count = max((d["contributionCount"] for d in days), default=0)

    longest_streak = 0
    run = 0
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            longest_streak = max(longest_streak, run)
        else:
            run = 0

    return {
        "active_days": active_days,
        "peak_count": peak_count,
        "longest_streak": longest_streak,
    }


def render_heatmap_svg(user: dict[str, Any], username: str, mode: str) -> str:
    """Render a borderless transparent 53-week GitHub heatmap SVG."""
    pal = PALETTES[mode]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-53:]
    stats = compute_calendar_stats(weeks)
    max_count = max(stats["peak_count"], 1)

    grid_x0 = 36
    grid_y0 = 24
    cell = 11.5
    pitch = 15.6

    month_labels: list[str] = []
    last_month = ""
    last_label_week = -4
    cells: list[str] = []

    for w_idx, week in enumerate(weeks):
        wx = grid_x0 + w_idx * pitch
        days = week.get("contributionDays", [])
        if days:
            sample = days[min(4, len(days) - 1)]
            m_name = datetime.strptime(sample["date"], "%Y-%m-%d").strftime("%b")
            if m_name != last_month and (w_idx - last_label_week) >= 2:
                month_labels.append(
                    f'  <text x="{wx:.1f}" y="13" fill="{pal["text"]}" '
                    f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" '
                    f'font-size="10">{m_name}</text>'
                )
                last_month = m_name
                last_label_week = w_idx

        for day in days:
            wd = int(day["weekday"])
            cnt = int(day["contributionCount"])
            dy = grid_y0 + wd * pitch
            lvl = map_level(cnt, max_count)
            fill = pal["levels"][lvl]
            stroke_attr = f' stroke="{pal["empty_stroke"]}" stroke-opacity="0.35" stroke-width="0.6"' if lvl == 0 else ""
            cells.append(
                f'  <rect x="{wx:.1f}" y="{dy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.5" fill="{fill}"{stroke_attr}/>'
            )

    weekdays = "\n".join([
        f'  <text x="0" y="{grid_y0 + 1 * pitch + 9.5:.1f}" fill="{pal["text"]}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10">Mon</text>',
        f'  <text x="0" y="{grid_y0 + 3 * pitch + 9.5:.1f}" fill="{pal["text"]}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10">Wed</text>',
        f'  <text x="0" y="{grid_y0 + 5 * pitch + 9.5:.1f}" fill="{pal["text"]}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10">Fri</text>',
    ])

    legend_rects = "\n".join(
        f'    <rect x="{idx * 15}" y="0" width="11" height="11" rx="2.2" fill="{col}"/>'
        for idx, col in enumerate(pal["levels"])
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 868 158" width="868" height="158" role="img" aria-label="GitHub contribution heatmap for {html.escape(username)}">
{chr(10).join(month_labels)}
{weekdays}
{chr(10).join(cells)}
  <g transform="translate(730, 142)">
    <text x="-30" y="9" fill="{pal["text"]}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10">Less</text>
{legend_rects}
    <text x="78" y="9" fill="{pal["text"]}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10">More</text>
  </g>
</svg>
"""


def extract_external_oss_prs(user: dict[str, Any], username: str) -> list[dict[str, Any]]:
    """Return public pull requests submitted to external repositories."""
    prs = user.get("pullRequests", {}).get("nodes", [])
    out: list[dict[str, Any]] = []
    for pr in prs:
        repo = pr.get("repository") or {}
        owner = (repo.get("owner") or {}).get("login", "")
        if repo.get("isPrivate", True) or owner.lower() == username.lower():
            continue
        out.append(pr)
    rank = {"OPEN": 0, "MERGED": 1, "CLOSED": 2}
    out.sort(key=lambda pr: pr["createdAt"], reverse=True)
    out.sort(key=lambda pr: rank.get(pr["state"], 3))
    return out


def render_contrib_summary_block(user: dict[str, Any]) -> str:
    """Render clean plain-Markdown contribution metrics line."""
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    stats = compute_calendar_stats(cal["weeks"][-53:])
    total = cal["totalContributions"]
    commits = cc["totalCommitContributions"]
    prs = cc["totalPullRequestContributions"]
    reviews = cc["totalPullRequestReviewContributions"]
    streak = stats["longest_streak"]
    active = stats["active_days"]
    return "\n".join([
        CONTRIB_START,
        f"<strong>{total}</strong> contributions in the past year &nbsp;·&nbsp; <strong>{commits}</strong> commits &nbsp;·&nbsp; <strong>{prs}</strong> PRs &nbsp;·&nbsp; <strong>{reviews}</strong> review &nbsp;·&nbsp; <strong>{active}</strong> active days &nbsp;·&nbsp; <strong>{streak}d</strong> best streak",
        CONTRIB_END,
    ])


def render_oss_block(user: dict[str, Any], username: str) -> str:
    """Render clean Markdown list of external open-source PR contributions (no personal repos)."""
    prs = extract_external_oss_prs(user, username)
    if not prs:
        lines = ["- Exploring upstream issues and pull requests."]
    else:
        lines = []
        for pr in prs[:5]:
            title = pr["title"]
            url = pr["url"]
            pr_num = url.rstrip("/").split("/")[-1]
            state = pr["state"].capitalize()
            date_label = datetime.strptime(pr["createdAt"][:10], "%Y-%m-%d").strftime("%b %Y")
            lines.append(f"- [`#{pr_num}` {title}]({url}) — {state} ({date_label})")

    return "\n".join([OSS_START, *lines, OSS_END])


def replace_marker(text: str, start: str, end: str, block: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), flags=re.DOTALL)
    return pattern.sub(block, text, count=1) if pattern.search(text) else text


def main() -> int:
    parser = argparse.ArgumentParser(description="Update contribution heatmaps and Markdown summaries")
    parser.add_argument("--username", default="khiemtt31", help="GitHub username")
    parser.add_argument("--snapshot", default="", help="Optional local JSON snapshot")
    args = parser.parse_args()

    if args.snapshot:
        raw = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
        user = raw["data"]["user"] if "data" in raw else raw
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            print("GITHUB_TOKEN or --snapshot is required", file=sys.stderr)
            return 1
        user = fetch_github_graphql(args.username, token)

    DARK_OUT.parent.mkdir(parents=True, exist_ok=True)
    DARK_OUT.write_text(render_heatmap_svg(user, args.username, "dark"), encoding="utf-8")
    LIGHT_OUT.write_text(render_heatmap_svg(user, args.username, "light"), encoding="utf-8")

    if README_PATH.exists():
        content = README_PATH.read_text(encoding="utf-8")
        cc = user["contributionsCollection"]
        cal = cc["contributionCalendar"]
        days = [d for w in cal["weeks"] for d in w.get("contributionDays", [])]
        end_date = days[-1]["date"] if days else "latest"
        ver = f'{cal["totalContributions"]}-{end_date}'
        img_block = "\n".join([
            CONTRIB_IMG_START,
            '<div align="center">',
            '  <a href="#user-content-github-contributions">',
            '    <picture>',
            f'      <source media="(prefers-color-scheme: dark)" srcset="https://cdn.jsdelivr.net/gh/{html.escape(args.username)}/{html.escape(args.username)}@main/assets/contributions-dark.svg?v={ver}" />',
            f'      <source media="(prefers-color-scheme: light)" srcset="https://cdn.jsdelivr.net/gh/{html.escape(args.username)}/{html.escape(args.username)}@main/assets/contributions-light.svg?v={ver}" />',
            f'      <img src="https://cdn.jsdelivr.net/gh/{html.escape(args.username)}/{html.escape(args.username)}@main/assets/contributions-dark.svg?v={ver}" alt="GitHub contribution heatmap" width="100%" />',
            '    </picture>',
            '  </a>',
            '</div>',
            CONTRIB_IMG_END,
        ])
        content = replace_marker(content, CONTRIB_IMG_START, CONTRIB_IMG_END, img_block)
        content = replace_marker(content, CONTRIB_START, CONTRIB_END, render_contrib_summary_block(user))
        content = replace_marker(content, OSS_START, OSS_END, render_oss_block(user, args.username))
        README_PATH.write_text(content, encoding="utf-8")

    print(f"Wrote {DARK_OUT}, {LIGHT_OUT}, and updated README markers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
