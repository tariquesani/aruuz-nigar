"""
A map of the bahrs the engine knows, and how they relate.

    catalog()        every meter: feet, family, weights, variants, Ghalib usage
    families()       meters grouped by bahr, with the bahr's sound (سالم) feet
    circles()        Khalil's five circles (دوائر), with each rotation's bahr
    zihaf_table()    named changes (زحافات) from each sound foot to its variants
    derivation(i)    per foot of meter i: sound foot -> this foot, zihaf name
    graph()          meters as nodes; edges for one-foot zihaf steps and
                     تسکینِ اوسط variants (for the meter map)
    atlas()          all of the above in one JSON-ready dict

Codes: "=" long (sabab khafif / closed syllable), "-" short. A watad majmu'
(وتد مجموع) is "-=", a watad mafruq (وتد مفروق) "=-", a sabab thaqil
(سبب ثقیل) "--".
"""
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

from aruuz.meters import (
    CODE_TO_NAME, DUPLICATE_METER_INDICES, METERS, METER_NAMES, METER_ROMAN,
    NUM_METERS, RUBAI_METERS, RUBAI_METER_NAMES, SPECIAL_METERS, SPECIAL_METERS_AFAIL,
    SPECIAL_METER_NAMES,
)
from aruuz.meter_families import bahr_family, flat_code, sibling_names

# ---------------------------------------------------------------- bahrs ---

# Sound (سالم) feet of each bahr, as one repeating cycle. A misra of size n
# takes the first n feet of the repeated cycle (مربع 2, مسدس 3, مثمن 4).
BAHR_INFO: Dict[str, Dict[str, Any]] = {
    "ہزج":     {"roman": "Hazaj",     "cycle": ["مفاعیلن"],                      "circle": "مجتلبہ"},
    "رجز":     {"roman": "Rajaz",     "cycle": ["مستفعلن"],                      "circle": "مجتلبہ"},
    "رمل":     {"roman": "Ramal",     "cycle": ["فاعلاتن"],                      "circle": "مجتلبہ"},
    "متقارب":  {"roman": "Mutaqārib", "cycle": ["فعولن"],                        "circle": "متفقہ"},
    "متدارک":  {"roman": "Mutadārik", "cycle": ["فاعلن"],                        "circle": "متفقہ"},
    "کامل":    {"roman": "Kāmil",     "cycle": ["متفاعلن"],                      "circle": "مؤتلفہ"},
    "وافر":    {"roman": "Wāfir",     "cycle": ["مفاعلتن"],                      "circle": "مؤتلفہ"},
    "طویل":    {"roman": "Ṭawīl",     "cycle": ["فعولن", "مفاعیلن"],             "circle": "مختلفہ"},
    "مدید":    {"roman": "Madīd",     "cycle": ["فاعلاتن", "فاعلن"],             "circle": "مختلفہ"},
    "بسیط":    {"roman": "Basīṭ",     "cycle": ["مستفعلن", "فاعلن"],             "circle": "مختلفہ"},
    "سریع":    {"roman": "Sarīʿ",     "cycle": ["مستفعلن", "مستفعلن", "مفعولات"], "circle": "مشتبہ"},
    "منسرح":   {"roman": "Munsariḥ",  "cycle": ["مستفعلن", "مفعولات"],           "circle": "مشتبہ"},
    "خفیف":    {"roman": "Khafīf",    "cycle": ["فاعلاتن", "مستفعلن", "فاعلاتن"], "circle": "مشتبہ"},
    "مضارع":   {"roman": "Muḍāriʿ",   "cycle": ["مفاعیلن", "فاعلاتن"],           "circle": "مشتبہ"},
    "مقتضب":   {"roman": "Muqtaḍab",  "cycle": ["مفعولات", "مستفعلن"],           "circle": "مشتبہ"},
    "مجتث":    {"roman": "Mujtathth", "cycle": ["مستفعلن", "فاعلاتن"],           "circle": "مشتبہ"},
    "قریب":    {"roman": "Qarīb",     "cycle": ["مفاعیلن", "مفاعیلن", "فاعلاتن"], "circle": None},
    "جدید":    {"roman": "Jadīd",     "cycle": ["فاعلاتن", "فاعلاتن", "مستفعلن"], "circle": None},
    "مشاکل":   {"roman": "Mushākil",  "cycle": ["فاعلاتن", "مفاعیلن", "مفاعیلن"], "circle": None},
    "جمیل":    {"roman": "Jamīl",     "cycle": ["مفاعلاتن"],                     "circle": None},
    "ہندی":    {"roman": "Hindī (Mutaqārib, free)", "cycle": ["فعلن"],          "circle": None},
    "زمزمہ":   {"roman": "Zamzama (Mutadārik, free)", "cycle": ["فعلن"],        "circle": None},
    "رباعی":   {"roman": "Rubāʿī (Hazaj Akhrab/Akhram)", "cycle": ["مفاعیلن"],  "circle": "مجتلبہ"},
}

