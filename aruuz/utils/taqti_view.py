"""
Classical taqti view builder.

The engine resolves every line to a string of syllable weights
("-", "=", "x"), one code per word. This module turns that back into the
classical presentation a teacher writes on the board:

    مفاعیلن     مفاعیلن     مفاعیلن     مفاعیلن
    ہزا رو خا   ہشے ای سی   کہ ہر خا ہش   پہ دم نک لے

To do that it:

1. Splits each word into letter tokens (diacritics, ھ and ں ride on the
   letter before them; a shadda doubles its letter).
2. Moves letters across word boundaries where the engine applied a
   cross-word rule (wasl over an alif, the ال of an Arabic article,
   the conjunction و).
3. Segments each word's letters into its syllables with a small cost
   search: a long syllable normally takes two letters, a short one takes
   one, with cheap exceptions for آ, a silent و in خوا, and a word-final
   vowel letter or ہ that is shortened.
4. Resolves every flexible "x" against the meter and lays the syllables
   out under the meter's feet, marking any extra (zaid) short syllable
   allowed at the end of the line or at the half-line break.
5. Adds the two other classical readings of each foot: its sabab/watad
   building blocks and the moving/still (mutaharrik/sakin) letter marks.

This is a presentation layer only: it never changes scansion results.
"""

from typing import Any, Dict, List, Optional, Tuple

from aruuz.meters import (
    METERS, METER_NAMES, METER_ROMAN, RUBAI_METERS, RUBAI_METER_NAMES,
    CODE_TO_NAME,
)
from aruuz.utils.araab import ARABIC_DIACRITICS

# Marks that never start a token: diacritics plus do-chashmi he and noon ghunna.
_ATTACHED = set(ARABIC_DIACRITICS) | {"ٓ", "ھ", "ں"}
_SHADDA = "ّ"
_VOWEL_LETTERS = set("اآویےۓ")
_SOFT_FINALS = set("اویےۓہۂة")
_INF = float("inf")


# ---------------------------------------------------------------------------
# Letters
# ---------------------------------------------------------------------------

def tokenize(word: str) -> List[Dict[str, Any]]:
    """
    Split a word into letter tokens.

    Each token is {"base": letter, "text": letter plus attached marks}.
    A letter carrying shadda becomes two tokens (still + moving).
    """
    tokens: List[Dict[str, Any]] = []
    for ch in word:
        if ch in _ATTACHED and tokens:
            tokens[-1]["text"] += ch
            continue
        if ch.isspace() or ch == "‌":
            continue
        tokens.append({"base": ch, "text": ch})
    out: List[Dict[str, Any]] = []
    for tok in tokens:
        if _SHADDA in tok["text"]:
            out.append({"base": tok["base"], "text": tok["base"]})
            out.append({"base": tok["base"], "text": tok["text"].replace(_SHADDA, "")})
        else:
            out.append(tok)
    for tok in out:
        tok.setdefault("style", "normal")
    return out


def _piece(tok: Dict[str, Any], style: Optional[str] = None) -> Dict[str, str]:
    """Display piece for a token; 'before'/'after' carry silent letters moved with it."""
    piece = {"t": tok["text"], "style": style or tok.get("style", "normal")}
    if tok.get("before"):
        piece["before"] = tok["before"]
    if tok.get("after"):
        piece["after"] = tok["after"]
    return piece


# ---------------------------------------------------------------------------
# Syllable segmentation inside one word
# ---------------------------------------------------------------------------

