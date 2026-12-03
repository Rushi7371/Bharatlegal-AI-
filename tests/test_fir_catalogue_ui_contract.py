from pathlib import Path
import unittest


class FirCatalogueUiContractTests(unittest.TestCase):
    def test_catalogue_is_loaded_only_after_explicit_user_action(self):
        source = (Path(__file__).resolve().parents[1] / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn("firLoadCatalog", source)
        self.assertIn("addEventListener('click'", source)
        self.assertIn("/api/police-fir/provider/catalog", source)
        self.assertNotIn("loadFirProviderLocations();", source)
        self.assertIn("uncached provider requests may incur a fee", source)


if __name__ == "__main__":
    unittest.main()
