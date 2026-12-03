import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
USERNAME = os.environ.get("GITHUB_USERNAME", "Regragui-Mohammed")

GRAPHQL_LEVELS = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

GRAPHQL_VIEWER_QUERY = """
query {
  viewer {
    login
    contributionsCollection {
      contributionCalendar {
        totalContributions
        months {
          name
          totalWeeks
        }
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

GRAPHQL_USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        months {
          name
          totalWeeks
        }
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""


def _parse_graphql_calendar(calendar: dict) -> tuple[int, list[dict], list[dict]]:
    """Extract total, days, and month week-spans from GraphQL contributionCalendar."""
    days = [
        {
            "date": day["date"],
            "level": GRAPHQL_LEVELS.get(day["contributionLevel"], 0),
            "count": int(day["contributionCount"]),
        }
        for week in calendar["weeks"]
        for day in week["contributionDays"]
    ]
    months = [
        {"name": m["name"][:3], "weeks": int(m["totalWeeks"])}
        for m in calendar.get("months", [])
    ]
    return int(calendar["totalContributions"]), days, months


def _post_graphql(token: str, query: str, variables: dict | None = None) -> dict:
    """Execute a GitHub GraphQL request and validate errors."""
    resp = requests.post(
        "https://api.github.com/graphql",
        json={"query": query, "variables": variables or {}},
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-art-sync",
        },
        timeout=20,
    )
    resp.raise_for_status()
    payload = resp.json()
    if payload.get("errors"):
        raise RuntimeError(f"GraphQL error: {payload['errors']}")
    return payload["data"]


def _fetch_via_graphql(token: str) -> tuple[int, list[dict], list[dict]]:
    """Fetch full contribution calendar via GraphQL, preferring viewer for own private data."""
    viewer = _post_graphql(token, GRAPHQL_VIEWER_QUERY)["viewer"]
    if viewer and viewer.get("login", "").lower() == USERNAME.lower():
        return _parse_graphql_calendar(viewer["contributionsCollection"]["contributionCalendar"])

    user = _post_graphql(token, GRAPHQL_USER_QUERY, {"login": USERNAME})["user"]
    return _parse_graphql_calendar(user["contributionsCollection"]["contributionCalendar"])


def _fetch_via_scrape() -> tuple[int, list[dict], list[dict]]:
    """Fetch public contribution calendar HTML from GitHub profile endpoint."""
    url = f"https://github.com/users/{USERNAME}/contributions"
    resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    total_text = soup.find("h2", id="js-contribution-activity-description")
    total_count = 0
    if total_text:
        m = re.search(r"([\d,]+)", total_text.get_text())
        if m:
            total_count = int(m.group(1).replace(",", ""))

    months: list[dict] = []
    for td in soup.select("table.ContributionCalendar-grid thead td.ContributionCalendar-label"):
        visible = td.find("span", attrs={"aria-hidden": "true"})
        label = (visible.get_text(strip=True) if visible else td.get_text(strip=True))[:3]
        colspan = int(td.get("colspan") or 0)
        if label and colspan > 0:
            months.append({"name": label, "weeks": colspan})

    # Index tooltips once in O(N) instead of scanning DOM per day cell
    tooltips = {
        tip["for"]: tip.get_text(" ", strip=True)
        for tip in soup.select("tool-tip[for]")
        if tip.get("for")
    }

    days = []
    for cell in soup.select("td.ContributionCalendar-day"):
        date_str = cell.get("data-date")
        if not date_str:
            continue
        level = int(cell.get("data-level", 0))
        tip_id = cell.get("id")
        count = 0
        if tip_id and tip_id in tooltips:
            m = re.search(r"(\d+)\s+contribution", tooltips[tip_id])
            if m:
                count = int(m.group(1))
        days.append({"date": date_str, "level": level, "count": count})

    return total_count, days, months


def _compute_streaks(days: list[dict], today_str: str) -> tuple[int, int]:
    """Return (current_streak, longest_streak) ignoring future zero cells."""
    longest_streak = 0
    cur = 0
    for d in days:
        if d["count"] > 0 or d["level"] > 0:
            cur += 1
            longest_streak = max(longest_streak, cur)
        else:
            cur = 0

    current_streak = 0
    for d in reversed(days):
        if d["date"] > today_str:
            continue
        if d["count"] > 0 or d["level"] > 0:
            current_streak += 1
        elif d["date"] == today_str:
            continue
        else:
            break
    return current_streak, longest_streak


def fetch_contributions(output_path: str | Path = ROOT / "data" / "contributions.json") -> None:
    """Fetch GitHub contributions (GraphQL when token provided, HTML fallback) and cache JSON."""
    token = (
        os.environ.get("GH_PAT")
        or os.environ.get("CONTRIB_TOKEN")
        or os.environ.get("GH_TOKEN")
        or ""
    ).strip()

    total_count = 0
    days: list[dict] = []
    months: list[dict] = []
    source = "public-scrape"

    if token:
        try:
            total_count, days, months = _fetch_via_graphql(token)
            source = "graphql"
        except Exception as exc:
            print(f"GraphQL fetch failed ({exc}); falling back to public contributions page...")

    if not days:
        total_count, days, months = _fetch_via_scrape()
        source = "public-scrape"

    days.sort(key=lambda d: d["date"])
    if total_count == 0:
        total_count = sum(d["count"] for d in days)

    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    current_streak, longest_streak = _compute_streaks(days, today_str)

    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.exists():
        try:
            prev = json.loads(out_path.read_text(encoding="utf-8"))
            if (
                prev.get("username") == USERNAME
                and prev.get("total") == total_count
                and prev.get("current_streak") == current_streak
                and prev.get("longest_streak") == longest_streak
                and prev.get("months") == months
                and prev.get("days") == days
            ):
                print(
                    f"No contribution changes ({source}) | Total: {total_count} | Streak: {current_streak}d"
                )
                return
        except Exception:
            pass

    payload = {
        "username": USERNAME,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total": total_count,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "months": months,
        "days": days,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"Fetched {len(days)} days ({source}) | Total: {total_count} | Streak: {current_streak}d | Best: {longest_streak}d"
    )


if __name__ == "__main__":
    fetch_contributions()
