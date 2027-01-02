"""Public Aruuz imports from the API freeze list."""

import importlib
import unittest

PUBLIC_IMPORTS = (
    ("aruuz.scansion", ("Scansion",)),
    (
        "aruuz.models",
        ("Lines", "Words", "LineScansionResult", "LineScansionResultFuzzy"),
    ),
    ("aruuz.rhyme", ("check_radeef", "check_kafiya")),
    ("aruuz.rhyme.kafiya_dict", ("KafiyaDict", "KafiyaResult", "KafiyaMatch")),
)

INTERNAL_SCANSION_EXPORTS = (
    "length_one_scan",
    "compute_scansion",
    "is_vowel_plus_h",
    "ExplanationBuilder",
    "is_match",
)


class TestPublicApi(unittest.TestCase):
    def test_frozen_imports(self):
        for module_name, names in PUBLIC_IMPORTS:
            module = importlib.import_module(module_name)
            self.assertEqual(set(module.__all__), set(names))
            for name in names:
                self.assertTrue(hasattr(module, name), f"{module_name}.{name}")

    def test_scansion_helpers_are_not_package_exports(self):
        scansion = importlib.import_module("aruuz.scansion")
        for name in INTERNAL_SCANSION_EXPORTS:
            self.assertNotIn(name, scansion.__all__)
            self.assertFalse(hasattr(scansion, name), name)

    def test_database_has_no_public_exports(self):
        database = importlib.import_module("aruuz.database")
        self.assertEqual(list(database.__all__), [])
        self.assertFalse(hasattr(database, "get_db_path"))
        self.assertFalse(hasattr(database, "WordLookup"))

    def test_tree_has_no_public_exports(self):
        tree = importlib.import_module("aruuz.tree")
        self.assertEqual(list(tree.__all__), [])
        self.assertFalse(hasattr(tree, "CodeTree"))
        self.assertFalse(hasattr(tree, "PatternTree"))
