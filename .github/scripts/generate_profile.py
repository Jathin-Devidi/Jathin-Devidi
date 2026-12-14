import os
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from collections import defaultdict

USERNAME = os.environ.get("GH_USERNAME", "Jathin-Devidi")
TOKEN = os.environ["GITHUB_TOKEN"]

GRAPHQL_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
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
      totalCount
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

def run_graphql(from_dt, to_dt):
    payload = json.dumps({
        "query": GRAPHQL_QUERY,
        "variables": {"login": USERNAME, "from": from_dt, "to": to_dt}
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Profile-SVG-Generator"
        }
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))["data"]["user"]

def compute_streak(days):
    days_sorted = sorted(days, key=lambda d: d["date"])
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    yesterday_str = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    
    streak = 0
    for d in reversed(days_sorted):
        if d["date"] > today_str:
            continue
        if d["contributionCount"] > 0:
            streak += 1
        elif d["date"] in (today_str, yesterday_str) and streak == 0:
            continue
        else:
            break
    return streak

def build_hero_svg(weeks, total_contribs, merged_prs_count, orgs_count, streak):
    # Warm dark theme matching the reference screenshot
    bg_color = "#12100e"
    card_stroke = "#26221e"
    palette = ["#231d28", "#4c2c52", "#8e3b63", "#d46a4e", "#f6bd60"]
    
    # Take last 19 weeks (19 cols x 7 rows = 133 days grid like reference)
    recent_weeks = weeks[-19:] if len(weeks) >= 19 else weeks
    total_days_shown = sum(len(w["contributionDays"]) for w in recent_weeks)
    
    cells_svg = []
    for col_idx, week in enumerate(recent_weeks):
        for row_idx, day in enumerate(week["contributionDays"]):
            c = day["contributionCount"]
            color = palette[0] if c == 0 else palette[1] if c <= 2 else palette[2] if c <= 5 else palette[3] if c <= 9 else palette[4]
            x = 24 + col_idx * 17
            y = 24 + row_idx * 34
            cells_svg.append(f'<rect x="{x}" y="{y}" width="13" height="29" rx="3" fill="{color}"/>')

    # Vinyl record grooves
    grooves = []
    for r in range(52, 128, 7):
        grooves.append(f'<circle cx="445" cy="148" r="{r}" fill="none" stroke="#262422" stroke-width="1.2"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="296" viewBox="0 0 880 296">
  <rect width="880" height="296" rx="14" fill="{bg_color}" stroke="{card_stroke}" stroke-width="1.5"/>
  
  <!-- Vinyl Record Graphic -->
  <circle cx="445" cy="148" r="132" fill="#171615" stroke="#2c2926" stroke-width="1.5"/>
  {''.join(grooves)}
  <circle cx="445" cy="148" r="44" fill="#e89b4c"/>
  <circle cx="445" cy="148" r="6" fill="#12100e"/>
  <text x="445" y="176" text-anchor="middle" fill="#12100e" font-family="monospace" font-size="11" font-weight="bold" transform="rotate(-22 445 148)">JD26</text>

  <!-- Left Heatmap Box -->
  <rect x="14" y="14" width="342" height="268" rx="10" fill="#18141a" stroke="#2c2430" stroke-width="1"/>
  {''.join(cells_svg)}
  <text x="26" y="272" fill="#a89f96" font-family="monospace" font-size="10.5" letter-spacing="1.5">{total_days_shown} DAYS OF CONTRIBUTIONS</text>

  <!-- Right Bio & Stats -->
  <text x="530" y="62" fill="#e89b4c" font-family="monospace" font-size="11.5" font-weight="bold" letter-spacing="2">AI/ML & SYSTEMS ENGINEER</text>
  <text x="530" y="102" fill="#f7f3ee" font-family="system-ui, -apple-system, sans-serif" font-size="34" font-weight="800">Jathin Devidi</text>
  <text x="530" y="130" fill="#d6cec5" font-family="Georgia, serif" font-style="italic" font-size="17">Multi-agent systems, Mojo & C++</text>
  
  <text x="530" y="160" fill="#8f877e" font-family="monospace" font-size="10.5" letter-spacing="1">HYDERABAD, INDIA · CS SOPHOMORE @ BITS PILANI</text>
  <text x="530" y="178" fill="#8f877e" font-family="monospace" font-size="10.5" letter-spacing="1">LEFT: ONE COLUMN PER WEEK OF CONTRIBUTIONS</text>

  <!-- 4 Stat Columns -->
  <text x="530" y="226" fill="#f7f3ee" font-family="system-ui, sans-serif" font-size="26" font-weight="700">{merged_prs_count}</text>
  <text x="530" y="244" fill="#8f877e" font-family="monospace" font-size="10" letter-spacing="1">MERGED PRS</text>

  <text x="625" y="226" fill="#f7f3ee" font-family="system-ui, sans-serif" font-size="26" font-weight="700">{orgs_count}</text>
  <text x="625" y="244" fill="#8f877e" font-family="monospace" font-size="10" letter-spacing="1">ORGS</text>

  <text x="695" y="226" fill="#f7f3ee" font-family="system-ui, sans-serif" font-size="26" font-weight="700">{total_contribs}</text>
  <text x="695" y="244" fill="#8f877e" font-family="monospace" font-size="10" letter-spacing="1">CONTRIBUTIONS</text>

  <text x="802" y="226" fill="#f7f3ee" font-family="system-ui, sans-serif" font-size="26" font-weight="700">{streak}</text>
  <text x="802" y="244" fill="#8f877e" font-family="monospace" font-size="10" letter-spacing="1">DAY STREAK</text>
</svg>"""
    return svg

def build_pr_timeline_svg(external_prs, year):
    # Group PRs by owner/org (or owner/repo if single repo)
    grouped = defaultdict(list)
    repos_set = set()
    orgs_set = set()
    for pr in external_prs:
        owner = pr["repository"]["owner"]["login"]
        nwo = pr["repository"]["nameWithOwner"]
        repos_set.add(nwo)
        orgs_set.add(owner)
        grouped[owner].append(pr)

    # Sort orgs by PR count descending
    sorted_groups = sorted(grouped.items(), key=lambda x: len(x[1]), reverse=True)
    if not sorted_groups:
        sorted_groups = [("No external merged PRs yet", [])]

    row_height = 38
    header_height = 75
    height = header_height + len(sorted_groups) * row_height + 20
    
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    dot_colors = ["#e89b4c", "#d96b98", "#4ecdc4", "#9b7ede", "#5c9ce6"]
    
    month_labels = []
    for idx, m in enumerate(months):
        mx = 290 + idx * 42
        month_labels.append(f'<text x="{mx}" y="52" fill="#8b949e" font-family="monospace" font-size="11">{m}</text>')

    rows_svg = []
    for idx, (org, prs) in enumerate(sorted_groups):
        y = header_height + idx * row_height
        color = dot_colors[idx % len(dot_colors)]
        distinct_repos = {p["repository"]["nameWithOwner"] for p in prs}
        label = org if len(distinct_repos) > 1 or not prs else list(distinct_repos)[0]
        sublabel = f"  {len(distinct_repos)} repos" if len(distinct_repos) > 1 else ""
        
        search_url = f"https://github.com/pulls?q=is%3Apr+author%3A{USERNAME}+org%3A{org}+is%3Amerged" if prs else f"https://github.com/{USERNAME}"
        
        # Timeline track line
        line = f'<line x1="290" y1="{y}" x2="780" y2="{y}" stroke="#21262d" stroke-width="1.5"/>'
        
        # Plot dots by month/day
        xs = []
        dots = []
        for p in prs:
            dt = datetime.fromisoformat(p["mergedAt"].replace("Z", "+00:00"))
            day_of_year = dt.timetuple().tm_yday
            px = 290 + int((day_of_year / 366.0) * 485)
            xs.append(px)
            dots.append(f'<circle cx="{px}" cy="{y}" r="4.5" fill="{color}" stroke="#0d1117" stroke-width="1.5"><title>{p["title"]}</title></circle>')
        
        pill_bar = ""
        if len(xs) > 1:
            min_x, max_x = min(xs), max(xs)
            pill_bar = f'<rect x="{min_x - 6}" y="{y - 8}" width="{(max_x - min_x) + 12}" height="16" rx="8" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-opacity="0.45" stroke-width="1"/>'
        elif len(xs) == 1:
            pill_bar = f'<circle cx="{xs[0]}" cy="{y}" r="9" fill="{color}" fill-opacity="0.22"/>'

        badge = ""
        if prs:
            badge = f'''
            <rect x="802" y="{y - 10}" width="32" height="20" rx="10" fill="{color}" fill-opacity="0.2" stroke="{color}" stroke-width="1"/>
            <text x="818" y="{y + 4}" text-anchor="middle" fill="{color}" font-family="monospace" font-size="11" font-weight="bold">{len(prs)}</text>
            <text x="846" y="{y + 4}" fill="#8b949e" font-family="sans-serif" font-size="12">↗</text>
            '''

        rows_svg.append(f'''
        <a href="{search_url}" target="_blank">
          <text x="20" y="{y + 4}" fill="#e6edf3" font-family="monospace" font-size="12.5" font-weight="600">{label}<tspan fill="#7d8590" font-weight="normal">{sublabel}</tspan></text>
          {line}
          {pill_bar}
          {''.join(dots)}
          {badge}
        </a>
        ''')

    total_ext_prs = len(external_prs)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}">
  <rect width="880" height="{height}" rx="12" fill="#0d1117" stroke="#21262d" stroke-width="1"/>
  <text x="20" y="28" fill="#f0f6fc" font-family="system-ui, sans-serif" font-size="16" font-weight="700">Merged pull requests in other projects</text>
  <text x="855" y="28" text-anchor="end" fill="#8b949e" font-family="monospace" font-size="11.5">{total_ext_prs} PRs · {len(repos_set)} repos · {len(orgs_set)} orgs</text>
  <text x="290" y="36" fill="#8b949e" font-family="monospace" font-size="10">{year}</text>
  {''.join(month_labels)}
  {''.join(rows_svg)}
</svg>"""
    return svg

def main():
    now = datetime.now(timezone.utc)
    one_year_ago = now - timedelta(days=365)
    user_data = run_graphql(one_year_ago.isoformat(), now.isoformat())
    
    cal = user_data["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    
    total_contribs = cal["totalContributions"]
    streak = compute_streak(all_days)
    
    all_merged_prs = user_data["pullRequests"]["nodes"]
    # Filter PRs in repositories not owned by USERNAME
    external_prs = [
        p for p in all_merged_prs
        if p["repository"]["owner"]["login"].lower() != USERNAME.lower()
    ]
    orgs_count = len({p["repository"]["owner"]["login"] for p in external_prs})
    
    os.makedirs("assets", exist_ok=True)
    with open("assets/hero.svg", "w", encoding="utf-8") as f:
        f.write(build_hero_svg(weeks, total_contribs, len(external_prs), orgs_count, streak))
        
    with open("assets/pr-timeline.svg", "w", encoding="utf-8") as f:
        f.write(build_pr_timeline_svg(external_prs, now.year))

if __name__ == "__main__":
    main()
