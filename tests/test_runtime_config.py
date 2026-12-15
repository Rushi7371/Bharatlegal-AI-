"""Regression tests for shared runtime path defaults."""
import unittest
from pathlib import Path

from app.runtime_config import (
    BASE,
    _ACCOUNT_DB,
    _PERSISTENT_DATA_DIR,
    _TRANSLATION_MODEL_LOCK,
    _TRANSLATION_MODELS,
)


class RuntimeConfigTests(unittest.TestCase):
    def test_base_points_to_repository_root(self):
        self.assertEqual(BASE.name, "Bharatlegal-AI-")
        self.assertTrue(BASE.is_absolute())

    def test_database_path_is_absolute(self):
        self.assertIsInstance(_ACCOUNT_DB, Path)
        self.assertTrue(_ACCOUNT_DB.is_absolute())

    def test_persistent_data_directory_is_stable(self):
        self.assertEqual(_PERSISTENT_DATA_DIR, Path("/app/data"))

    def test_translation_cache_primitives_are_process_local(self):
        self.assertIsInstance(_TRANSLATION_MODELS, dict)
        self.assertTrue(hasattr(_TRANSLATION_MODEL_LOCK, "acquire"))


if __name__ == "__main__":
    unittest.main()