SOUND_FEET: Dict[str, str] = {
    "مفاعیلن": "-===", "مستفعلن": "==-=", "فاعلاتن": "=-==", "فعولن": "-==",
    "فاعلن": "=-=", "متفاعلن": "--=-=", "مفاعلتن": "-=--=", "مفعولات": "===-",
    "مفاعلاتن": "-=-==", "فعلن": "==",
}

SIZE_ROMAN = {"مربع": "Murabbaʿ (4 feet)", "مسدس": "Musaddas (6 feet)",
              "مثمن": "Musamman (8 feet)", "": ""}
SIZE_PER_MISRA = {"مربع": 2, "مسدس": 3, "مثمن": 4}

# ---------------------------------------------------------------- zihaf ---

# (sound foot code) -> list of (variant code, zihaf urdu, zihaf roman, what it does)
ZIHAFS: Dict[str, List[Tuple[str, str, str, str]]] = {
    "-===": [  # مفاعیلن
        ("-=-=", "قبض", "qabḍ", "drop the 5th letter, a silent one: مفاعیلن → مفاعلن"),
        ("-==-", "کف", "kaff", "drop the final silent letter (7th): مفاعیلن → مفاعیلُ"),
        ("-==", "حذف", "ḥadhf", "drop the final light cord (sabab): مفاعیلن → فعولن"),
        ("===", "خرم", "kharm", "drop the first letter of the peg (watad): مفاعیلن → مفعولن"),
        ("==-", "خرب", "kharb", "kharm + kaff: مفاعیلن → مفعولُ"),
        ("=-=", "شتر", "shatar", "kharm + qabḍ: مفاعیلن → فاعلن"),
        ("-=", "جب", "jabb", "drop both final cords: مفاعیلن → فَعَل"),
        ("=", "بتر", "batr", "kharm + jabb: مفاعیلن → فع"),
        ("=-", "زلل", "zalal", "kharm + hatm: مفاعیلن → فاع"),
        ("-=-", "ہتم", "hatm", "ḥadhf + qaṣr: مفاعیلن → فعول"),
        ("==", "حذف و ثلم", "ḥadhf + thalm", "مفاعیلن → فعولن → فعْلن"),
    ],
    "=-==": [  # فاعلاتن
        ("--==", "خبن", "khabn", "drop the 2nd letter, a silent one: فاعلاتن → فَعِلاتن"),
        ("=-=-", "کف", "kaff", "drop the final silent letter: فاعلاتن → فاعلاتُ"),
        ("--=-", "شکل", "shakl", "khabn + kaff: فاعلاتن → فَعِلاتُ"),
        ("=-=", "حذف", "ḥadhf", "drop the final cord: فاعلاتن → فاعلن"),
        ("--=", "خبن و حذف", "khabn + ḥadhf", "فاعلاتن → فَعِلن"),
        ("===", "تشعیث", "tashʿīth", "drop a letter of the peg: فاعلاتن → مفعولن"),
        ("==", "خبن، حذف و تسکین", "khabn + ḥadhf + taskīn", "فاعلاتن → فَعْلن"),
        ("=-==-", "اسباغ", "isbāgh", "add a silent letter at the end: فاعلاتن → فاعلاتان"),
        ("--==-", "خبن و اسباغ", "khabn + isbāgh", "فاعلاتن → فَعِلاتان"),
        ("==-", "شکل و تسکین", "shakl + taskīn", "فاعلاتن → فَعِلاتُ → مفعولُ"),
        ("=", "جحف", "jaḥf", "drop all but the first cord: فاعلاتن → فع"),
    ],
    "==-=": [  # مستفعلن
        ("-=-=", "خبن", "khabn", "drop the 2nd letter: مستفعلن → مفاعلن"),
        ("=--=", "طی", "ṭayy", "drop the 4th letter: مستفعلن → مفتَعِلن"),
        ("---=", "خبل", "khabl", "khabn + ṭayy: مستفعلن → فَعِلَتن"),
        ("===", "قطع", "qaṭʿ", "drop the peg's last letter, silence the one before: مستفعلن → مفعولن"),
        ("-==", "خبن و قطع", "khabn + qaṭʿ", "مستفعلن → فعولن"),
        ("==-=-", "تذییل", "tadhyīl", "add a silent letter to the final peg: مستفعلن → مستفعلان"),
        ("-=-=-", "خبن و تذییل", "khabn + tadhyīl", "مستفعلن → مفاعلان"),
        ("=--=-", "طی و تذییل", "ṭayy + tadhyīl", "مستفعلن → مفتعلان"),
    ],
    "=-=": [  # فاعلن
        ("--=", "خبن", "khabn", "drop the 2nd letter: فاعلن → فَعِلن"),
        ("==", "قطع / تشعیث", "qaṭʿ / tashʿīth", "فاعلن → فعْلن"),
        ("=-=-", "اذالہ", "idhāla", "add a silent letter: فاعلن → فاعلان"),
        ("=-==", "ترفیل", "tarfīl", "add a light cord: فاعلن → فاعلاتن"),
        ("=", "حذذ", "ḥadhadh", "drop the peg: فاعلن → فع"),
        ("-=", "خلع", "khalʿ", "khabn + qaṭʿ: فاعلن → فَعَل"),
    ],
    "-==": [  # فعولن
        ("-=-", "قبض / قصر", "qabḍ / qaṣr", "drop or silence the 5th letter: فعولن → فعولُ / فعول"),
        ("-=", "حذف", "ḥadhf", "drop the final cord: فعولن → فَعَل"),
        ("==", "ثلم", "thalm", "drop the peg's first letter: فعولن → فعْلن"),
        ("=-", "ثرم", "tharm", "thalm + qabḍ: فعولن → فعْلُ"),
        ("=", "بتر", "batr", "thalm + ḥadhf: فعولن → فع"),
        ("-==-", "اسباغ", "isbāgh", "add a silent letter: فعولن → فعولان"),
    ],
    "--=-=": [  # متفاعلن
        ("==-=", "اضمار", "iḍmār", "silence the 2nd letter: متفاعلن → متْفاعلن (مستفعلن)"),
        ("-=-=", "وقص", "waqṣ", "drop the 2nd letter: متفاعلن → مفاعلن"),
        ("=--=", "خزل", "khazl", "iḍmār + ṭayy: متفاعلن → مفتعلن"),
        ("--==", "قطع", "qaṭʿ", "متفاعلن → فَعِلاتن"),
        ("--=", "حذذ", "ḥadhadh", "drop the final peg: متفاعلن → فَعِلن"),
        ("--=-=-", "تذییل", "tadhyīl", "متفاعلن → متفاعلان"),
    ],
    "-=--=": [  # مفاعلتن
        ("-===", "عصب", "ʿaṣb", "silence the 5th letter: مفاعلَتن → مفاعلْتن (مفاعیلن)"),
        ("-=-=", "عقل", "ʿaql", "drop the 5th letter: مفاعلتن → مفاعلن"),
        ("-==-", "نقص", "naqṣ", "ʿaṣb + kaff: مفاعلتن → مفاعیلُ"),
        ("-==", "قطف", "qaṭf", "ʿaṣb + ḥadhf: مفاعلتن → فعولن"),
    ],
    "===-": [  # مفعولات
        ("=-=-", "طی", "ṭayy", "drop the 4th letter: مفعولات → فاعلات"),
        ("-==-", "خبن", "khabn", "drop the 2nd letter: مفعولات → مفاعیل"),
        ("--=-", "خبل", "khabl", "khabn + ṭayy: مفعولات → فَعِلات"),
        ("===", "کسف", "kasf", "drop the final letter: مفعولات → مفعولن"),
        ("=-=", "طی و کسف", "ṭayy + kasf", "مفعولات → فاعلن"),
        ("==", "صلم", "ṣalm", "drop the final peg: مفعولات → فعْلن"),
        ("=", "نحر", "naḥr", "drop the peg and a cord: مفعولات → فع"),
        ("-==", "خبن و کسف", "khabn + kasf", "مفعولات → مفاعیل → فعولن"),
    ],
    "-=-==": [  # مفاعلاتن
        ("-=-=", "حذف", "ḥadhf", "drop the final cord: مفاعلاتن → مفاعلن"),
    ],
}


