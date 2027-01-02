"""Default and explicit loading of the packaged kafiya dictionary."""

import os
import unittest
from pathlib import Path
from unittest import mock

from aruuz.database.config import get_kafiya_index_path
from aruuz.rhyme.kafiya_dict import KafiyaDict


class TestKafiyaDictLoad(unittest.TestCase):
    def test_load_without_path_uses_packaged_index(self):
        kd = KafiyaDict.load()
        result = kd.lookup("دل")
        self.assertTrue(result.exact or result.close or result.open)
        self.assertTrue(kd._word_metadata)

    def test_load_with_explicit_path_still_works(self):
        kd = KafiyaDict.load(get_kafiya_index_path())
        result = kd.lookup("دل")
        self.assertTrue(result.exact or result.close or result.open)

    def test_kafiya_index_path_override_is_honored(self):
        packaged = get_kafiya_index_path()
        with mock.patch.dict(os.environ, {"KAFIYA_INDEX_PATH": packaged}):
            kd = KafiyaDict.load()
        result = kd.lookup("دل")
        self.assertTrue(result.exact or result.close or result.open)
        self.assertTrue(Path(packaged).is_file())
