# core/features/saliency.py
from __future__ import annotations
import numpy as np
import cv2


def saliency_spectral(rgb: np.ndarray) -> np.ndarray:
    """
    Try OpenCV contrib spectral residual saliency.
    Fallback: edge + Laplacian-based proxy saliency, normalized to 0..255 uint8.
    Returns a single-channel uint8 saliency map.
    """
    # Attempt contrib saliency
    sal_map = None
    if hasattr(cv2, "saliency"):
        try:
            algo = cv2.saliency.StaticSaliencySpectralResidual_create()
            success, saliency = algo.computeSaliency(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
            if success and saliency is not None:
                sal_map = (saliency * 255.0).clip(0, 255).astype(np.uint8)
        except Exception:
            sal_map = None

    if sal_map is None:
        # Fallback proxy: blend edges + Laplacian variance
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        # Edges
        v = np.median(gray)
        lo = int(max(0, 0.66 * v))
        hi = int(min(255, 1.33 * v))
        edges = cv2.Canny(gray, lo, hi)

        # Laplacian magnitude as detail map
        lap = cv2.Laplacian(gray, cv2.CV_32F)
        lap = np.abs(lap)
        lap = (lap / (lap.max() + 1e-6) * 255).astype(np.uint8)

        # Blend + blur
        sal = cv2.addWeighted(lap, 0.7, edges, 0.3, 0)
        sal = cv2.GaussianBlur(sal, (5, 5), 0)
        # Normalize to 0..255
        sal_map = cv2.normalize(sal, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    return sal_map


def colorize_saliency(saliency_u8: np.ndarray, cmap: int = cv2.COLORMAP_TURBO) -> np.ndarray:
    """
    Convert single-channel saliency map to RGB heatmap.
    """
    colored = cv2.applyColorMap(saliency_u8, cmap)
    rgb = cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)
    return rgb
