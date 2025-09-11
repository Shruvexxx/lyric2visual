# core/io/images.py
from __future__ import annotations
import os
import cv2
import numpy as np


def _ensure_dir(path: str) -> None:
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)


def read_image(path: str) -> np.ndarray:
    """
    Read an image from disk and return RGB uint8 ndarray (H,W,3).
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Image not found: {path}")
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError(f"Failed to read image: {path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return rgb


def save_image(path: str, rgb: np.ndarray) -> None:
    """
    Save an RGB uint8 ndarray to disk. Format inferred from extension.
    """
    _ensure_dir(path)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    ok = cv2.imwrite(path, bgr)
    if not ok:
        raise IOError(f"Failed to write image: {path}")


def to_lab(rgb: np.ndarray) -> np.ndarray:
    """RGB uint8 -> Lab float32 (OpenCV D65)."""
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)


def to_gray(rgb: np.ndarray) -> np.ndarray:
    """RGB uint8 -> Gray uint8."""
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
