"""Failure modes specific to the Audit 005 local and reverse checks."""
import argparse
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
import audit005_neighborhood as audit


def cloud(points, ids, rows=None):
    n = len(points)
    return audit.Cloud(np.array(points, dtype=float), np.array(ids),
                       np.arange(1, n + 1) if rows is None else np.array(rows),
                       np.full(n, 8.), np.full(n, 2.))


class NeighborhoodTests(unittest.TestCase):
    def test_similarity_preserves_parity_and_affine_recovers_shear(self):
        source = np.array([[3., 5.], [1., 2.], [7., 2.], [6., 8.]])
        for name, matrix in [("similarity", np.array([[0, 1.5], [1.5, 0]])),
                             ("affine", np.array([[1, 0.25], [-0.1, 0.95]]))]:
            shift = np.array([-17., 0.3])
            result = audit.fit_alternatives(source, source @ matrix + shift, np.sign(np.linalg.det(matrix)))
            np.testing.assert_allclose(result[name][0], matrix, atol=1e-12)
            np.testing.assert_allclose(result[name][1], shift, atol=1e-12)

    def test_median_annulus_excludes_inner_boundary_and_requires_eight_pairs(self):
        radii = np.array([0., 0.040, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.75, 0.8])
        xy = np.column_stack((radii, np.zeros(len(radii))))
        offsets = audit.LocalOffsets(xy, xy * np.array([-1, 1]))
        np.testing.assert_array_equal(offsets.members([0., 0.], .75), np.arange(2, 10))
        self.assertTrue(np.isnan(offsets.at([0., 0.], .65)).all())
        np.testing.assert_allclose(offsets.at([0., 0.], .75), [-.35, 0.])

    def test_excluded_competitor_cannot_supply_a_landmark(self):
        old = cloud([[0, 0], [.2, 0]], [4160, 8])
        new = cloud([[.2, 0], [.201, 0], [.205, 0]], [169931, 169932, 7])
        a, b = audit.anchored_pairs(old, new, old.eligible([4160], 4),
                                    new.eligible([169931, 169932], 4), np.eye(2), np.zeros(2))
        self.assertEqual((old.ids[a].tolist(), new.ids[b].tolist()), ([8], [7]))

    def test_inverse_rank_uses_legacy_metric_and_all_source_records(self):
        old = cloud([[0, 0], [0.3, 0.4]], [4160, 8])
        new = cloud([[.25, 0], [0, .2]], [169932, 169931])
        result = audit.target_query(old, new, 0, [0, 1], np.diag([0.25, 2]), np.zeros(2))
        self.assertEqual(result["inside_0.040"], [])
        self.assertEqual(result["nearest"]["id"], 169931)
        # In transformed coordinates this reference is closer to 4160. In legacy coordinates it is closer to 8.
        self.assertEqual(result["original_candidates"][0]["reverse_nearest_two"][0]["id"], 8)
        self.assertEqual(result["original_candidates"][0]["reverse_4160"]["rank"], 2)

    def test_distance_ties_are_flagged_and_sorted_by_source_row(self):
        points = cloud([[1, 0], [0, -1], [2, 0]], [4, 8, 9], [9, 2, 1])
        distances, order, ranks = audit.ranked(np.zeros(2), points)
        self.assertEqual(order.tolist(), [1, 0, 2])
        self.assertTrue(audit.rank_row(points, 0, distances, ranks)["distance_tied"])

    def test_control_counts_use_intersection_and_flag_zero_common_coverage(self):
        values = [np.array(s, dtype=bool) for s in ([1, 1, 0], [0, 1, 1], [1, 0, 1], [0, 1, 0])]
        row = audit.paired_control(*values, 45)
        self.assertEqual((row["common"], row["observed"], row["displaced"]), (1, 0, 1))
        row = audit.paired_control(values[0], ~values[0], *values[2:], 45)
        self.assertIsNone(row["observed_fraction"])
        self.assertIsNone(row["displaced_fraction"])

    def test_existing_run_survives_before_any_sources_are_opened(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            with self.assertRaises(audit.AuditError):
                audit.run(argparse.Namespace(output=output))
            self.assertTrue(output.exists())
