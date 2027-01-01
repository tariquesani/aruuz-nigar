"""
Show which dictionary codes a change moves.

    git stash; python scripts/compare_dictionary_codes.py save before.tsv; git stash pop
    python scripts/compare_dictionary_codes.py save after.tsv
    python scripts/compare_dictionary_codes.py diff before.tsv after.tsv [--full changes.tsv]

"diff" prints how many first codes changed, which syllable weights moved, and
examples of each kind. --full writes every changed spelling.
"""

import argparse
import logging
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def save(path: str) -> None:
    logging.disable(logging.CRITICAL)
    from aruuz.database.word_lookup import WordLookup
    from aruuz.models import Words

    # The same dictionary for the spellings and the codes, ARUUZ_DB_PATH included
    lookup = WordLookup()
    conn = sqlite3.connect(f"{Path(lookup.db_path).as_uri()}?mode=ro", uri=True)
    spellings = sorted({row[0].strip() for row in conn.execute("SELECT word FROM mastertable") if row[0]})
    conn.close()
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        for spelling in spellings:
            word = Words()
            word.word = spelling
            word = lookup.find_word(word)
            taqti = next((t for t in reversed(word.taqti) if t), "")
            out.write(f"{spelling}\t{' '.join(word.code)}\t{taqti}\n")


def _load(path: str) -> dict:
    with open(path, encoding="utf-8") as lines:
        return {row[0]: row[1:] for row in (line.rstrip("\n").split("\t") for line in lines)}


def _kind(old: str, new: str) -> str:
    if len(old) != len(new):
        return "syllable count"
    return ", ".join(sorted({f"{a} to {b}" for a, b in zip(old, new) if a != b}))


def diff(before: str, after: str, full: str = "", examples: int = 8) -> None:
    old, new = _load(before), _load(after)
    kinds, shown, rows = Counter(), defaultdict(list), []
    for spelling in old:
        a, b = old[spelling][0].split(" ")[0], new.get(spelling, [""])[0].split(" ")[0]
        if a != b:
            kind = _kind(a, b)
            kinds[kind] += 1
            rows.append(f"{spelling}\t{a}\t{b}\t{old[spelling][1]}\n")
            shown[kind].append(f"{spelling}: {a} -> {b}  ({old[spelling][1]})")
    print(f"{len(rows)} of {len(old)} first codes changed ({len(rows) / (len(old) or 1):.1%})")
    for kind, count in kinds.most_common():
        print(f"\n{kind}: {count}")
        step = max(1, len(shown[kind]) // examples)
        print("\n".join("  " + s for s in shown[kind][::step][:examples]))
    if full:
        with open(full, "w", encoding="utf-8", newline="\n") as out:
            out.write("".join(rows))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("save").add_argument("path")
    compare = commands.add_parser("diff")
    compare.add_argument("before")
    compare.add_argument("after")
    compare.add_argument("--full", default="")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.command == "save":
        save(args.path)
    else:
        diff(args.before, args.after, args.full)


if __name__ == "__main__":
    main()
