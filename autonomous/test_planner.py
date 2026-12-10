import json, unittest
import runtime, management, planner
class PlannerTests(unittest.TestCase):
    def test_scope(self):
        p={"repo":"smartprobonoip","kind":"engineering_review","rationale":"Review open PRs","evidence_id":1}
        self.assertEqual(len(planner.validate(json.dumps([p]),{1:"smartprobonoip"})),1)
        for change in ({"kind":"deploy"},{"evidence_id":2},{"repo":"MeetopiaAPP"}):
            with self.assertRaises(ValueError): planner.validate(json.dumps([{**p,**change}]),{1:"smartprobonoip"})
    def test_cadence(self):
        c=runtime.db(":memory:")
        c.execute("INSERT INTO memory VALUES(1,'smartprobonoip','{}',1)")
        c.commit()
        self.assertTrue(planner.plan(c,lambda _: "[]",21600))
        self.assertFalse(planner.plan(c,lambda _: "[]",21601))
        c.close()
