import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROMPTS = [
    ("./contributions.sh", ROOT / "prompt-contrib.svg", 340),
    ("whoami", ROOT / "prompt-whoami.svg", 244),
    ("./skills.sh", ROOT / "prompt-skills.svg", 284),
]


def make_prompt_svg(command: str, output_path: Path, width: int) -> None:
    """Render a syntax-highlighted zsh prompt pill SVG with a blinking cursor."""
    height = 36
    font = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    cx = width / 2.0
    svg = "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            "  <style>",
            "    @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }",
            "    .cur { animation: blink 1.1s step-end infinite; }",
            "    @media (prefers-reduced-motion: reduce) { .cur { animation: none; opacity: 1; } }",
            "  </style>",
            f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" fill="#0d1117" stroke="#30363d" stroke-width="1"/>',
            f'  <text x="{cx:.1f}" y="22.5" text-anchor="middle" font-family="{font}" font-size="13" font-weight="600">',
            '    <tspan fill="#39d353">regragui@github</tspan>'
            '<tspan fill="#8b949e">:</tspan>'
            '<tspan fill="#58a6ff">~</tspan>'
            '<tspan fill="#8b949e"> $ </tspan>'
            f'<tspan fill="#e6edf3">{html.escape(command)} </tspan>'
            '<tspan class="cur" fill="#39d353">&#x258C;</tspan>',
            "  </text>",
            "</svg>",
        ]
    )
    output_path.write_text(svg + "\n", encoding="utf-8")
    print(f"Generated {output_path} ({width}x{height})")


def main() -> None:
    """Generate all README terminal prompt SVGs."""
    for command, out_path, width in PROMPTS:
        make_prompt_svg(command, out_path, width)


if __name__ == "__main__":
    main()
