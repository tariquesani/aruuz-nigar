"""
Import ghazals of public-domain poets from the urdu_ghazals_rekhta dataset.

Source: https://github.com/amir9ume/urdu_ghazals_rekhta (dataset/dataset.zip),
text parsed from Rekhta (https://www.rekhta.org). Only poets whose work is in
the public domain are imported; see aruuz/data/poets/SOURCE.md.

Usage:
    python scripts/import_rekhta_poets.py path/to/dataset.zip
    python scripts/import_rekhta_poets.py path/to/dataset.zip --local
        # also poets still under copyright, for local study only (git-ignored)
    python scripts/precompute_poets.py        # then scan them

Writes aruuz/data/poets/<slug>/divan.json in the shape of Ghalib's divan.json.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "aruuz" / "data" / "poets"

# slug in the dataset -> (our slug, Urdu name, English name, years)
# All died long enough ago for their poetry to be in the public domain.
POETS = {
    "allama-iqbal": ("iqbal", "علامہ اقبال", "Allama Iqbal", "1877–1938"),
    "meer-taqi-meer": ("mir", "میر تقی میر", "Mir Taqi Mir", "1723–1810"),
    "dagh-dehlvi": ("dagh", "داغ دہلوی", "Dagh Dehlvi", "1831–1905"),
    "bahadur-shah-zafar": ("zafar", "بہادر شاہ ظفر", "Bahadur Shah Zafar", "1775–1862"),
    "akbar-allahabadi": ("akbar", "اکبر الہ آبادی", "Akbar Allahabadi", "1846–1921"),
    "altaf-hussain-hali": ("hali", "الطاف حسین حالی", "Altaf Hussain Hali", "1837–1914"),
    "wali-mohammad-wali": ("wali", "ولی محمد ولی", "Wali Dakhani", "1667–1707"),
}

# Poets whose work is still under copyright. Imported only for local study
# (python scripts/import_rekhta_poets.py dataset.zip --local); their folders
# are git-ignored and must not be committed or redistributed.
LOCAL_POETS = {
    "faiz-ahmad-faiz": ("faiz", "فیض احمد فیض", "Faiz Ahmad Faiz", "1911–1984"),
    "ahmad-faraz": ("faraz", "احمد فراز", "Ahmad Faraz", "1931–2008"),
    "jaun-eliya": ("jaun", "جون ایلیا", "Jaun Elia", "1931–2002"),
    "parveen-shakir": ("parveen", "پروین شاکر", "Parveen Shakir", "1952–1994"),
    "firaq-gorakhpuri": ("firaq", "فراق گورکھپوری", "Firaq Gorakhpuri", "1896–1982"),
    "jigar-moradabadi": ("jigar", "جگر مرادآبادی", "Jigar Moradabadi", "1890–1960"),
    "habib-jalib": ("jalib", "حبیب جالب", "Habib Jalib", "1928–1993"),
    "nida-fazli": ("nida", "ندا فاضلی", "Nida Fazli", "1938–2016"),
    "sahir-ludhianvi": ("sahir", "ساحر لدھیانوی", "Sahir Ludhianvi", "1921–1980"),
    "waseem-barelvi": ("waseem", "وسیم بریلوی", "Waseem Barelvi", "1940–"),
    "mohsin-naqvi": ("mohsin", "محسن نقوی", "Mohsin Naqvi", "1947–1996"),
    "jaan-nisar-akhtar": ("jaannisar", "جاں نثار اختر", "Jaan Nisar Akhtar", "1914–1976"),
    "javed-akhtar": ("javed", "جاوید اختر", "Javed Akhtar", "1945–"),
}


def clean(line: str) -> str:
    line = line.replace("\u00a0", " ").replace("ـ", "")
    line = re.sub(r"[\u200b\u200d\u2060\ufeff]", "", line)
    return re.sub(r"\s+", " ", line).strip()


def main(zip_path: str, local: bool = False) -> None:
    z = zipfile.ZipFile(zip_path)
    names = z.namelist()
    poets = {**POETS, **(LOCAL_POETS if local else {})}
    for src, (slug, ur, en, years) in poets.items():
        files = sorted(n for n in names
                       if n.startswith(f"dataset/{src}/ur/") and not n.endswith("/") and "__MACOSX" not in n)
        ghazals = []
        for f in files:
            lines = [clean(l) for l in z.read(f).decode("utf-8").splitlines()]
            lines = [l for l in lines if l and re.search(r"[\u0600-\u06ff]", l)]
            if len(lines) < 2:
                continue
            if len(lines) % 2:
                lines = lines[:-1]
            shers = [[lines[i], lines[i + 1]] for i in range(0, len(lines), 2)]
            ghazals.append({
                "number": len(ghazals) + 1,
                "radeef_section": "",
                "title": f.rsplit("/", 1)[1].rsplit(f"-{src}-ghazals", 1)[0].replace("-", " "),
                "shers": shers,
            })
        data = {
            "poet": {"slug": slug, "name": ur, "name_en": en, "years": years,
                     "local_only": src in LOCAL_POETS},
            "source": {
                "name": "Rekhta, via the urdu_ghazals_rekhta dataset",
                "url": "https://github.com/amir9ume/urdu_ghazals_rekhta",
                "credit": "Text parsed from Rekhta (rekhta.org); credit for the transcriptions belongs to the Rekhta Foundation.",
            },
            "ghazals": ghazals,
        }
        d = OUT / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "divan.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{slug:6} {en:22} {len(ghazals):3} ghazals {sum(len(g['shers']) for g in ghazals):4} shers")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--local"]
    if len(args) != 1:
        sys.exit(__doc__)
    main(args[0], local="--local" in sys.argv)
