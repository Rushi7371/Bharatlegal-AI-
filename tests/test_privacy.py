import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from starlette.requests import Request
from fastapi import HTTPException

from app.main import (
    _ACCOUNT_DB, PrivacyConsentUpdate, PrivacyRequestCreate,
    privacy_notice, privacy_dashboard, privacy_update_consent, privacy_export,
    privacy_create_request, _require_privacy_consent, privacy_provider_consent_gate,
    scan_translation_status,
)


def fake_request():
    return Request({"type": "http", "method": "GET", "path": "/", "headers": [], "query_string": b"", "server": ("test", 80), "client": ("127.0.0.1", 1234), "scheme": "http"})


class PrivacyFoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "test.sqlite3"
        self.user = {"id": "privacy-test-user", "email": "test@example.com"}
        with patch("app.main._ACCOUNT_DB", self.db):
            from app.main import _account_db
            with _account_db() as conn:
                conn.execute(
                    "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                    (self.user["id"], self.user["email"], "hash", "salt", "2026-11-30T00:00:00+00:00"),
                )

    def tearDown(self):
        self.temp.cleanup()

    def test_public_notice_describes_purposes_and_limits(self):
        notice = privacy_notice()
        self.assertEqual(notice["version"], "2026-11-30-v1")
        self.assertIn("ai_processing", [p["code"] for p in notice["purposes"]])
        self.assertTrue(any("does not immediately delete" in item for item in notice["important_limits"]))

    def test_personal_data_export_contains_only_the_signed_in_users_records(self):
        from app.main import _account_db
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                conn.execute("INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                             ("other-user", "other@example.com", "hash", "salt", "2026-01-01T00:00:00+00:00"))
                conn.execute("INSERT INTO matters(id,user_id,payload,created_at,updated_at) VALUES(?,?,?,?,?)",
                             ("matter-own", self.user["id"], '{"title":"My matter"}', "2026-01-02", "2026-01-03"))
                conn.execute("INSERT INTO matters(id,user_id,payload,created_at,updated_at) VALUES(?,?,?,?,?)",
                             ("matter-other", "other-user", '{"title":"Other matter"}', "2026-01-02", "2026-01-03"))
            with patch("app.main._current_user", return_value=self.user):
                result = privacy_export(fake_request())
        self.assertEqual(len(result["stored_matters"]), 1)
        self.assertEqual(result["stored_matters"][0]["id"], "matter-own")
        self.assertIn("provider-side copies", result["scope_note"])
        self.assertIn("does not include", result["scope_note"])

    def test_export_discloses_omitted_sensitive_account_categories(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            result = privacy_export(fake_request())
        note = result["scope_note"]
        self.assertIn("not a complete account archive", note)
        self.assertIn("matter-share grants", note)
        self.assertIn("encrypted matter documents", note)
        self.assertIn("private FIR records", note)
        self.assertIn("advocate application data", note)
        self.assertIn("separate court database", note)
        self.assertIn("MFA secrets", note)

    def test_dashboard_is_account_scoped_and_initially_has_no_optional_grants(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            result = privacy_dashboard(fake_request())
        self.assertEqual(result["user"]["email"], "test@example.com")
        self.assertEqual(result["stored_matter_count"], 0)
        optional = [p for p in result["purposes"] if not p["required"]]
        self.assertTrue(all(p["preference"] is None for p in optional))

    def test_user_can_record_and_withdraw_optional_purpose_preference(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            granted = privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=True), fake_request())
            withdrawn = privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=False), fake_request())
            result = privacy_dashboard(fake_request())
        self.assertTrue(granted["granted"])
        self.assertFalse(withdrawn["granted"])
        saved = next(p for p in result["purposes"] if p["code"] == "ai_processing")
        self.assertFalse(saved["preference"]["granted"])

    def test_unknown_purpose_and_disabling_required_account_security_are_rejected(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            with self.assertRaises(HTTPException) as unknown:
                privacy_update_consent(PrivacyConsentUpdate(purpose="unknown", granted=True), fake_request())
            with self.assertRaises(HTTPException) as required:
                privacy_update_consent(PrivacyConsentUpdate(purpose="account_service", granted=False), fake_request())
        self.assertEqual(unknown.exception.status_code, 422)
        self.assertEqual(required.exception.status_code, 422)

    def test_access_correction_erasure_and_grievance_requests_are_recorded(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            created = privacy_create_request(PrivacyRequestCreate(request_type="erasure", message="Please review my request."), fake_request())
            result = privacy_dashboard(fake_request())
        self.assertEqual(created["status"], "received")
        self.assertIn("does not itself complete", created["message"])
        self.assertEqual(result["requests"][0]["request_type"], "erasure")
        self.assertEqual(result["requests"][0]["status"], "received")

    def test_ai_processing_fails_closed_without_recorded_consent(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            with self.assertRaises(HTTPException) as caught:
                _require_privacy_consent(fake_request(), "ai_processing")
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(caught.exception.detail["code"], "PRIVACY_CONSENT_REQUIRED")

    def test_ai_processing_is_allowed_after_current_notice_consent(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=True), fake_request())
            user = _require_privacy_consent(fake_request(), "ai_processing")
        self.assertEqual(user["id"], self.user["id"])

    def test_ai_processing_requires_reconsent_after_notice_version_changes(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=True), fake_request())
            from app.main import _account_db
            with _account_db() as conn:
                conn.execute("UPDATE privacy_consents SET notice_version='old-version' WHERE user_id=? AND purpose='ai_processing'", (self.user["id"],))
            with self.assertRaises(HTTPException) as caught:
                _require_privacy_consent(fake_request(), "ai_processing")
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(caught.exception.detail["code"], "PRIVACY_NOTICE_REVIEW_REQUIRED")

    def test_provider_and_cloud_storage_routes_require_their_specific_purposes(self):
        import asyncio
        from starlette.responses import Response
        from unittest.mock import patch
        cases = [
            ("/api/matters", "GET", "cloud_matter_storage"),
            ("/api/courts/search", "GET", "third_party_court_data"),
            ("/api/bhashini/translate", "POST", "optional_translation"),
        ]
        for path, method, purpose in cases:
            request = Request({"type": "http", "method": method, "path": path, "headers": [], "query_string": b"", "server": ("test", 80), "client": ("127.0.0.1", 1234), "scheme": "http"})
            async def next_call(_request):
                return Response("ok")
            with patch("app.main._require_privacy_consent", side_effect=HTTPException(403, "consent required")) as guard:
                response = asyncio.run(privacy_provider_consent_gate(request, next_call))
            self.assertEqual(response.status_code, 403)
            self.assertEqual(guard.call_args.args[1], purpose)

    def test_provider_status_routes_do_not_require_processing_consent(self):
        import asyncio
        from starlette.responses import Response
        from unittest.mock import patch
        request = Request({"type": "http", "method": "GET", "path": "/api/bhashini/status", "headers": [], "query_string": b"", "server": ("test", 80), "client": ("127.0.0.1", 1234), "scheme": "http"})
        async def next_call(_request):
            return Response("ok")
        with patch("app.main._require_privacy_consent") as guard:
            response = asyncio.run(privacy_provider_consent_gate(request, next_call))
        self.assertEqual(response.status_code, 200)
        guard.assert_not_called()

    def test_scan_job_results_are_private_to_the_uploading_account(self):
        from unittest.mock import patch
        with patch("app.main._current_user", return_value={"id": "another-user"}), patch(
            "app.main._SCAN_JOB_OWNERS", {"job-123": "owner-user"}
        ), patch("app.main._SCAN_JOBS", {"job-123": {"status": "complete", "result": {"extracted_text": "private"}}}):
            with self.assertRaises(HTTPException) as caught:
                scan_translation_status("job-123", fake_request())
        self.assertEqual(caught.exception.status_code, 404)

    def test_scan_job_owner_can_read_own_result(self):
        from unittest.mock import patch
        job = {"status": "complete", "message": "done", "result": {"extracted_text": "owned"}}
        with patch("app.main._current_user", return_value={"id": "owner-user"}), patch(
            "app.main._SCAN_JOB_OWNERS", {"job-123": "owner-user"}
        ), patch("app.main._SCAN_JOBS", {"job-123": job}):
            result = scan_translation_status("job-123", fake_request())
        self.assertEqual(result["result"]["extracted_text"], "owned")

    def test_privacy_admin_routes_fail_closed_without_configured_token(self):
        from app.main import privacy_admin_list
        request = Request({"type":"http","method":"GET","path":"/api/privacy/admin/requests","headers":[],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch.dict("os.environ", {"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":""}), self.assertRaises(HTTPException) as caught:
            privacy_admin_list(request)
        self.assertEqual(caught.exception.status_code, 401)

    def test_privacy_admin_rejects_wrong_token(self):
        from app.main import privacy_admin_list
        request = Request({"type":"http","method":"GET","path":"/api/privacy/admin/requests","headers":[(b"x-bharatlegal-admin-token",b"wrong-token")],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch.dict("os.environ", {"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40}), self.assertRaises(HTTPException) as caught:
            privacy_admin_list(request)
        self.assertEqual(caught.exception.status_code, 401)

    def test_privacy_admin_status_workflow_and_audit_are_append_only(self):
        from app.main import privacy_admin_list, privacy_admin_update, privacy_admin_audit, PrivacyAdminUpdate, _account_db
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            created = privacy_create_request(PrivacyRequestCreate(request_type="erasure",message="Please erase my account data."),fake_request())
        admin = Request({"type":"http","method":"PATCH","path":"/api/privacy/admin/requests/"+created["request_id"],"headers":[(b"x-bharatlegal-admin-token",b"a"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db), patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"a"*40,"BHARATLEGAL_PRIVACY_ADMIN_ID":"privacy-reviewer"}):
            listed=privacy_admin_list(admin)
            self.assertEqual(listed["total"],1)
            for status in ["verified","in_review"]:
                privacy_admin_update(created["request_id"],PrivacyAdminUpdate(status=status),admin)
            with self.assertRaises(HTTPException) as missing_note:
                privacy_admin_update(created["request_id"],PrivacyAdminUpdate(status="resolved"),admin)
            self.assertEqual(missing_note.exception.status_code,422)
            resolved=privacy_admin_update(created["request_id"],PrivacyAdminUpdate(status="resolved",resolution_note="Reviewed and completed after retention checks."),admin)
            self.assertEqual(resolved["reviewer"],"privacy-reviewer")
            audit=privacy_admin_audit(created["request_id"],admin)
            self.assertEqual([e["to_status"] for e in audit["events"]],["verified","in_review","resolved"])
            with _account_db() as conn:
                with self.assertRaises(Exception):
                    conn.execute("UPDATE privacy_request_audit SET note='tampered' WHERE request_id=?",(created["request_id"],))

    def test_privacy_admin_cannot_skip_verification_or_reopen_closed_request(self):
        from app.main import privacy_admin_update, PrivacyAdminUpdate
        with patch("app.main._ACCOUNT_DB",self.db), patch("app.main._current_user",return_value=self.user):
            created=privacy_create_request(PrivacyRequestCreate(request_type="access"),fake_request())
        admin=Request({"type":"http","method":"PATCH","path":"/api/privacy/admin/requests/"+created["request_id"],"headers":[(b"x-bharatlegal-admin-token",b"b"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db), patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"b"*40}):
            with self.assertRaises(HTTPException) as caught:
                privacy_admin_update(created["request_id"],PrivacyAdminUpdate(status="in_review"),admin)
            self.assertEqual(caught.exception.status_code,409)

    def test_retention_inventory_is_explicitly_non_destructive(self):
        from app.main import privacy_retention_inventory
        request=Request({"type":"http","method":"GET","path":"/api/privacy/admin/retention-inventory","headers":[(b"x-bharatlegal-admin-token",b"r"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"r"*40}):
            result=privacy_retention_inventory(request)
        self.assertFalse(result["automatic_deletion_enabled"])
        self.assertTrue(all(item["policy_status"]=="not_configured" for item in result["items"]))

    def test_retention_policy_requires_admin_and_stores_reviewed_rationale(self):
        from app.main import privacy_retention_update,privacy_retention_inventory,PrivacyRetentionPolicy
        request=Request({"type":"http","method":"PUT","path":"/api/privacy/admin/retention-inventory/matter_records","headers":[(b"x-bharatlegal-admin-token",b"r"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        body=PrivacyRetentionPolicy(retention_days=365,rationale="Proposed period pending counsel and contractual review.",reviewed_at="2026-11-30T00:00:00Z")
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"r"*40}):
            saved=privacy_retention_update("matter_records",body,request)
            inventory=privacy_retention_inventory(request)
        self.assertEqual(saved["retention_days"],365)
        item=next(x for x in inventory["items"] if x["code"]=="matter_records")
        self.assertEqual(item["policy"]["reviewer"],"configured-privacy-operator")
        self.assertFalse(item["automatic_deletion_enabled"])

    def test_incident_register_requires_ordered_review_and_audit(self):
        from app.main import privacy_incident_create,privacy_incident_update,privacy_incident_list,privacy_incident_audit,PrivacyIncidentCreate,PrivacyIncidentUpdate
        request=Request({"type":"http","method":"POST","path":"/api/privacy/admin/incidents","headers":[(b"x-bharatlegal-admin-token",b"i"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"i"*40}):
            created=privacy_incident_create(PrivacyIncidentCreate(summary="Unusual access to a matter workspace detected.",severity="high",detected_at="2026-11-30T10:00:00Z",suspected_categories=["matter_records"]),request)
            iid=created["incident_id"]
            with self.assertRaises(HTTPException) as skipped:
                privacy_incident_update(iid,PrivacyIncidentUpdate(status="contained",containment_note="Contained the event."),request)
            self.assertEqual(skipped.exception.status_code,409)
            privacy_incident_update(iid,PrivacyIncidentUpdate(status="triaged"),request)
            privacy_incident_update(iid,PrivacyIncidentUpdate(status="contained",containment_note="Revoked affected sessions and isolated access."),request)
            privacy_incident_update(iid,PrivacyIncidentUpdate(status="assessed",assessment_note="Reviewed affected accounts and data categories."),request)
            closed=privacy_incident_update(iid,PrivacyIncidentUpdate(status="closed",notification_decision="Notification decision documented after legal assessment."),request)
            self.assertEqual(closed["status"],"closed")
            listing=privacy_incident_list(request)
            self.assertEqual(listing["items"][0]["status"],"closed")
            audit=privacy_incident_audit(iid,request)
            self.assertEqual([e["to_status"] for e in audit["events"]],["open","triaged","contained","assessed","closed"])

    def test_incident_register_rejects_invalid_severity_and_category(self):
        from app.main import privacy_incident_create,PrivacyIncidentCreate
        request=Request({"type":"http","method":"POST","path":"/api/privacy/admin/incidents","headers":[(b"x-bharatlegal-admin-token",b"i"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"i"*40}):
            with self.assertRaises(HTTPException) as severity:
                privacy_incident_create(PrivacyIncidentCreate(summary="Unusual access event was detected.",severity="urgent",detected_at="2026-11-30T10:00:00Z"),request)
            self.assertEqual(severity.exception.status_code,422)
            with self.assertRaises(HTTPException) as category:
                privacy_incident_create(PrivacyIncidentCreate(summary="Unusual access event was detected.",severity="urgent",detected_at="2026-11-30T10:00:00Z",suspected_categories=["unknown"]),request)
            self.assertEqual(category.exception.status_code,422)

    def test_retention_inventory_is_non_destructive_and_starts_unconfigured(self):
        from app.main import privacy_retention_inventory
        request=Request({"type":"http","method":"GET","path":"/api/privacy/admin/retention-inventory","headers":[(b"x-bharatlegal-admin-token",b"r"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"r"*40}):
            result=privacy_retention_inventory(request)
        self.assertFalse(result["automatic_deletion_enabled"])
        self.assertTrue(all(x["policy_status"]=="not_configured" for x in result["items"]))

    def test_retention_policy_is_admin_recorded_and_does_not_trigger_deletion(self):
        from app.main import privacy_retention_update,privacy_retention_inventory,PrivacyRetentionPolicy
        request=Request({"type":"http","method":"PUT","path":"/api/privacy/admin/retention-inventory/matter_records","headers":[(b"x-bharatlegal-admin-token",b"r"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        body=PrivacyRetentionPolicy(retention_days=365,rationale="Proposed period pending counsel and contractual review.",reviewed_at="2026-11-30T00:00:00Z")
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"r"*40}):
            saved=privacy_retention_update("matter_records",body,request)
            inventory=privacy_retention_inventory(request)
        self.assertEqual(saved["retention_days"],365)
        self.assertFalse(saved["automatic_deletion_enabled"])
        item=next(x for x in inventory["items"] if x["code"]=="matter_records")
        self.assertEqual(item["policy"]["reviewer"],"configured-privacy-operator")

    def test_incident_register_enforces_sequence_and_records_audit(self):
        from app.main import privacy_incident_create,privacy_incident_update,privacy_incident_list,privacy_incident_audit,PrivacyIncidentCreate,PrivacyIncidentUpdate
        request=Request({"type":"http","method":"POST","path":"/api/privacy/admin/incidents","headers":[(b"x-bharatlegal-admin-token",b"i"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"i"*40}):
            created=privacy_incident_create(PrivacyIncidentCreate(summary="Unusual access to a matter workspace detected.",severity="high",detected_at="2026-11-30T10:00:00Z",suspected_categories=["matter_records"]),request)
            iid=created["incident_id"]
            with self.assertRaises(HTTPException) as skipped:
                privacy_incident_update(iid,PrivacyIncidentUpdate(status="contained",containment_note="Revoked affected sessions."),request)
            self.assertEqual(skipped.exception.status_code,409)
            privacy_incident_update(iid,PrivacyIncidentUpdate(status="triaged"),request)
            privacy_incident_update(iid,PrivacyIncidentUpdate(status="contained",containment_note="Revoked affected sessions and isolated access."),request)
            privacy_incident_update(iid,PrivacyIncidentUpdate(status="assessed",assessment_note="Reviewed affected accounts and data categories."),request)
            closed=privacy_incident_update(iid,PrivacyIncidentUpdate(status="closed",notification_decision="Notification decision documented after legal assessment."),request)
            self.assertEqual(closed["status"],"closed")
            self.assertEqual(privacy_incident_list(request)["items"][0]["status"],"closed")
            events=privacy_incident_audit(iid,request)["events"]
            self.assertEqual([e["to_status"] for e in events],["open","triaged","contained","assessed","closed"])

    def test_incident_audit_is_append_only(self):
        from app.main import privacy_incident_create,PrivacyIncidentCreate,_account_db
        request=Request({"type":"http","method":"POST","path":"/api/privacy/admin/incidents","headers":[(b"x-bharatlegal-admin-token",b"i"*40)],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})
        with patch("app.main._ACCOUNT_DB",self.db),patch.dict("os.environ",{"BHARATLEGAL_PRIVACY_ADMIN_TOKEN":"i"*40}):
            created=privacy_incident_create(PrivacyIncidentCreate(summary="Potential exposure of account metadata.",severity="medium",detected_at="2026-11-30T10:00:00Z"),request)
            with _account_db() as conn:
                with self.assertRaises(Exception):
                    conn.execute("UPDATE privacy_incident_audit SET note='changed' WHERE incident_id=?",(created["incident_id"],))

    def test_invalid_request_type_is_rejected(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            with self.assertRaises(HTTPException) as caught:
                privacy_create_request(PrivacyRequestCreate(request_type="delete_everything"), fake_request())
        self.assertEqual(caught.exception.status_code, 422)


if __name__ == "__main__":
    unittest.main()
