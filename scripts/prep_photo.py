from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def _segment_rembg(bgr_img: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Segment foreground subject using rembg's lightweight u2netp model."""
    from rembg import new_session, remove

    ok, buf = cv2.imencode(".png", bgr_img)
    if not ok:
        raise RuntimeError("Failed to encode image buffer for rembg")
    session = new_session("u2netp")
    img_no_bg = remove(buf.tobytes(), session=session)
    rgba = cv2.imdecode(np.frombuffer(img_no_bg, np.uint8), cv2.IMREAD_UNCHANGED)
    if rgba is None or rgba.shape[2] < 4:
        raise RuntimeError("rembg returned invalid RGBA buffer")
    alpha = rgba[:, :, 3].astype(np.float32) / 255.0
    return rgba[:, :, :3], alpha


def _segment_grabcut(bgr_img: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Fallback foreground segmentation using OpenCV GrabCut."""
    h, w = bgr_img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    rect = (int(w * 0.08), int(h * 0.04), int(w * 0.84), int(h * 0.94))
    cv2.grabCut(bgr_img, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
    alpha = np.where((mask == 2) | (mask == 0), 0.0, 1.0).astype(np.float32)
    return bgr_img, alpha


def _crop_square_foreground(
    rgb: np.ndarray, alpha: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Center and square-crop around the segmented subject without Haar dependency."""
    h, w = alpha.shape
    ys, xs = np.where(alpha > 0.2)
    if len(xs) == 0:
        side = min(h, w)
        x0 = (w - side) // 2
        y0 = max(0, int((h - side) * 0.25))
        return rgb[y0 : y0 + side, x0 : x0 + side], alpha[y0 : y0 + side, x0 : x0 + side]

    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    cx = (x0 + x1) // 2
    span = max(x1 - x0, int((y1 - y0) * 0.98))
    side = min(max(int(span * 1.06), int(min(h, w) * 0.85)), max(h, w))
    top = max(0, y0 - int(side * 0.04))

    pad = side
    rgb_p = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0))
    alp_p = cv2.copyMakeBorder(alpha, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0.0)
    left_p = cx + pad - side // 2
    top_p = top + pad
    return (
        rgb_p[top_p : top_p + side, left_p : left_p + side],
        alp_p[top_p : top_p + side, left_p : left_p + side],
    )


def prep_photo(
    input_path: str | Path = ROOT / "source-photo.jpg",
    output_path: str | Path = ROOT / "data" / "source-prepped.png",
) -> None:
    """Segment, center, enhance, and save grayscale+alpha portrait for ASCII rendering."""
    in_path = Path(input_path)
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    raw = cv2.imread(str(in_path))
    if raw is None:
        raise FileNotFoundError(f"Could not find {in_path}")

    try:
        rgb, alpha = _segment_rembg(raw)
    except Exception as exc:
        print(f"rembg skipped ({exc}), using OpenCV GrabCut fallback...")
        rgb, alpha = _segment_grabcut(raw)

    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
    alpha[alpha < 0.15] = 0.0

    rgb_c, alp_c = _crop_square_foreground(rgb, alpha)

    luma = cv2.cvtColor(rgb_c, cv2.COLOR_BGR2GRAY).astype(np.float32)
    blur = cv2.GaussianBlur(luma, (0, 0), 1.8)
    sharp = np.clip(luma * 1.35 - blur * 0.35, 0, 255).astype(np.uint8)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(sharp).astype(np.float32)

    fg = enhanced[alp_c > 0.25]
    if len(fg) > 0:
        lo, hi = np.percentile(fg, (2, 98))
        if hi > lo:
            enhanced = np.clip((enhanced - lo) * (255.0 / (hi - lo)), 0, 255)

    l_u8 = enhanced.astype(np.uint8)
    a_u8 = np.clip(alp_c * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([l_u8, a_u8]), mode="LA").save(out_path)
    print(f"Saved centered LA portrait to {out_path}")


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else ROOT / "source-photo.jpg"
    prep_photo(src)
