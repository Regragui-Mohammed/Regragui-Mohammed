import sys
import cv2
import numpy as np
from PIL import Image

def center_crop_portrait(bgr_img):
    gray = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
    h, w = bgr_img.shape[:2]
    if len(faces) > 0:
        fx, fy, fw, fh = max(faces, key=lambda f: f[2] * f[3])
        cx = fx + fw // 2
        cy = int(fy + fh * 0.62)
        half_size = int(max(fw, fh) * 1.45)
    else:
        cx, cy = w // 2, int(h * 0.45)
        half_size = min(w, h) // 2

    pad = half_size
    padded = cv2.copyMakeBorder(bgr_img, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cx_p, cy_p = cx + pad, cy + pad
    return padded[cy_p - half_size : cy_p + half_size, cx_p - half_size : cx_p + half_size]

def prep_photo(input_path="source-photo.jpg", output_path="data/source-prepped.png"):
    raw = cv2.imread(input_path)
    if raw is None:
        raise FileNotFoundError(f"Could not find {input_path}")

    cropped = center_crop_portrait(raw)
    _, buf = cv2.imencode(".png", cropped)

    try:
        from rembg import remove, new_session
        session = new_session("u2netp")
        img_no_bg = remove(buf.tobytes(), session=session)
        rgba = cv2.imdecode(np.frombuffer(img_no_bg, np.uint8), cv2.IMREAD_UNCHANGED)
        alpha = rgba[:, :, 3].astype(np.float32) / 255.0
        kernel = np.ones((9, 9), np.uint8)
        alpha = cv2.dilate(alpha, kernel, iterations=1)
        alpha = cv2.GaussianBlur(alpha, (9, 9), 0)
        rgb = rgba[:, :, :3]
    except Exception:
        alpha = np.ones(cropped.shape[:2], dtype=np.float32)
        rgb = cropped

    gray = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    fg_pixels = enhanced[alpha > 0.3]
    if len(fg_pixels) > 0:
        lo, hi = np.percentile(fg_pixels, (3, 96))
        if hi > lo:
            enhanced = np.clip((enhanced.astype(np.float32) - lo) * (240.0 / (hi - lo)), 0, 245).astype(np.uint8)

    final = (enhanced * alpha + 255.0 * (1.0 - alpha)).astype(np.uint8)
    Image.fromarray(final).save(output_path)
    print(f"Saved centered portrait to {output_path}")

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "source-photo.jpg"
    prep_photo(src)