def zihaf_table() -> List[Dict[str, Any]]:
    out = []
    for base_code, rows in ZIHAFS.items():
        base_name = next((n for n, c in SOUND_FEET.items() if c == base_code), CODE_TO_NAME.get(base_code, base_code))
        out.append({
            "foot": base_name, "code": base_code, "parts": foot_units(base_code),
            "variants": [
                {"code": c, "foot": CODE_TO_NAME.get(c, c), "zihaf": z, "roman": r, "what": w,
                 "parts": foot_units(c)}
                for c, z, r, w in rows
            ],
        })
    return out


def _zihaf_name(base_code: str, code: str) -> Optional[Dict[str, str]]:
    if base_code == code:
        return {"zihaf": "سالم", "roman": "sālim", "what": "unchanged"}
    for c, z, r, w in ZIHAFS.get(base_code, []):
        if c == code:
            return {"zihaf": z, "roman": r, "what": w}
    return None


_UNIT = {
    "-=": ("watad_majmu", "وتدِ مجموع"),
    "=-": ("watad_mafruq", "وتدِ مفروق"),
    "--": ("sabab_thaqil", "سببِ ثقیل"),
    "=": ("sabab_khafif", "سببِ خفیف"),
    "-": ("harf", "حرف"),
}


def foot_units(code: str) -> List[Dict[str, str]]:
    """
    Split a foot code into cords (sabab) and pegs (watad), first syllable
    first. A foot holds one peg: two shorts before a long are read as a
    lone letter + joined peg (فَ + عِلن in فَعِلن) unless the foot has a
    peg elsewhere, when they are a heavy cord (مُتَ in متفاعلن, لَتُ in
    مفاعلَتن). A long + short closing the foot is a split peg (لاتُ in
    مفعولاتُ).
    """
    out: List[str] = []
    has_peg = False
    i = 0
    while i < len(code):
        rest = code[i:]
        if rest.startswith("-="):
            out.append("-="); has_peg = True; i += 2
        elif rest.startswith("--"):
            peg_later = "-=" in rest[3:]
            if rest[1:3] == "-=" and not has_peg and not peg_later:
                out.append("-"); i += 1
            else:
                out.append("--"); i += 2
        elif rest == "=-":
            out.append("=-"); has_peg = True; i += 2
        elif rest[0] == "=":
            out.append("="); i += 1
        else:
            out.append("-"); i += 1
    return [{"code": c, "kind": _UNIT[c][0], "label": _UNIT[c][1]} for c in out]


