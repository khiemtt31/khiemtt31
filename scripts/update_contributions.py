#!/usr/bin/env python3
"""Generate GitHub Contributions and Open Source Contributions SVG cards."""

from __future__ import annotations

import argparse
import html
import json
import os
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
GH_OUT = ROOT / "assets" / "github-contributions.svg"
OSS_OUT = ROOT / "assets" / "oss-contributions.svg"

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
            color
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


def map_heatmap_color(count: int, max_count: int) -> str:
    """Map daily contribution count to dark-mode emerald intensity."""
    if count <= 0:
        return "#161b22"
    if max_count <= 4:
        thresholds = [1, 2, 3, 4]
    else:
        thresholds = [
            1,
            max(2, round(max_count * 0.35)),
            max(3, round(max_count * 0.65)),
            max(4, round(max_count * 0.85)),
        ]
    if count <= thresholds[0]:
        return "#0e4429"
    if count <= thresholds[1]:
        return "#006d32"
    if count <= thresholds[2]:
        return "#26a641"
    return "#39d353"


def compute_calendar_stats(weeks: list[dict[str, Any]]) -> dict[str, Any]:
    """Derive active days, best streak, peak day, and date range from calendar weeks."""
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

    start_date = days[0]["date"] if days else ""
    end_date = days[-1]["date"] if days else ""
    return {
        "active_days": active_days,
        "peak_count": peak_count,
        "longest_streak": longest_streak,
        "start_date": start_date,
        "end_date": end_date,
    }


def render_github_contributions_svg(user: dict[str, Any], username: str) -> str:
    """Render 53-week heatmap and contribution metrics card."""
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks: list[dict[str, Any]] = cal["weeks"][-53:]
    stats = compute_calendar_stats(weeks)
    max_count = max(stats["peak_count"], 1)

    kpis = [
        ("1Y CONTRIBUTIONS", str(cal["totalContributions"]), "#34d399"),
        ("COMMITS", str(cc["totalCommitContributions"]), "#38bdf8"),
        ("PULL REQUESTS", str(cc["totalPullRequestContributions"]), "#a78bfa"),
        ("CODE REVIEWS", str(cc["totalPullRequestReviewContributions"]), "#fbbf24"),
        ("BEST STREAK", f'{stats["longest_streak"]}d', "#10b981"),
    ]

    kpi_svg: list[str] = []
    kpi_w = 162
    kpi_gap = 12
    for idx, (label, value, accent) in enumerate(kpis):
        x = 32 + idx * (kpi_w + kpi_gap)
        kpi_svg.append(
            f'    <g transform="translate({x}, 52)">\n'
            f'      <rect width="{kpi_w}" height="52" rx="10" fill="#0d1422" stroke="#1e293b" stroke-width="1.1"/>\n'
            f'      <rect width="{kpi_w}" height="2" rx="1" fill="{accent}" opacity="0.75"/>\n'
            f'      <text x="14" y="20" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.8" font-weight="700">{label}</text>\n'
            f'      <text x="14" y="42" fill="#f8fafc" font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, sans-serif" font-size="20" font-weight="800">{value}</text>\n'
            f"    </g>"
        )

    # Heatmap geometry
    grid_x0 = 66
    grid_y0 = 138
    cell = 11.5
    pitch = 15.2

    month_labels: list[str] = []
    last_month = ""
    last_label_week = -4
    cells_svg: list[str] = []

    for w_idx, week in enumerate(weeks):
        wx = grid_x0 + w_idx * pitch
        days = week.get("contributionDays", [])
        if days:
            # Label by the week's representative Thursday/end day to avoid 1-day partial month collisions
            sample_day = days[min(4, len(days) - 1)]
            first_dt = datetime.strptime(sample_day["date"], "%Y-%m-%d")
            m_name = first_dt.strftime("%b")
            if m_name != last_month and (w_idx - last_label_week) >= 2:
                month_labels.append(
                    f'    <text x="{wx:.1f}" y="{grid_y0 - 9}" fill="#64748b" '
                    f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5">{m_name}</text>'
                )
                last_month = m_name
                last_label_week = w_idx

        for day in days:
            wd = int(day["weekday"])
            cnt = int(day["contributionCount"])
            dy = grid_y0 + wd * pitch
            fill = map_heatmap_color(cnt, max_count)
            pulse = ""
            if cnt >= max(3, int(max_count * 0.6)):
                delay = f"{(w_idx % 12) * 0.28:.2f}s"
                pulse = (
                    f'<animate attributeName="opacity" values="0.78;1;0.78" '
                    f'dur="3.2s" begin="{delay}" repeatCount="indefinite"/>'
                )
            cells_svg.append(
                f'    <rect x="{wx:.1f}" y="{dy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.5" '
                f'fill="{fill}" stroke="#0b101b" stroke-opacity="0.45" stroke-width="0.6">{pulse}</rect>'
            )

    weekday_labels = "\n".join([
        f'    <text x="32" y="{grid_y0 + 1 * pitch + 9.5:.1f}" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5">Mon</text>',
        f'    <text x="32" y="{grid_y0 + 3 * pitch + 9.5:.1f}" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5">Wed</text>',
        f'    <text x="32" y="{grid_y0 + 5 * pitch + 9.5:.1f}" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5">Fri</text>',
    ])

    legend_colors = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    legend_rects = "\n".join(
        f'      <rect x="{idx * 15}" y="0" width="11" height="11" rx="2.5" fill="{col}"/>'
        for idx, col in enumerate(legend_colors)
    )

    date_span = f'{stats["start_date"]} -> {stats["end_date"]}' if stats["start_date"] else "Rolling 12 months"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 282" width="920" height="282" role="img" aria-label="GitHub Contributions for {html.escape(username)}">
  <defs>
    <linearGradient id="ghBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b101b"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <clipPath id="ghClip">
      <rect x="1" y="1" width="918" height="280" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#ghClip)">
    <rect width="920" height="282" fill="url(#ghBg)"/>

    <!-- Header -->
    <circle cx="38" cy="27" r="4" fill="#34d399">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <text x="50" y="31" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="14.5" font-weight="800" letter-spacing="0.6">GITHUB CONTRIBUTIONS</text>
    <text x="888" y="31" text-anchor="end" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.8">{html.escape(date_span)}</text>

    <!-- KPI Strip -->
{chr(10).join(kpi_svg)}

    <!-- Heatmap Panel -->
    <rect x="24" y="114" width="872" height="140" rx="12" fill="#080c15" stroke="#1e293b" stroke-width="1"/>
{chr(10).join(month_labels)}
{weekday_labels}
{chr(10).join(cells_svg)}

    <!-- Footer Meta & Legend -->
    <text x="32" y="269" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5">Active days: {stats["active_days"]} · Peak day: {stats["peak_count"]} contributions</text>
    <g transform="translate(762, 259)">
      <text x="-34" y="9" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">Less</text>
{legend_rects}
      <text x="79" y="9" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">More</text>
    </g>
  </g>

  <rect x="1" y="1" width="918" height="280" rx="16" fill="none" stroke="#30363d" stroke-width="1.5"/>
