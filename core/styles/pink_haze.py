# core/styles/pink_haze.py
from __future__ import annotations
import numpy as np
import cv2
import random
from typing import List, Tuple


def hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    hx = hx.lstrip("#")
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def _multi_stop_gradient(h: int, w: int, colors: List[Tuple[int, int, int]]) -> np.ndarray:
    """
    Radial multi-stop gradient between palette colors.
    """
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2.0, h / 2.0
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    r /= r.max() + 1e-6
    r = r[..., None]

    stops = np.linspace(0, 1, len(colors))
    grad = np.zeros((h, w, 3), dtype=np.float32)

    for i in range(len(colors) - 1):
        c0, c1 = np.array(colors[i], dtype=np.float32), np.array(colors[i + 1], dtype=np.float32)
        mask = np.clip((r - stops[i]) / (stops[i + 1] - stops[i] + 1e-6), 0, 1)
        grad += ((1 - mask) * c0 + mask * c1)

    return grad.astype(np.float32)


def _draw_bokeh(h: int, w: int, palette: List[Tuple[int, int, int]], rng: random.Random,
                count: int = 80) -> np.ndarray:
    """
    Soft bokeh scatter with varied transparency and blur.
    """
    layer = np.zeros((h, w, 3), dtype=np.float32)
    for _ in range(count):
        r = rng.randint(25, 90)
        cx, cy = rng.randint(0, w - 1), rng.randint(0, h - 1)
        col = np.array(rng.choice(palette), dtype=np.float32)
        alpha = rng.uniform(0.08, 0.25)

        temp = np.zeros_like(layer)
        axes = (r, int(r * rng.uniform(0.7, 1.3)))  # slight ellipse variation
        cv2.ellipse(temp, (cx, cy), axes, angle=rng.randint(0, 180),
                    startAngle=0, endAngle=360, color=tuple(float(c) for c in col),
                    thickness=-1)
        k = max(5, int(r * 0.3) | 1)
        temp = cv2.GaussianBlur(temp, (k, k), 0)
        cv2.addWeighted(temp, alpha, layer, 1, 0, layer)
    return layer


def _add_glow(img: np.ndarray, strength: float = 0.2) -> np.ndarray:
    blur = cv2.GaussianBlur(img, (0, 0), sigmaX=40, sigmaY=40)
    return cv2.addWeighted(img, 1.0, blur, strength, 0)


def _add_grain(img: np.ndarray, rng: random.Random, std: float = 5.0) -> None:
    noise = np.random.normal(0.0, std, size=img.shape).astype(np.float32)
    img += noise


def _apply_vignette(img: np.ndarray, strength: float = 1.4) -> None:
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2.0, h / 2.0
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    d /= d.max() + 1e-6
    mask = (1.0 - d) ** strength
    img *= mask[..., None].astype(np.float32)


def render_pink_haze(
    width: int,
    height: int,
    palette_hex: List[str],
    seed: int,
) -> np.ndarray:
    """
    Render an aesthetic 'Pink Haze' background (dreamy, filmic).
    """
    rng = random.Random(seed)
    palette = [hex_to_rgb(hx) for hx in palette_hex]
    if len(palette) < 2:
        palette = [(245, 194, 231), (200, 182, 255), (255, 214, 224)]

    # Gradient wash
    base = _multi_stop_gradient(height, width, palette[:min(3, len(palette))])

    # Bokeh layers
    bokeh1 = _draw_bokeh(height, width, palette, rng, count=60)
    bokeh2 = _draw_bokeh(height, width, palette, rng, count=40)

    img = base + bokeh1 * 0.6 + bokeh2 * 0.4

    # Global blur + glow
    img = cv2.GaussianBlur(img, (0, 0), sigmaX=12, sigmaY=12)
    img = _add_glow(img, strength=0.25)

    # Grain + vignette
    _add_grain(img, rng, std=4.0)
    _apply_vignette(img, strength=1.5)

    return np.clip(img, 0, 255).astype(np.uint8)
