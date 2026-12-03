from pathlib import Path
from make_ascii_svg import build_ascii_card
from make_info_card import build_info_card

ROOT = Path(__file__).resolve().parent.parent


def make_whoami_svg(
    portrait_path: str | Path = ROOT / "data" / "source-prepped.png",
    output_path: str | Path = ROOT / "whoami.svg",
) -> None:
    """Compose the ASCII portrait and terminal info cards into a unified 860x380 SVG."""
    left_w, gap, right_w = 364, 14, 482
    total_w = left_w + gap + right_w
    h = 380

    defs, ascii_body = build_ascii_card(input_path=portrait_path, w=left_w, h=h, offset_x=0)
    info_body = build_info_card(w=right_w, h=h, offset_x=left_w + gap)

    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{h}" viewBox="0 0 {total_w} {h}">']
    if defs:
        lines.extend(["  <defs>", *defs, "  </defs>"])
    lines.extend(ascii_body)
    lines.extend(info_body)
    lines.append("</svg>")

    out_path = Path(output_path)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out_path} ({total_w}x{h}, {out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    make_whoami_svg()
