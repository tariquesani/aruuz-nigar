"""Verb forms take their weight from the infinitive; nothing else gains a reading."""

import unittest

from aruuz.models import Words
from aruuz.scansion import Scansion


def _codes(text: str) -> list:
    word = Words()
    word.word = text
    return Scansion().assign_scansion_to_word(word).code


def _steps(text: str) -> str:
    word = Words()
    word.word = text
    return " ".join(Scansion().assign_scansion_to_word(word).scansion_generation_steps)


class TestVerbReadings(unittest.TestCase):
    def test_form_weighs_what_its_infinitive_weighs(self):
        for form in ("سمجھتے", "ٹپکتی", "بدلتے", "پکڑتے", "تڑپتے"):
            with self.subTest(form=form):
                self.assertIn("-=x", _codes(form))

    def test_nothing_is_added_when_the_weight_is_already_right(self):
        for form in ("کرنے", "ملتا", "ہوتے", "سامنے", "راستی"):
            with self.subTest(form=form):
                self.assertNotIn("VERB_FORM_READING", _steps(form))

    def test_heuristic_code_stays_first(self):
        self.assertEqual(_codes("سمجھتے")[0], "=-=")

    def test_old_imperative(self):
        for form in ("رکھیو", "سنیو"):
            with self.subTest(form=form):
                self.assertIn("=x", _codes(form))
                self.assertIn("--x", _codes(form))

    def test_old_imperative_needs_a_long_stem(self):
        # دھنا, ڈھنا and گھنا are -x in the dictionary
        for form in ("دھیو", "ڈھیو", "گھیو"):
            with self.subTest(form=form):
                self.assertNotIn("VERB_FORM_READING", _steps(form))

    def test_words_that_only_look_like_verbs(self):
        for word in (
            "جوگی", "خدیو", "پلیو", "پچھیو", "تجزیے", "مرثیے", "شکریے", "امور", "انگور",
            "بھنور", "آسودہ", "ابوبکر", "افواہ", "ابتدائیے", "دعائیے", "نامور",
        ):
            with self.subTest(word=word):
                self.assertNotIn("VERB_FORM_READING", _steps(word))


if __name__ == "__main__":
    unittest.main()
