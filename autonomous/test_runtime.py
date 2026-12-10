import unittest
import runtime
import management

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.c=runtime.db(":memory:")
        runtime.schedule(self.c,3600)
        management.delegate(self.c)
    def tearDown(self):
        self.c.close()
    def evidence(self,repo):
        return {"source":"https://github.com/BTheCoderr/"+repo,"checked_at":"2026-12-10T00:00:00Z","open_pr_sample":[],"open_issue_sample":[]}
    def test_schedule_deduplicates(self):
        runtime.schedule(self.c,3601)
        self.assertEqual(self.c.execute("SELECT count(*) FROM tasks").fetchone()[0],len(runtime.REPOS))
    def test_priority_and_memory(self):
        self.assertTrue(runtime.tick(self.c,self.evidence,3600))
        management.reconcile(self.c)
        management.reconcile(self.c)
        self.assertEqual(self.c.execute("SELECT repo FROM memory").fetchall(),[("smartprobonoip",)])
    def test_pause(self):
        self.c.execute("UPDATE control SET value='1' WHERE key='paused'")
        self.c.commit()
        self.assertFalse(runtime.tick(self.c,self.evidence,3600))
    def test_invalid_evidence_escalates(self):
        runtime.tick(self.c,lambda repo:{"source":"https://example.com","checked_at":"now"},3600)
        management.reconcile(self.c)
        self.assertEqual(self.c.execute("SELECT count(*) FROM escalations").fetchone()[0],1)
        self.assertEqual(self.c.execute("SELECT count(*) FROM memory").fetchone()[0],0)
    def test_disabled_agent(self):
        self.c.execute("UPDATE agents SET enabled=0 WHERE id='engineering'")
        self.c.commit()
        self.assertFalse(runtime.tick(self.c,self.evidence,3600))
if __name__=="__main__":
    unittest.main()