# ------------------------------------------------------------- catalog ---

def _feet_of(pattern: str) -> Tuple[List[Dict[str, str]], Optional[int]]:
    feet: List[Dict[str, str]] = []
    caesura = None
    halves = pattern.split("+")
    for h, half in enumerate(halves):
        for fc in half.split("/"):
            if fc:
                feet.append({"code": fc, "name": CODE_TO_NAME.get(fc, fc)})
        if h < len(halves) - 1:
            caesura = len(feet) - 1
    return feet, caesura


def _weights(code: str) -> Dict[str, int]:
    longs, shorts = code.count("="), code.count("-")
    return {"syllables": longs + shorts, "longs": longs, "shorts": shorts, "matras": 2 * longs + shorts}


@lru_cache(maxsize=1)
def _ghalib_usage() -> Dict[str, List[int]]:
    try:
        from aruuz import ghalib
        rows = ghalib.index()["ghazals"]
    except Exception:
        return {}
    usage: Dict[str, List[int]] = {}
    for r in rows:
        if r.get("meter_name"):
            usage.setdefault(r["meter_name"], []).append(r["number"])
    return usage


@lru_cache(maxsize=1)
def _ghalib_feet() -> Dict[int, Tuple[str, ...]]:
    """Ghazal number -> foot names of its bahr, to tell same-named meter forms apart."""
    try:
        from aruuz import ghalib
        return {r["number"]: tuple(r.get("feet") or ()) for r in ghalib.index()["ghazals"]}
    except Exception:
        return {}


