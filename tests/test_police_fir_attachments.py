import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PrivateFIRAttachmentTests(unittest.TestCase):
    def test_attachment_api_is_account_scoped_and_encrypted(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('@app.post("/api/police-fir/records/{record_id}/documents")', main)
        self.assertIn('@app.get("/api/police-fir/records/{record_id}/documents")', main)
        self.assertIn('@app.get("/api/police-fir/records/{record_id}/documents/{document_id}/download")', main)
        self.assertIn('@app.delete("/api/police-fir/records/{record_id}/documents/{document_id}")', main)
        self.assertIn('_require_privacy_consent(request,"police_fir_storage")', main)
        self.assertIn('_owned_police_fir_record(conn,user["id"],record_id)', main)
        self.assertIn('encrypted_content BLOB NOT NULL', main)
        self.assertIn('cipher.encrypt(data)', main)
        self.assertIn('cipher.decrypt(bytes(row["encrypted_content"]))', main)
        self.assertIn('hmac.compare_digest(hashlib.sha256(data).hexdigest(),row["sha256"])', main)
        self.assertIn("status='deleted',deleted_at=?", main)

    def test_attachment_type_and_size_are_validated(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('12 * 1024 * 1024 + 1', main)
        self.assertIn('Maximum attachment size is 12 MB.', main)
        self.assertIn('file content does not match its selected document type', main)
        self.assertIn('".pdf": ("application/pdf"', main)
        self.assertIn('".docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document"', main)

    def test_workspace_supports_attachment_management_and_brief_generation(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-fir-attachment=', page)
        self.assertIn('data-fir-documents=', page)
        self.assertIn('data-fir-doc-analyze=', page)
        self.assertIn('data-fir-doc-delete=', page)
        self.assertIn("const payload=await post('/api/analyze',data,true)", page)
        self.assertIn("data.append('question',document.getElementById('firPrompt').value)", page)
        self.assertIn('/download', page)

    def test_generated_briefs_are_saved_with_source_document_provenance(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('save_record_id: str = Form("")', main)
        self.assertIn('source_document_id: str = Form("")', main)
        self.assertIn('upload_digest = hashlib.sha256(data).hexdigest()', main)
        self.assertIn('hmac.compare_digest(source["sha256"], upload_digest)', main)
        self.assertIn('CREATE TABLE IF NOT EXISTS police_fir_briefs', main)
        self.assertIn('saved_to_private_fir', main)
        self.assertIn('@app.get("/api/police-fir/records/{record_id}/briefs")', main)

    def test_workspace_saves_and_displays_brief_history(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn("data.append('save_record_id',analyzeRecordId)", page)
        self.assertIn("data.append('source_document_id',analyzeDocId)", page)
        self.assertIn('data-fir-brief-history=', page)
        self.assertIn("+'/briefs'", page)
        self.assertIn('Saved in this private FIR case file.', page)

    def test_deleting_parent_fir_removes_files_and_briefs_but_keeps_audit(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        delete_start = main.index('@app.delete("/api/police-fir/records/{record_id}")')
        delete_end = main.index('@app.get("/api/police-fir/records/{record_id}/audit")', delete_start)
        delete_route = main[delete_start:delete_end]
        self.assertIn('DELETE FROM police_fir_briefs', delete_route)
        self.assertIn('DELETE FROM police_fir_documents', delete_route)
        self.assertIn('parent_record_deleted', delete_route)
        self.assertIn('_police_fir_audit(conn,user["id"],record_id,"deleted")', delete_route)


if __name__ == "__main__":
    unittest.main()
