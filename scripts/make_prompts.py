import html
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROMPTS = [
    ("./contributions.sh", ROOT / "prompt-contrib.svg", 364, "c1"),
    ("whoami", ROOT / "prompt-whoami.svg", 282, "c2"),
    ("./skills.sh", ROOT / "prompt-skills.svg", 318, "c3"),
    ("./projects.sh", ROOT / "prompt-projects.svg", 332, "c4"),
    ("./contact.sh", ROOT / "prompt-contact.svg", 324, "c5"),
]


def make_prompt_svg(command: str, output_path: Path, width: int, pid: str, static: bool = False) -> None:
    """Render an animated syntax-highlighted zsh prompt pill SVG with sheen and cursor."""
    height = 38
    font = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    cx = width / 2.0
    grad_id = f"border-{pid}"
    clip_id = f"type-{pid}"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "  <defs>",
        f'    <linearGradient id="{grad_id}" x1="-40%" y1="0%" x2="0%" y2="0%">',
        '      <stop offset="0%" stop-color="#30363d"/>',
        '      <stop offset="45%" stop-color="#39d353"/>',
        '      <stop offset="65%" stop-color="#58a6ff"/>',
        '      <stop offset="100%" stop-color="#30363d"/>',
        "" if static else '      <animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="2.5 0" dur="4.2s" repeatCount="indefinite"/>',
        "    </linearGradient>",
        f'    <clipPath id="{clip_id}">',
        f'      <rect x="0" y="0" width="{"0" if not static else width}" height="{height}">',
        "" if static else f'        <animate attributeName="width" from="0" to="{width}" dur="0.55s" begin="0.05s" fill="freeze"/>',
        "      </rect>",
        "    </clipPath>",
        "  </defs>",
        "  <style>",
        "    @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }",
        "    @keyframes livePulse { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }",
        "    .cur { animation: blink 1.05s step-end infinite; }",
        "    .live { animation: livePulse 2s ease-in-out infinite; }",
        "    @media (prefers-reduced-motion: reduce) { .cur, .live { animation: none; opacity: 1; } }",
        "  </style>",
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="#0d1117" stroke="url(#{grad_id})" stroke-width="1.2"/>',
        f'  <circle class="{"live" if not static else ""}" cx="16" cy="{height / 2:.0f}" r="3" fill="#39d353"/>',
        f'  <text x="{cx + 4:.1f}" y="23.5" text-anchor="middle" font-family="{font}" font-size="13" font-weight="600" clip-path="url(#{clip_id})">',
        '    <tspan fill="#39d353">regragui@github</tspan>'
        '<tspan fill="#8b949e">:</tspan>'
        '<tspan fill="#58a6ff">~</tspan>'
        '<tspan fill="#8b949e"> $ </tspan>'
        f'<tspan fill="#e6edf3">{html.escape(command)} </tspan>'
        f'<tspan class="{"cur" if not static else ""}" fill="#39d353">&#x258C;</tspan>',
        "  </text>",
        "</svg>",
    ]
    output_path.write_text("\n".join(line for line in lines if line) + "\n", encoding="utf-8")
    print(f"Generated {output_path} ({width}x{height})")


def main() -> None:
    """Generate all README terminal prompt SVGs."""
    static = os.environ.get("STATIC") == "1"
    for command, out_path, width, pid in PROMPTS:
        make_prompt_svg(command, out_path, width, pid, static=static)


if __name__ == "__main__":
    main()
