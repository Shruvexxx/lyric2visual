# core/features/prepare.py
from __future__ import annotations
from typing import List, Dict, Tuple, Optional
import random

from core.interpreter.models import DesignDirectives
from core.features.spec import PreparedSpec

def _ensure_palette_length(palette: List[str], min_n=3, max_n=5) -> List[str]:
    if not palette:
        palette = ["#FFFFFF", "#000000", "#E6E6E6"]
    if len(palette) < min_n:
        base = list(palette)
        while len(palette) < min_n:
            palette.append(base[len(palette) % len(base)])
    if len(palette) > max_n:
        palette = palette[:max_n]
    return palette

def _derive_contrast_target(mood: str, style: str) -> float:
    if style == "minimal_bw":
        return 2.0
    if mood in ("melancholic", "minimal"):
        return 1.8
    if mood == "energetic":
        return 1.6
    return 1.7

def _derive_panel_shadow_defaults(style: str, mood: str) -> tuple[bool, tuple[float, float], int]:
    if style == "minimal_bw":
        return True, (0.12, 0.22), 2
    if mood == "melancholic":
        return True, (0.14, 0.26), 3
    if style == "neon_nights":
        return True, (0.10, 0.20), 3
    return True, (0.08, 0.18), 2

def _layout_defaults(style: str) -> tuple[dict, tuple[float, float]]:
    if style == "minimal_bw":
        return {"top": 80, "right": 80, "bottom": 100, "left": 80}, (0.75, 0.45)
    if style == "neon_nights":
        return {"top": 64, "right": 64, "bottom": 96, "left": 64}, (0.72, 0.50)
    return {"top": 64, "right": 64, "bottom": 96, "left": 64}, (0.78, 0.52)

def _derive_motion_hint(d: DesignDirectives) -> str:
    if d.mood == "melancholic" and d.motion_hint not in ("slow_zoom","reveal"):
        return "slow_zoom"
    return d.motion_hint

def _seed_channels(master_seed: int) -> Dict[str, int]:
    rnd = random.Random(master_seed)
    return {
        "bokeh": rnd.randrange(1, 1 << 31),
        "glow": rnd.randrange(1, 1 << 31),
        "grain": rnd.randrange(1, 1 << 31),
        "layout": rnd.randrange(1, 1 << 31),
        "motion": rnd.randrange(1, 1 << 31),
        "palette": rnd.randrange(1, 1 << 31),
    }

def build_preset_spec(d: DesignDirectives, seed: Optional[int] = None) -> PreparedSpec:
    style = d.style_preset
    mood = d.mood
    palette = _ensure_palette_length(list(d.palette_hint), 3, 5)

    motion = _derive_motion_hint(d)
    contrast_target = _derive_contrast_target(mood, style)
    add_panel, panel_op_range, shadow_px = _derive_panel_shadow_defaults(style, mood)
    margins, max_box_frac = _layout_defaults(style)

    seed_master = int(seed if seed is not None else random.randrange(1, 1 << 31))
    channels = _seed_channels(seed_master)

    notes = f"from directives: style={style}, mood={mood}; adjusted motion={motion}; palette={palette}"

    return PreparedSpec(
        style_preset=style,
        mood=mood,
        palette_hex=palette,
        typography_tone=d.typography_tone,
        motion_hint=motion,
        semantic_tokens=list(d.semantic_tokens),
        contrast_target=contrast_target,
        add_panel_if_low_contrast=add_panel,
        panel_opacity_range=panel_op_range,
        shadow_px=shadow_px,
        layout_margins_px=margins,
        max_text_box_frac=max_box_frac,
        seed_master=seed_master,
        seed_channels=channels,
        notes=notes,
    )
