import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FIRWorkspaceExportTests(unittest.TestCase):
    def test_private_fir_workspace_exports_only_returned_private_records(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="firExportCsv"', page)
        self.assertIn("let lastPrivateFirRecords=[]", page)
        self.assertIn("lastPrivateFirRecords=d.records", page)
        self.assertIn("bharatlegal-private-fir-records.csv", page)
        self.assertIn("URL.createObjectURL(blob)", page)
        self.assertIn("exportFirButton.disabled=!lastPrivateFirRecords.length", page)

    def test_csv_export_quotes_fields_and_neutralises_spreadsheet_formulas(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn("text.replace(/\"/g,'\"\"')", page)
        self.assertIn("/^[\\s]*[=+\\-@]/.test(text)", page)
        self.assertIn("['Allegation summary','allegation_summary']", page)
        self.assertIn("['Source reference','source_reference']", page)


if __name__ == "__main__":
    unittest.main()
