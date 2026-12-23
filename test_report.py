import unittest
import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from unit_economics_audit import analyze


class TestReport(unittest.TestCase):
    def fixture(self):
        return json.loads(Path(__file__).with_name("example.json").read_text())

    def test_observed(self):
        r=analyze(self.fixture())["cohorts"][0]
        self.assertEqual(r["observed_contribution_per_acquired"],Decimal(47))
        self.assertEqual(r["cac_low"],Decimal(30));self.assertEqual(r["first_payback_month_low_spend"],2)
    def test_high_spend_not_recovered(self):
        self.assertIsNone(analyze(self.fixture())["cohorts"][0]["first_payback_month_high_spend"])
    def test_retention(self):
        r=analyze(self.fixture())["cohorts"][0];self.assertEqual(r["timeline"][-1]["retention"],Decimal(".4"))
    def test_month_gap(self):
        d=self.fixture();d["cohorts"][0]["months"][1]["month"]=3
        with self.assertRaises(ValueError):analyze(d)
    def test_reactivation_rejected(self):
        d=self.fixture();d["cohorts"][0]["months"][1]["active"]=90
        with self.assertRaises(ValueError):analyze(d)
    def test_spend_range(self):
        d=self.fixture();d["cohorts"][0]["acquisition_spend_low"]=6000
        with self.assertRaises(ValueError):analyze(d)
    def test_fraction_customer(self):
        d=self.fixture();d["cohorts"][0]["acquired"]=100.5
        with self.assertRaises(ValueError):analyze(d)
    def test_negative_contribution(self):
        d=self.fixture();d["cohorts"][0]["months"][0]["variable_cost"]=4000
        self.assertEqual(analyze(d)["cohorts"][0]["timeline"][0]["contribution"],Decimal(-1000))

if __name__ == "__main__":
    unittest.main()
