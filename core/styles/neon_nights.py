# core/styles/neon_nights.py
from __future__ import annotations
import numpy as np
import cv2
import random
from typing import List, Tuple


def hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    hx = hx.lstrip("#")
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def _dark_base(h: int, w: int, base_color=(5, 10, 25)) -> np.ndarray:
    """
    Start with a very dark navy/black background.
    """
    return np.full((h, w, 3), base_color, dtype=np.float32)


def _draw_glow_lines(h: int, w: int, palette: List[Tuple[int, int, int]], rng: random.Random, count=20) -> np.ndarray:
    """
    Draw random glowing diagonal lines with neon colors.
    """
    layer = np.zeros((h, w, 3), dtype=np.float32)
    for _ in range(count):
        x1, y1 = rng.randint(0, w-1), rng.randint(0, h-1)
        x2, y2 = rng.randint(0, w-1), rng.randint(0, h-1)
        color = rng.choice(palette)
        thickness = rng.randint(1, 3)

        cv2.line(layer, (x1, y1), (x2, y2), tuple(float(c) for c in color), thickness=thickness)

    # heavy blur for glow effect
    for _ in range(2):
        layer = cv2.GaussianBlur(layer, (0, 0), sigmaX=15, sigmaY=15)
    return layer


def _add_noise(img: np.ndarray, rng: random.Random, std=12.0):
    """
    Add coarse noise for a gritty nightlife feel.
    """
    n = np.random.normal(0, std, img.shape).astype(np.float32)
    img += n


def render_neon_nights(
    width: int,
    height: int,
    palette_hex: List[str],
    seed: int,
) -> np.ndarray:
    """
    Render an 'Neon Nights' background (RGB uint8).
    Dark base + neon glow streaks + grain.
    """
    rng = random.Random(seed)
    palette = [hex_to_rgb(hx) for hx in palette_hex]
    if not palette:
        palette = [(0, 194, 255), (255, 45, 252), (10, 20, 40)]

    img = _dark_base(height, width, base_color=(10, 15, 25))

    # Glow lines
    glow = _draw_glow_lines(height, width, palette, rng, count=25)
    cv2.addWeighted(glow, 1.0, img, 1.0, 0, img)

    # Blur a bit to blend glow
    img = cv2.GaussianBlur(img, (0, 0), sigmaX=4, sigmaY=4)

    # Add noise/grain
    _add_noise(img, rng, std=10.0)

    return np.clip(img, 0, 255).astype(np.uint8)
