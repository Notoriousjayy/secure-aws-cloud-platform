import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "policies"))
from plan_guard import violations

def plan(kind, after, actions=None, unknown=None):
    return {"format_version": "1.2", "complete": True, "resource_changes": [
        {"mode": "managed", "type": kind, "change": {
            "actions": actions or ["create"], "after": after, "after_unknown": unknown or {}}}]}

class PlanTests(unittest.TestCase):
    def test_private_subnet(self):
        self.assertFalse(violations(plan("aws_subnet", {"map_public_ip_on_launch": False})))
    def test_public_subnet(self):
        self.assertTrue(violations(plan("aws_subnet", {"map_public_ip_on_launch": True})))
    def test_unknown_public(self):
        self.assertTrue(violations(plan("aws_subnet", {"map_public_ip_on_launch": False}, unknown={"map_public_ip_on_launch": True})))
    def test_delete(self):
        self.assertTrue(violations(plan("aws_vpc", {}, ["delete"])))
    def test_unapproved_type(self):
        self.assertTrue(violations(plan("aws_iam_role", {})))
    def test_missing_plan(self):
        self.assertTrue(violations({}))
    def test_bucket_block(self):
        self.assertTrue(violations(plan("aws_s3_bucket_public_access_block", {"block_public_acls": True})))
