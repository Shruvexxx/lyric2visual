# core/features/edges.py
from __future__ import annotations
import numpy as np
import cv2


def canny_edges(gray: np.ndarray) -> np.ndarray:
    """
    Auto-thresholded Canny via median heuristic.
    Returns single-channel uint8 edge map (0/255).
    """
    med = np.median(gray)
    lo = int(max(0, 0.66 * med))
    hi = int(min(255, 1.33 * med))
    edges = cv2.Canny(gray, lo, hi)
    return edges


def overlay_edges(rgb: np.ndarray, edges: np.ndarray, color=(255, 255, 255)) -> np.ndarray:
    """
    Overlay thin edges on RGB image; returns RGB uint8.
    """
    out = rgb.copy()
    y, x = np.where(edges > 0)
    out[y, x] = color
    return out
