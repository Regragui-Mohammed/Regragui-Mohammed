import html
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Crisp vector icons in a 16x16 viewBox coordinate system
ICONS = {
    "code": '<path d="M5.5 4.5L2 8l3.5 3.5M10.5 4.5L14 8l-3.5 3.5M9 3l-2 10" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
    "ai": '<path d="M8 1.5l1.6 4.1L13.7 7.2 9.6 8.8 8 13l-1.6-4.2L2.3 7.2l4.1-1.6z" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/><circle cx="13" cy="2.5" r="1" fill="{c}"/>',
    "layers": '<path d="M8 2L2 5.2 8 8.4l6-3.2L8 2zM2 8.2L8 11.4l6-3.2M2 11.2L8 14.4l6-3.2" fill="none" stroke="{c}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>',
    "shield": '<path d="M8 1.8L2.8 4v4.1c0 3.2 2.2 5.8 5.2 6.5 3-.7 5.2-3.3 5.2-6.5V4L8 1.8z" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/><path d="M5.8 8.2l1.6 1.6 3-3.2" fill="none" stroke="{c}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>',
    "db": '<ellipse cx="8" cy="4.2" rx="5" ry="2" fill="none" stroke="{c}" stroke-width="1.4"/><path d="M3 4.2v7.6c0 1.1 2.2 2 5 2s5-.9 5-2V4.2M3 8c0 1.1 2.2 2 5 2s5-.9 5-2" fill="none" stroke="{c}" stroke-width="1.4"/>',
}

HEADERS = [
    ("languages", "LANGUAGES", "8 TOOLS", "#58a6ff", "#102038", "code", 0.05),
    ("ai", "AI · ML · DATA SCIENCE", "13 TOOLS", "#ffbd2e", "#261f0d", "ai", 0.15),
    ("web", "BACKEND · FRONTEND", "10 TOOLS", "#bc8cff", "#1e1633", "layers", 0.25),
    ("secops", "LINUX · SECOPS", "9 TOOLS", "#ff7b72", "#2b1518", "shield", 0.35),
    ("infra", "DATA ENG · INFRA · QA", "12 TOOLS", "#39c5cf", "#0f242b", "db", 0.45),
]


