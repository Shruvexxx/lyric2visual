# core/features/models.py
from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel, Field


class FeaturePack(BaseModel):
    """
    Phase-2 feature outputs for a single reference image.
    """
    palette_hex: List[str] = Field(description="Top 3–6 hex colors extracted via k-means in Lab")
    saliency_path: Optional[str] = Field(default=None, description="Path to saved saliency heatmap preview")
    edges_path: Optional[str] = Field(default=None, description="Path to saved edges overlay preview")
    notes: str = Field(default="", description="Short description of methods/params used")
