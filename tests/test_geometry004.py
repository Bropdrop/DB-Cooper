"""Bounded registration, exclusion, and immutable-output checks; no network."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("geometry004", ROOT / "research/audit004_geometry.py")
geo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(geo)


class GeometryTests(unittest.TestCase):
    def test_row_vector_rotation_and_translation_recovered(self):
        x = np.array([[0., 0.], [1., 0.], [0., 2.], [2., 3.]])
        q = np.array([[0., 1.], [-1., 0.]])
        t = np.array([4., -7.])
        found_q, found_t = geo.rigid_fit(x, x @ q + t)
        np.testing.assert_allclose(found_q, q, atol=1e-12)
        np.testing.assert_allclose(found_t, t, atol=1e-12)

    def test_reflection_is_permitted_but_scale_is_fixed(self):
        x = np.array([[0., 0.], [1., 0.], [0., 2.], [2., 3.]])
        q = np.diag([-1., 1.])
        found_q, t = geo.rigid_fit(x, x @ q)
        self.assertLess(np.linalg.det(found_q), 0)
        np.testing.assert_allclose(x @ found_q + t, x @ q, atol=1e-12)
        found_q, t = geo.rigid_fit(x, 1.05*x)
        self.assertGreater(np.linalg.norm(x @ found_q + t - 1.05*x), .05)
        np.testing.assert_allclose(found_q.T @ found_q, np.eye(2), atol=1e-12)

    def test_triangle_descriptors_invariant_to_rigid_motion(self):
        rng = np.random.default_rng(12)
        x = rng.uniform(size=(15, 2))
        y = x @ np.array([[0., -1.], [1., 0.]]) + [8., -3.]
        _, a = geo.canonical_triangles(x)
        _, b = geo.canonical_triangles(y)
        np.testing.assert_allclose(a, b, atol=1e-12)

    def test_target_exclusion_and_spatial_holdout_are_disjoint(self):
        fields = ["PART#", "X_ABS", "Y_ABS", "DAVE", "ASPECT"]
        a = np.array([[4160, .1, .1, 10, 2], [2, .1, .1, 10, 2],
                      [3, .8, .1, 10, 2], [4, .8, .1, 5, 2]], float)
        b = np.array([[99, .1, .1, 10, 2], [100, .2, .2, 10, 2]], float)
        c = geo.select_cohorts({"legacy": a, "s2": b, "legacy_fields": fields, "s2_fields": fields}, [99])
        self.assertEqual(c["fit_a"].tolist(), [1])
        self.assertEqual(c["held_a"].tolist(), [2, 3])
        self.assertEqual(c["fit_b"].tolist(), [1])
        self.assertEqual(c["held_b"].tolist(), [1])
        self.assertEqual(set(c["fit_a"]) & set(c["held_a"]), set())

    def test_reciprocal_pairs_reject_duplicate_target_assignment(self):
        x = np.array([[0., 0.], [.01, 0.], [1., 0.]])
        y = np.array([[.001, 0.], [1.001, 0.]])
        i, j, d = geo.reciprocal_pairs(x, y, .02)
        self.assertEqual(i.tolist(), [0, 2])
        self.assertEqual(j.tolist(), [0, 1])
        self.assertEqual(len(np.unique(j)), len(j))

    def test_bad_within_file_ids_and_nonfinite_values_fail(self):
        for values in [[[1, 0], [1, 1]], [[1, 0], [1.5, 1]], [[1, 0], [2, float('nan')]]]:
            with self.subTest(values=values), self.assertRaises(geo.AuditError):
                geo.validate_array(np.array(values), ["PART#", "X_ABS"], np.array([6, 7]))

    def test_mutated_cache_fails_before_numpy_parser(self):
        ll = json.loads((ROOT / "data/legacy/source_lock.json").read_text())
        sl = json.loads((ROOT / "source_lock.json").read_text())
        ls = next(s for s in ll["sources"] if s["name"] == "ma-16-550-summary02.xlsx")
        ss = next(s for s in sl["sources"] if s.get("table") == "S2")
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            (p / "extracted_arrays.npz").write_bytes(b"changed array bytes")
            manifest = {"legacy_sha256": ls["sha256"], "s2_sha256": ss["sha256"],
                        "legacy_source_lock_sha256": geo.digest(ROOT / "data/legacy/source_lock.json"),
                        "s2_source_lock_sha256": geo.digest(ROOT / "source_lock.json"), "npz_sha256": "0"*64}
            (p / "extraction_manifest.json").write_text(json.dumps(manifest))
            with patch.object(geo, "verify_file"), patch.object(geo.np, "load") as parser:
                with self.assertRaisesRegex(geo.AuditError, "hash failed before parsing"):
                    geo.load_verified(p, p, p)
                parser.assert_not_called()

    def test_existing_run_directory_is_never_modified(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            marker = p / "preserve.txt"
            marker.write_text("existing output")
            with self.assertRaisesRegex(geo.AuditError, "choose a fresh"):
                geo.run(p, p, p, p)
            self.assertEqual(marker.read_text(), "existing output")

    def test_excluded_target_cannot_supply_coverage_and_empty_controls_are_unavailable(self):
        fields = ["PART#", "X_ABS", "Y_ABS", "DAVE", "ASPECT", "AREA", "DMAX"]
        a = np.array([[1, 100, 100, 8, 2, 50, 10], [2, 101, 101, 8, 2, 50, 10], [3, 102, 102, 8, 2, 50, 10]], float)
        b = np.array([[99, 100, 100, 8, 2, 50, 10], [10, 0, 0, 8, 2, 50, 10],
                      [11, 1, 1, 8, 2, 50, 10], [12, 2, 2, 8, 2, 50, 10]], float)
        arrays = {"legacy": a, "s2": b, "legacy_fields": fields, "s2_fields": fields,
                  "legacy_rows": np.array([6,7,8]), "s2_rows": np.array([4,5,6,7])}
        cohorts = {"held_a": np.array([0,1,2]), "held_b": np.array([1,2,3])}
        result = geo.heldout_checks(arrays, cohorts, np.eye(2), np.zeros(2), [99])
        self.assertEqual(result["holdout_covered_records"], 0)
        for comparison in result["distance_tests"].values():
            self.assertEqual(comparison["unavailable_zero_common_coverage_controls"], 64)
            self.assertEqual(comparison["controls_count"], 0)
            self.assertIsNone(comparison["common_coverage_observed_fraction_range"])


if __name__ == "__main__":
    unittest.main()