def make_header_svg(
    slug: str,
    title: str,
    tag: str,
    accent: str,
    bg: str,
    icon_key: str,
    delay: float,
    output_dir: Path,
    static: bool,
) -> None:
    """Render an 860x34 animated terminal section divider header SVG."""
    w, h = 860, 34
    cx = w / 2.0
    font = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

    # Measure center pill safely from monospace title + tag width
    pill_w = round(len(title) * 7.6 + 62.0, 1)
    pill_h = 26.0
    pill_x = cx - pill_w / 2.0
    pill_y = (h - pill_h) / 2.0
    wing_gap = 12.0
    left_end = pill_x - wing_gap
    right_start = pill_x + pill_w + wing_gap
    wing_w = left_end - 12.0

    icon_svg = ICONS[icon_key].format(c=accent)
    grad_l = f"gl-{slug}"
    grad_r = f"gr-{slug}"
    sheen_id = f"sh-{slug}"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "  <defs>",
        f'    <linearGradient id="{grad_l}" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>',
        f'      <stop offset="100%" stop-color="{accent}" stop-opacity="0.75"/>',
        "    </linearGradient>",
        f'    <linearGradient id="{grad_r}" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{accent}" stop-opacity="0.75"/>',
        f'      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>',
        "    </linearGradient>",
        f'    <linearGradient id="{sheen_id}" x1="-30%" y1="0%" x2="0%" y2="0%">',
        '      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>',
        f'      <stop offset="50%" stop-color="{accent}" stop-opacity="0.55"/>',
        '      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>',
        "" if static else f'      <animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="2.3 0" dur="3.6s" begin="{delay + 0.5:.2f}s" repeatCount="indefinite"/>',
        "    </linearGradient>",
        f'    <clipPath id="cp-{slug}"><rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="{pill_h:.0f}" rx="13"/></clipPath>',
        "  </defs>",
        "  <style>",
        f"    .t {{ font-family: {font}; }}",
    ]
    if not static:
        lines.extend(
            [
                "    @keyframes popIn { 0% { opacity: 0; transform: translateY(4px); } 100% { opacity: 1; transform: translateY(0); } }",
                f"    .hdr {{ opacity: 0; animation: popIn 0.4s ease-out {delay:.2f}s forwards; }}",
                "    @keyframes pulse { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }",
                "    .dot { animation: pulse 2.2s ease-in-out infinite; }",
                "    @media (prefers-reduced-motion: reduce) { .hdr, .dot { opacity: 1 !important; animation: none !important; } }",
            ]
        )
    lines.append("  </style>")

    cls = "" if static else ' class="hdr"'
    lines.append(f"  <g{cls}>")

    # Left and right flanking gradient lines expanding outward
    if static:
        lines.append(f'    <rect x="12" y="{h/2 - 0.75:.2f}" width="{wing_w:.1f}" height="1.5" rx="0.75" fill="url(#{grad_l})"/>')
        lines.append(f'    <rect x="{right_start:.1f}" y="{h/2 - 0.75:.2f}" width="{wing_w:.1f}" height="1.5" rx="0.75" fill="url(#{grad_r})"/>')
    else:
        lines.append(
            f'    <rect x="{left_end:.1f}" y="{h/2 - 0.75:.2f}" width="0" height="1.5" rx="0.75" fill="url(#{grad_l})">'
            f'<animate attributeName="x" from="{left_end:.1f}" to="12" dur="0.45s" begin="{delay + 0.1:.2f}s" fill="freeze"/>'
            f'<animate attributeName="width" from="0" to="{wing_w:.1f}" dur="0.45s" begin="{delay + 0.1:.2f}s" fill="freeze"/>'
            "</rect>"
        )
        lines.append(
            f'    <rect x="{right_start:.1f}" y="{h/2 - 0.75:.2f}" width="0" height="1.5" rx="0.75" fill="url(#{grad_r})">'
            f'<animate attributeName="width" from="0" to="{wing_w:.1f}" dur="0.45s" begin="{delay + 0.1:.2f}s" fill="freeze"/>'
            "</rect>"
        )

    # Center pill with subtle border glow + animated sheen sweep
    lines.append(
        f'    <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="{pill_h:.0f}" rx="13" fill="{bg}" stroke="{accent}" stroke-opacity="0.55" stroke-width="1"/>'
    )
    if not static:
        lines.append(
            f'    <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="{pill_h:.0f}" rx="13" fill="url(#{sheen_id})" opacity="0.28" clip-path="url(#cp-{slug})"/>'
        )
    # Icon on left inside pill + title + pulsing dot on right
    lines.append(f'    <g transform="translate({pill_x + 12:.1f}, {pill_y + 5:.1f})">{icon_svg}</g>')
    lines.append(
        f'    <text class="t" x="{cx + 4:.1f}" y="{pill_y + 17:.1f}" text-anchor="middle" font-size="11" font-weight="bold" letter-spacing="1.2" fill="#e6edf3">{html.escape(title)}</text>'
    )
    lines.append(
        f'    <circle class="dot" cx="{pill_x + pill_w - 13:.1f}" cy="{h / 2:.1f}" r="2.5" fill="{accent}"/>'
    )
    lines.append("  </g>")
    lines.append("</svg>")

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"header-{slug}.svg"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out_path}")


def main(output_dir: Path | None = None) -> None:
    """Generate all animated category header SVGs."""
    out_dir = output_dir or (ROOT / "assets")
    static = os.environ.get("STATIC") == "1"
    for slug, title, tag, accent, bg, icon_key, delay in HEADERS:
        make_header_svg(slug, title, tag, accent, bg, icon_key, delay, out_dir, static)


if __name__ == "__main__":
    main()
