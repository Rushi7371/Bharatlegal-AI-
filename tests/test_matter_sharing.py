import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import HTTPException
from starlette.requests import Request

from app.matter_sharing import grant_share, get_shares, revoke_share, get_share_audit, MatterShareCreate, access
from app.main import list_cloud_matters, save_cloud_matter, MatterPayload

def req():
    return Request({"type":"http","method":"GET","path":"/","headers":[],"query_string":b"","server":("test",80),"client":("127.0.0.1",1234),"scheme":"http"})

class MatterSharingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"db.sqlite3"
        self.owner={"id":"owner-1","email":"owner@example.com"}
        self.editor={"id":"editor-1","email":"editor@example.com"}
        self.viewer={"id":"viewer-1","email":"viewer@example.com"}
        from app.main import _account_db
        with patch("app.main._ACCOUNT_DB",self.db):
            with _account_db() as c:
                for u in (self.owner,self.editor,self.viewer):
                    c.execute("INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                              (u["id"],u["email"],"hash","salt","2026-11-30"))
                c.execute("INSERT INTO matters(id,user_id,payload,created_at,updated_at) VALUES(?,?,?,?,?)",
                          ("matter-A",self.owner["id"],'{"id":"matter-A","title":"Client matter"}',"2026-11-30","2026-11-30"))
        self.dbpatch=patch("app.main._ACCOUNT_DB",self.db); self.dbpatch.start()
        self.userpatch=patch("app.matter_sharing._user",return_value=self.owner); self.userpatch.start()

    def tearDown(self):
        self.userpatch.stop(); self.dbpatch.stop(); self.tmp.cleanup()

    def test_owner_can_grant_list_and_revoke_share(self):
        grant=grant_share("matter-A",MatterShareCreate(email=self.editor["email"],role="editor"),req())
        self.assertEqual(grant["share"]["role"],"editor")
        shares=get_shares("matter-A",req())["shares"]
        self.assertEqual(shares[0]["email"],self.editor["email"])
        self.assertEqual(revoke_share("matter-A",grant["share"]["id"],req())["status"],"revoked")
        events=get_share_audit("matter-A",grant["share"]["id"],req())["events"]
        self.assertEqual([e["action"] for e in events],["share_granted","share_revoked"])

    def test_only_existing_accounts_can_be_shared_with(self):
        with self.assertRaises(HTTPException) as err:
            grant_share("matter-A",MatterShareCreate(email="missing@example.com",role="viewer"),req())
        self.assertEqual(err.exception.status_code,404)

    def test_non_owner_cannot_grant_or_revoke(self):
        with patch("app.matter_sharing._user",return_value=self.editor):
            with self.assertRaises(HTTPException) as err:
                grant_share("matter-A",MatterShareCreate(email=self.viewer["email"],role="viewer"),req())
            self.assertEqual(err.exception.status_code,404)

    def test_shared_matter_is_listed_and_editor_can_update(self):
        grant_share("matter-A",MatterShareCreate(email=self.editor["email"],role="editor"),req())
        with patch("app.main._current_user",return_value=self.editor):
            listed=list_cloud_matters(req())["matters"]
            self.assertEqual(listed[0]["title"],"Client matter")
            saved=save_cloud_matter("matter-A",MatterPayload(id="matter-A",data={"title":"Updated by editor"}),req())
            self.assertTrue(saved["ok"])
        from app.main import _account_db
        with _account_db() as c:
            row=c.execute("SELECT payload FROM matters WHERE id='matter-A' AND user_id='owner-1'").fetchone()
            self.assertIn("Updated by editor",row["payload"])

    def test_viewer_cannot_edit_and_revoked_share_loses_access(self):
        grant=grant_share("matter-A",MatterShareCreate(email=self.viewer["email"],role="viewer"),req())
        with patch("app.main._current_user",return_value=self.viewer):
            with self.assertRaises(HTTPException) as denied:
                save_cloud_matter("matter-A",MatterPayload(id="matter-A",data={"title":"No"}),req())
            self.assertEqual(denied.exception.status_code,403)
        revoke_share("matter-A",grant["share"]["id"],req())
        with patch("app.matter_sharing._user",return_value=self.viewer):
            from app.main import _account_db
            with _account_db() as c:
                with self.assertRaises(HTTPException) as missing:
                    access(c,self.viewer["id"],"matter-A")
                self.assertEqual(missing.exception.status_code,404)

    def test_share_audit_is_append_only(self):
        grant=grant_share("matter-A",MatterShareCreate(email=self.editor["email"],role="editor"),req())
        from app.main import _account_db
        with _account_db() as c:
            with self.assertRaises(Exception):
                c.execute("UPDATE matter_share_audit SET action='tampered' WHERE share_id=?",(grant["share"]["id"],))
            with self.assertRaises(Exception):
                c.execute("DELETE FROM matter_share_audit WHERE share_id=?",(grant["share"]["id"],))

    def test_unshared_account_cannot_read_or_modify_another_owners_matter(self):
        from app.main import delete_cloud_matter
        with patch("app.main._current_user", return_value=self.viewer):
            self.assertEqual(list_cloud_matters(req())["matters"], [])
            with self.assertRaises(HTTPException) as denied:
                save_cloud_matter("matter-A", MatterPayload(id="matter-A", data={"title": "Intrusion"}), req())
            self.assertEqual(denied.exception.status_code, 404)
            result = delete_cloud_matter("matter-A", req())
            self.assertTrue(result["ok"])
        from app.main import _account_db
        with _account_db() as c:
            row = c.execute("SELECT payload FROM matters WHERE id='matter-A' AND user_id='owner-1'").fetchone()
        self.assertIsNotNone(row)
        self.assertIn("Client matter", row["payload"])

    def test_revoked_share_is_removed_from_shared_matter_listing(self):
        grant = grant_share("matter-A", MatterShareCreate(email=self.editor["email"], role="viewer"), req())
        revoke_share("matter-A", grant["share"]["id"], req())
        with patch("app.main._current_user", return_value=self.editor):
            self.assertEqual(list_cloud_matters(req())["matters"], [])
            with self.assertRaises(HTTPException) as denied:
                save_cloud_matter("matter-A", MatterPayload(id="matter-A", data={"title": "After revoke"}), req())
        self.assertEqual(denied.exception.status_code, 404)

if __name__=="__main__":
    unittest.main()
