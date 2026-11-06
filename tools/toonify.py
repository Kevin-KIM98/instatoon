#!/usr/bin/env python3
"""사진 → 만화풍(무료, 코드만). 같은 사진 묶음으로 생김새는 그대로, 그림체만 웹툰처럼.

  python3 tools/toonify.py <입력.png> <출력.png> [--style soft|ink]
soft: 색면 단순화 + 부드러운 외곽선(기본) / ink: 선이 더 진한 만화체
"""
import argparse, cv2, numpy as np


def toon(img, style="soft"):
    h, w = img.shape[:2]
    img = cv2.resize(img, (1080, int(h * 1080 / w)), interpolation=cv2.INTER_AREA)
    # 1) 수채/셀 느낌의 색면: OpenCV stylization(엣지 보존) → 색 수 줄이기(24색, 주황 목줄 유지)
    st = cv2.stylization(img, sigma_s=60 if style == "soft" else 45, sigma_r=0.35)
    Z = st.reshape(-1, 3).astype(np.float32)
    _, lab, cen = cv2.kmeans(Z, 24, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 12, 1.0), 2, cv2.KMEANS_PP_CENTERS)
    flat = cen[lab.flatten()].reshape(st.shape).astype(np.uint8)
    flat = cv2.bilateralFilter(flat, 7, 40, 7)
    hsv = cv2.cvtColor(flat, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.15, 0, 255)
    flat = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    # 2) 외곽선: 강한 경계만(Canny) → 살짝 굵게 → 부드럽게
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), 2.2)
    e = cv2.Canny(g, 30 if style == "ink" else 40, 90 if style == "ink" else 110)
    e = cv2.dilate(e, np.ones((2, 2), np.uint8), iterations=1 if style == "soft" else 2)
    e = cv2.GaussianBlur(e, (3, 3), 0).astype(np.float32) / 255 * (0.75 if style == "soft" else 0.95)
    ink = np.array([45, 50, 70], np.float32)
    out = flat.astype(np.float32) * (1 - e[..., None]) + ink * e[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("--style", default="soft")
    a = ap.parse_args()
    cv2.imwrite(a.dst, toon(cv2.imread(a.src), a.style))
