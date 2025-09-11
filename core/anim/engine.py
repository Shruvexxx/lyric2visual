# core/anim/engine.py
from __future__ import annotations
from typing import List, Tuple
import numpy as np
import cv2
import random
import math
import imageio.v2 as imageio

from core.styles.pink_haze import render_pink_haze
from core.styles.neon_nights import render_neon_nights
from core.overlays.symbolic import token_overlays


def _hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    s = hx.lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _zoom(img: np.ndarray, scale: float) -> np.ndarray:
    """Center zoom (scale>1 = zoom-in) with bilinear resample."""
    h, w = img.shape[:2]
    nh, nw = int(h * scale), int(w * scale)
    big = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    y0 = (nh - h) // 2
    x0 = (nw - w) // 2
    return big[y0:y0+h, x0:x0+w]


def _light_sweep(h: int, w: int, angle_deg: float, pos: float) -> np.ndarray:
    """
    Diagonal light sweep mask 0..1. pos in [0,1] moves the band across frame.
    """
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2.0, h / 2.0
    ang = math.radians(angle_deg)
    # rotate coords
    xr = (xx - cx) * math.cos(ang) + (yy - cy) * math.sin(ang)
    xr = (xr - (pos - 0.5) * 1.7 * max(h, w)) / (0.18 * max(h, w))
    band = np.clip(1.0 - np.abs(xr), 0.0, 1.0)
    band = cv2.GaussianBlur(band, (0, 0), 20)
    return band


def _flicker(t: float, base: float = 1.0, jitter: float = 0.12) -> float:
    """
    Smooth neon flicker: sinusoid + a tiny pseudo-random jitter.
    t in seconds.
    """
    s = 0.5 * (1 + math.sin(2 * math.pi * (0.9 * t) + 0.4 * math.sin(2 * math.pi * 0.07 * t)))
    rnd = 0.5 * (1 + math.sin(13.0 * t + 0.7 * math.sin(7.0 * t)))
    return base * (1.0 + jitter * (s * 0.6 + rnd * 0.4 - 0.5))


def _twinkle_layer(h: int, w: int, rng: random.Random, density: int = 70) -> np.ndarray:
    """Sparse small white dots slightly blurred."""
    layer = np.zeros((h, w, 3), dtype=np.float32)
    for _ in range(density):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        b = rng.randint(210, 255)
        layer[y, x] = (b, b, b)
    layer = cv2.GaussianBlur(layer, (0, 0), 1.0)
    return layer


def _compose_token_overlays(img: np.ndarray, style: str, tokens: List[str], palette_rgb: List[Tuple[int,int,int]],
                            mood: str, seed: int, phase: float) -> None:
    """
    Reuse token_overlays but vary seed slightly across time (phase 0..1) for gentle motion.
    """
    animated_seed = int(seed + int(10_000 * phase))
    token_overlays(img, tokens, palette_rgb, animated_seed, mood)


def animate_pink_haze(
    width: int,
    height: int,
    palette_hex: List[str],
    tokens: List[str],
    mood: str,
    seed_channels: dict,
    seconds: float = 6.0,
    fps: int = 24,
    out_path: str = "outputs/anim/pink_haze.mp4",
) -> str:
    """
    Soft drift + breathing glow + slow zoom. Deterministic via seed channels.
    """
    rng = random.Random(seed_channels["motion"])
    pal_rgb = [_hex_to_rgb(h) for h in palette_hex]
    base = render_pink_haze(width, height, palette_hex, seed_channels["bokeh"]).astype(np.float32)

    osize = (height, width)  # for imageio
    writer = imageio.get_writer(out_path, fps=fps, quality=8)

    n = int(seconds * fps)
    for i in range(n):
        t = i / fps
        phase = (i % n) / max(1, n - 1)
        # breathing zoom 1.00 → 1.06
        scale = 1.0 + 0.06 * 0.5 * (1 + math.sin(2 * math.pi * (t / seconds)))
        frame = _zoom(base, scale)

        # glow veil breathing
        blur = cv2.GaussianBlur(frame, (0, 0), 30)
        a = 0.18 + 0.08 * (0.5 * (1 + math.sin(2 * math.pi * (t * 0.5))))
        frame = cv2.addWeighted(frame, 1.0, blur, a, 0)

        # token overlays with slight evolution
        token_over = frame.copy()
        _compose_token_overlays(token_over, "pink_haze", tokens, pal_rgb, mood, seed_channels["palette"], phase)
        frame = np.clip(token_over, 0, 255)

        writer.append_data(frame.astype(np.uint8))

    writer.close()
    return out_path


def animate_neon_nights(
    width: int,
    height: int,
    palette_hex: List[str],
    tokens: List[str],
    mood: str,
    seed_channels: dict,
    seconds: float = 6.0,
    fps: int = 24,
    out_path: str = "outputs/anim/neon_nights.mp4",
) -> str:
    """
    Flicker + light sweep + twinkles on dark neon base. Deterministic via seed channels.
    """
    rng = random.Random(seed_channels["motion"])
    pal_rgb = [_hex_to_rgb(h) for h in palette_hex]
    base = render_neon_nights(width, height, palette_hex, seed_channels["glow"]).astype(np.float32)

    osize = (height, width)
    writer = imageio.get_writer(out_path, fps=fps, quality=8)

    n = int(seconds * fps)
    for i in range(n):
        t = i / fps
        phase = (i % n) / max(1, n - 1)

        frame = base.copy()

        # neon flicker (global brightness micro-variation)
        f = _flicker(t, base=1.0, jitter=0.18)
        frame *= f

        # moving light sweep
        pos = (t / seconds) % 1.0
        band = _light_sweep(height, width, angle_deg=35.0, pos=pos)
        sweep = np.dstack([band, band, band]) * 90.0  # intensity
        frame = np.clip(frame + sweep, 0, 255)

        # occasional twinkles
        if (i % 3) == 0:
            tw = _twinkle_layer(height, width, rng, density=60)
            frame = np.clip(frame + tw * 0.8, 0, 255)

        # token overlays with slight evolution (electric/night adds stars via module too)
        token_over = frame.copy()
        _compose_token_overlays(token_over, "neon_nights", tokens, pal_rgb, mood, seed_channels["palette"], phase)
        frame = np.clip(token_over, 0, 255)

        writer.append_data(frame.astype(np.uint8))

    writer.close()
    return out_path


def render_loop(style: str,
                width: int,
                height: int,
                palette_hex: List[str],
                tokens: List[str],
                mood: str,
                seed_channels: dict,
                seconds: float,
                fps: int,
                out_path: str) -> str:
    if style == "pink_haze":
        return animate_pink_haze(width, height, palette_hex, tokens, mood, seed_channels, seconds, fps, out_path)
    elif style == "neon_nights":
        return animate_neon_nights(width, height, palette_hex, tokens, mood, seed_channels, seconds, fps, out_path)
    else:
        raise ValueError(f"Unsupported style for animation: {style}")
