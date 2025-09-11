# app_phase4_demo.py
from __future__ import annotations
import os, argparse
from datetime import datetime
import numpy as np
from typing import List, Tuple

from core.interpreter.rule_based import interpret_lyric
from core.features.prepare import build_preset_spec
from core.styles.pink_haze import render_pink_haze
from core.styles.neon_nights import render_neon_nights
from core.overlays.symbolic import token_overlays
from core.io.images import save_image


def _hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    s = hx.lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def main():
    p = argparse.ArgumentParser(description="Phase-4: Sentiment/Meaning-based poster (no typography)")
    p.add_argument("--lyric", type=str, required=True)
    p.add_argument("--style", type=str, default="", help="pink_haze | neon_nights (default: interpreter)")
    p.add_argument("--w", type=int, default=1080)
    p.add_argument("--h", type=int, default=1350)
    p.add_argument("--seed", type=int, default=-1)
    p.add_argument("--save", action="store_true")
    args = p.parse_args()

    # ---- Phase-1 & Phase-2
    directives = interpret_lyric(args.lyric)
    spec = build_preset_spec(directives, None if args.seed == -1 else args.seed)

    # convert palette to RGB tuples (for overlays)
    palette_rgb: List[Tuple[int, int, int]] = [_hex_to_rgb(h) for h in spec.palette_hex]

    # ---- Phase-3 background
    style = args.style or spec.style_preset
    if style == "pink_haze":
        bg = render_pink_haze(args.w, args.h, spec.palette_hex, spec.seed_channels["bokeh"])
    elif style == "neon_nights":
        bg = render_neon_nights(args.w, args.h, spec.palette_hex, spec.seed_channels["glow"])
    else:
        raise ValueError(f"Unsupported style: {style}")

    # ---- Phase-4 overlays (no text, just sentiment tokens)
    img = bg.astype(np.float32)
    token_overlays(img, spec.semantic_tokens, palette_rgb, seed=spec.seed_channels["palette"], mood=spec.mood)
    img = np.clip(img, 0, 255).astype(np.uint8)

    # ---- Save
    if args.save:
        os.makedirs("outputs/images", exist_ok=True)
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        out = f"outputs/images/{ts}_{style}_concept.png"
        save_image(out, img)
        print(f"\nSaved: {out}")
    else:
        print("Rendered (not saved). Use --save to write to disk.")

    print(f"Tokens: {spec.semantic_tokens} | Mood: {spec.mood} | Style: {style} | Palette: {spec.palette_hex}")


if __name__ == "__main__":
    main()
