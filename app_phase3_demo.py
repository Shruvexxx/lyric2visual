# app_phase3_demo.py
from __future__ import annotations
import os, argparse
from datetime import datetime

from core.interpreter.rule_based import interpret_lyric
from core.features.prepare import build_preset_spec
from core.styles.pink_haze import render_pink_haze
from core.styles.neon_nights import render_neon_nights
from core.io.images import save_image


def main():
    p = argparse.ArgumentParser(description="Phase-3: Render backgrounds (Pink Haze / Neon Nights)")
    p.add_argument("--lyric", type=str, required=True, help="Short lyric line")
    p.add_argument("--style", type=str, default="", help="Force style: pink_haze | neon_nights")
    p.add_argument("--w", type=int, default=768, help="Width")
    p.add_argument("--h", type=int, default=768, help="Height")
    p.add_argument("--seed", type=int, default=-1, help="Master seed (-1=random)")
    p.add_argument("--save", action="store_true", help="Save output image under outputs/images/")
    args = p.parse_args()

    # Phase-1 & 2
    d = interpret_lyric(args.lyric)
    spec = build_preset_spec(d, None if args.seed == -1 else args.seed)

    style = args.style or spec.style_preset
    print(f"Interpreter suggested: {spec.style_preset}, using style: {style}")

    if style == "pink_haze":
        img = render_pink_haze(args.w, args.h, spec.palette_hex, spec.seed_channels["bokeh"])
    elif style == "neon_nights":
        img = render_neon_nights(args.w, args.h, spec.palette_hex, spec.seed_channels["glow"])
    else:
        raise ValueError(f"Unsupported style: {style}")

    if args.save:
        os.makedirs("outputs/images", exist_ok=True)
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        out = f"outputs/images/{ts}_{style}.png"
        save_image(out, img)
        print(f"\nSaved: {out}")
    else:
        print("Rendered (not saved). Use --save to write to disk.")


if __name__ == "__main__":
    main()
