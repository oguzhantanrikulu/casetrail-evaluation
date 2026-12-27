import unittest
from unittest.mock import patch

import report
from supplier import scoped


class Evaluation(unittest.TestCase):
    def setUp(self):
        self.rows, self.audit = report.load_fields()

    def test_before_after(self):
        self.assertEqual(report.metrics(self.rows, "roberta"),
                         dict(definite=35, false=14, true=9, repair=6, exact=18))
        self.assertEqual(report.metrics(self.rows, "roberta_verified"),
                         dict(definite=2, false=0, true=1, repair=0, exact=1))

    def test_alert_can_have_wrong_value(self):
        row = self.rows["B01", "legal_name"]
        self.assertEqual(row["roberta_verified_decision"], "conflicting")
        self.assertEqual(row["roberta_verified_value_match_if_present"], "0")

    def test_lost_conflict(self):
        row = self.rows["A02", "company_number"]
        self.assertEqual(row["roberta_value_match_if_present"], "1")
        self.assertEqual(row["roberta_verified_decision"], "insufficient")

    def test_audit(self):
        self.assertEqual([sum(int(r[k]) for r in self.audit.values())
                          for k in ("in_text", "in_line", "allowed_form", "reachable")], [33, 27, 2, 2])
        self.assertEqual({k: self.rows[k]["reference_decision"] for k, r in self.audit.items()
                          if r["reachable"] == "1"},
                         {("B01", "company_number"): "supported", ("B02", "registered_address"): "conflicting"})

    def test_candidates(self):
        for m, doc in [("rules", "B01"), ("reader", "A02")]:
            key = f"exploratory_{m}_before_verification"
            self.assertEqual([k for k, r in self.rows.items() if r[key] == "mismatch"], [(doc, "registered_address")])
        self.assertEqual(sum(r["luna_verified_value_match_if_present"] == "1" for r in self.rows.values()), 1)

    def test_repeated_key(self):
        row = next(iter(self.rows.values()))
        with self.assertRaises(ValueError):
            report.index([row, row])

    def check_rejected(self):
        with patch("report.read_rows", side_effect=[list(self.rows.values()), list(self.audit.values())]):
            with self.assertRaises(ValueError):
                report.load_fields()

    def test_missing_field(self):
        self.rows.popitem()
        self.check_rejected()

    def test_missing_audit_key(self):
        self.audit.popitem()
        self.check_rejected()

    def test_impossible_audit(self):
        self.audit["B01", "company_number"]["in_text"] = "0"
        self.check_rejected()

    def test_absence_is_not_zero(self):
        row = next(r for r in self.rows.values() if r["reference_decision"] == "missing")
        row["roberta_value_match_if_present"] = "0"
        self.check_rejected()


class Supplier(unittest.TestCase):
    def test_preserve_zeroes_and_prefixes(self):
        for value in ("00100001", "SC990003"):
            self.assertEqual(scoped("Supplier company number: " + value), value)

    def test_retracted(self):
        self.assertIsNone(scoped("Withdrawn: company number 00100001"))

    def test_conflicting(self):
        self.assertIsNone(scoped("Company no. 01000012 and company no. 99010017"))

    def test_replay(self):
        rows = report.suppliers()
        self.assertEqual(report.outcomes(rows, "rule"), dict(hit=5, blank=8, miss=5, spurious=2))
        self.assertEqual(report.outcomes(rows, "fallback"), dict(hit=10, blank=8, spurious=2))
        self.assertEqual(report.outcomes(rows, "recorded"), dict(hit=10, blank=10))
        self.assertEqual(sum(r["rule"] is None for r in rows), 13)

    def test_known_wrong_party_suggestions_survive_fallback(self):
        self.assertEqual([r["id"] for r in report.suppliers()
                          if r["fallback"] and not r["expected"]], [9, 14])
