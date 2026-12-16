import base64
import html
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent

GROUPS = [
    (
        "languages",
        0.05,
        [
            [
                ("Python", "3776AB", "python", "white"),
                ("SQL", "4479A1", "postgresql", "white"),
                ("JavaScript", "F7DF1E", "javascript", "black"),
                ("Bash", "4EAA25", "gnubash", "white"),
                ("Lua", "2C2D72", "lua", "white"),
                ("HTML5", "E34F26", "html5", "white"),
                ("CSS3", "1572B6", "css", "white"),
                ("LaTeX", "008080", "latex", "white"),
            ]
        ],
    ),
    (
        "ai",
        0.12,
        [
            [
                ("PyTorch", "EE4C2C", "pytorch", "white"),
                ("scikit--learn", "F7931E", "scikitlearn", "white"),
                ("spaCy", "09A3D5", "spacy", "white"),
                ("TF--IDF", "0F766E", "python", "white"),
                ("Ollama_(LLaMA_3.2)", "111827", "ollama", "white"),
                ("Claude_API", "D97757", "claude", "white"),
            ],
            [
                ("SMOTE", "6D28D9", "scikitlearn", "white"),
                ("Pandas", "150458", "pandas", "white"),
                ("NumPy", "013243", "numpy", "white"),
                ("Matplotlib", "11557C", "python", "white"),
                ("Seaborn", "4C72B0", "python", "white"),
                ("OpenCV", "5C3EE8", "opencv", "white"),
                ("Jupyter", "F37626", "jupyter", "white"),
            ],
        ],
    ),
    (
        "web",
        0.20,
        [
            [
                ("FastAPI", "009688", "fastapi", "white"),
                ("Flask", "000000", "flask", "white"),
                ("React", "20232A", "react", "61DAFB"),
                ("Vite", "646CFF", "vite", "white"),
                ("asyncio", "3776AB", "python", "white"),
            ],
            [
                ("WebSockets", "0F766E", "socketdotio", "white"),
                ("asyncpg", "336791", "postgresql", "white"),
                ("Pydantic_V2", "E92063", "pydantic", "white"),
                ("React_Router", "CA4245", "reactrouter", "white"),
                ("Recharts", "22B5BF", "react", "white"),
            ],
        ],
    ),
    (
        "secops",
        0.28,
        [
            [
                ("Linux", "FCC624", "linux", "black"),
                ("systemd", "2563EB", "linux", "white"),
                ("nftables", "B91C1C", "linux", "white"),
                ("OpenSSL", "721412", "openssl", "white"),
                ("mTLS", "991B1B", "openssl", "white"),
            ],
            [
                ("GPG_RSA--4096", "0093DD", "gnuprivacyguard", "white"),
                ("POSIX_ACLs", "1F2937", "linux", "white"),
                ("chattr_%2Bi", "374151", "linux", "white"),
                ("sudoers_%26_rsync", "4EAA25", "gnubash", "white"),
            ],
        ],
    ),
    (
        "infra",
        0.36,
        [
            [
                ("TimescaleDB", "FDB515", "timescale", "black"),
                ("PostgreSQL", "4169E1", "postgresql", "white"),
                ("Redis_7", "DC382D", "redis", "white"),
                ("dbt_Core", "FF694B", "dbt", "white"),
            ],
            [
                ("Apache_Parquet", "50ABF1", "apacheparquet", "white"),
                ("DVC", "945DD6", "dvc", "white"),
                ("Docker", "2496ED", "docker", "white"),
                ("Grafana", "F46800", "grafana", "white"),
            ],
            [
                ("GitHub_Actions", "2088FF", "githubactions", "white"),
                ("pytest", "0A9EDC", "pytest", "white"),
                ("mypy", "2A6DB2", "python", "white"),
                ("Git", "F05032", "git", "white"),
            ],
        ],
    ),
]


