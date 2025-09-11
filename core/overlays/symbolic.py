# core/overlays/symbolic.py
from __future__ import annotations
import numpy as np
import cv2
import random
from typing import Tuple, List

def _alpha_blend(dst: np.ndarray, src: np.ndarray, alpha: float) -> None:
    cv2.addWeighted(src, alpha, dst, 1 - alpha, 0, dst)

def add_orb(dst: np.ndarray, center: Tuple[int,int], radius: int, color: Tuple[int,int,int],
            softness: float = 0.6, alpha: float = 0.35):
    h, w = dst.shape[:2]
    layer = np.zeros_like(dst, dtype=np.float32)
    col = tuple(int(c) for c in color)
    cv2.circle(layer, center, int(radius), col, -1)
    k = max(7, int(radius * softness) | 1)
    layer = cv2.GaussianBlur(layer, (k, k), 0)
    _alpha_blend(dst, layer, float(alpha))

def add_horizon(dst: np.ndarray, y: int, thickness: int, color: Tuple[int,int,int],
                blur_px: int = 14, alpha: float = 0.25):
    h, w = dst.shape[:2]
    layer = np.zeros_like(dst, dtype=np.float32)
    col = tuple(int(c) for c in color)
    y0 = max(0, int(y - thickness // 2))
    y1 = min(h - 1, int(y + thickness // 2))
    cv2.rectangle(layer, (0, y0), (w, y1), col, -1)
    if blur_px > 0:
        layer = cv2.GaussianBlur(layer, (0, 0), int(blur_px))
    _alpha_blend(dst, layer, float(alpha))

def add_starfield(dst: np.ndarray, rng: random.Random, count: int = 180, brightness=(180, 255)):
    h, w = dst.shape[:2]
    layer = dst.copy().astype(np.float32)
    for _ in range(int(count)):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        b = int(rng.randint(int(brightness[0]), int(brightness[1])))
        cv2.circle(layer, (x, y), 1, (b, b, b), -1)
    layer = cv2.GaussianBlur(layer, (0, 0), 0.8)
    _alpha_blend(dst, layer - dst, 0.6)

def add_veil(dst: np.ndarray, color: Tuple[int,int,int], strength: float = 0.12):
    veil = np.full_like(dst, tuple(int(c) for c in color), dtype=np.float32)
    _alpha_blend(dst, veil, float(strength))

def token_overlays(dst: np.ndarray, tokens: List[str], palette_rgb: List[Tuple[int,int,int]],
                   seed: int, mood: str):
    rng = random.Random(int(seed))
    h, w = dst.shape[:2]
    pal = palette_rgb or [(255, 255, 255)]
    mid = pal[min(1, len(pal)-1)]
    acc = pal[0]

    if mood in ("melancholic", "dreamy"):
        add_veil(dst, color=mid, strength=0.08 if mood == "dreamy" else 0.12)

    tset = set(tokens)
    if {"yearning","fragile","drift"} & tset:
        cx = int(w*0.52 + rng.uniform(-0.05, 0.05)*w)
        cy = int(h*0.45 + rng.uniform(-0.05, 0.05)*h)
        add_orb(dst, (cx, cy), radius=int(min(w,h)*0.18), color=acc, softness=0.9, alpha=0.28)

    if {"silence","stillness"} & tset:
        y = int(h*0.68 + rng.uniform(-0.02,0.02)*h)
        add_horizon(dst, y=y, thickness=max(2, int(h*0.006)), color=(240,240,240), blur_px=18, alpha=0.18)

    if {"electric","night"} & tset:
        add_starfield(dst, rng, count=160, brightness=(190,255))

    dst[:] = np.clip(dst, 0, 255).astype(np.uint8)
