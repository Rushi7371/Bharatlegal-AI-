import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request

from app.main import (
    _account_db, _police_fir_tables, _police_fir_document_schema,
    police_fir_legal_hold_create, police_fir_legal_hold_release,
    police_fir_legal_hold_audit, police_fir_record_delete,
    delete_police_fir_timeline_event, delete_police_fir_document_checklist_item,
    delete_police_fir_document, add_police_fir_timeline_event,
    update_police_fir_document_checklist_item, confirm_police_fir_timeline_event,
    PoliceFIRTimelineEventCreate, PoliceFIRDocumentChecklistItem,
    PoliceFIRLegalHoldCreate, PoliceFIRLegalHoldRelease,
)


def request_with_admin_token(token="a" * 40):
    return Request({
        "type":"http","method":"POST","path":"/api/privacy/admin/police-fir-legal-holds",
        "headers":[(b"x-bharatlegal-admin-token",token.encode())],
        "query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"
    })


def user_request():
    return Request({
        "type":"http","method":"DELETE","path":"/api/police-fir/records/fir-1",
        "headers":[],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"
    })


class PoliceFIRLegalHoldTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "fir-holds.sqlite3"
        self.user = {"id":"fir-owner","email":"owner@example.test"}
        with patch("app.main._ACCOUNT_DB",self.db):
            with _account_db() as conn:
                conn.execute(
                    "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                    (self.user["id"],self.user["email"],"hash","salt","2026-12-01T00:00:00Z")
                )
                _police_fir_tables(conn)
                _police_fir_document_schema(conn)
                conn.execute(
                    """INSERT INTO police_fir_records
                       (id,user_id,jurisdiction,district,police_station,fir_number,year,
                        incident_date,acts_sections,allegation_summary,source_name,
                        source_reference,access_basis,created_at,updated_at)
                       VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    ("fir-1",self.user["id"],"Maharashtra","Pune","Central","12/2026",2026,
                     "2026-12-01","","Allegation summary","Court record","ref-1",
                     "Authorised case file access","2026-12-01T00:00:00Z","2026-12-01T00:00:00Z")
                )
                conn.execute(
                    """INSERT INTO police_fir_timeline_events
                       (id,user_id,record_id,event_date,description,created_at)
                       VALUES(?,?,?,?,?,?)""",
                    ("timeline-1",self.user["id"],"fir-1","2026-12-01","Initial entry","2026-12-01T00:00:00Z")
                )
                conn.execute(
                    """INSERT INTO police_fir_document_checklist
                       (id,user_id,record_id,document_type,status,created_at,updated_at)
                       VALUES(?,?,?,?,?,?,?)""",
                    ("check-1",self.user["id"],"fir-1","FIR copy","required",
                     "2026-12-01T00:00:00Z","2026-12-01T00:00:00Z")
                )
                conn.execute(
                    """INSERT INTO police_fir_documents
                       (id,user_id,record_id,filename,content_type,size_bytes,sha256,encrypted_content,status,created_at)
                       VALUES(?,?,?,?,?,?,?,?,?,?)""",
                    ("doc-1",self.user["id"],"fir-1","fir.pdf","application/pdf",7,
                     "test-sha256",b"encrypted-payload","active","2026-12-01T00:00:00Z")
                )
                conn.execute(
                    """INSERT INTO police_fir_briefs
                       (id,user_id,record_id,source_document_id,analysis,metadata,created_at)
                       VALUES(?,?,?,?,?,?,?)""",
                    ("brief-1",self.user["id"],"fir-1","doc-1","Saved AI analysis",
                     "{}", "2026-12-01T00:00:00Z")
                )

    def tearDown(self):
        self.temp.cleanup()

    def test_active_hold_blocks_delete_without_changing_fir_or_children(self):
        with patch("app.main._ACCOUNT_DB",self.db), \
             patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40}), \
             patch("app.main._require_privacy_consent",return_value=self.user):
            hold = police_fir_legal_hold_create(
                PoliceFIRLegalHoldCreate(record_id="fir-1",reason="Preserve records for pending proceedings."),
                request_with_admin_token()
            )
            with self.assertRaises(HTTPException) as caught:
                police_fir_record_delete("fir-1",user_request())
            self.assertEqual(caught.exception.status_code,423)
            self.assertEqual(caught.exception.detail["code"],"LEGAL_HOLD_ACTIVE")
            with _account_db() as conn:
                self.assertIsNotNone(conn.execute("SELECT 1 FROM police_fir_records WHERE id='fir-1'").fetchone())
                self.assertIsNotNone(conn.execute("SELECT 1 FROM police_fir_timeline_events WHERE id='timeline-1'").fetchone())
                self.assertIsNone(conn.execute("SELECT deleted_at FROM police_fir_document_checklist WHERE id='check-1'").fetchone()["deleted_at"])
                document = conn.execute(
                    "SELECT encrypted_content,status FROM police_fir_documents WHERE id='doc-1'"
                ).fetchone()
                self.assertEqual(bytes(document["encrypted_content"]),b"encrypted-payload")
                self.assertEqual(document["status"],"active")
                self.assertEqual(
                    conn.execute("SELECT analysis FROM police_fir_briefs WHERE id='brief-1'").fetchone()["analysis"],
                    "Saved AI analysis"
                )
                self.assertEqual(conn.execute("SELECT status FROM police_fir_legal_holds WHERE id=?",(hold["hold_id"],)).fetchone()["status"],"active")

    def test_active_hold_blocks_individual_timeline_checklist_and_attachment_deletion(self):
        with patch("app.main._ACCOUNT_DB",self.db), \
             patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40}), \
             patch("app.main._require_privacy_consent",return_value=self.user):
            hold = police_fir_legal_hold_create(
                PoliceFIRLegalHoldCreate(record_id="fir-1",reason="Preserve all evidence for pending proceedings."),
                request_with_admin_token()
            )
            operations = (
                lambda: delete_police_fir_timeline_event("fir-1","timeline-1",user_request()),
                lambda: delete_police_fir_document_checklist_item("fir-1","check-1",user_request()),
                lambda: delete_police_fir_document("fir-1","doc-1",user_request()),
            )
            for operation in operations:
                with self.subTest(operation=operation), self.assertRaises(HTTPException) as caught:
                    operation()
                self.assertEqual(caught.exception.status_code,423)
                self.assertEqual(caught.exception.detail["code"],"LEGAL_HOLD_ACTIVE")
            with _account_db() as conn:
                self.assertIsNone(conn.execute(
                    "SELECT deleted_at FROM police_fir_timeline_events WHERE id='timeline-1'"
                ).fetchone()["deleted_at"])
                self.assertIsNone(conn.execute(
                    "SELECT deleted_at FROM police_fir_document_checklist WHERE id='check-1'"
                ).fetchone()["deleted_at"])
                document=conn.execute(
                    "SELECT status,encrypted_content FROM police_fir_documents WHERE id='doc-1'"
                ).fetchone()
                self.assertEqual(document["status"],"active")
                self.assertEqual(bytes(document["encrypted_content"]),b"encrypted-payload")
                self.assertEqual(conn.execute(
                    "SELECT status FROM police_fir_legal_holds WHERE id=?",(hold["hold_id"],)
                ).fetchone()["status"],"active")

    def test_active_hold_blocks_timeline_checklist_and_confirmation_mutations(self):
        with patch("app.main._ACCOUNT_DB",self.db), \\
             patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40}), \\
             patch("app.main._require_privacy_consent",return_value=self.user):
            hold = police_fir_legal_hold_create(
                PoliceFIRLegalHoldCreate(record_id="fir-1",reason="Preserve all evidence for pending proceedings."),
                request_with_admin_token()
            )
            operations = (
                lambda: add_police_fir_timeline_event(
                    "fir-1",PoliceFIRTimelineEventCreate(event_date="2026-12-02",description="New event record"),user_request()),
                lambda: update_police_fir_document_checklist_item(
                    "fir-1","check-1",PoliceFIRDocumentChecklistItem(document_type="Updated FIR copy",status="received"),user_request()),
                lambda: confirm_police_fir_timeline_event("fir-1","timeline-1",{"confirmation_note":"Checked against source"},user_request()),
            )
            for operation in operations:
                with self.subTest(operation=operation), self.assertRaises(HTTPException) as caught:
                    operation()
                self.assertEqual(caught.exception.status_code,423)
                self.assertEqual(caught.exception.detail["code"],"LEGAL_HOLD_ACTIVE")
            with _account_db() as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM police_fir_timeline_events WHERE record_id='fir-1'").fetchone()[0],1)
                self.assertEqual(conn.execute("SELECT document_type,status FROM police_fir_document_checklist WHERE id='check-1'").fetchone()["document_type"],"FIR copy")
                self.assertEqual(conn.execute("SELECT verification_status FROM police_fir_timeline_events WHERE id='timeline-1'").fetchone()["verification_status"],"needs_review")
                self.assertEqual(conn.execute("SELECT status FROM police_fir_legal_holds WHERE id=?",(hold["hold_id"],)).fetchone()["status"],"active")

    def test_release_with_reason_allows_later_delete_and_keeps_hold_audit(self):
        with patch("app.main._ACCOUNT_DB",self.db), \
             patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40}), \
             patch("app.main._require_privacy_consent",return_value=self.user):
            hold = police_fir_legal_hold_create(
                PoliceFIRLegalHoldCreate(record_id="fir-1",reason="Preserve records for pending proceedings."),
                request_with_admin_token()
            )
            released = police_fir_legal_hold_release(
                hold["hold_id"],
                PoliceFIRLegalHoldRelease(release_note="Proceedings concluded; retention review completed."),
                request_with_admin_token()
            )
            self.assertEqual(released["status"],"released")
            events = police_fir_legal_hold_audit(hold["hold_id"],request_with_admin_token())["events"]
            self.assertEqual([e["action"] for e in events],["hold_created","hold_released"])
            police_fir_record_delete("fir-1",user_request())
            with _account_db() as conn:
                self.assertIsNone(conn.execute("SELECT 1 FROM police_fir_records WHERE id='fir-1'").fetchone())
                self.assertEqual(conn.execute("SELECT status FROM police_fir_legal_holds WHERE id=?",(hold["hold_id"],)).fetchone()["status"],"released")

    def test_hold_admin_endpoint_requires_configured_token(self):
        with patch("app.main._ACCOUNT_DB",self.db), \
             patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40}):
            with self.assertRaises(HTTPException) as caught:
                police_fir_legal_hold_create(
                    PoliceFIRLegalHoldCreate(record_id="fir-1",reason="Preserve records for pending proceedings."),
                    request_with_admin_token("wrong-token")
                )
            self.assertEqual(caught.exception.status_code,401)

    def test_hold_audit_is_append_only(self):
        with patch("app.main._ACCOUNT_DB",self.db), \
             patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40}):
            hold = police_fir_legal_hold_create(
                PoliceFIRLegalHoldCreate(record_id="fir-1",reason="Preserve records for pending proceedings."),
                request_with_admin_token()
            )
            with _account_db() as conn:
                with self.assertRaises(Exception):
                    conn.execute("UPDATE police_fir_legal_hold_audit SET note='tampered' WHERE hold_id=?",(hold["hold_id"],))
                with self.assertRaises(Exception):
                    conn.execute("DELETE FROM police_fir_legal_hold_audit WHERE hold_id=?",(hold["hold_id"],))


if __name__ == "__main__":
    unittest.main()
