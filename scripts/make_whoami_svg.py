import os
from pathlib import Path
from make_ascii_svg import build_ascii_card
from make_info_card import build_info_card

ROOT = Path(__file__).resolve().parent.parent


def make_whoami_svg(
    portrait_path: str | Path = ROOT / "data" / "source-prepped.png",
    output_path: str | Path = ROOT / "whoami.svg",
) -> None:
    """Compose the animated ASCII portrait and terminal info cards into a unified 860x380 SVG."""
    static = os.environ.get("STATIC") == "1"
    left_w, gap, right_w = 364, 14, 482
    total_w = left_w + gap + right_w
    h = 380

    defs, ascii_body = build_ascii_card(input_path=portrait_path, w=left_w, h=h, offset_x=0, static=static)
    info_body = build_info_card(w=right_w, h=h, offset_x=left_w + gap, static=static)

    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{h}" viewBox="0 0 {total_w} {h}">']
    if defs:
        lines.extend(["  <defs>", *defs, "  </defs>"])
    if not static:
        lines.extend([
            "  <style>",
            "    @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }",
            "    @keyframes livePulse { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }",
            "    @keyframes swatch { 0%, 100% { opacity: 0.82; } 50% { opacity: 1; } }",
            "    .cur { animation: blink 1.05s step-end infinite; }",
            "    .live { animation: livePulse 2s ease-in-out infinite; }",
            "    .sw { animation: swatch 2.6s ease-in-out infinite; }",
            "    @media (prefers-reduced-motion: reduce) { .cur, .live, .sw { animation: none !important; opacity: 1 !important; } }",
            "  </style>",
        ])
    lines.extend(ascii_body)
    lines.extend(info_body)
    lines.append("</svg>")

    out_path = Path(output_path)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out_path} ({total_w}x{h}, {out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    make_whoami_svg()
