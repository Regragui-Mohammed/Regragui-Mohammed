import html
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ROWS = [
    ("OS", "Linux (systemd, nftables, POSIX ACLs) / Windows"),
    ("Host", "ENSIASD — AI & Big Data Engineering (CPGE MP)"),
    ("Loc", "Taroudant / El Jadida, Morocco (Open to EU)"),
    ("Now", "2nd-Year Engineering Student | Seeking Summer '27"),
    ("Prev", "AI/ML Intern @ TAQA Morocco (Air-Gapped RAG)"),
    ("Stack", "Python, asyncio, PyTorch, scikit-learn, Docker"),
    ("Infra", "TimescaleDB, asyncpg, mTLS, GPG RSA-4096, Grafana"),
    ("Wins", "98.52% Ticket NLP | 95.0% Churn AUC | Zero-Trust"),
    ("Langs", "Arabic (Native), French (Fluent), English, German"),
]

PALETTE_COLORS = [
    "#161b22",
    "#ff5f56",
    "#39d353",
    "#ffbd2e",
    "#58a6ff",
    "#bc8cff",
    "#39c5cf",
    "#c9d1d9",
]


def build_info_card(
    w: int = 482,
    h: int = 380,
    offset_x: int = 0,
    static: bool | None = None,
) -> list[str]:
    """Build reusable SVG <g> layers for the animated neofetch terminal info card."""
    if static is None:
        static = os.environ.get("STATIC") == "1"

    font = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    lines = [
        f'  <g transform="translate({offset_x}, 0)">',
        f'    <rect width="{w}" height="{h}" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>',
        '    <circle cx="18" cy="18" r="5" fill="#ff5f56"/>',
        '    <circle cx="36" cy="18" r="5" fill="#ffbd2e"/>',
        '    <circle cx="54" cy="18" r="5" fill="#27c93f"/>',
        f'    <text x="{w / 2:.0f}" y="22" text-anchor="middle" font-family="{font}" font-size="11.5" fill="#8b949e">regragui@github — zsh</text>',
        f'    <line x1="0" y1="36" x2="{w}" y2="36" stroke="#21262d" stroke-width="1"/>',
        f'    <text x="22" y="64" font-family="{font}" font-size="13" font-weight="bold" fill="#39d353">regragui@github'
        + ("" if static else ' <tspan class="cur" fill="#39d353">&#x258C;</tspan>')
        + "</text>",
    ]
    lines.append(f'    <line x1="22" y1="75" x2="{w - 22}" y2="75" stroke="#21262d" stroke-width="1"/>')

    start_y = 102
    step_y = 26
    for i, (key, val) in enumerate(ROWS):
        y = start_y + i * step_y
        delay = f"{0.08 + i * 0.08:.2f}s"
        opacity = "1" if static else "0"
        anim = (
            ""
            if static
            else f'<animate attributeName="opacity" from="0" to="1" dur="0.28s" begin="{delay}" fill="freeze"/>'
        )
        lines.append(
            f'    <g opacity="{opacity}">{anim}'
            f'<text x="22" y="{y}" font-family="{font}" font-size="12" font-weight="bold" fill="#58a6ff">{html.escape(key)}:</text>'
            f'<text x="82" y="{y}" font-family="{font}" font-size="12" fill="#c9d1d9">{html.escape(val)}</text>'
            "</g>"
        )

    py = start_y + len(ROWS) * step_y + 6
    lines.append("    <g>")
    for idx, col in enumerate(PALETTE_COLORS):
        cls = "" if static else f' class="sw" style="animation-delay:{idx * 0.18:.2f}s"'
        lines.append(f'      <rect{cls} x="{22 + idx * 26}" y="{py}" width="26" height="14" fill="{col}"/>')
    lines.append("    </g>")
    lines.append("  </g>")
    return lines


def make_info_card(output_path: str | Path = ROOT / "info-card.svg") -> None:
    """Write standalone neofetch info card SVG."""
    w, h = 482, 380
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        *build_info_card(w=w, h=h),
        "</svg>",
    ]
    out_path = Path(output_path)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out_path} ({w}x{h})")


if __name__ == "__main__":
    make_info_card()
