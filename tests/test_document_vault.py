import asyncio
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from starlette.datastructures import UploadFile
from starlette.requests import Request
from fastapi import HTTPException

from app.main import (
    upload_matter_document, list_matter_documents, download_matter_document,
    soft_delete_matter_document, matter_document_audit,
    legal_hold_create, legal_hold_release, legal_hold_audit,
    LegalHoldCreate, LegalHoldRelease, delete_cloud_matter,
)

def fake_request():
    return Request({"type":"http","method":"GET","path":"/","headers":[],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})

class EncryptedMatterDocumentTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.db=Path(self.temp.name)/"test.sqlite3"
        self.user={"id":"doc-user","email":"doc@example.com"}
        from app.main import _account_db
        with patch("app.main._ACCOUNT_DB",self.db):
            with _account_db() as conn:
                conn.execute("INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                             (self.user["id"],self.user["email"],"hash","salt","2026-11-30"))
                conn.execute("INSERT INTO matters(id,user_id,payload,created_at,updated_at) VALUES(?,?,?,?,?)",
                             ("matter-1",self.user["id"],'{"id":"matter-1"}',"2026-11-30","2026-11-30"))
        self.env=patch.dict(os.environ,{"BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY":"MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA="})
        self.env.start()
        from cryptography.fernet import Fernet
        self.key=Fernet.generate_key().decode()
        os.environ["BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY"]=self.key
        self.patches=[
            patch("app.main._ACCOUNT_DB",self.db),
            patch("app.main._require_privacy_consent",return_value=self.user),
        ]
        for p in self.patches: p.start()

    def tearDown(self):
        for p in reversed(self.patches): p.stop()
        self.env.stop()
        self.temp.cleanup()

    def upload(self,filename="brief.txt",data=b"confidential legal text"):
        file=UploadFile(file=io.BytesIO(data),filename=filename)
        return asyncio.run(upload_matter_document("matter-1",fake_request(),file))

    def test_upload_encrypts_content_and_lists_metadata_only(self):
        result=self.upload()
        self.assertTrue(result["ok"])
        listed=list_matter_documents("matter-1",fake_request())["documents"]
        self.assertEqual(len(listed),1)
        self.assertEqual(listed[0]["sha256"],result["document"]["sha256"])
        from app.main import _account_db
        with _account_db() as conn:
            stored=conn.execute("SELECT encrypted_content FROM matter_documents WHERE id=?",(result["document"]["id"],)).fetchone()[0]
        self.assertNotIn(b"confidential legal text",bytes(stored))

    def test_download_verifies_and_returns_original_bytes(self):
        result=self.upload()
        response=download_matter_document(result["document"]["id"],fake_request())
        self.assertEqual(response.body,b"confidential legal text")
        self.assertEqual(response.headers["cache-control"],"no-store")

    def test_soft_delete_blocks_download_and_list_but_preserves_audit(self):
        result=self.upload()
        document_id=result["document"]["id"]
        deleted=soft_delete_matter_document(document_id,fake_request())
        self.assertEqual(deleted["status"],"deleted")
        self.assertEqual(list_matter_documents("matter-1",fake_request())["documents"],[])
        with self.assertRaises(HTTPException) as missing:
            download_matter_document(document_id,fake_request())
        self.assertEqual(missing.exception.status_code,404)
        actions=[e["action"] for e in matter_document_audit(document_id,fake_request())["events"]]
        self.assertEqual(actions,["uploaded","soft_deleted"])

    def test_other_account_cannot_download_document(self):
        result=self.upload()
        with self.assertRaises(HTTPException) as missing:
            with patch("app.main._require_privacy_consent",return_value={"id":"different-user","email":"other@example.com"}):
                download_matter_document(result["document"]["id"],fake_request())
        self.assertEqual(missing.exception.status_code,404)

    def test_unsupported_file_type_is_rejected(self):
        with self.assertRaises(HTTPException) as unsupported:
            self.upload("payload.exe",b"not allowed")
        self.assertEqual(unsupported.exception.status_code,415)


    def test_active_legal_hold_blocks_document_deletion_until_admin_release(self):
        result=self.upload()
        document_id=result["document"]["id"]
        with patch("app.main._privacy_admin_authorized",return_value="privacy-operator"):
            hold=legal_hold_create(LegalHoldCreate(matter_id="matter-1",reason="Preserve all documents for pending litigation."),fake_request())
            with self.assertRaises(HTTPException) as blocked:
                soft_delete_matter_document(document_id,fake_request())
            self.assertEqual(blocked.exception.status_code,423)
            released=legal_hold_release(hold["hold_id"],LegalHoldRelease(release_note="Counsel confirmed the preservation duty has ended."),fake_request())
            self.assertEqual(released["status"],"released")
            deleted=soft_delete_matter_document(document_id,fake_request())
            self.assertEqual(deleted["status"],"deleted")
            events=legal_hold_audit(hold["hold_id"],fake_request())["events"]
            self.assertEqual([e["action"] for e in events],["hold_created","hold_released"])


    def test_matter_delete_is_blocked_by_active_legal_hold(self):
        with patch("app.main._privacy_admin_authorized",return_value="privacy-operator"):
            legal_hold_create(
                LegalHoldCreate(matter_id="matter-1",reason="Preserve matter for pending litigation."),
                fake_request(),
            )
        with patch("app.main._current_user",return_value=self.user):
            with self.assertRaises(HTTPException) as blocked:
                delete_cloud_matter("matter-1",fake_request())
        self.assertEqual(blocked.exception.status_code,423)
        self.assertEqual(blocked.exception.detail["code"],"LEGAL_HOLD_ACTIVE")

    def test_matter_delete_is_blocked_while_document_rows_remain(self):
        self.upload()
        with patch("app.main._current_user",return_value=self.user):
            with self.assertRaises(HTTPException) as blocked:
                delete_cloud_matter("matter-1",fake_request())
        self.assertEqual(blocked.exception.status_code,409)
        self.assertEqual(blocked.exception.detail["code"],"MATTER_DOCUMENTS_REMAIN")

    def test_matter_without_documents_or_hold_can_be_deleted(self):
        with patch("app.main._current_user",return_value=self.user):
            result=delete_cloud_matter("matter-1",fake_request())
        self.assertTrue(result["ok"])
        from app.main import _account_db
        with _account_db() as conn:
            self.assertIsNone(conn.execute(
                "SELECT 1 FROM matters WHERE user_id=? AND id=?",
                (self.user["id"],"matter-1"),
            ).fetchone())

    def test_legal_hold_admin_routes_fail_closed_without_authorization(self):
        with patch("app.main._privacy_admin_authorized",side_effect=HTTPException(401,"admin auth required")):
            with self.assertRaises(HTTPException) as denied:
                legal_hold_create(LegalHoldCreate(matter_id="matter-1",reason="Preserve records for review."),fake_request())
            self.assertEqual(denied.exception.status_code,401)

    def test_legal_hold_audit_is_append_only(self):
        result=self.upload()
        with patch("app.main._privacy_admin_authorized",return_value="privacy-operator"):
            hold=legal_hold_create(LegalHoldCreate(matter_id="matter-1",reason="Preserve records for pending litigation."),fake_request())
        from app.main import _account_db
        with _account_db() as conn:
            with self.assertRaises(Exception):
                conn.execute("UPDATE legal_hold_audit SET note='tampered' WHERE hold_id=?",(hold["hold_id"],))
            with self.assertRaises(Exception):
                conn.execute("DELETE FROM legal_hold_audit WHERE hold_id=?",(hold["hold_id"],))

if __name__=="__main__":
    unittest.main()
