import unittest
from datetime import date

from app.court_data.source_governance import approve_source, suspend_source, revoke_source


class Cursor:
    def __init__(self, connection):
        self.connection = connection
        self.rowcount = 1
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, sql, params=None):
        self.connection.calls.append((sql, params))
        if "missing-source" in (params or ()):
            self.rowcount = 0


class Connection:
    def __init__(self):
        self.calls=[]; self.committed=False; self.rolled_back=False; self.closed=False
    def cursor(self): return Cursor(self)
    def commit(self): self.committed=True
    def rollback(self): self.rolled_back=True
    def close(self): self.closed=True


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.conn=Connection()
        self.factory=lambda:self.conn
        self.catalog={"source_id":"bombay-hc","name":"Bombay HC","jurisdiction":"Maharashtra",
          "source_url":"https://example.gov.in","access_method":"approved_api","enabled":True,
          "reuse_permission":"permitted","approval":{"reviewer":"Reviewer","approved_at":date.today().isoformat(),
          "evidence_url":"https://example.gov.in/terms","expires_at":"2099-12-31"}}

    def test_approval_writes_governance_and_audit_atomically(self):
        approve_source(self.factory,self.catalog,actor="admin",rationale="Written reuse permission reviewed")
        self.assertEqual(len(self.conn.calls),2)
        self.assertIn("INSERT INTO court_sources",self.conn.calls[0][0])
        self.assertIn("source_approved",self.conn.calls[1][0])
        self.assertTrue(self.conn.committed)

    def test_approval_rejects_missing_evidence_before_connection(self):
        opened=[]
        with self.assertRaises(PermissionError):
            approve_source(lambda:opened.append(1),{**self.catalog,"approval":{}},
                           actor="admin",rationale="review")
        self.assertEqual(opened,[])

    def test_suspension_does_not_claim_rights_withdrawal(self):
        suspend_source(self.factory,"bombay-hc",actor="admin",reason="Review requested")
        self.assertIn("review_required",self.conn.calls[0][1])
        self.assertEqual(self.conn.calls[1][1][1], "source_suspended")
        self.assertTrue(self.conn.committed)

    def test_revocation_records_prohibited_permission(self):
        revoke_source(self.factory,"bombay-hc",actor="admin",reason="Permission withdrawn")
        self.assertIn("prohibited",self.conn.calls[0][1])
        self.assertEqual(self.conn.calls[1][1][1], "source_revoked")

    def test_failed_audit_rolls_back_governance_change(self):
        class BrokenCursor(Cursor):
            def execute(self,sql,params=None):
                if "court_data_audit" in sql: raise RuntimeError("audit unavailable")
                super().execute(sql,params)
        class BrokenConnection(Connection):
            def cursor(self): return BrokenCursor(self)
        conn=BrokenConnection()
        with self.assertRaises(RuntimeError):
            suspend_source(lambda:conn,"bombay-hc",actor="admin",reason="pause")
        self.assertTrue(conn.rolled_back)
        self.assertTrue(conn.closed)


if __name__=="__main__": unittest.main()
