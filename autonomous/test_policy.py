import unittest
from policy import Request, decision, ALLOWED
class PolicyTests(unittest.TestCase):
    def test_allowed(self):
        for action in ALLOWED:
            self.assertTrue(decision(Request(action,"venturestudio","agent/test"))[0])
    def test_risk_flags(self):
        for flag in ("spending","external_communication","production_change","destructive"):
            self.assertFalse(decision(Request("monitor_infrastructure",**{flag:True}))[0])
    def test_unknown(self):
        for action in ("send_email","deploy","merge_pull_request","publish_post","create_agent"):
            self.assertFalse(decision(Request(action))[0])
    def test_branch_and_repo(self):
        for repo,branch in (("venturestudio","main"),("venturestudio","production"),("other","agent/test")):
            self.assertFalse(decision(Request("fix_code_development_branch",repo,branch))[0])
