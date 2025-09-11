# app_phase5_demo.py
from __future__ import annotations
import os, argparse
from datetime import datetime

from core.interpreter.rule_based import interpret_lyric
from core.features.prepare import build_preset_spec
from core.anim.engine import render_loop


def main():
    p = argparse.ArgumentParser(description="Phase-5: Sentiment-based animation loop (no text)")
    p.add_argument("--lyric", type=str, required=True)
    p.add_argument("--style", type=str, default="", help="pink_haze | neon_nights (default: interpreter)")
    p.add_argument("--w", type=int, default=864)
    p.add_argument("--h", type=int, default=1080)
    p.add_argument("--seconds", type=float, default=6.0)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--seed", type=int, default=-1)
    p.add_argument("--outfile", type=str, default="")
    args = p.parse_args()

    # Phase-1 & 2
    d = interpret_lyric(args.lyric)
    spec = build_preset_spec(d, None if args.seed == -1 else args.seed)

    style = args.style or spec.style_preset
    os.makedirs("outputs/anim", exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    outname = args.outfile or f"{ts}_{style}_loop.mp4"
    out_path = f"outputs/anim/{outname}"

    path = render_loop(style, args.w, args.h, spec.palette_hex, spec.semantic_tokens,
                       spec.mood, spec.seed_channels, args.seconds, args.fps, out_path)

    print(f"\nSaved animation: {path}")
    print(f"Style={style} | Mood={spec.mood} | Tokens={spec.semantic_tokens} | Palette={spec.palette_hex}")


if __name__ == "__main__":
    main()
