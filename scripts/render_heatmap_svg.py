import json
import os
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
WEEKDAY_LABELS = [(1, "Mon"), (3, "Wed"), (5, "Fri")]


def _group_weeks(days: list[dict]) -> list[list[tuple[int, datetime, dict]]]:
    """Group contribution days into Sunday-first week columns."""
    weeks: list[list[tuple[int, datetime, dict]]] = []
    current_week: list[tuple[int, datetime, dict]] = []
    for d in days:
        dt = datetime.strptime(d["date"], "%Y-%m-%d")
        dow = (dt.weekday() + 1) % 7  # Sun=0 .. Sat=6
        if dow == 0 and current_week:
            weeks.append(current_week)
            current_week = []
        current_week.append((dow, dt, d))
    if current_week:
        weeks.append(current_week)
    return weeks[-53:]


def _month_labels(
    weeks: list[list[tuple[int, datetime, dict]]],
    months: list[dict] | None = None,
) -> list[tuple[int, str]]:
    """Compute month labels aligned with GitHub's exact week spans when available."""
    if months:
        labels: list[tuple[int, str]] = []
        col = 0
        for m in months:
            span = int(m.get("weeks", 0))
            if span >= 2 and col < len(weeks) - 1:
                labels.append((col, m["name"][:3]))
            col += span
        if labels:
            return labels

    labels = []
    last_month: tuple[int, int] | None = None
    last_col = -99

    for col_idx, week in enumerate(weeks):
        if col_idx >= len(weeks) - 1:
            continue
        month_dt = next((dt for _, dt, _ in week if dt.day == 1), week[0][1])
        ym = (month_dt.year, month_dt.month)
        if ym != last_month and (col_idx - last_col >= 2):
            labels.append((col_idx, month_dt.strftime("%b")))
            last_month = ym
            last_col = col_idx
    return labels


def render_heatmap(
    input_path: str | Path = ROOT / "data" / "contributions.json",
    output_path: str | Path = ROOT / "contrib-heatmap.svg",
) -> None:
    """Render compact animated SVG contribution heatmap with live shimmer accents."""
    static = os.environ.get("STATIC") == "1"
    data = json.loads(Path(input_path).read_text(encoding="utf-8"))

    username = data.get("username", "Regragui-Mohammed")
    days = data["days"]
    total = data["total"]
    streak = data["current_streak"]
    longest = data["longest_streak"]

    weeks = _group_weeks(days)
    w, h = 860, 192
    start_x, start_y = 56.0, 52.0
    cell, gap = 11.6, 3.1
    step = cell + gap

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "  <defs>",
        '    <linearGradient id="hm-sheen" x1="-30%" y1="0%" x2="0%" y2="0%">',
        '      <stop offset="0%" stop-color="#30363d"/>',
        '      <stop offset="50%" stop-color="#39d353"/>',
        '      <stop offset="100%" stop-color="#30363d"/>',
    ]
    if not static:
        lines.append(
            '      <animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="2.5 0" dur="5.5s" repeatCount="indefinite"/>'
        )
    lines.extend([
        "    </linearGradient>",
        "  </defs>",
        "  <style>",
        "    .t { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }",
        "    .l1 { fill: #0e4429; } .l2 { fill: #006d32; } .l3 { fill: #26a641; } .l4 { fill: #39d353; }",
    ])
    if not static:
        lines.extend([
            "    @keyframes pop { 0% { opacity: 0; transform: translateY(-3px); } 100% { opacity: 1; transform: translateY(0); } }",
            "    @keyframes glow4 { 0%, 100% { fill: #39d353; } 50% { fill: #69f07f; } }",
            "    @keyframes live { 0%, 100% { opacity: 0.4; } 50% { opacity: 1; } }",
            "    .c { opacity: 0; animation: pop 0.32s ease-out forwards; }",
            "    .l4 { animation: glow4 2.8s ease-in-out infinite; }",
            "    .live { animation: live 2s ease-in-out infinite; }",
            "    @media (prefers-reduced-motion: reduce) { .c, .l4, .live { opacity: 1 !important; animation: none !important; } }",
        ])
    lines.extend([
        "  </style>",
        f'  <rect width="{w}" height="{h}" rx="10" fill="#0d1117" stroke="url(#hm-sheen)" stroke-width="1"/>',
        f'  <text class="t" x="24" y="24" font-size="12" fill="#c9d1d9">{total:,} contributions in the last year</text>',
        f'  <text class="t" x="836" y="24" text-anchor="end" font-size="11.5" fill="#8b949e">streak: {streak}d · best: {longest}d</text>',
    ])

    for col_idx, label in _month_labels(weeks, data.get("months")):
        x = start_x + col_idx * step
        lines.append(f'  <text class="t" x="{x:.1f}" y="44" font-size="10.5" fill="#8b949e">{label}</text>')

    for dow, name in WEEKDAY_LABELS:
        y = start_y + dow * step + 9.2
        lines.append(f'  <text class="t" x="24" y="{y:.1f}" font-size="10.5" fill="#8b949e">{name}</text>')

    lines.append('  <g fill="#161b22">')
    for col_idx, week in enumerate(weeks):
        x = start_x + col_idx * step
        if static:
            lines.append("    <g>")
        else:
            lines.append(f'    <g class="c" style="animation-delay:{col_idx * 0.014:.3f}s">')
        for dow, _, d in week:
            y = start_y + dow * step
            lvl = min(len(PALETTE) - 1, max(0, d["level"]))
            cls = f' class="l{lvl}"' if lvl > 0 else ""
            lines.append(f'      <rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5"{cls}/>')
        lines.append("    </g>")
    lines.append("  </g>")

    fy = 175
    live_cls = "" if static else ' class="live"'
    lines.append(f'  <circle{live_cls} cx="27.5" cy="{fy - 3.5}" r="3" fill="#39d353"/>')
    lines.append(
        f'  <text class="t" x="36" y="{fy}" font-size="11" fill="#8b949e">@{username} · auto-synced daily</text>'
    )
    lx = 735.0
    lines.append(f'  <text class="t" x="{lx - 7:.0f}" y="{fy}" text-anchor="end" font-size="11" fill="#8b949e">Less</text>')
    for i, col in enumerate(PALETTE):
        lines.append(f'  <rect x="{lx + i * 14.5:.1f}" y="{fy - 10}" width="11" height="11" rx="2" fill="{col}"/>')
    lines.append(f'  <text class="t" x="836" y="{fy}" text-anchor="end" font-size="11" fill="#8b949e">More</text>')
    lines.append("</svg>")

    out_path = Path(output_path)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out_path} ({len(lines)} lines, {out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    render_heatmap()
