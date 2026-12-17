"""
Print the classical taqti view for a poem in the terminal.

Usage:
    python scripts/show_taqti.py path/to/poem.txt
    python scripts/show_taqti.py            (uses a built-in Ghalib couplet)
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
logging.disable(logging.CRITICAL)

from aruuz.utils.taqti_view import build_poem_view  # noqa: E402

SAMPLE = [
    "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے",
    "بہت نکلے مرے ارمان لیکن پھر بھی کم نکلے",
]


def main() -> None:
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text(encoding="utf-8")
        lines = [l.strip() for l in text.splitlines() if l.strip()]
    else:
        lines = SAMPLE
    view = build_poem_view(lines)
    dom = view["dominant"]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("BAHR:", dom["meter_name"] if dom else "-", "|", dom["meter_roman"] if dom else "")
    for line in view["lines"]:
        print()
        print(line["text"])
        if not line["scanned"]:
            print("   (no meter found)")
            continue
        flag = "" if line["fits_dominant"] else "   [does not fit the poem's bahr]"
        approx = "   [letter split approximate]" if line["approximate"] else ""
        print("  ", line["meter_name"], flag, approx)
        for foot in line["feet"]:
            parts = " + ".join(p["roman"] for p in foot["parts"])
            sy = " | ".join(
                ("+" if s["extra"] else "") + s["text"] + "(" + s["weight"] + ")"
                for s in foot["syllables"]
            )
            print(f"   {foot['name']:<10} {foot['code']:<6} {foot['taqti']:<18} {sy}    [{parts}]")


if __name__ == "__main__":
    main()
