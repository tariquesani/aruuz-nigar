"""
Scan every Ghalib ghazal and store the results for the web app.

Writes:
    aruuz/data/ghalib/index.json        summary row per ghazal (committed)
    aruuz/data/ghalib/cache/<n>.json    full classical view of ghazal n
                                        (not committed; built on demand too)

It doubles as the engine's benchmark: the printed fit rate is the share of
lines that scan in their own ghazal's bahr (a ghazal keeps one bahr, so
misses are engine gaps or text variants).

Usage:
    python scripts/precompute_ghalib.py              # write index + cache, print stats
    python scripts/precompute_ghalib.py --stats      # print stats only
    python scripts/precompute_ghalib.py --jobs 8
"""
import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _scan(number: int) -> dict:
    import logging
    logging.disable(logging.CRITICAL)
    from aruuz import ghalib
    return ghalib.build_ghazal(number)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", action="store_true", help="print stats only, write nothing")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    from aruuz import ghalib

    numbers = [g["number"] for g in ghalib.divan()["ghazals"]][: args.limit or None]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(_scan, numbers, chunksize=4))
    elapsed = time.time() - t0

    lines = sum(r["num_lines"] for r in results)
    fit = sum(r["lines_fit"] for r in results)
    scanned = sum(r["lines_scanned"] for r in results)
    with_meter = sum(1 for r in results if r["meter_name"])
    full = sum(1 for r in results if r["meter_name"] and r["lines_fit"] == r["num_lines"])
    print(f"ghazals {len(results)} | with bahr {with_meter} | every line fits {full}")
    print(f"lines {lines} | scanned in some bahr {scanned} ({scanned / lines:.1%})"
          f" | fit ghazal bahr {fit} ({fit / lines:.1%}) | {elapsed:.1f}s"
          f" | engine {ghalib.engine_fingerprint()}")

    if args.stats:
        return
    ghalib.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for r in results:
        (ghalib.CACHE_DIR / f"{r['number']}.json").write_text(
            json.dumps(r, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if not args.limit:
        ghalib.write_index(results)
        print(f"wrote {ghalib.INDEX_PATH} and {len(results)} cached views")
    else:
        print(f"wrote {len(results)} cached views (index not rewritten with --limit)")


if __name__ == "__main__":
    main()
