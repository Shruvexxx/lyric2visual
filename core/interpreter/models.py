# core/interpreter/models.py
from pydantic import BaseModel, Field
from typing import List

class DesignDirectives(BaseModel):
    mood: str = Field(description="dreamy | melancholic | energetic | minimal")
    visual_keywords: List[str] = Field(description="CV-friendly hints like haze, glow, grain, edge-glow, bokeh, streaks")
    palette_hint: List[str] = Field(description="List of 3–5 #hex colors to bias backgrounds and accents")
    typography_tone: str = Field(description="soft | bold | uppercase | mixed-case | airy | compact")
    motion_hint: str = Field(description="drift | flicker | reveal | slow_zoom | parallax")
    style_preset: str = Field(description="pink_haze | neon_nights | minimal_bw")
    confidence: float = Field(description="0..1 heuristic confidence based on keyword scoring")
    notes: str = Field(default="", description="Short human-readable rationale for chosen mapping")
    # NEW:
    semantic_tokens: List[str] = Field(default_factory=list, description="1–3 conceptual words/phrases derived from lyric meaning")
