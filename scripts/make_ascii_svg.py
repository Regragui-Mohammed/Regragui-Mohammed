import html
import os
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

# Ordered from dimmest to brightest visual density on a dark (#0d1117) background
RAMP = " .:-=+*co#%@"


def _load_portrait_grid(input_path: Path, cols: int, rows: int) -> tuple[np.ndarray, np.ndarray]:
    """Load prepped portrait, trim outer side margin for full shoulder width, and resample."""
    img = Image.open(input_path)
    w_im, h_im = img.size
    crop_x = int(w_im * 0.05)
    crop_top = int(h_im * 0.02)
    img = img.crop((crop_x, crop_top, w_im - crop_x, h_im))

    if "A" in img.getbands():
        la = img.convert("LA").resize((cols, rows), Image.Resampling.LANCZOS)
        arr = np.array(la, dtype=np.float32) / 255.0
        lum, alpha = arr[:, :, 0], arr[:, :, 1]
    else:
        gray = img.convert("L").resize((cols, rows), Image.Resampling.LANCZOS)
        lum = np.array(gray, dtype=np.float32) / 255.0
        alpha = np.where(lum > 0.96, 0.0, 1.0).astype(np.float32)

    fg_mask = alpha >= 0.25
    if np.any(fg_mask):
        lo, hi = np.percentile(lum[fg_mask], (3, 97))
        if hi > lo:
            lum = np.clip((lum - lo) / (hi - lo), 0.0, 1.0)
    return lum, alpha


def build_ascii_card(
    input_path: str | Path = ROOT / "data" / "source-prepped.png",
    w: int = 364,
    h: int = 380,
    cols: int = 82,
    rows: int = 39,
    offset_x: int = 0,
    static: bool | None = None,
) -> tuple[list[str], list[str]]:
    """Build reusable SVG <defs> and <g> layers for the animated ASCII portrait card."""
    if static is None:
        static = os.environ.get("STATIC") == "1"

    lum_grid, alp_grid = _load_portrait_grid(Path(input_path), cols, rows)
    line_h = 8.0
    top_y = 36.0 + (h - 36.0 - rows * line_h) / 2.0 - 2.0

    defs: list[str] = []
    if not static:
        defs.extend([
            '    <linearGradient id="ascii-scan" x1="0%" y1="0%" x2="0%" y2="100%">',
            '      <stop offset="0%" stop-color="#39d353" stop-opacity="0"/>',
            '      <stop offset="50%" stop-color="#39d353" stop-opacity="0.16"/>',
            '      <stop offset="100%" stop-color="#58a6ff" stop-opacity="0"/>',
            "    </linearGradient>",
            f'    <clipPath id="ascii-body-clip"><rect x="1" y="37" width="{w - 2}" height="{h - 38}" rx="9"/></clipPath>',
        ])
        for r in range(rows):
            begin = f"{r * 0.020:.3f}s"
            clip_y = top_y + r * line_h + 1.0
            defs.append(
                f'    <clipPath id="ascii-clip-{r}">'
                f'<rect x="0" y="{clip_y:.1f}" width="0" height="{line_h + 2.5:.1f}">'
                f'<animate attributeName="width" from="0" to="{w}" dur="0.18s" begin="{begin}" fill="freeze"/>'
                f"</rect></clipPath>"
            )

    body = [
        f'  <g transform="translate({offset_x}, 0)">',
        f'    <rect width="{w}" height="{h}" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>',
        '    <circle cx="18" cy="18" r="5" fill="#ff5f56"/>',
        '    <circle cx="36" cy="18" r="5" fill="#ffbd2e"/>',
        '    <circle cx="54" cy="18" r="5" fill="#27c93f"/>',
        f'    <text x="{w / 2:.0f}" y="22" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" fill="#8b949e">portrait.txt</text>',
        f'    <circle class="{"live" if not static else ""}" cx="{w - 18}" cy="18" r="3" fill="#39d353"/>',
        f'    <line x1="0" y1="36" x2="{w}" y2="36" stroke="#21262d" stroke-width="1"/>',
        '    <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="7.1" fill="#d0d7de" text-anchor="middle">',
    ]

    cx = w / 2.0
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            if alp_grid[r, c] < 0.25:
                row_chars.append("\u00a0")
            else:
                brightness = float(lum_grid[r, c]) ** 0.78
                idx = 2 + int(brightness * (len(RAMP) - 3))
                row_chars.append(RAMP[max(2, min(len(RAMP) - 1, idx))])
        y = top_y + (r + 1) * line_h
        clip_attr = "" if static else f' clip-path="url(#ascii-clip-{r})"'
        body.append(
            f'      <text x="{cx:.1f}" y="{y:.1f}"{clip_attr}>{html.escape("".join(row_chars))}</text>'
        )

    body.append("    </g>")
    if not static:
        body.append(
            f'    <rect x="1" y="10" width="{w - 2}" height="32" fill="url(#ascii-scan)" clip-path="url(#ascii-body-clip)">'
            f'<animate attributeName="y" from="10" to="{h}" dur="4.8s" begin="0.9s" repeatCount="indefinite"/>'
            "</rect>"
        )
    body.append("  </g>")
    return defs, body


def make_ascii_svg(
    input_path: str | Path = ROOT / "data" / "source-prepped.png",
    output_path: str | Path = ROOT / "ascii-portrait.svg",
) -> None:
    """Write standalone ASCII portrait SVG."""
    w, h = 364, 380
    defs, body = build_ascii_card(input_path=input_path, w=w, h=h)
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    if defs:
        lines.extend(["  <defs>", *defs, "  </defs>"])
    lines.extend(body)
    lines.append("</svg>")

    out_path = Path(output_path)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out_path} ({w}x{h})")


if __name__ == "__main__":
    make_ascii_svg()