</svg>
"""


def extract_external_oss_prs(user: dict[str, Any], username: str) -> list[dict[str, Any]]:
    """Collect public pull requests opened in external open-source projects."""
    prs = user.get("pullRequests", {}).get("nodes", [])
    external: list[dict[str, Any]] = []
    for pr in prs:
        repo = pr.get("repository") or {}
        owner = (repo.get("owner") or {}).get("login", "")
        if repo.get("isPrivate", True):
            continue
        if owner.lower() == username.lower():
            continue
        external.append(pr)
    return external


def _truncate(text: str, limit: int = 58) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def render_oss_contributions_svg(user: dict[str, Any], username: str) -> str:
    """Render external Open Source Contributions card without personal repositories."""
    external_prs = extract_external_oss_prs(user, username)
    state_rank = {"OPEN": 0, "MERGED": 1, "CLOSED": 2}
    external_prs.sort(key=lambda pr: (state_rank.get(pr["state"], 3), pr["createdAt"]), reverse=False)
    # Keep newest first within same state rank
    external_prs.sort(key=lambda pr: pr["createdAt"], reverse=True)
    external_prs.sort(key=lambda pr: state_rank.get(pr["state"], 3))

    merged_or_open = sum(1 for pr in external_prs if pr["state"] in ("OPEN", "MERGED"))
    unique_ecosystems = len({(pr["repository"]["nameWithOwner"].split("/")[-1]) for pr in external_prs})

    shown = external_prs[:3]
    row_h = 46
    card_h = max(214, 86 + len(shown) * (row_h + 10))
    summary_h = card_h - 78

    rows_svg: list[str] = []
    if not shown:
        rows_svg.append(
            '    <rect x="308" y="64" width="584" height="84" rx="10" fill="#0d1422" stroke="#1e293b"/>\n'
            '    <text x="600" y="110" text-anchor="middle" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">Actively exploring upstream open-source issues and PRs</text>'
        )
    else:
        for idx, pr in enumerate(shown):
            ry = 56 + idx * (row_h + 10)
            state = pr["state"]
            if state == "MERGED":
                badge_col, badge_bg = "#a78bfa", "#1e1635"
            elif state == "OPEN":
                badge_col, badge_bg = "#34d399", "#0b2922"
            else:
                badge_col, badge_bg = "#94a3b8", "#1e293b"

            project_label = pr["repository"]["nameWithOwner"].split("/")[-1]
            pr_num = pr["url"].rstrip("/").split("/")[-1]
            date_str = pr["createdAt"][:10]
            title = html.escape(_truncate(pr["title"], 52))

            rows_svg.append(
                f'    <g transform="translate(304, {ry})">\n'
                f'      <rect width="588" height="{row_h}" rx="10" fill="#0d1422" stroke="#1e293b" stroke-width="1.1"/>\n'
                f'      <rect x="12" y="12" width="62" height="22" rx="6" fill="{badge_bg}" stroke="{badge_col}" stroke-opacity="0.5"/>\n'
                f'      <text x="43" y="26.5" text-anchor="middle" fill="{badge_col}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" font-weight="700">{state}</text>\n'
                f'      <text x="86" y="22" fill="#f8fafc" font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12.5" font-weight="600">{title}</text>\n'
                f'      <text x="86" y="37" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.2">#{html.escape(pr_num)} · {html.escape(project_label)} · {date_str}</text>\n'
                f"    </g>"
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 {card_h}" width="920" height="{card_h}" role="img" aria-label="Open Source Contributions">
  <defs>
    <linearGradient id="ossBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b101b"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <clipPath id="ossClip">
      <rect x="1" y="1" width="918" height="{card_h - 2}" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#ossClip)">
    <rect width="920" height="{card_h}" fill="url(#ossBg)"/>

    <!-- Header -->
    <circle cx="38" cy="27" r="4" fill="#38bdf8">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.1s" repeatCount="indefinite"/>
    </circle>
    <text x="50" y="31" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="14.5" font-weight="800" letter-spacing="0.6">OPEN SOURCE CONTRIBUTIONS</text>
    <text x="888" y="31" text-anchor="end" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.8">Upstream Pull Requests &amp; Fixes</text>

    <!-- Left Summary Column -->
    <g transform="translate(28, 54)">
      <rect width="254" height="{summary_h}" rx="12" fill="#080c15" stroke="#1e293b" stroke-width="1.1"/>
      <text x="18" y="24" fill="#38bdf8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="700">UPSTREAM IMPACT</text>

      <text x="18" y="57" fill="#f8fafc" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="27" font-weight="800">{len(external_prs)}</text>
      <text x="52" y="53" fill="#94a3b8" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12">External PRs submitted</text>

      <line x1="18" y1="71" x2="236" y2="71" stroke="#1e293b" stroke-width="1"/>
      <text x="18" y="91" fill="#cbd5e1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">Active / Merged: {merged_or_open}</text>
      <text x="18" y="109" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">Upstream Targets: {unique_ecosystems}</text>
      <text x="18" y="127" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5">Focus: Core Fixes · MCP</text>
    </g>

    <!-- Right PR Contribution Entries -->
{chr(10).join(rows_svg)}
  </g>

  <rect x="1" y="1" width="918" height="{card_h - 2}" rx="16" fill="none" stroke="#30363d" stroke-width="1.5"/>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate GitHub & OSS contribution SVGs")
    parser.add_argument("--username", default="khiemtt31", help="GitHub username")
    parser.add_argument("--snapshot", default="", help="Optional local JSON snapshot file")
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

    GH_OUT.parent.mkdir(parents=True, exist_ok=True)
    GH_OUT.write_text(render_github_contributions_svg(user, args.username), encoding="utf-8")
    OSS_OUT.write_text(render_oss_contributions_svg(user, args.username), encoding="utf-8")
    print(f"Wrote {GH_OUT} and {OSS_OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
