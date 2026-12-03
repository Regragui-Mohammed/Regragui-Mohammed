import html
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Curated strictly from the user's repositories and profile bio
CATEGORIES = [
    {
        "title": "LANGUAGES",
        "accent": "#58a6ff",
        "bg": "#111f33",
        "border": "#1f426b",
        "skills": [
            "Python",
            "SQL",
            "JavaScript",
            "Bash / Shell",
            "HTML5",
            "CSS3",
            "LaTeX",
        ],
    },
    {
        "title": "AI, ML & DATA SCIENCE",
        "accent": "#ffbd2e",
        "bg": "#27200f",
        "border": "#574417",
        "skills": [
            "PyTorch",
            "scikit-learn",
            "spaCy",
            "TF-IDF",
            "LLaMA 3.2 (Ollama)",
            "RAG",
            "Claude API",
            "SMOTE",
            "Pandas",
            "NumPy",
            "Matplotlib",
            "Seaborn",
            "OpenCV",
            "Pillow",
            "Jupyter",
        ],
    },
    {
        "title": "BACKEND & FRONTEND",
        "accent": "#bc8cff",
        "bg": "#1f1833",
        "border": "#432f70",
        "skills": [
            "FastAPI",
            "Flask",
            "React",
            "Vite",
            "asyncio",
            "asyncpg",
            "Pydantic V2",
            "Recharts",
            "React Router",
            "REST APIs",
        ],
    },
    {
        "title": "LINUX & SECOPS",
        "accent": "#ff7b72",
        "bg": "#2b1618",
        "border": "#5e292d",
        "skills": [
            "Linux",
            "systemd",
            "nftables",
            "OpenSSL",
            "mTLS",
            "GPG RSA-4096",
            "POSIX ACLs",
            "chattr +i",
            "sudoers",
            "rsync",
            "SHA-256",
            "Zero-Trust",
        ],
    },
    {
        "title": "DATABASES, INFRA & QA",
        "accent": "#39c5cf",
        "bg": "#10252b",
        "border": "#1e4b54",
        "skills": [
            "TimescaleDB",
            "PostgreSQL",
            "Docker",
            "Grafana",
            "GitHub Actions",
            "pytest",
            "mypy",
            "Git",
        ],
    },
]


def _pill_width(label: str) -> float:
    """Estimate pill width safely using max monospace glyph advance (~6.8px at 11.5px)."""
    return round(len(label) * 6.8 + 22.0, 1)


def make_skills_svg(output_path: str | Path = ROOT / "skills.svg") -> None:
    """Render a color-coded terminal stack card SVG aligned to 860px README width."""
    static = os.environ.get("STATIC") == "1"
    font = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    w = 860
    pad_x = 24.0
    max_x = w - pad_x
    pill_h = 24.0
    pill_gap_x = 6.0
    pill_gap_y = 8.0

    # Pre-compute wrapped pill layout so total card height fits cleanly
    y = 58.0
    blocks: list[tuple[dict, float, list[tuple[str, float, float, float]]]] = []
    total_skills = 0

    for cat in CATEGORIES:
        header_y = y
        y += 14.0
        cur_x = pad_x
        cur_y = y
        placed: list[tuple[str, float, float, float]] = []

        for skill in cat["skills"]:
            pw = _pill_width(skill)
            if cur_x > pad_x and cur_x + pw > max_x:
                cur_x = pad_x
                cur_y += pill_h + pill_gap_y
            placed.append((skill, cur_x, cur_y, pw))
            cur_x += pw + pill_gap_x
            total_skills += 1

        blocks.append((cat, header_y, placed))
        y = cur_y + pill_h + 22.0

    footer_y = y + 8.0
    h = int(footer_y + 20.0)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "  <style>",
        f"    .t {{ font-family: {font}; }}",
    ]
    if not static:
        lines.extend(
            [
                "    @keyframes fadeUp { 0% { opacity: 0; transform: translateY(4px); } 100% { opacity: 1; transform: translateY(0); } }",
                "    .grp { opacity: 0; animation: fadeUp 0.35s ease-out forwards; }",
                "    @media (prefers-reduced-motion: reduce) { .grp { opacity: 1 !important; animation: none !important; } }",
            ]
        )
    lines.extend(
        [
            "  </style>",
            f'  <rect width="{w}" height="{h}" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>',
            '  <circle cx="18" cy="18" r="5" fill="#ff5f56"/>',
            '  <circle cx="36" cy="18" r="5" fill="#ffbd2e"/>',
            '  <circle cx="54" cy="18" r="5" fill="#27c93f"/>',
            f'  <text class="t" x="{w / 2:.0f}" y="22" text-anchor="middle" font-size="11.5" fill="#8b949e">skills.sh — stack across repositories</text>',
            f'  <line x1="0" y1="36" x2="{w}" y2="36" stroke="#21262d" stroke-width="1"/>',
        ]
    )

    for idx, (cat, header_y, placed) in enumerate(blocks):
        accent = cat["accent"]
        bg = cat["bg"]
        border = cat["border"]
        cls_attr = "" if static else f' class="grp" style="animation-delay:{0.06 + idx * 0.09:.2f}s"'
        lines.append(f"  <g{cls_attr}>")
        lines.append(f'    <rect x="{pad_x}" y="{header_y - 9:.1f}" width="3" height="11" rx="1.5" fill="{accent}"/>')
        lines.append(
            f'    <text class="t" x="{pad_x + 10:.1f}" y="{header_y:.1f}" font-size="11" font-weight="bold" letter-spacing="0.6" fill="{accent}">{html.escape(cat["title"])}</text>'
        )
        for skill, px, py, pw in placed:
            lines.append(
                f'    <rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{pill_h:.0f}" rx="6" fill="{bg}" stroke="{border}" stroke-width="1"/>'
            )
            lines.append(
                f'    <circle cx="{px + 9:.1f}" cy="{py + pill_h / 2:.1f}" r="2.5" fill="{accent}"/>'
            )
            lines.append(
                f'    <text class="t" x="{px + 15 + (pw - 18) / 2:.1f}" y="{py + 15.8:.1f}" text-anchor="middle" font-size="11.5" fill="#e6edf3">{html.escape(skill)}</text>'
            )
        lines.append("  </g>")

    lines.append(f'  <line x1="{pad_x}" y1="{footer_y - 18:.1f}" x2="{max_x}" y2="{footer_y - 18:.1f}" stroke="#21262d" stroke-width="1"/>')
    lines.append(
        f'  <text class="t" x="{pad_x}" y="{footer_y:.1f}" font-size="11" fill="#8b949e">@Regragui-Mohammed · verified across 7 project repos</text>'
    )
    # Mini domain color legend on bottom right
    legend_x = max_x
    lines.append(
        f'  <text class="t" x="{legend_x:.1f}" y="{footer_y:.1f}" text-anchor="end" font-size="11" fill="#8b949e">{len(CATEGORIES)} domains · {total_skills} tools</text>'
    )
    dot_start = max_x - 135 - (len(CATEGORIES) * 14)
    for i, cat in enumerate(CATEGORIES):
        lines.append(
            f'  <circle cx="{dot_start + i * 14:.1f}" cy="{footer_y - 3.5:.1f}" r="3.5" fill="{cat["accent"]}"/>'
        )
    lines.append("</svg>")

    out_path = Path(output_path)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out_path} ({w}x{h}, {total_skills} skills, {out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    make_skills_svg()
