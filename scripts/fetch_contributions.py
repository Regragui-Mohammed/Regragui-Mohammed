import json
import re
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup

USERNAME = "Regragui-Mohammed"

def fetch_contributions():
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

    days = []
    for cell in soup.select("td.ContributionCalendar-day"):
        date_str = cell.get("data-date")
        level = int(cell.get("data-level", 0))
        if not date_str:
            continue
        tip_id = cell.get("id")
        count = 0
        if tip_id:
            tip = soup.find("tool-tip", attrs={"for": tip_id})
            if tip:
                m = re.search(r"(\d+)\s+contribution", tip.get_text())
                if m:
                    count = int(m.group(1))
        days.append({"date": date_str, "level": level, "count": count})

    days.sort(key=lambda d: d["date"])
    if total_count == 0:
        total_count = sum(d["count"] for d in days)

    longest_streak = 0
    cur = 0
    for d in days:
        if d["count"] > 0 or d["level"] > 0:
            cur += 1
            longest_streak = max(longest_streak, cur)
        else:
            cur = 0

    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    current_streak = 0
    for d in reversed(days):
        if d["count"] > 0 or d["level"] > 0:
            current_streak += 1
        elif d["date"] == today_str:
            continue
        else:
            break

    payload = {
        "username": USERNAME,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total": total_count,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "days": days,
    }
    with open("data/contributions.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Fetched {len(days)} days | Total: {total_count} | Streak: {current_streak}d")

if __name__ == "__main__":
    fetch_contributions()