# core/layout/saliency_synth.py
from __future__ import annotations
import numpy as np
import cv2

def synthetic_density(rgb: np.ndarray) -> np.ndarray:
    """
    Compute a synthetic 'clutter' density map from the background (0..1 float).
    Higher = busier. We combine edge magnitude and local variance.
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    # Edge magnitude
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    edges = cv2.magnitude(gx, gy)
    edges = edges / (edges.max() + 1e-6)

    # Local variance (texture)
    blur = cv2.GaussianBlur(gray, (0, 0), 3)
    var = cv2.GaussianBlur((gray - blur) ** 2, (0, 0), 3)
    var = var / (var.max() + 1e-6)

    dens = 0.6 * edges + 0.4 * var
    dens = cv2.GaussianBlur(dens, (0, 0), 2)
    dens = (dens - dens.min()) / (dens.max() - dens.min() + 1e-6)
    return dens