def _assign_ghalib(out: List[Dict[str, Any]]) -> None:
    """
    Give each Ghalib ghazal to exactly one catalog entry. Several patterns
    share a name in the engine's table (sālim and makhbūn first feet, for
    example), so a ghazal goes to the entry whose feet match its bahr's feet,
    or to the first entry of that name when none matches.
    """
    feet_of = _ghalib_feet()
    by_name: Dict[str, List[Dict[str, Any]]] = {}
    for m in out:
        by_name.setdefault(m["name"], []).append(m)
    for name, entries in by_name.items():
        if len(entries) < 2:
            continue
        numbers = entries[0]["ghalib"]
        for m in entries:
            m["ghalib"] = []
        for n in numbers:
            feet = feet_of.get(n, ())
            target = next((m for m in entries if tuple(f["name"] for f in m["feet"]) == feet), entries[0])
            target["ghalib"].append(n)


@lru_cache(maxsize=1)
def catalog() -> List[Dict[str, Any]]:
    try:
        from aruuz.utils.meter_summaries import METER_SUMMARIES
    except Exception:
        METER_SUMMARIES = {}
    usage = _ghalib_usage()
    out: List[Dict[str, Any]] = []
    for i in range(NUM_METERS):
        if i in DUPLICATE_METER_INDICES:
            continue
        name, pattern = METER_NAMES[i], METERS[i]
        feet, caesura = _feet_of(pattern)
        bahr, size = bahr_family(name)
        flat = flat_code(pattern)
        summary = METER_SUMMARIES.get(name, {})
        out.append({
            "id": f"m{i}", "index": i, "kind": "regular", "name": name, "roman": METER_ROMAN[i],
            "pattern": pattern, "code": flat, "feet": feet, "caesura_after": caesura,
            "mudaaf": "+" in pattern, "bahr": bahr, "size": size,
            **_weights(flat),
            "variants": sorted(sibling_names(name)),
            "summary": summary.get("summary", ""),
            "ghalib": usage.get(name, []),
        })
    for i, (name, pattern) in enumerate(zip(RUBAI_METER_NAMES, RUBAI_METERS)):
        feet, _ = _feet_of(pattern)
        flat = flat_code(pattern)
        out.append({
            "id": f"r{i}", "index": i, "kind": "rubai", "name": name, "roman": "Rubāʿī form %d" % (i + 1),
            "pattern": pattern, "code": flat, "feet": feet, "caesura_after": None, "mudaaf": False,
            "bahr": "رباعی", "size": "", **_weights(flat), "variants": [], "summary":
            "One of the rubāʿī's forms of Hazaj (akhrab / akhram); a rubāʿī may mix them line by line.",
            "ghalib": usage.get(name + " (رباعی)", []),
        })
    for i, (name, pattern, afail) in enumerate(zip(SPECIAL_METER_NAMES, SPECIAL_METERS, SPECIAL_METERS_AFAIL)):
        bahr, size = bahr_family(name)
        out.append({
            "id": f"s{i}", "index": i, "kind": "special", "name": name,
            "roman": BAHR_INFO.get(bahr, {}).get("roman", ""), "pattern": pattern,
            "code": pattern.replace("/", "").replace("(", "").replace(")", ""),
            "feet": [{"code": "", "name": n} for n in afail.split()], "caesura_after": None,
            "mudaaf": "مضاعف" in name, "bahr": bahr, "size": size,
            "syllables": None, "longs": None, "shorts": None, "matras": None,
            "variants": [], "ghalib": usage.get(name, []),
            "summary": "Counted in matras rather than fixed feet: a long may stand for two shorts. "
                       "(=) marks a place where a long or two shorts may come.",
        })
    _assign_ghalib(out)
    return out


