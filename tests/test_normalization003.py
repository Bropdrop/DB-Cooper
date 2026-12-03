"""Focused exact-arithmetic tests for Audit003's restricted scalar model."""
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

PATH = Path(__file__).resolve().parents[1] / "research" / "audit003_normalization.py"
spec = importlib.util.spec_from_file_location("normalization003", PATH)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class NormalizationTests(unittest.TestCase):
    def test_proportional_fixture(self):
        s1, s2 = {"Ag": 20, "Sn": 80}, {"Ag": 10, "Sn": 40}
        result = audit.scalar_feasibility(s1, s2, Fraction(1, 2000), Fraction(0))
        self.assertEqual(result["status"], "compatible")
        self.assertEqual(audit.minimum_uniform_perturbation(s1, s2)["delta_source_units"], 0)

    def test_impossible_within_rounding(self):
        s1, s2 = {"Ag": 20, "Sn": 80}, {"Ag": 10, "Sn": 30}
        self.assertEqual(audit.scalar_feasibility(s1, s2, Fraction(1, 2000))["status"], "incompatible")
        minimum = audit.minimum_uniform_perturbation(s1, s2)
        self.assertEqual(minimum["delta_exact"]["numerator"], "2")
        self.assertEqual(minimum["delta_exact"]["denominator"], "1")

    def test_touching_interval_endpoints_are_feasible(self):
        # alpha=1 is the sole feasible value when epsilon=1.
        result = audit.scalar_feasibility({"Ag": 1, "Sn": 1}, {"Ag": 0, "Sn": 2}, Fraction(1), Fraction(0), "clipped")
        self.assertEqual(result["status"], "compatible")
        self.assertEqual(result["scalar_lower"], result["scalar_upper"])

    def test_single_positive_shared_value_is_underdetermined(self):
        result = audit.scalar_feasibility({"Ag": 100, "Sn": 0}, {"Ag": 30, "Sn": 70}, Fraction(1, 2000))
        self.assertEqual(result["status"], "untestable")

    def test_missing_or_null_column_is_not_numeric_zero(self):
        s1 = {"Ag": 20, "Sn": 30, "Hg": 50}
        y, x, absent = audit.positive_shared(s1, {"Ag": 10, "Sn": 15, "Hg": None})
        self.assertEqual(absent, ["Hg"])
        self.assertNotIn("Hg", x)
        self.assertEqual(audit.scalar_feasibility(s1, {"Ag": 10, "Sn": 15}, Fraction(0), Fraction(0))["status"], "compatible")
        rows = [{"particle_id": 1, "s1": {"values": {"Cu": 0}}}, {"particle_id": 2, "s1": {"values": {}}}]
        summary = audit.column_summary(rows, "Cu")
        self.assertEqual(summary["zero_ids"], [1])
        self.assertEqual(summary["missing_or_null_ids"], [2])
        self.assertFalse(summary["all_records_present_and_numeric_zero"])

    def test_strict_and_clipped_zero_policies_differ(self):
        s1, s2 = {"Ag": 1, "Sn": 1}, {"Ag": 0, "Sn": 2}
        self.assertEqual(audit.scalar_feasibility(s1, s2, Fraction(1), Fraction(0), "strict")["status"], "incompatible")
        self.assertEqual(audit.scalar_feasibility(s1, s2, Fraction(1), Fraction(0), "clipped")["status"], "compatible")

    def test_changed_selected_bytes_fail_manifest_before_json_parse(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "selected61.json").write_bytes(b"changed!")
            (root / "manifest.json").write_text(json.dumps({"status": "complete", "outputs": {
                "selected61.json": {"bytes": 8, "sha256": hashlib.sha256(b"correct!").hexdigest()}}}))
            with self.assertRaisesRegex(audit.AuditError, "SHA-256"):
                audit.read_verified(root)


if __name__ == "__main__":
    unittest.main()
