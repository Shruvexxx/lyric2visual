# core/interpreter/rule_based.py
from __future__ import annotations
from typing import Dict, Tuple, List
from core.interpreter.models import DesignDirectives

BUCKETS: Dict[str, List[str]] = {
    "dreamy": [
        "dream","float","haze","soft","sleep","cloud","pastel","love",
        "darling","pink","lilac","glow","bokeh","breath","breathe"
    ],
    "melancholic": [
        "die","alone","fall","blue","cry","lost","empty","sometimes",
        "hurt","tired","quiet","fade","cold"
    ],
    "energetic": [
        "night","neon","drive","run","move","dance","club","fire",
        "fast","rush","wild","electric"
    ],
    "minimal": [
        "silence","quiet","empty","clean","plain","white","black",
        "simple","lines","space"
    ],
}

STYLE_DEFAULTS = {
    "pink_haze": {
        "palette": ["#F5C2E7","#C8B6FF","#FFD6E0","#FFF1F7"],
        "visual": ["haze","glow","bokeh","grain"],
        "typography": "soft",
        "motion": "drift",
    },
    "neon_nights": {
        "palette": ["#0A1A2F","#00C2FF","#FF2DFC","#081018"],
        "visual": ["edge-glow","streaks","neon","grain"],
        "typography": "bold uppercase",
        "motion": "flicker",
    },
    "minimal_bw": {
        "palette": ["#FFFFFF","#000000","#E6E6E6","#1A1A1A"],
        "visual": ["posterize","clean","keyline"],
        "typography": "minimal uppercase",
        "motion": "reveal",
    },
}

def _score_buckets(text: str) -> Dict[str, int]:
    t = text.lower()
    return {name: sum(word in t for word in words) for name, words in BUCKETS.items()}

def _choose_primary(scores: Dict[str, int]) -> Tuple[str, float]:
    total = sum(scores.values()) or 1
    primary = max(scores, key=lambda k: scores[k])
    conf = scores[primary] / total if total > 0 else 0.0
    return primary, float(conf)

def interpret_lyric(lyric: str) -> DesignDirectives:
    assert isinstance(lyric, str) and lyric.strip(), "Lyric must be a non-empty string."
    scores = _score_buckets(lyric)
    primary, conf = _choose_primary(scores)

    # map mood -> style
    if primary == "dreamy":
        preset = "pink_haze"
    elif primary == "energetic":
        preset = "neon_nights"
    elif primary == "minimal":
        preset = "minimal_bw"
    else:
        preset = "pink_haze"

    base = STYLE_DEFAULTS[preset]
    palette = list(base["palette"])
    visual = list(base["visual"])
    motion = base["motion"]
    typo = base["typography"]

    if primary == "melancholic":
        motion = "slow_zoom"
        if "fade" not in visual:
            visual.append("fade")

    t = lyric.lower()
    if any(k in t for k in ["black and white","b&w","bw","minimal","silence","quiet","space"]):
        preset = "minimal_bw"
        base = STYLE_DEFAULTS[preset]
        palette = list(base["palette"])
        visual = list(base["visual"])
        motion = base["motion"]
        typo = base["typography"]

    confidence = round(min(1.0, max(0.15, conf)), 3)
    notes = f"primary={primary}; scores={scores}; preset={preset}"

    # semantic tokens (conceptual, not the lyric)
    sem: List[str] = []
    if primary == "dreamy":
        sem += ["drift","tender"]
    elif primary == "energetic":
        sem += ["electric","rush"]
    elif primary == "minimal":
        sem += ["stillness","silence"]
    else:
        sem += ["yearning","fragile"]

    if any(k in t for k in ["night","city","club","neon"]):
        if "electric" not in sem: sem.append("electric")
    if any(k in t for k in ["die","alone","hurt","empty"]):
        if "hollow" not in sem: sem.append("hollow")
    if any(k in t for k in ["love","kiss","darling","soft"]):
        if "tender" not in sem: sem.append("tender")

    tokens: List[str] = []
    for s in sem:
        if s not in tokens:
            tokens.append(s)
        if len(tokens) >= 3:
            break

    return DesignDirectives(
        mood=primary,
        visual_keywords=visual,
        palette_hint=palette,
        typography_tone=typo,
        motion_hint=motion,
        style_preset=preset,
        confidence=confidence,
        notes=notes,
        semantic_tokens=tokens,
    )