def _option_cost(toks: List[Dict[str, Any]], start: int, k: int, weight: str,
                 word_end: bool) -> Tuple[float, List[Dict[str, str]]]:
    """Cost and display pieces for giving letters toks[start:start+k] to one syllable."""
    chunk = toks[start:start + k]
    if k == 0:
        return 6.0, []
    bases = [t["base"] for t in chunk]
    if weight == "=":
        if k == 2:
            return 0.0, [_piece(t) for t in chunk]
        if k == 1:
            if bases[0] == "آ" or "ٰ" in chunk[0]["text"]:
                # alif madd, or a letter with khari zabar (لٰ in الٰہی) is long alone
                return 0.0, [_piece(chunk[0])]
            # consonant + izafat/short vowel at word end, lengthened by the meter
            return (1.0 if word_end else 3.0), [_piece(chunk[0])]
        if k == 3:
            if bases[0] == "خ" and bases[1] == "و":
                return 0.5, [_piece(chunk[0]), _piece(chunk[1], "silent"), _piece(chunk[2])]
            if bases[1] in "ہھ":
                return 2.0, [_piece(chunk[0]), _piece(chunk[1], "silent"), _piece(chunk[2])]
            nxt = toks[start + k]["base"] if start + k < len(toks) else ""
            if bases[1] in "اویے" and bases[2] == "ن" and nxt and nxt in "چجگکدڈٹتسپ":  # same set as the scanner
                # noon ghunna: a nasal ن after a long vowel, before a consonant
                # (کھی + ن | چا), adds no weight
                return 0.5, [_piece(chunk[0]), _piece(chunk[1]), _piece(chunk[2], "ghunna")]
            return 4.0, [_piece(t) for t in chunk]
        return _INF, []
    # short syllable
    if k == 1:
        return 0.0, [_piece(chunk[0])]
    if k == 2:
        if bases[0] == "خ" and bases[1] == "و":
            return 0.5, [_piece(chunk[0]), _piece(chunk[1], "silent")]
        if word_end and bases[1] in _SOFT_FINALS:
            # final vowel letter shortened (گرایا ہوا حرف) or silent ہ as in کہ
            style = "silent" if bases[1] in "ہۂ" else "dropped"
            return 0.5, [_piece(chunk[0]), _piece(chunk[1], style)]
        return 3.0, [_piece(t) for t in chunk]
    return _INF, []


def segment_word(toks: List[Dict[str, Any]], weights: List[str]) -> Optional[List[List[Dict[str, str]]]]:
    """
    Split a word's letter tokens into len(weights) syllables, cheapest first.

    Returns one list of display pieces per syllable, or None if no split exists.
    """
    n, m = len(toks), len(weights)
    if m == 0:
        return [] if n == 0 else None
    # best[i][j]: min cost to give the first i syllables the first j letters
    best = [[_INF] * (n + 1) for _ in range(m + 1)]
    back: List[List[Optional[Tuple[int, List[Dict[str, str]]]]]] = [[None] * (n + 1) for _ in range(m + 1)]
    best[0][0] = 0.0
    for i in range(m):
        for j in range(n + 1):
            if best[i][j] == _INF:
                continue
            for k in range(0, 4):
                if j + k > n:
                    break
                word_end = (j + k == n)
                cost, pieces = _option_cost(toks, j, k, weights[i], word_end)
                if cost == _INF:
                    continue
                total = best[i][j] + cost
                if total < best[i + 1][j + k]:
                    best[i + 1][j + k] = total
                    back[i + 1][j + k] = (k, pieces)
    if best[m][n] == _INF:
        return None
    result: List[List[Dict[str, str]]] = []
    j = n
    for i in range(m, 0, -1):
        k, pieces = back[i][j]  # type: ignore[misc]
        result.append(pieces)
        j -= k
    result.reverse()
    return result


