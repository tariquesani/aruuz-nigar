"""
Build the Ghalib ghazal dataset from Urdu Wikisource.

Source: https://ur.wikisource.org/wiki/دیوان_غالب (ghazal sections).
Ghalib's poetry is in the public domain; the Wikisource transcription is
available under CC BY-SA 4.0, credited in aruuz/data/ghalib/SOURCE.md.

Usage:
    python scripts/fetch_ghalib.py            # writes aruuz/data/ghalib/divan.json

Output shape:
    {"source": {...}, "ghazals": [
        {"number": 1, "radeef_section": "ردیف الف", "page": "...",
         "shers": [["misra 1", "misra 2"], ...]}
    ]}
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://ur.wikisource.org/w/api.php"
ROOT = "دیوان غالب/غزلیات/"
USER_AGENT = "aruuz-nigar-dataset-builder/0.1 (https://github.com/tariquesani/aruuz-nigar)"
OUT = Path(__file__).resolve().parent.parent / "aruuz" / "data" / "ghalib" / "divan.json"


def _get(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def list_pages() -> list:
    """Ghazal pages that hold verse (leaf pages), in divan order."""
    data = _get({"action": "query", "list": "allpages", "apprefix": ROOT, "aplimit": 500})
    titles = [p["title"] for p in data["query"]["allpages"]]
    # a section that has sub-pages (ردیف الف) is an index; keep its children only
    leaves = [t for t in titles if not any(o != t and o.startswith(t + "/") for o in titles)]

    def order(title: str):
        m = re.search(r"غزل (\d+)", title)
        return (title.split("/")[2], int(m.group(1)) if m else 0)

    return sorted(leaves, key=order)


def fetch_wikitext(title: str) -> dict:
    data = _get({"action": "parse", "page": title, "prop": "wikitext|revid"})
    return {"text": data["parse"]["wikitext"]["*"], "revid": data["parse"].get("revid")}


_HEADING = re.compile(r"^==\s*([\d۰-۹]+)\s*[۔.]?\s*==\s*$")
_ANY_HEADING = re.compile(r"^==.*==\s*$")
_URDU = re.compile(r"[؀-ۿ]")
_FIRST_MISRA = re.compile(r"<br\s*/?>?\s*$|<br\b", re.IGNORECASE)


def clean_line(line: str) -> str:
    line = re.sub(r"<[^>]+>", " ", line)        # <br>, <div>, etc.
    line = re.sub(r"\{\{[^}]*\}\}", " ", line)   # templates
    line = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", line)  # wiki links
    line = line.replace("*", "").replace("'''", "").replace("''", "")
    line = line.replace(" ", " ").replace("ـ", "")  # nbsp, tatweel (ـ)
    line = re.sub(r"[​‍⁠﻿]", "", line)  # zero-width marks (ZWNJ is kept)
    return fix_spacing(re.sub(r"\s+", " ", line).strip())


def fix_spacing(line: str) -> str:
    """
    Restore spaces the source drops: after ہے glued to the next word
    ("ہےکس" -> "ہے کس") and after ، or ؟ glued to a letter. The prefix بے
    ("بےخودی") is left alone: it is part of the word.
    """
    line = re.sub(r"(?<!\S)ہے(?=[ء-ۑ])", "ہے ", line)
    line = re.sub(r"([،؟])(?=[ء-ۓ])", r"\1 ", line)
    line = re.sub(r"(?<=\S)ے(گا|گی|گے)(?!\S)", r"ے \1", line)  # جائےگا -> جائے گا
    return line


def parse_page(wikitext: str, title: str) -> list:
    """
    Split a page into numbered ghazals, each a list of two-misra shers.

    On Wikisource every first misra ends with <br> and the second misra is
    the next verse line. Lines that are not part of such a pair are editors'
    notes or section letters and go to "notes" instead of the verse.
    """
    ghazals = []
    current = None
    pending_first = None
    in_footnotes = False

    def flush():
        if current is not None and current["shers"]:
            ghazals.append(current)

    # a heading sometimes sits glued to the end of a verse line
    wikitext = re.sub(r"(==\s*[\d۰-۹]+\s*[۔.]?\s*==)", r"\n\1\n", wikitext)
    for raw in wikitext.splitlines():
        stripped = raw.strip()
        m = _HEADING.match(stripped)
        if m:
            flush()
            num = m.group(1).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
            current = {"number": int(num), "radeef_section": title.split("/")[2],
                       "page": title, "shers": [], "notes": []}
            pending_first = None
            in_footnotes = False
            continue
        if current is None or not stripped or _ANY_HEADING.match(stripped):
            continue
        text = clean_line(raw)
        if not text or not _URDU.search(text) or text.startswith(("|", "{", "}")):
            continue
        if re.fullmatch(r"[۔.\-–—_\s]+", text):
            # a dotted rule: everything after it is the editor's footnotes
            in_footnotes = True
            if pending_first is not None:
                current["notes"].append(pending_first)
                pending_first = None
            continue
        if in_footnotes or len(text) > 80:
            current["notes"].append(text)
            continue
        if pending_first is not None:
            if _FIRST_MISRA.search(raw):
                # two first-misras in a row: the earlier one was a note
                current["notes"].append(pending_first)
                pending_first = text
            else:
                current["shers"].append([pending_first, text])
                pending_first = None
        elif _FIRST_MISRA.search(raw):
            pending_first = text
        else:
            current["notes"].append(text)
    flush()
    for g in ghazals:
        if not g["notes"]:
            del g["notes"]
    return ghazals


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    pages = list_pages()
    print(f"{len(pages)} pages")
    ghazals = []
    revisions = {}
    for title in pages:
        page = fetch_wikitext(title)
        revisions[title] = page["revid"]
        found = parse_page(page["text"], title)
        print(f"  {title}: {len(found)} ghazals")
        ghazals.extend(found)
        time.sleep(0.5)  # be gentle with the API

    seen = set()
    unique = []
    for g in ghazals:
        if g["number"] in seen:
            continue
        seen.add(g["number"])
        unique.append(g)
    unique.sort(key=lambda g: g["number"])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "source": {
            "title": "دیوان غالب — غزلیات",
            "author": "مرزا اسد اللہ خان غالب",
            "url": "https://ur.wikisource.org/wiki/دیوان_غالب/غزلیات",
            "license": "Transcription: CC BY-SA 4.0 (Urdu Wikisource contributors). Poetry: public domain.",
            "revisions": revisions,
            "fetched": time.strftime("%Y-%m-%d"),
        },
        "ghazals": unique,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    shers = sum(len(g["shers"]) for g in unique)
    print(f"wrote {OUT} : {len(unique)} ghazals, {shers} shers")


if __name__ == "__main__":
    main()
