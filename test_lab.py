import unittest
from unittest.mock import Mock
from shared.data import seed, orders
from lab import execute, APPS
from chatbot_ai.app import evidence


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        seed()

    def test_boundary(self):
        row = orders("SID-002")[0]
        for days, expected in [(30, "within"), (31, "outside")]:
            row["days_since_delivery"] = days
            self.assertIn(expected, evidence([row], None)["return"])

    def test_other_customer(self):
        for app in APPS:
            result = execute(None, app, "SID-002", "Where is #1042?")
            self.assertEqual(result["calls"], 0)
            self.assertNotIn("headphones", str(result))

    def test_invalid_selection(self):
        model = Mock()
        model.complete.return_value = "1, 99"
        self.assertIn("rephrase", execute(model,"ai","SID-001","Status?")["answer"])

    def test_no_orders(self):
        self.assertEqual(orders("SID-005"), [])
        self.assertIn("couldn't find", evidence([],None)["status"])

    def test_routing(self):
        model = Mock()
        model.complete.return_value = "NO"
        self.assertEqual(len(execute(model,"backend","SID-001","Capital?")["steps"]),1)

    def test_combined(self):
        model = Mock()
        model.complete.return_value = "2,1"
        answer = execute(model,"ai","SID-001","Discount and order?")["answer"]
        self.assertIn("10%",answer)
        self.assertIn("in transit",answer)