def _even_split(toks: List[Dict[str, Any]], m: int) -> List[List[Dict[str, str]]]:
    """Fallback when no sensible split exists: spread letters evenly."""
    if m == 0:
        return []
    out: List[List[Dict[str, str]]] = [[] for _ in range(m)]
    for idx, tok in enumerate(toks):
        out[min(m - 1, idx * m // max(1, len(toks)))].append(_piece(tok))
    return out


# ---------------------------------------------------------------------------
# Meter layout
# ---------------------------------------------------------------------------

def _compatible(pattern: str, code: str) -> bool:
    if len(pattern) != len(code):
        return False
    return all(c == "x" or c == p for p, c in zip(pattern, code))


def layout_against_meter(full_code: str, feet_codes: List[str],
                         caesura_after: Optional[int]) -> Optional[List[Dict[str, Any]]]:
    """
    Map each syllable of the line to a foot.

    Tries the four forms the engine accepts: the plain meter, one extra short
    at the end, one extra short at the half-line break, and both.

    Returns a list with one slot per syllable:
    {"weight": resolved "-"/"=", "foot": foot index, "extra": bool}.
    """
    plain = [(ch, fi, False) for fi, fc in enumerate(feet_codes) for ch in fc]
    variants = [plain, plain + [("-", len(feet_codes) - 1, True)]]
    if caesura_after is not None:
        cut = sum(len(fc) for fc in feet_codes[:caesura_after + 1])
        mid = plain[:cut] + [("-", caesura_after, True)] + plain[cut:]
        variants += [mid, mid + [("-", len(feet_codes) - 1, True)]]
    for slots in variants:
        if _compatible("".join(s[0] for s in slots), full_code):
            return [{"weight": w, "foot": f, "extra": e} for w, f, e in slots]
    return None


def foot_parts(code: str, name: str = "") -> List[Dict[str, Any]]:
    """
    Break a foot into its classical building blocks, reading right to left
    the way the feet are built from their final watad/sabab.

    sabab-e-khafif "=", sabab-e-saqil "--", watad-e-majmu "-=",
    watad-e-mafruq "=-", and a lone moving letter "-".
    """
    labels = {
        "Sk": ("سببِ خفیف", "sabab-e-khafīf"),
        "Ss": ("سببِ ثقیل", "sabab-e-saqīl"),
        "Wm": ("وتدِ مجموع", "watad-e-majmūʿ"),
        "Wf": ("وتدِ مفروق", "watad-e-mafrūq"),
        "H": ("حرفِ متحرک", "harf"),
    }
    parts: List[Tuple[str, str]] = []
    i = len(code)
    lead: List[Tuple[str, str]] = []
    if code.startswith("--=-="):
        # متفاعلن opens with a heavy sabab then a light one (مُتَ + فا), not فَ + عِلا
        lead = [("Ss", "--"), ("Sk", "=")]
        code = code[3:]
        i = len(code)
    if name.startswith("مفعولات") and code.endswith("=-"):
        parts.append(("Wf", "=-"))
        i -= 2
    while i > 0:
        two = code[i - 2:i] if i >= 2 else ""
        if two == "-=":
            parts.append(("Wm", two)); i -= 2
        elif code[i - 1] == "=":
            parts.append(("Sk", "=")); i -= 1
        elif two == "--":
            parts.append(("Ss", two)); i -= 2
        else:
            parts.append(("H", code[i - 1])); i -= 1
    parts.reverse()
    parts = lead + parts
    return [{"type": t, "code": c, "urdu": labels[t][0], "roman": labels[t][1],
             "length": len(c)} for t, c in parts]


def _harakat(weight: str, pieces: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Moving (/) and still (o) marks for the sounded letters of one syllable."""
    sounded = [p for p in pieces if p["style"] not in ("silent", "ghunna")]
    marks: List[Dict[str, str]] = []
    for idx, p in enumerate(sounded):
        if weight == "-":
            mark = "/" if idx == 0 else ""
        else:
            mark = "/" if idx == 0 else "o"
        if mark:
            marks.append({"t": p["t"], "mark": mark})
    if weight == "=" and len(marks) == 1:
        marks.append({"t": "", "mark": "o"})  # آ = اَا
    return marks


# ---------------------------------------------------------------------------
# Line + poem
# ---------------------------------------------------------------------------

def _meter_feet(so: Any, plain: bool = False) -> Tuple[List[str], List[str], Optional[int], str]:
    """Foot codes, foot names, caesura foot index and roman name for a result.
    The line's own feet (after تسکین / تخنیق) unless `plain`."""
    pattern: Optional[str] = None
    roman = getattr(so, "meter_roman", "") or ""
    if 0 <= so.id < len(METERS):
        pattern = (None if plain else getattr(so, "taskeen_pattern", None)) or METERS[so.id]
        roman = roman or METER_ROMAN[so.id]
    elif so.meter_name.endswith(" (رباعی)"):
        base = so.meter_name[: -len(" (رباعی)")]
        if base in RUBAI_METER_NAMES:
            pattern = RUBAI_METERS[RUBAI_METER_NAMES.index(base)]
    if pattern:
        codes: List[str] = []
        caesura: Optional[int] = None
        halves = pattern.split("+")
        for h_idx, half in enumerate(halves):
            for fc in half.split("/"):
                if fc:
                    codes.append(fc)
            if h_idx < len(halves) - 1:
                caesura = len(codes) - 1
        names = [CODE_TO_NAME.get(c, c) for c in codes]
        return codes, names, caesura, roman
    # Hindi / Zamzama: feet were derived from the line itself
    feet = getattr(so, "feet_list", []) or []
    return [f.code for f in feet], [f.foot for f in feet], None, roman


def _transfer_cross_word(words: List[Any], codes: List[str]) -> List[List[Dict[str, Any]]]:
    """Token lists per word after moving letters that the engine moved across words."""
    toks = [tokenize(w.word) for w in words]
    for i, w in enumerate(words):
        steps = getattr(w, "prosodic_transformation_steps", []) or []
        # conjunction و merged into the previous word
        if w.word == "و" and codes[i] == "" and i > 0:
            for t in toks[i]:
                t["style"] = "ataf"
            toks[i - 1].extend(toks[i])
            toks[i] = []
        # wasl: last consonant of this word slides onto the next word's alif
        graft = getattr(w, "taqti_word_graft", []) or []
        if (codes[i] in graft and codes[i] not in (w.code or []) and i + 1 < len(words)
                and toks[i] and toks[i + 1]):
            moved = toks[i].pop()
            moved["style"] = "wasl"
            nxt = toks[i + 1]
            # the initial alif is swallowed by the wasl (اَب → رَب in ہر اب)
            if len(nxt) > 1 and nxt[0]["base"] == "ا":
                moved["after"] = nxt.pop(0)["text"]
            nxt.insert(0, moved)
        # ال of an Arabic article joins the previous word
        if "MERGED_AL_WITH_PREVIOUS_WORD" in steps and i > 0 and len(toks[i]) >= 2:
            alif = toks[i].pop(0)
            lam = toks[i].pop(0)
            lam["style"] = "wasl"
            lam["before"] = alif["text"]
            toks[i - 1].append(lam)
    return toks


def build_line_view(so: Any) -> Dict[str, Any]:
    from aruuz.utils.word_notes import word_notes

    """Classical taqti view for one LineScansionResult."""
    words = list(so.words)
    codes = list(so.word_taqti)
    full_code = "".join(codes)
    feet_codes, feet_names, caesura, roman = _meter_feet(so)
    slots = layout_against_meter(full_code, feet_codes, caesura)
    if slots is None:  # should not happen for exact matches; keep raw weights
        slots = [{"weight": c if c != "x" else "=", "foot": -1, "extra": False} for c in full_code]

    word_tokens = _transfer_cross_word(words, codes)
    syllables: List[Dict[str, Any]] = []
    pos = 0
    approximate = False
    for wi, (w, code) in enumerate(zip(words, codes)):
        weights = [slots[pos + k]["weight"] for k in range(len(code))]
        segs = segment_word(word_tokens[wi], weights)
        if segs is None:
            approximate = True
            segs = _even_split(word_tokens[wi], len(code))
        for k, pieces in enumerate(segs):
            slot = slots[pos + k]
            syllables.append({
                "word_index": wi,
                "raw": code[k],
                "weight": slot["weight"],
                "foot": slot["foot"],
                "extra": slot["extra"],
                "pieces": pieces,
                "text": "".join(p["t"] for p in pieces if p["style"] not in ("silent",)),
                "harakat": _harakat(slot["weight"], pieces),
            })
        pos += len(code)

    feet: List[Dict[str, Any]] = []
    for fi, (fc, fname) in enumerate(zip(feet_codes, feet_names)):
        syls = [s for s in syllables if s["foot"] == fi]
        main = [s for s in syls if not s["extra"]]
        parts = foot_parts(fc, fname)
        cursor = 0
        for part in parts:
            part["syllables"] = [cursor + n for n in range(part["length"])]
            cursor += part["length"]
        feet.append({
            "index": fi,
            "name": fname,
            "code": fc,
            "resolved": "".join(s["weight"] for s in main),
            "syllables": syls,
            "parts": parts,
            "caesura_after": caesura == fi,
            "taqti": _join_taqti(syls),
        })

    return {
        "text": so.original_line,
        "line_index": so.line_index,
        "meter_name": so.meter_name,
        "meter_roman": roman,
        "full_code": full_code,
        "resolved_code": "".join(s["weight"] for s in syllables),
        "feet": feet,
        "syllables": syllables,
        "words": [w.word for w in words],
        "word_notes": [word_notes(w) for w in words],
        "line_notes": _line_notes(so, feet_names),
        "approximate": approximate,
    }


def _line_notes(so: Any, feet_names: List[str]) -> List[Dict[str, str]]:
    """Meter-level rules this reading needed: تسکینِ اوسط and تخنیق."""
    from aruuz.meter_families import flat_code
    applied = getattr(so, "taskeen_applied", None) or ()
    if not applied or not (0 <= so.id < len(METERS)):
        return []
    plain = [CODE_TO_NAME.get(c, c) for h in METERS[so.id].split("+") for c in h.split("/") if c]
    notes = []
    for kind, f1, f2 in applied:
        if kind == "taskeen":
            was = plain[f1] if f1 < len(plain) else ""
            now = feet_names[f1] if f1 < len(feet_names) else ""
            notes.append({
                "key": "taskeen",
                "title": "Taskīn-e-ausat (تسکینِ اوسط)",
                "text": (f"Foot {f1 + 1}: three moving letters in a row; the middle one is made sākin, "
                         f"so two shorts become one long: {was} → {now}."),
            })
        else:
            was = " ".join(plain[f1:f2 + 1])
            now = " ".join(feet_names[f1:f2 + 1])
            notes.append({
                "key": "takhniq",
                "title": "Takhnīq (تخنیق)",
                "text": (f"Feet {f1 + 1}–{f2 + 1}: a foot ending on a short meets one starting with a short; "
                         f"the middle of the three moving letters is made sākin and both feet are renamed: "
                         f"{was} → {now}."),
            })
    return notes


def _join_taqti(syls: List[Dict[str, Any]]) -> str:
    """Letters of a foot as written in classical taqti: syllables of one word run together."""
    out = ""
    prev_word = None
    for s in syls:
        if prev_word is not None and s["word_index"] != prev_word:
            out += " "
        out += s["text"]
        prev_word = s["word_index"]
    return out


def _choose_poem_meter(per_line: List[List[Any]], engine_choice: Optional[str]) -> Optional[str]:
    """
    Pick the poem's meter by distinct lines, counting تسکینِ اوسط variants.

    Start from the engine's choice. Another regular meter replaces it only
    if strictly more lines fit that meter's family (the meter itself or a
    تسکینِ اوسط sibling). Lines are counted once, however many scan paths
    they have.
    """
    from aruuz.meter_families import sibling_names
    from aruuz.meters import SPECIAL_METER_NAMES

    line_sets = [{r.meter_name for r in res if r.meter_name} for res in per_line]

    def family_fit(name: str) -> int:
        fam = {name} | set(sibling_names(name))
        return sum(1 for names in line_sets if names & fam)

    def exact_fit(name: str) -> int:
        return sum(1 for names in line_sets if name in names)

    best = engine_choice
    best_key = (family_fit(best), exact_fit(best)) if best else (0, 0)
    candidates = {n for names in line_sets for n in names if n not in SPECIAL_METER_NAMES}
    for name in sorted(candidates):
        key = (family_fit(name), exact_fit(name))
        if key[0] > best_key[0] or (key[0] == best_key[0] and best is None):
            best, best_key = name, key
    return best


# Words an izafat never follows (particles, pronouns, verbs of being)
_NO_IZAFAT = set("""کا کی کے کو سے میں پر نے ہے ہیں تھا تھی تھے ہو ہوں ہوا ہوئی ہوئے ہوتا ہوتی ہوتے
تو بھی نہ نہیں مت وہ یہ جو جس اس ان کس کیا کیوں کب جب تب اب کہ اور یا پھر ہم تم میں مجھ تجھ
میرا میری میرے تیرا تیری تیرے اپنا اپنی اپنے ہی سب کچھ کوئی کسی ایک دو گر اگر مگر لیکن جہاں""".split())
_VOWEL_END = set("اآوےیۓئہںءۂ")


def _unmarked_izafat_fit(scanner: Any, text: str, idx: int, meter: str, siblings: Any) -> Optional[Tuple[Any, Dict[str, Any]]]:
    """
    Try an izafat zer on each word that could take one (a noun ending in a
    consonant, followed by another word). Returns (result, guess) for the
    first word that makes the line fit `meter` or a تسکین sibling of it.

    This is a guess: the text does not mark the izafat, so the studio shows
    it as one and asks readers whether it is right.
    """
    from aruuz.models import Lines
    from aruuz.utils.araab import remove_araab

    words = text.split()
    for i, w in enumerate(words[:-1]):
        bare = remove_araab(w)
        if (len(bare) < 2 or bare in _NO_IZAFAT or bare[-1] in _VOWEL_END
                or remove_araab(words[i + 1]) in _NO_IZAFAT or w.endswith("\u0650")):
            continue
        trial = " ".join(words[:i] + [w + "\u0650"] + words[i + 1:])
        try:
            res = scanner.match_line_to_meters(Lines(trial), idx)
        except Exception:
            continue
        hit = [r for r in res if r.meter_name == meter] or [r for r in res if r.meter_name in siblings]
        if hit:
            return hit[0], {"kind": "izafat", "word_index": i, "word": w,
                            "text": f"Fits only if {w} takes an izafat ({w}ِ) that the text does not mark."}
    return None


def build_poem_view(lines: List[str], scanner: Any = None) -> Dict[str, Any]:
    """
    Scan a poem and build the classical taqti view for every line.

    The poem's meter starts from the engine's dominant-meter step and is
    then checked by distinct lines, counting تسکینِ اوسط variants (see
    _choose_poem_meter). Each line is shown in that meter; else in a
    تسکین variant of it (fit = "variant"); else in its own first meter
    (fit = "other"). A line with no meter at all has fit = "none".
    """
    from aruuz.models import Lines
    from aruuz.scansion import Scansion
    from aruuz.meter_families import sibling_names

    scanner = scanner or Scansion()
    per_line: List[List[Any]] = []
    all_results: List[Any] = []
    for idx, text in enumerate(lines):
        res = scanner.match_line_to_meters(Lines(text), idx)
        per_line.append(res)
        all_results.extend(res)

    engine = scanner.resolve_dominant_meter(all_results) if all_results else []
    engine_name = engine[0].meter_name if engine else None
    dominant_name = _choose_poem_meter(per_line, engine_name)
    siblings = sibling_names(dominant_name) if dominant_name else frozenset()

    views: List[Dict[str, Any]] = []
    dominant_so = None
    for idx, (text, res) in enumerate(zip(lines, per_line)):
        chosen, fit = None, "none"
        if dominant_name:
            same = [r for r in res if r.meter_name == dominant_name]
            if same:
                chosen, fit = same[0], "exact"
                dominant_so = dominant_so or same[0]
            else:
                var = [r for r in res if r.meter_name in siblings]
                if var:
                    chosen, fit = var[0], "variant"
        guess = None
        if chosen is None and dominant_name:
            # the line may fit with an izafat the text does not mark (داغِ)
            g = _unmarked_izafat_fit(scanner, text, idx, dominant_name, siblings)
            if g:
                chosen, fit, guess = g[0], "guess", g[1]
        if chosen is None and res:
            chosen, fit = res[0], "other"
        if chosen is None:
            views.append({"text": text, "line_index": idx, "scanned": False, "fit": "none",
                          "fits_dominant": False, "alternatives": []})
            continue
        view = build_line_view(chosen)
        view["scanned"] = True
        view["fit"] = fit
        view["fits_dominant"] = fit in ("exact", "variant", "guess")
        if guess:
            view["guess"] = guess
            view["text"] = text  # the line as written, without the guessed zer
        view["alternatives"] = sorted({r.meter_name for r in res if r.meter_name != chosen.meter_name})
        views.append(view)

    dom: Optional[Dict[str, Any]] = None
    if dominant_so is None and dominant_name:
        dominant_so = next((r for r in all_results if r.meter_name == dominant_name), None)
    if dominant_so is not None:
        codes, names, caesura, roman = _meter_feet(dominant_so, plain=True)
        dom = {
            "meter_name": dominant_name,
            "meter_roman": roman,
            "feet": [{"name": n, "code": c, "parts": foot_parts(c, n)} for c, n in zip(codes, names)],
            "caesura_after": caesura,
            "engine_choice": engine_name,
            "variants": sorted(siblings),
        }
    return {"dominant": dom, "lines": views}
