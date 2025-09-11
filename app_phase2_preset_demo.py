# app_phase2_preset_demo.py
from __future__ import annotations
import os
import json
import argparse
from datetime import datetime

from core.interpreter.rule_based import interpret_lyric
from core.features.prepare import build_preset_spec


def main():
    parser = argparse.ArgumentParser(description="Phase-2 (preset-only) demo: Lyric -> PreparedSpec")
    parser.add_argument("--lyric", type=str, required=True, help="Short lyric line")
    parser.add_argument("--seed", type=int, default=-1, help="Master seed (-1=random)")
    parser.add_argument("--save", action="store_true", help="Save JSON under outputs/meta/")
    args = parser.parse_args()

    d = interpret_lyric(args.lyric)
    spec = build_preset_spec(d, seed=None if args.seed == -1 else args.seed)

    print("\n== Phase-2 (Preset) PreparedSpec ==")
    print(json.dumps(spec.model_dump(), indent=2))

    if args.save:
        os.makedirs("outputs/meta", exist_ok=True)
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        base = "".join(c for c in args.lyric if c.isalnum() or c in (" ", "-", "_")).strip().replace(" ", "_")
        out_path = f"outputs/meta/{ts}_{base}_preset_spec.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(spec.model_dump(), f, indent=2)
        print(f"\nSaved: {out_path}\n")


if __name__ == "__main__":
    main()
