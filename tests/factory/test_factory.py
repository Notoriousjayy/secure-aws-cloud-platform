import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "factory"))
import cloud_platform as cp

class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.items = cp.inventory()
        self.item = copy.deepcopy(self.items[0])

    def test_examples_match(self):
        cp.validate_inventory(self.items)
        for item in self.items:
            self.assertEqual(cp.read(cp.destination(item)), cp.render(item))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            cp.validate_inventory([self.item, self.item])

    def test_overlap(self):
        other = copy.deepcopy(self.item)
        other["metadata"]["name"] = "other-sandbox"
        with self.assertRaises(ValueError):
            cp.validate_inventory([self.item, other])

    def test_invalid_account(self):
        self.item["spec"]["account_id"] = "wrong"
        with self.assertRaises(ValueError):
            cp.validate(self.item)

    def test_public_network(self):
        self.item["spec"]["networking"]["vpc_cidr"] = "8.8.0.0/16"
        with self.assertRaises(ValueError):
            cp.validate(self.item)

    def test_unsupported_blueprint(self):
        self.item["spec"]["blueprint"] = "production"
        with self.assertRaises(ValueError):
            cp.validate(self.item)

    def test_boolean_az_count(self):
        self.item["spec"]["networking"]["availability_zone_count"] = True
        with self.assertRaises(ValueError):
            cp.validate(self.item)

    def test_isolated_state(self):
        keys = [cp.render(item)["terraform"]["backend"]["s3"]["key"] for item in self.items]
        self.assertEqual(len(set(keys)), len(keys))

    def test_unknown_property(self):
        self.item["spec"]["public"] = True
        with self.assertRaises(ValueError):
            cp.validate(self.item)

if __name__ == "__main__":
    unittest.main()
