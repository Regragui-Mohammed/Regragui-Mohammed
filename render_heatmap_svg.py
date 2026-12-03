import json
from datetime import datetime

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]

def render_heatmap():
    with open("data/contributions.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    days = data["days"]
    total = data["total"]
    streak = data["current_streak"]
    longest = data["longest_streak"]

    # Group into weeks (columns starting Sunday)
    weeks = []
    current_week = []
    for d in days:
        dt = datetime.strptime(d["date"], "%Y-%m-%d")
        dow = (dt.weekday() + 1) % 7  # Sun=0 .. Sat=6
        if dow == 0 and current_week:
            weeks.append(current_week)
            current_week = []
        current_week.append((dow, d))
    if current_week:
        weeks.append(current_week)

    weeks = weeks[-53:]
    w, h = 860, 178
    start_x, start_y = 32, 34
    cell, gap = 12, 3.2

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '  <style>',
        '    @keyframes pop { 0% { opacity: 0; transform: translateY(-4px); } 100% { opacity: 1; transform: translateY(0); } }',
        '    .box { opacity: 0; animation: pop 0.35s ease-out forwards; }',
        '  </style>',
        f'  <rect width="100%" height="100%" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>',
        f'  <text x="32" y="21" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="12" fill="#c9d1d9">{total:,} contributions in the last year</text>',
        f'  <text x="828" y="21" text-anchor="end" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11.5" fill="#8b949e">streak: {streak}d · best: {longest}d</text>',
    ]

    for col_idx, week in enumerate(weeks):
        for dow, d in week:
            x = start_x + col_idx * (cell + gap)
            y = start_y + dow * (cell + gap)
            lvl = min(len(PALETTE) - 1, max(0, d["level"]))
            color = PALETTE[lvl]
            delay = (col_idx + dow) * 0.015
            lines.append(
                f'  <rect class="box" x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" '
                f'fill="{color}" style="animation-delay: {delay:.3f}s"/>'
            )

    # Footer legend
    fy = 158
    lines.append(f'  <text x="32" y="{fy}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11" fill="#8b949e">@Regragui-Mohammed · auto-synced daily</text>')
    lx = 715
    lines.append(f'  <text x="{lx - 8}" y="{fy}" text-anchor="end" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11" fill="#8b949e">Less</text>')
    for i, col in enumerate(PALETTE):
        lines.append(f'  <rect x="{lx + i * 15}" y="{fy - 10}" width="11" height="11" rx="2" fill="{col}"/>')
    lines.append(f'  <text x="{lx + len(PALETTE) * 15 + 6}" y="{fy}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11" fill="#8b949e">More</text>')
    lines.append('</svg>')

    with open("contrib-heatmap.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("Generated contrib-heatmap.svg")

if __name__ == "__main__":
    render_heatmap()