def _extract_badge(spec: tuple[str, str, str, str]) -> dict:
    """Fetch a shields.io for-the-badge SVG and extract its geometry, label, and vector icon."""
    label, color, logo, logo_color = spec
    url = f"https://img.shields.io/badge/{label}-{color}?style=for-the-badge&logo={logo}&logoColor={logo_color}"
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    svg_txt = resp.text

    root = ET.fromstring(svg_txt)
    width = float(root.attrib["width"])
    height = float(root.attrib["height"])

    rects = root.findall(".//{http://www.w3.org/2000/svg}rect")
    bg_fill = rects[0].attrib.get("fill", f"#{color}") if rects else f"#{color}"

    text_el = root.find(".//{http://www.w3.org/2000/svg}text")
    text_group = root.findall(".//{http://www.w3.org/2000/svg}g")[1]
    text_fill = text_el.attrib.get("fill") or text_group.attrib.get("fill", "#fff")
    text_x = float(text_el.attrib.get("x", width * 5))
    text_len = float(text_el.attrib.get("textLength", 0))
    display_text = text_el.text or label

    icon_paths: list[str] = []
    icon_fill = "#fff" if logo_color == "white" else ("#000" if logo_color == "black" else f"#{logo_color}")
    icon_vb = (0.0, 0.0, 24.0, 24.0)
    m = re.search(r'data:image/svg\+xml;base64,([^"\']+)', svg_txt)
    if m:
        icon_xml = base64.b64decode(m.group(1)).decode("utf-8")
        icon_root = ET.fromstring(icon_xml)
        icon_fill = icon_root.attrib.get("fill", icon_fill)
        vb_parts = [float(v) for v in icon_root.attrib.get("viewBox", "0 0 24 24").split()]
        if len(vb_parts) == 4:
            icon_vb = tuple(vb_parts)  # type: ignore[assignment]
        for child in icon_root.iter():
            tag = child.tag.split("}")[-1]
            if tag in ("path", "circle", "rect", "polygon", "polyline", "ellipse"):
                attrs = " ".join(f'{k}="{html.escape(v)}"' for k, v in child.attrib.items())
                icon_paths.append(f"<{tag} {attrs}/>")

    return {
        "width": width,
        "height": height,
        "bg_fill": bg_fill,
        "text_fill": text_fill,
        "text_x": text_x,
        "text_len": text_len,
        "display_text": display_text,
        "icon_fill": icon_fill,
        "icon_vb": icon_vb,
        "icon_paths": icon_paths,
    }


