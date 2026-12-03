import html
import numpy as np
from PIL import Image

RAMP = " .`:-=+*cs#%@"  # bright (space) -> dark (dense)

def make_ascii_svg(input_path="data/source-prepped.png", output_path="ascii-portrait.svg", cols=86, rows=48):
    img = Image.open(input_path).convert("L")
    # Crop slightly to center face/shoulders
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = int((h - side) * 0.15)
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((cols, rows), Image.Resampling.LANCZOS)
    pixels = np.array(img, dtype=np.float32) / 255.0

    char_w = 4.1
    line_h = 7.4
    pad_x, pad_y = 10, 14
    svg_w = int(cols * char_w + pad_x * 2)
    svg_h = int(rows * line_h + pad_y * 2)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}">',
        f'  <rect width="100%" height="100%" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>',
        '  <defs>'
    ]

    for r in range(rows):
        begin = f"{r * 0.032:.3f}s"
        lines.append(
            f'    <clipPath id="clip-{r}">'
            f'<rect x="{pad_x}" y="{pad_y + r * line_h - 6:.1f}" width="0" height="{line_h + 2:.1f}">'
            f'<animate attributeName="width" from="0" to="{cols * char_w:.1f}" dur="0.22s" begin="{begin}" fill="freeze"/>'
            f'</rect></clipPath>'
        )
    lines.append('  </defs>')
    lines.append('  <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="6.8" fill="#c9d1d9" xml:space="preserve">')

    for r in range(rows):
        row_chars = []
        for c in range(cols):
            brightness = pixels[r, c]
            idx = int((1.0 - brightness) * (len(RAMP) - 1))
            row_chars.append(RAMP[max(0, min(len(RAMP) - 1, idx))])
        text_escaped = html.escape("".join(row_chars))
        y = pad_y + (r + 1) * line_h - 1.5
        lines.append(f'    <text x="{pad_x}" y="{y:.1f}" clip-path="url(#clip-{r})">{text_escaped}</text>')

    lines.append('  </g>')
    lines.append('</svg>')

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated {output_path} ({svg_w}x{svg_h})")

if __name__ == "__main__":
    make_ascii_svg()