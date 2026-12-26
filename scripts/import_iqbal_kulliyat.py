"""
Import Iqbal's Urdu ghazals from the full Kulliyat-e-Iqbal text.

Source: the "Allama Iqbal Poetry (Kulliyat-e-Iqbal)" dataset on Hugging Face
(muneebable/Allama_Iqbal_Poetry-Kulliyat_e_qbal, file iqbal.txt): Bang-e-Dara,
Bal-e-Jibril, Zarb-e-Kalim and the Urdu part of Armaghan-e-Hijaz in one file.
Iqbal died in 1938; the poems are in the public domain.

    python scripts/import_iqbal_kulliyat.py <iqbal.txt>

The file has no ghazal markers in Bal-e-Jibril, so ghazals are found by their
rhyme: a block of at least four shers whose first misra and every second
misra end in the same radeef (or the same last letters), and whose text is
Urdu rather than Persian. Nazms in couplets rhyme couplet by couplet and fail
that test. Writes aruuz/data/poets/iqbal/divan.json (replacing the Rekhta one).
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "aruuz" / "data" / "poets" / "iqbal"
URDU = {"ہے", "ہیں", "میں", "کی", "کا", "کے", "کو", "سے", "نہیں", "تھا", "تھی", "ہو", "نے", "پہ", "پر", "بھی", "یہ", "وہ"}
MARKS = re.compile(r"[\u064b-\u065f\u0670\u0614\u0615\u0617-\u061a\u06e1\u06ea-\u06ed]")
PUNCT = re.compile(r"[؟?!،,۔.:;\"'“”‘’()\[\]«»٭*]")


def clean(line: str) -> str:
    line = line.replace("\u00a0", " ").replace("ـ", "").replace("ؔ", "")
    line = re.sub(r"[\u200b-\u200f\u2060\ufeff]", "", line)
    line = re.sub(r"(?<=\S)[٭*]", "", line)  # footnote marks inside a misra
    line = re.sub(r"\s+", " ", line).strip()
    return line


def tail(line: str) -> str:
    """The misra's end without vowel marks or punctuation."""
    return re.sub(r"\s+", " ", PUNCT.sub(" ", MARKS.sub("", line))).strip()


def radeef_of(a: str, b: str) -> str:
    """Longest common word-suffix of two misras ('' if none)."""
    wa, wb = tail(a).split(), tail(b).split()
    n = 0
    while n < min(len(wa), len(wb)) and wa[-1 - n] == wb[-1 - n]:
        n += 1
    return " ".join(wa[len(wa) - n:]) if n else ""


def rhymes(a: str, b: str) -> bool:
    ta, tb = tail(a), tail(b)
    return bool(ta) and bool(tb) and (radeef_of(a, b) != "" or ta[-2:] == tb[-2:])


def is_ghazal(lines):
    if len(lines) < 8 or len(lines) % 2:
        return False
    if not rhymes(lines[0], lines[1]):
        return False
    evens = lines[1::2]
    # every second misra rhymes with the matla
    if sum(rhymes(lines[1], e) for e in evens[1:]) < len(evens) - 1:
        return False
    # and some odd misra (after the matla) does not: a masnavi rhymes inside each couplet
    if all(rhymes(lines[i], lines[i + 1]) for i in range(2, len(lines), 2)):
        return False
    words = " ".join(lines).split()
    return sum(w in URDU for w in words) / max(1, len(words)) > 0.06


def blocks(text: str):
    cur = []
    for raw in text.splitlines():
        line = clean(raw)
        if not line or line.strip("٭* ") == "":
            if cur:
                yield cur
            cur = []
            continue
        cur.append(line)
    if cur:
        yield cur


def main(path: str) -> None:
    text = Path(path).read_text(encoding="utf-8")
    # skip the list of first lines at the top: the poems start at the first title "ہمالہ"
    start = text.find("\nہمالہ\n")
    if start > 0:
        text = text[start:]
    ghazals, seen = [], set()
    for b in blocks(text):
        # a heading line (short, no rhyme partner) may sit on top of the block
        while b and len(b) % 2 and len(b[0].split()) <= 4:
            b = b[1:]
        if b and b[0] in {"غزل", "غزلیات"}:
            b = b[1:]
        if not is_ghazal(b):
            continue
        if b[0] in seen:
            continue
        seen.add(b[0])
        shers = [[b[i], b[i + 1]] for i in range(0, len(b), 2)]
        ghazals.append({"number": len(ghazals) + 1, "radeef_section": "",
                        "title": tail(b[0]), "shers": shers})
    data = {
        "poet": {"slug": "iqbal", "name": "محمد اقبال", "name_en": "Muhammad Iqbal", "years": "1877–1938"},
        "source": {
            "name": "Kulliyat-e-Iqbal (Urdu), via Hugging Face",
            "url": "https://huggingface.co/datasets/muneebable/Allama_Iqbal_Poetry-Kulliyat_e_qbal",
            "credit": "Text of Bang-e-Dara, Bal-e-Jibril, Zarb-e-Kalim and Armaghan-e-Hijaz (Urdu); ghazals picked out by their rhyme.",
        },
        "ghazals": ghazals,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "divan.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"iqbal: {len(ghazals)} ghazals, {sum(len(g['shers']) for g in ghazals)} shers")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
