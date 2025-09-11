import json
import os
import argparse
from datetime import datetime
from core.interpreter.rule_based import interpret_lyric
from core.utils.text import to_slug


def main():
    parser = argparse.ArgumentParser(description="Phase-1 demo: Lyric -> Design Directives")
    parser.add_argument("--lyric", type=str, required=True, help="Short lyric line")
    parser.add_argument("--save", action="store_true", help="Save JSON under outputs/meta/")
    args = parser.parse_args()

    directives = interpret_lyric(args.lyric)
    print("\n== Design Directives ==")
    print(json.dumps(directives.model_dump(), indent=2))

    if args.save:
        os.makedirs("outputs/meta", exist_ok=True)
        fname = f"{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}_{to_slug(args.lyric)}.json"
        path = os.path.join("outputs", "meta", fname)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(directives.model_dump(), f, indent=2)
        print(f"\nSaved: {path}")


if __name__ == "__main__":
    main()
