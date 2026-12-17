"""Tests for the classical taqti view builder (aruuz/utils/taqti_view.py)."""
import pytest

from aruuz.utils.taqti_view import (
    build_poem_view, foot_parts, layout_against_meter, segment_word, tokenize,
)


def _syllable_texts(line):
    return [s["text"] for s in line["syllables"]]


def test_tokenize_attaches_marks_and_doubles_shadda():
    toks = tokenize("محبّت")
    assert [t["base"] for t in toks] == ["م", "ح", "ب", "ب", "ت"]
    toks = tokenize("بھی")
    assert [t["text"] for t in toks] == ["بھ", "ی"]


def test_segment_word_silent_waw_in_khwa():
    toks = tokenize("خواہش")
    segs = segment_word(toks, ["=", "="])
    assert ["".join(p["t"] for p in s if p["style"] != "silent") for s in segs] == ["خا", "ہش"]


def test_segment_word_khari_zabar_is_long_alone():
    segs = segment_word(tokenize("الٰہی"), ["-", "=", "="])
    assert ["".join(p["t"] for p in s) for s in segs] == ["ا", "لٰ", "ہی"]


def test_layout_extra_short_at_line_end():
    slots = layout_against_meter("=-==-=-=", ["=-==", "-=-="], None)
    # length 8 = meter 8: plain fit
    assert slots is not None and not any(s["extra"] for s in slots)
    slots = layout_against_meter("=-==-=-=-", ["=-==", "-=-="], None)
    assert slots is not None and slots[-1]["extra"]


@pytest.mark.parametrize("code,expected", [
    ("-===", ["Wm", "Sk", "Sk"]),       # مفاعیلن
    ("=-==", ["Sk", "Wm", "Sk"]),       # فاعلاتن
    ("==-=", ["Sk", "Sk", "Wm"]),       # مستفعلن
    ("--=-=", ["Ss", "Sk", "Wm"]),      # متفاعلن
    ("--==", ["H", "Wm", "Sk"]),        # فعلاتن
])
def test_foot_parts(code, expected):
    assert [p["type"] for p in foot_parts(code)] == expected


def test_ghalib_hazaj_couplet():
    view = build_poem_view([
        "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے",
        "بہت نکلے مرے ارمان لیکن پھر بھی کم نکلے",
    ])
    assert view["dominant"]["meter_name"] == "ہزج مثمن سالم"
    line = view["lines"][0]
    assert line["fits_dominant"] and not line["approximate"]
    assert [f["name"] for f in line["feet"]] == ["مفاعیلن"] * 4
    assert _syllable_texts(line)[:4] == ["ہ", "زا", "روں", "خا"]
    assert all(f["resolved"] == "-===" for f in line["feet"])


def test_wasl_moves_consonant_over_alif():
    view = build_poem_view(["ہر ایک بات پہ کہتے ہو تم کہ تو کیا ہے"])
    line = view["lines"][0]
    second = line["syllables"][1]
    assert second["text"] == "ری"
    assert second["pieces"][0]["style"] == "wasl"
    assert second["pieces"][0].get("after") == "ا"
