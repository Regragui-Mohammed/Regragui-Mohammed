import sys
import cv2
import numpy as np
from PIL import Image

def remove_bg_fallback(bgr_img):
    h, w = bgr_img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    rect = (int(w * 0.08), int(h * 0.04), int(w * 0.84), int(h * 0.94))
    cv2.grabCut(bgr_img, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
    alpha = np.where((mask == 2) | (mask == 0), 0.0, 1.0).astype(np.float32)
    return cv2.GaussianBlur(alpha, (7, 7), 0)

def prep_photo(input_path="source-photo.jpg", output_path="data/source-prepped.png"):
    try:
        from rembg import remove, new_session
        session = new_session("u2netp")  # 4.7 MB model
        with open(input_path, "rb") as f:
            img_no_bg = remove(f.read(), session=session)
        nparr = np.frombuffer(img_no_bg, np.uint8)
        rgba = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
        alpha = rgba[:, :, 3] / 255.0
        rgb = rgba[:, :, :3]
    except Exception as e:
        print(f"rembg skipped ({e}), using local OpenCV GrabCut...")
        rgb = cv2.imread(input_path)
        if rgb is None:
            raise FileNotFoundError(f"Could not find {input_path}")
        alpha = remove_bg_fallback(rgb)

    white_bg = np.ones_like(rgb, dtype=np.uint8) * 255
    composited = (rgb * alpha[:, :, None] + white_bg * (1 - alpha[:, :, None])).astype(np.uint8)

    gray = cv2.cvtColor(composited, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    final = np.where(alpha > 0.15, enhanced, 255).astype(np.uint8)
    Image.fromarray(final).save(output_path)
    print(f"Saved prepped portrait to {output_path}")

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "source-photo.jpg"
    prep_photo(src)