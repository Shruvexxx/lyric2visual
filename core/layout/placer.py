# core/layout/placer.py
from __future__ import annotations
from typing import Tuple, Dict
import numpy as np
import cv2

def find_text_region(density: np.ndarray,
                     margins: Dict[str, int],
                     max_frac: Tuple[float, float]) -> Tuple[int, int, int, int]:
    """
    Find a text box (x,y,w,h) inside margins with minimal density,
    capped by max_frac of canvas size.
    """
    h, w = density.shape[:2]
    left, right = margins.get("left", 64), margins.get("right", 64)
    top, bottom = margins.get("top", 64), margins.get("bottom", 96)

    Wmax = int(w * max_frac[0])
    Hmax = int(h * max_frac[1])

    # search grid (coarse to fast)
    step = max(8, min(w, h) // 64)
    best = (0, 0, Wmax, Hmax)
    best_score = 1e9

    for yy in range(top, h - bottom - Hmax + 1, step):
        for xx in range(left, w - right - Wmax + 1, step):
            patch = density[yy:yy + Hmax, xx:xx + Wmax]
            score = float(patch.mean())
            if score < best_score:
                best_score = score
                best = (xx, yy, Wmax, Hmax)

    return best


def estimate_contrast(bg_rgb: np.ndarray, box: Tuple[int, int, int, int], text_color=(255, 255, 255)) -> float:
    """
    Rough contrast proxy: mean luminance difference between text color and box background (0..~3).
    """
    x, y, w, h = box
    crop = bg_rgb[y:y + h, x:x + w]
    if crop.size == 0:
        return 0.0
    bg_lum = (0.2126 * crop[..., 0] + 0.7152 * crop[..., 1] + 0.0722 * crop[..., 2]).mean() / 255.0
    txt_lum = (0.2126 * text_color[0] + 0.7152 * text_color[1] + 0.0722 * text_color[2]) / 255.0
    return abs(txt_lum - bg_lum) * 3.0  # scaled to ~0..3


def draw_panel(dst: np.ndarray, box: Tuple[int, int, int, int], opacity: float = 0.18, radius: int = 18) -> None:
    """
    Rounded rectangle translucent panel behind text.
    """
    x, y, w, h = box
    overlay = dst.copy()
    color = (0, 0, 0)  # black panel
    # rounded rect
    rect = (x, y, x + w, y + h)
    r = radius
    # corners
    cv2.rectangle(overlay, (x + r, y), (x + w - r, y + h), color, -1)
    cv2.rectangle(overlay, (x, y + r), (x + w, y + h - r), color, -1)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)]:
        cv2.circle(overlay, (cx, cy), r, color, -1)
    cv2.addWeighted(overlay, opacity, dst, 1 - opacity, 0, dst)
