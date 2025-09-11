# core/features/spec.py
from __future__ import annotations
from typing import List, Tuple, Dict
from pydantic import BaseModel, Field

class PreparedSpec(BaseModel):
    style_preset: str
    mood: str
    palette_hex: List[str]
    typography_tone: str
    motion_hint: str
    semantic_tokens: List[str] = Field(default_factory=list)

    contrast_target: float
    add_panel_if_low_contrast: bool
    panel_opacity_range: Tuple[float, float]
    shadow_px: int
    layout_margins_px: Dict[str, int]
    max_text_box_frac: Tuple[float, float]
    seed_master: int
    seed_channels: Dict[str, int]
    notes: str = ""
