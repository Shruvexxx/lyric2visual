# app_web.py
from __future__ import annotations
import os
from typing import Tuple, List
import numpy as np
import streamlit as st
from PIL import Image

# Project modules
from core.interpreter.rule_based import interpret_lyric
from core.features.prepare import build_preset_spec
from core.styles.pink_haze import render_pink_haze
from core.styles.neon_nights import render_neon_nights
from core.overlays.symbolic import token_overlays

# Animation (optional)
from core.anim.engine import render_loop


def _hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    s = hx.lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


st.set_page_config(page_title="Lyric → Visual Concept", page_icon="🎶", layout="wide")

st.title("Lyric → Visual Concept (sentiment-based, no text)")

with st.sidebar:
    st.subheader("Controls")
    lyric = st.text_input("Lyric line", "I always wanna die (sometimes)")
    style = st.selectbox("Style", ["auto (from lyric)", "pink_haze", "neon_nights"])
    w = st.number_input("Width (px)", 480, 2048, 864, step=48)
    h = st.number_input("Height (px)", 480, 2048, 1080, step=48)
    seed = st.number_input("Seed (-1 for random)", -1, 2_147_483_647, -1, step=1)
    st.caption("Tip: poster first (fast), animation later (heavier).")

col1, col2 = st.columns([1, 1])

# Compute directives/spec once; reuse for poster + animation
directives = interpret_lyric(lyric)
spec = build_preset_spec(directives, None if seed == -1 else int(seed))

# Decide style
chosen_style = spec.style_preset if style.startswith("auto") else style

with col1:
    st.subheader("Poster")
    if st.button("Generate Poster", type="primary"):
        # Background
        if chosen_style == "pink_haze":
            bg = render_pink_haze(w, h, spec.palette_hex, spec.seed_channels["bokeh"])
        elif chosen_style == "neon_nights":
            bg = render_neon_nights(w, h, spec.palette_hex, spec.seed_channels["glow"])
        else:
            st.error(f"Unsupported style: {chosen_style}")
            st.stop()

        img = bg.astype(np.float32)
        palette_rgb: List[Tuple[int, int, int]] = [_hex_to_rgb(hx) for hx in spec.palette_hex]
        token_overlays(img, spec.semantic_tokens, palette_rgb,
                       seed=spec.seed_channels["palette"], mood=spec.mood)
        img = np.clip(img, 0, 255).astype(np.uint8)

        st.image(Image.fromarray(img), use_column_width=True,
                 caption=f"Style={chosen_style} | Mood={spec.mood} | Tokens={spec.semantic_tokens} | Palette={spec.palette_hex}")

with col2:
    st.subheader("Animation (MP4)")
    seconds = st.slider("Duration (s)", 3.0, 12.0, 6.0, 0.5)
    fps = st.slider("FPS", 12, 30, 24, 1)
    if st.button("Generate Animation"):
        os.makedirs("outputs/anim", exist_ok=True)
        outname = f"web_{chosen_style}_{w}x{h}_{int(seconds)}s_{fps}fps.mp4"
        out_path = os.path.join("outputs", "anim", outname)

        # Render loop
        path = render_loop(chosen_style, int(w), int(h), spec.palette_hex, spec.semantic_tokens,
                           spec.mood, spec.seed_channels, float(seconds), int(fps), out_path)
        st.video(path)

st.markdown("---")
st.caption(f"Interpreter suggested: {spec.style_preset} • Mood: {spec.mood} • Tokens: {spec.semantic_tokens} • Palette: {spec.palette_hex}")
