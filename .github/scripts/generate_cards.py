import os
import json
import html
import urllib.request
from datetime import datetime, timedelta, timezone
from collections import defaultdict

# ================= CONFIGURATION =================
USERNAME = os.environ.get("GH_USERNAME", "Jathin-Devidi")
TOKEN = os.environ.get("GH_TOKEN")

ROLE_TAG = "AI & SYSTEMS ENGINEER"
DISPLAY_NAME = "Jathin Devidi"
SUBTITLE = "Multi-agent pipelines, RAG & systems in Python, Mojo & C++"
LOCATION_LINE = "HYDERABAD, INDIA · CS SOPHOMORE @ BITS PILANI · NIAT"
# =================================================

GRAPHQL_URL = "https://api.github.com/graphql"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    pullRequests(first: 100, states: MERGED, orderBy: {field: CREATED_AT, direction: DESC}) {
      nodes {
        title
        url
        mergedAt
        repository {
          name
          nameWithOwner
          owner {
            login
          }
        }
      }
    }
  }
}
"""


def fetch_github_data():
    if not TOKEN:
        raise RuntimeError("GH_TOKEN environment variable is missing.")

    now = datetime.now(timezone.utc)
    one_year_ago = now - timedelta(days=364)

    payload = json.dumps({
        "query": QUERY,
        "variables": {
            "login": USERNAME,
            "from": one_year_ago.isoformat(),
            "to": now.isoformat(),
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Profile-SVG-Generator"
        }
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        if "errors" in data:
            raise RuntimeError(f"GraphQL error: {data['errors']}")
        return data["data"]["user"]


def calculate_streak(days):
    sorted_days = sorted(days, key=lambda d: d["date"])
    current_streak = 0
    max_streak = 0
    for idx, d in enumerate(sorted_days):
        if d["contributionCount"] > 0:
            current_streak += 1
            max_streak = max(max_streak, current_streak)
        else:
            if idx != len(sorted_days) - 1:
                current_streak = 0
    return max_streak


def get_heat_color(count):
    if count == 0:
        return "#1f1b24"
    elif count <= 2:
        return "#4a2c40"
    elif count <= 5:
        return "#8c3b5e"
    elif count <= 10:
        return "#d95f59"
    else:
        return "#f5a65b"


def generate_header_svg(days, total_contribs, merged_pr_count, org_count, streak):
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    weeks = weeks[-28:]

    rects = []
    cell_size = 6.5
    gap = 2.0
    start_x = 18
    start_y = 18

    for col_idx, week in enumerate(weeks):
        for row_idx, day in enumerate(week):
            x = start_x + col_idx * (cell_size + gap)
            y = start_y + row_idx * (cell_size + gap)
            color = get_heat_color(day["contributionCount"])
            rects.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_size}" '
                f'height="{cell_size}" rx="1.2" fill="{color}"/>'
            )

    grid_svg = "\n    ".join(rects)

    svg = f"""<svg width="840" height="220" viewBox="0 0 840 220" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    @keyframes spin {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .vinyl-spin {{
      transform-origin: 360px 110px;
      animation: spin 12s linear infinite;
    }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    .serif {{ font-family: Georgia, "Times New Roman", serif; }}
  </style>

  <!-- Background Card -->
  <rect width="840" height="220" rx="8" fill="#16141a" stroke="#2a2631" stroke-width="1"/>

  <!-- Left Heatmap Box -->
  <rect x="12" y="12" width="256" height="196" rx="4" fill="#121015"/>
  {grid_svg}
  <text x="20" y="196" fill="#7d7687" font-size="7.5" letter-spacing="1.2" class="mono">365 DAYS OF CONTRIBUTIONS</text>

  <!-- Center Vinyl Record -->
  <g class="vinyl-spin">
    <circle cx="360" cy="110" r="88" fill="#0d0c0f" stroke="#28252e" stroke-width="1.5"/>
    <circle cx="360" cy="110" r="76" fill="none" stroke="#1d1b22" stroke-width="0.8"/>
    <circle cx="360" cy="110" r="64" fill="none" stroke="#1d1b22" stroke-width="0.8"/>
    <circle cx="360" cy="110" r="52" fill="none" stroke="#1d1b22" stroke-width="0.8"/>
    <circle cx="360" cy="110" r="40" fill="none" stroke="#1d1b22" stroke-width="0.8"/>
    <circle cx="360" cy="110" r="28" fill="#e58e4c"/>
    <circle cx="360" cy="110" r="4" fill="#16141a"/>
    <text x="360" y="123" text-anchor="middle" fill="#16141a" font-size="6.5" font-weight="bold" class="mono">SIDE A</text>
  </g>

  <!-- Divider Mask -->
  <rect x="445" y="1" width="394" height="218" rx="7" fill="#16141a"/>
  <line x1="445" y1="12" x2="445" y2="208" stroke="#26222c" stroke-width="1"/>

  <!-- Right Typography & Metrics -->
  <text x="472" y="42" fill="#e58e4c" font-size="9" font-weight="600" letter-spacing="1.6" class="mono">{html.escape(ROLE_TAG)}</text>
  <text x="472" y="70" fill="#f4f2f7" font-size="25" font-weight="700" class="sans">{html.escape(DISPLAY_NAME)}</text>
  <text x="472" y="92" fill="#c7c2cf" font-size="13" font-style="italic" class="serif">{html.escape(SUBTITLE)}</text>
  <text x="472" y="114" fill="#7d7687" font-size="8.5" letter-spacing="1" class="mono">{html.escape(LOCATION_LINE)}</text>
  <text x="472" y="127" fill="#5e5866" font-size="7.5" letter-spacing="0.8" class="mono">LEFT: ONE SQUARE PER DAY OF CONTRIBUTIONS</text>

  <!-- 4 Stat Columns -->
  <text x="472" y="168" fill="#f4f2f7" font-size="20" font-weight="700" class="sans">{merged_pr_count}</text>
  <text x="472" y="182" fill="#7d7687" font-size="7.5" letter-spacing="1" class="mono">MERGED PRS</text>

  <text x="556" y="168" fill="#f4f2f7" font-size="20" font-weight="700" class="sans">{org_count}</text>
  <text x="556" y="182" fill="#7d7687" font-size="7.5" letter-spacing="1" class="mono">ORGS</text>

  <text x="625" y="168" fill="#f4f2f7" font-size="20" font-weight="700" class="sans">{total_contribs}</text>
  <text x="625" y="182" fill="#7d7687" font-size="7.5" letter-spacing="1" class="mono">CONTRIBUTIONS</text>

  <text x="728" y="168" fill="#f4f2f7" font-size="20" font-weight="700" class="sans">{streak}</text>
  <text x="728" y="182" fill="#7d7687" font-size="7.5" letter-spacing="1" class="mono">DAY STREAK</text>
</svg>
"""
    os.makedirs("assets", exist_ok=True)
    with open("assets/header.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def generate_prs_svg(external_prs, one_year_ago):
    org_groups = defaultdict(list)
    repos_seen = set()

    for pr in external_prs:
        merged_dt = datetime.fromisoformat(pr["mergedAt"].replace("Z", "+00:00"))
        owner = pr["repository"]["owner"]["login"]
        repo_full = pr["repository"]["nameWithOwner"]
        org_groups[owner].append((merged_dt, repo_full))
        repos_seen.add(repo_full)

    sorted_orgs = sorted(org_groups.items(), key=lambda x: len(x[1]), reverse=True)[:9]
    total_prs = sum(len(items) for _, items in org_groups.items())
    total_orgs = len(org_groups)
    total_repos = len(repos_seen)

    row_height = 34
    header_height = 68
    height = max(140, header_height + len(sorted_orgs) * row_height + 20)

    timeline_start = 280
    timeline_width = 475
    month_labels = []
    for m in range(12):
        dt = one_year_ago + timedelta(days=int(m * 30.4))
        x = timeline_start + (m / 11.5) * timeline_width
        month_labels.append(
            f'<text x="{x:.1f}" y="52" fill="#7d7687" font-size="9" class="mono">{dt.strftime("%b")}</text>'
        )

    palette = ["#e58e4c", "#e05a6d", "#56b6c2", "#61afef", "#98c379", "#c678dd"]
    rows_svg = []

    for idx, (org, items) in enumerate(sorted_orgs):
        y = header_height + idx * row_height + 16
        unique_repos = {r for _, r in items}
        label_text = html.escape(org if len(unique_repos) > 1 else list(unique_repos)[0])
        sub_text = f"{len(unique_repos)} repos" if len(unique_repos) > 1 else ""
        color = palette[idx % len(palette)]

        rows_svg.append(
            f'<line x1="{timeline_start}" y1="{y}" x2="{timeline_start + timeline_width}" '
            f'y2="{y}" stroke="#26232c" stroke-width="1"/>'
        )
        rows_svg.append(
            f'<text x="22" y="{y + 3}" fill="#d8d4e0" font-size="11" class="mono">{label_text} '
            f'<tspan fill="#6e6878" font-size="9.5">{sub_text}</tspan></text>'
        )

        for merged_dt, _ in items:
            progress = (merged_dt - one_year_ago).total_seconds() / (365 * 86400)
            cx = timeline_start + max(0.0, min(1.0, progress)) * timeline_width
            rows_svg.append(f'<circle cx="{cx:.1f}" cy="{y}" r="3.5" fill="{color}" opacity="0.9"/>')

        rows_svg.append(
            f'<rect x="780" y="{y - 9}" width="26" height="18" rx="9" '
            f'fill="#232029" stroke="{color}" stroke-width="0.8"/>'
        )
        rows_svg.append(
            f'<text x="793" y="{y + 3}" text-anchor="middle" fill="{color}" '
            f'font-size="9.5" font-weight="bold" class="mono">{len(items)}</text>'
        )

    svg = f"""<svg width="840" height="{height}" viewBox="0 0 840 {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
  </style>

  <rect width="840" height="{height}" rx="8" fill="#16141a" stroke="#2a2631" stroke-width="1"/>

  <text x="22" y="30" fill="#f4f2f7" font-size="13" font-weight="600" class="sans">Merged pull requests in other projects</text>
  <text x="815" y="30" text-anchor="end" fill="#7d7687" font-size="10" class="mono">{total_prs} PRs · {total_repos} repos · {total_orgs} orgs</text>

  {"".join(month_labels)}
  {"".join(rows_svg)}
</svg>
"""
    with open("assets/prs.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    user_data = fetch_github_data()
    calendar = user_data["contributionsCollection"]["contributionCalendar"]
    total_contribs = calendar["totalContributions"]

    all_days = []
    for w in calendar["weeks"]:
        all_days.extend(w["contributionDays"])

    streak = calculate_streak(all_days)
    one_year_ago = datetime.now(timezone.utc) - timedelta(days=365)

    # Filter to external PRs merged in the last 365 days
    all_prs = user_data["pullRequests"]["nodes"]
    external_prs = [
        pr for pr in all_prs
        if pr["repository"]["owner"]["login"].lower() != USERNAME.lower()
        and datetime.fromisoformat(pr["mergedAt"].replace("Z", "+00:00")) >= one_year_ago
    ]
    unique_orgs = {pr["repository"]["owner"]["login"] for pr in external_prs}

    generate_header_svg(
        days=all_days,
        total_contribs=total_contribs,
        merged_pr_count=len(external_prs),
        org_count=len(unique_orgs),
        streak=streak
    )
    generate_prs_svg(external_prs, one_year_ago)
    print("Successfully generated assets/header.svg and assets/prs.svg")


if __name__ == "__main__":
    main()