def make_group_svg(
    slug: str,
    base_delay: float,
    rows: list[list[dict]],
    output_dir: Path,
    static: bool = False,
) -> None:
    """Compose a centered animated SVG containing exact for-the-badge pills with wave lift and sheen."""
    svg_w = 860
    badge_h = 28.0
    gap_x = 8.0
    gap_y = 10.0
    pad_top = 8.0
    pad_bottom = 8.0

    placed_rows: list[list[tuple[float, float, dict]]] = []
    cur_y = pad_top
    for row in rows:
        row_w = sum(b["width"] for b in row) + gap_x * max(0, len(row) - 1)
        if row_w > svg_w - 16:
            raise ValueError(f"Row in '{slug}' is {row_w:.1f}px wide, exceeding safe {svg_w - 16}px")
        cur_x = (svg_w - row_w) / 2.0
        placed_row = []
        for b in row:
            placed_row.append((cur_x, cur_y, b))
            cur_x += b["width"] + gap_x
        placed_rows.append(placed_row)
        cur_y += badge_h + gap_y

    svg_h = int(cur_y - gap_y + pad_bottom)
    sheen_id = f"sheen-{slug}"
    clip_id = f"badges-clip-{slug}"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}">',
        "  <defs>",
        f'    <linearGradient id="{sheen_id}" x1="-25%" y1="0%" x2="0%" y2="15%">',
        '      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>',
        '      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.28"/>',
        '      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>',
        "" if static else f'      <animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="2.3 0" dur="3.6s" begin="{base_delay + 0.5:.2f}s" repeatCount="indefinite"/>',
        "    </linearGradient>",
        f'    <clipPath id="{clip_id}">',
    ]
    for placed_row in placed_rows:
        for bx, by, b in placed_row:
            lines.append(f'      <rect x="{bx:.1f}" y="{by:.1f}" width="{b["width"]:.1f}" height="{badge_h:.0f}" rx="2"/>')
    lines.extend([
        "    </clipPath>",
        "  </defs>",
        "  <style>",
        "    .lbl { font-family: Verdana, Geneva, DejaVu Sans, sans-serif; font-weight: bold; text-anchor: middle; text-rendering: geometricPrecision; }",
    ])
    if not static:
        lines.extend([
            "    @keyframes popB { 0% { opacity: 0; transform: translateY(6px); } 100% { opacity: 1; transform: translateY(0); } }",
            "    @keyframes dockWave { 0%, 72%, 100% { transform: translateY(0) scale(1); } 84% { transform: translateY(-3.5px) scale(1.045); } 94% { transform: translateY(0.5px) scale(0.995); } }",
            "    .b { opacity: 0; animation: popB 0.34s cubic-bezier(0.22, 1, 0.36, 1) forwards; }",
            "    .bw { transform-box: fill-box; transform-origin: center; animation: dockWave 4.4s ease-in-out infinite; }",
            "    @media (prefers-reduced-motion: reduce) { .b, .bw { opacity: 1 !important; animation: none !important; transform: none !important; } }",
        ])
    lines.append("  </style>")

    idx = 0
    for placed_row in placed_rows:
        for bx, by, b in placed_row:
            bw = b["width"]
            pop_delay = base_delay + idx * 0.045
            wave_delay = base_delay + 0.6 + idx * 0.16
            pop_attr = "" if static else f' class="b" style="animation-delay:{pop_delay:.3f}s"'
            wave_attr = "" if static else f' class="bw" style="animation-delay:{wave_delay:.3f}s"'
            lines.append(f'  <g transform="translate({bx:.1f}, {by:.1f})">')
            lines.append(f'    <g{pop_attr}>')
            lines.append(f'      <g{wave_attr}>')
            lines.append(f'        <rect width="{bw:.1f}" height="{badge_h:.0f}" rx="2" fill="{b["bg_fill"]}" stroke="#ffffff" stroke-opacity="0.14" stroke-width="0.8"/>')
            if b["icon_paths"]:
                vx, vy, vw, vh = b["icon_vb"]
                scale = 14.0 / max(vw, vh)
                tx = 9.0 - vx * scale
                ty = 7.0 - vy * scale
                lines.append(f'        <g transform="translate({tx:.3f}, {ty:.3f}) scale({scale:.5f})" fill="{b["icon_fill"]}">')
                for p in b["icon_paths"]:
                    lines.append(f"          {p}")
                lines.append("        </g>")
            tx_pos = b["text_x"] / 10.0
            tlen = b["text_len"] / 10.0
            lines.append(
                f'        <text class="lbl" x="{tx_pos:.2f}" y="17.5" textLength="{tlen:.2f}" font-size="10" fill="{b["text_fill"]}">{html.escape(b["display_text"])}</text>'
            )
            lines.append("      </g>")
            lines.append("    </g>")
            lines.append("  </g>")
            idx += 1

    if not static:
        lines.append(
            f'  <rect x="0" y="0" width="{svg_w}" height="{svg_h}" fill="url(#{sheen_id})" clip-path="url(#{clip_id})"/>'
        )
    lines.append("</svg>")

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"skills-{slug}.svg"
    out_path.write_text("\n".join(line for line in lines if line) + "\n", encoding="utf-8")
    print(f"Generated {out_path} ({svg_w}x{svg_h}, {idx} badges, {out_path.stat().st_size} bytes)")


def main(output_dir: Path | None = None) -> None:
    """Fetch all shields.io badges and generate animated category badge row SVGs."""
    out_dir = output_dir or (ROOT / "assets")
    static = os.environ.get("STATIC") == "1"
    for slug, delay, row_specs in GROUPS:
        rows = [[_extract_badge(spec) for spec in row] for row in row_specs]
        make_group_svg(slug, delay, rows, out_dir, static=static)


if __name__ == "__main__":
    main()
