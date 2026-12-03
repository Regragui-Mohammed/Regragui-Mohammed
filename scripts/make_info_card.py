import html
import os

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

def make_info_card(output_path="info-card.svg"):
    static = os.environ.get("STATIC") == "1"
    w, h = 490, 382
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'  <rect width="100%" height="100%" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>',
        # Terminal window dots
        '  <circle cx="18" cy="18" r="5" fill="#ff5f56"/>',
        '  <circle cx="36" cy="18" r="5" fill="#ffbd2e"/>',
        '  <circle cx="54" cy="18" r="5" fill="#27c93f"/>',
        '  <text x="245" y="22" text-anchor="middle" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11.5" fill="#8b949e">regragui@github — zsh</text>',
        '  <line x1="0" y1="36" x2="490" y2="36" stroke="#21262d" stroke-width="1"/>',
        # Command prompt header
        '  <text x="20" y="62" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="13" font-weight="bold" fill="#39d353">regragui@github</text>',
        '  <text x="20" y="76" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="12" fill="#30363d">-------------------------------------------</text>',
    ]

    start_y = 100
    step_y = 26
    for i, (key, val) in enumerate(ROWS):
        y = start_y + i * step_y
        delay = f"{0.15 + i * 0.10:.2f}s"
        opacity = "1" if static else "0"
        anim = "" if static else f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" begin="{delay}" fill="freeze"/>'
        lines.append(
            f'  <g opacity="{opacity}">{anim}'
            f'<text x="20" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="12.5" font-weight="bold" fill="#58a6ff">{html.escape(key)}:</text>'
            f'<text x="82" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="12.5" fill="#c9d1d9">{html.escape(val)}</text>'
            f'</g>'
        )

    # Color palette blocks (neofetch signature)
    palette_colors = ["#161b22", "#ff5f56", "#39d353", "#ffbd2e", "#58a6ff", "#bc8cff", "#39c5cf", "#c9d1d9"]
    py = start_y + len(ROWS) * step_y + 12
    lines.append('  <g>')
    for idx, col in enumerate(palette_colors):
        lines.append(f'    <rect x="{20 + idx * 24}" y="{py}" width="24" height="14" fill="{col}"/>')
    lines.append('  </g>')
    lines.append('</svg>')

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated {output_path}")

if __name__ == "__main__":
    make_info_card()