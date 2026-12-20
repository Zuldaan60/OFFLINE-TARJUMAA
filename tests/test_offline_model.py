import unittest
from pathlib import Path

from tarjumaa.model_manager import model_ready


class BundledModelTests(unittest.TestCase):
    def test_model_files_are_bundled(self):
        self.assertTrue(
            model_ready("afrislm-08b"),
            "The offline installer build is missing required model files.",
        )

    def test_translation_engine_imports(self):
        from tarjumaa.engine import TranslationEngine
        self.assertTrue(callable(TranslationEngine.translate))


if __name__ == "__main__":
    unittest.main()
