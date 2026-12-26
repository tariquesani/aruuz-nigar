"""
Scan every imported poet's ghazals (aruuz/data/poets/<slug>) for the web app.

Writes per poet: index.json (summary rows, committed) and cache/<n>.json
(full views, not committed; built on demand too).

Usage:
    python scripts/precompute_poets.py              # all poets
    python scripts/precompute_poets.py iqbal mir    # some
    python scripts/precompute_poets.py --jobs 8
"""
import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _scan(job):
    import logging
    logging.disable(logging.CRITICAL)
    from aruuz import poets
    return poets.build_ghazal(*job)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--jobs", type=int, default=6)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    from aruuz import poets

    for slug in args.slugs or poets.slugs():
        t0 = time.time()
        jobs = [(slug, g["number"]) for g in poets.divan(slug)["ghazals"]]
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(_scan, jobs, chunksize=2))
        cache = poets.DATA_DIR / slug / "cache"
        cache.mkdir(parents=True, exist_ok=True)
        for r in results:
            (cache / f"{r['number']}.json").write_text(
                json.dumps(r, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        poets.write_index(slug, results)
        lines = sum(r["num_lines"] for r in results)
        fit = sum(r["lines_fit"] for r in results)
        print(f"{slug:6} ghazals {len(results):3} | lines {lines:4} | fit {fit} ({fit / (lines or 1):.1%})"
              f" | {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
