# core/features/palette.py
from __future__ import annotations
from typing import List, Tuple
import numpy as np
import cv2


def _rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    r, g, b = rgb
    return f"#{r:02X}{g:02X}{b:02X}"


def _lab_centers_to_hex(centers_lab: np.ndarray) -> List[str]:
    """
    centers_lab: (k,3) float32 in Lab (OpenCV L*a*b*)
    return list of HEX colors (upper-case)
    """
    centers_lab_reshaped = centers_lab.reshape(1, -1, 3).astype(np.float32)
    centers_rgb = cv2.cvtColor(centers_lab_reshaped, cv2.COLOR_Lab2RGB).reshape(-1, 3)
    centers_rgb = np.clip(centers_rgb, 0, 255).astype(np.uint8)
    return [_rgb_to_hex(tuple(int(x) for x in row)) for row in centers_rgb]


def _saturation_score(rgb_vals: np.ndarray) -> np.ndarray:
    """
    Simple saturation proxy in RGB (0..255): std deviation across channels per pixel.
    rgb_vals: (N,3) uint8
    returns: (N,) float32
    """
    return rgb_vals.astype(np.float32).std(axis=1)


def extract_palette_lab(
    rgb: np.ndarray,
    k: int = 6,
    sample: int = 200_000,
    min_return: int = 3,
    max_return: int = 6,
) -> List[str]:
    """
    Extract a color palette using k-means in Lab space.
    - Subsamples pixels for speed if needed.
    - Ranks clusters by (area weight * average saturation).
    - Returns 3–6 HEX colors.
    """
    assert k >= 2, "k must be >= 2"
    h, w, _ = rgb.shape
    pixels_rgb = rgb.reshape(-1, 3)

    # Subsample for speed/robustness
    if pixels_rgb.shape[0] > sample:
        idx = np.random.default_rng(12345).choice(pixels_rgb.shape[0], size=sample, replace=False)
        pixels_rgb = pixels_rgb[idx]

    # Prepare Lab for clustering
    pixels_lab = cv2.cvtColor(pixels_rgb.reshape(-1, 1, 3), cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)

    # K-means in Lab
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.1)
    compactness, labels, centers = cv2.kmeans(
        data=pixels_lab,
        K=k,
        bestLabels=None,
        criteria=criteria,
        attempts=4,
        flags=cv2.KMEANS_PP_CENTERS,
    )

    labels = labels.flatten()
    counts = np.bincount(labels, minlength=k).astype(np.float32)
    area_weight = counts / counts.sum()

    # Cluster saturation score (in RGB)
    sat_scores = np.zeros(k, dtype=np.float32)
    for c in range(k):
        cluster_rgb = pixels_rgb[labels == c]
        if cluster_rgb.size == 0:
            sat_scores[c] = 0.0
        else:
            sat_scores[c] = _saturation_score(cluster_rgb).mean()

    # Rank clusters by (area * saturation) — tweakable heuristic
    rank_score = area_weight * (sat_scores + 1e-3)
    order = np.argsort(rank_score)[::-1]

    centers = centers[order]
    hex_all = _lab_centers_to_hex(centers)

    # Deduplicate near-identical hexes (tolerant)
    dedup: List[str] = []
    for hx in hex_all:
        if not dedup or _hex_dist(hx, dedup[-1]) > 12:
            dedup.append(hx)

    dedup = dedup[: max_return]
    if len(dedup) < min_return and len(hex_all) >= min_return:
        dedup = hex_all[:min_return]

    return dedup


def _hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    hx = hx.lstrip("#")
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def _hex_dist(h1: str, h2: str) -> float:
    r1, g1, b1 = _hex_to_rgb(h1)
    r2, g2, b2 = _hex_to_rgb(h2)
    return ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5