def derivation(meter: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Per foot: the bahr's sound foot at that place and the zihaf that turns it into this foot."""
    info = BAHR_INFO.get(meter["bahr"])
    if not info or meter["kind"] == "special":
        return []
    cycle = info["cycle"]
    per_half = SIZE_PER_MISRA.get(meter["size"]) or len(meter["feet"])
    out = []
    for k, foot in enumerate(meter["feet"]):
        sound = cycle[(k % max(per_half, 1)) % len(cycle)]
        base_code = SOUND_FEET[sound]
        z = _zihaf_name(base_code, foot["code"])
        if z is None:
            # some Urdu sizes reorder the cycle (خفیف مثمن): try the bahr's other feet
            for other in cycle:
                z2 = _zihaf_name(SOUND_FEET[other], foot["code"])
                if z2 is not None:
                    sound, base_code, z = other, SOUND_FEET[other], z2
                    break
        out.append({"position": k, "sound": sound, "sound_code": base_code,
                    "foot": foot["name"], "code": foot["code"],
                    "zihaf": z["zihaf"] if z else None, "zihaf_roman": z["roman"] if z else None,
                    "what": z["what"] if z else None})
    return out


@lru_cache(maxsize=1)
def families() -> List[Dict[str, Any]]:
    by_bahr: Dict[str, List[Dict[str, Any]]] = {}
    for m in catalog():
        by_bahr.setdefault(m["bahr"], []).append(m)
    try:
        from aruuz.utils.meter_summaries import METER_SUMMARIES
        meaning = {v.get("bahr_short"): v.get("bahr_meaning") for v in METER_SUMMARIES.values()}
    except Exception:
        meaning = {}
    out = []
    for bahr, meters in by_bahr.items():
        info = BAHR_INFO.get(bahr, {"roman": bahr, "cycle": [], "circle": None})
        roman = info["roman"]
        out.append({
            "bahr": bahr, "roman": roman, "meaning": meaning.get(roman.split()[0], "") or "",
            "circle": info.get("circle"),
            "sound_feet": [{"name": f, "code": SOUND_FEET.get(f, ""), "parts": foot_units(SOUND_FEET.get(f, ""))}
                           for f in info.get("cycle", [])],
            "meters": [m["id"] for m in meters],
            "sizes": sorted({m["size"] for m in meters if m["size"]}, key=lambda s: SIZE_PER_MISRA.get(s, 9)),
            "ghalib_ghazals": sum(len(m["ghalib"]) for m in meters),
        })
    out.sort(key=lambda f: (-f["ghalib_ghazals"], -len(f["meters"]), f["bahr"]))
    return out


# ------------------------------------------------------------- circles ---

UNIT_CODES = {"W": "-=", "F": "=-", "S": "=", "T": "--"}
UNIT_LABELS = {"W": "وتدِ مجموع", "F": "وتدِ مفروق", "S": "سببِ خفیف", "T": "سببِ ثقیل"}

# Each circle: name, units of one round, and feet per rotation (units per foot)
CIRCLES = [
    {"name": "مختلفہ", "roman": "Mukhtalifa (the differing)",
     "units": ["W", "S", "W", "S", "S"], "foot_units": [2, 3],
     "note": "Feet of five and seven letters alternate."},
    {"name": "مؤتلفہ", "roman": "Muʾtalifa (the harmonious)",
     "units": ["W", "T", "S"], "foot_units": [3],
     "note": "Built on a heavy cord (two shorts): the seven-letter feet with three moving letters in a row."},
    {"name": "مجتلبہ", "roman": "Mujtaliba (the drawn-together)",
     "units": ["W", "S", "S"], "foot_units": [3],
     "note": "One peg and two light cords: Hazaj, Rajaz and Ramal are the same ring read from different points."},
    {"name": "مشتبہ", "roman": "Mushtabiha (the resembling)",
     "units": ["S", "S", "W", "S", "S", "W", "S", "S", "F"], "foot_units": [3],
     "note": "Mixes the joined peg with the split peg (watad mafruq) of مفعولاتُ."},
    {"name": "متفقہ", "roman": "Muttafiqa (the agreeing)",
     "units": ["W", "S"], "foot_units": [2],
     "note": "Five-letter feet only: Mutaqārib and, read from the cord, Mutadārik."},
]

# Rotation results: (circle, start unit) -> bahr name ("" = unused, مہمل)
_CIRCLE_BAHRS = {
    ("مختلفہ", 0): "طویل", ("مختلفہ", 1): "مدید", ("مختلفہ", 3): "بسیط",
    ("مؤتلفہ", 0): "وافر", ("مؤتلفہ", 1): "کامل",
    ("مجتلبہ", 0): "ہزج", ("مجتلبہ", 1): "رجز", ("مجتلبہ", 2): "رمل",
    ("مشتبہ", 0): "سریع", ("مشتبہ", 3): "منسرح", ("مشتبہ", 6): "مقتضب",
    ("مشتبہ", 4): "خفیف", ("مشتبہ", 5): "مضارع", ("مشتبہ", 7): "مجتث",
    ("متفقہ", 0): "متقارب", ("متفقہ", 1): "متدارک",
}


def _foot_name_for(units: List[str]) -> str:
    code = "".join(UNIT_CODES[u] for u in units)
    if code == "===-" and units[-1] == "F":
        return "مفعولاتُ"
    if code == "=-==" and units[0] == "F":
        return "فاع لاتن"
    if code == "==-=" and units[1] == "F":
        return "مستفع لن"
    return CODE_TO_NAME.get(code, code)


def circles() -> List[Dict[str, Any]]:
    fams = {f["bahr"]: f for f in families()}
    out = []
    for c in CIRCLES:
        units = c["units"]
        n = len(units)
        sizes = c["foot_units"]
        rotations = []
        for start in range(n):
            seq = units[start:] + units[:start]
            # cut into feet: alternate sizes for مختلفہ (2,3 or 3,2 depending on start)
            feet, i, k = [], 0, 0
            if len(sizes) == 2:
                # مختلفہ: five-letter and seven-letter feet; where the ring is
                # read from decides which comes first
                order = {0: [2, 3], 1: [3, 2], 2: [3, 2], 3: [3, 2], 4: [2, 3]}[start]
            else:
                order = sizes
            while i < n:
                step = order[k % len(order)]
                part = seq[i:i + step]
                feet.append({"units": part, "code": "".join(UNIT_CODES[u] for u in part),
                             "name": _foot_name_for(part)})
                i += step
                k += 1
            bahr = _CIRCLE_BAHRS.get((c["name"], start), "")
            rotations.append({
                "start": start, "bahr": bahr,
                "roman": BAHR_INFO.get(bahr, {}).get("roman", "") if bahr else "",
                "feet": feet, "used": bool(bahr),
                "in_engine": bool(bahr and bahr in fams),
                "ghalib_ghazals": fams.get(bahr, {}).get("ghalib_ghazals", 0) if bahr else 0,
            })
        out.append({
            "name": c["name"], "roman": c["roman"], "note": c["note"],
            "units": [{"unit": u, "code": UNIT_CODES[u], "label": UNIT_LABELS[u]} for u in units],
            "rotations": rotations,
        })
    return out


# --------------------------------------------------------------- graph ---

@lru_cache(maxsize=1)
def graph() -> Dict[str, Any]:
    """Nodes are regular meters; edges join meters one zihaf or one تسکین apart."""
    meters = [m for m in catalog() if m["kind"] == "regular"]
    by_name = {m["name"]: m for m in meters}
    edges = []
    seen = set()
    for a in meters:
        for b in meters:
            if a["id"] >= b["id"] or a["bahr"] != b["bahr"] or a["size"] != b["size"]:
                continue
            if a["mudaaf"] != b["mudaaf"] or len(a["feet"]) != len(b["feet"]):
                continue
            diff = [k for k, (fa, fb) in enumerate(zip(a["feet"], b["feet"])) if fa["code"] != fb["code"]]
            if len(diff) == 1:
                k = diff[0]
                edges.append({"source": a["id"], "target": b["id"], "kind": "zihaf", "position": k,
                              "from": a["feet"][k]["name"], "to": b["feet"][k]["name"]})
                seen.add((a["id"], b["id"]))
        for sib in a["variants"]:
            b = by_name.get(sib)
            if b and a["id"] < b["id"] and (a["id"], b["id"]) not in seen:
                edges.append({"source": a["id"], "target": b["id"], "kind": "taskeen"})
                seen.add((a["id"], b["id"]))
    nodes = [{"id": m["id"], "name": m["name"], "roman": m["roman"], "bahr": m["bahr"], "size": m["size"],
              "syllables": m["syllables"], "ghalib": len(m["ghalib"])} for m in meters]
    return {"nodes": nodes, "edges": edges}


@lru_cache(maxsize=1)
def atlas() -> Dict[str, Any]:
    cat = catalog()
    for m in cat:
        m["derivation"] = derivation(m)
    return {
        "meters": cat,
        "families": families(),
        "circles": circles(),
        "zihafs": zihaf_table(),
        "graph": graph(),
        "sizes": SIZE_ROMAN,
    }
