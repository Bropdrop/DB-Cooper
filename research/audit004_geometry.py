"""Bounded, exploratory cross-release geometry feasibility audit.

The common numerical distance scale is a hypothesis, not authenticated metadata.
PART# is never a cross-release key. Target records never fit the registration.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.metadata
import itertools
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import AuditError, verify_file

CONFIG = {
    "fit_min_DAVE": 8.0,
    "fit_max_ASPECT": 5.0,
    "holdout_min_DAVE": 4.0,
    "spatial_checkerboard_cell_width": 0.75,
    "triangle_neighbors": 6,
    "triangle_min_side": 0.025,
    "triangle_min_normalized_area": 0.08,
    "triangle_descriptor_neighbors": 3,
    "maximum_triangle_edge_difference": 0.020,
    "maximum_hypotheses": 1500,
    "training_distance_threshold": 0.020,
    "refine_best_hypotheses": 20,
    "refine_iterations": 8,
    "refine_distance_threshold": 0.040,
    "distance_thresholds": [0.005, 0.010, 0.020, 0.050],
    "null_displacement_radii": [0.10, 0.25],
    "null_angles_per_radius": 32,
    "coverage_nearest_any_point_threshold": 0.030,
    "morphology_permutations": 199,
    "morphology_permutation_cell_width": 1.5,
    "target_query_radius": 0.040,
    "target_nearest_ranks": 10,
    "random_seed": 6752024,
}
LIMITATIONS = [
    "Exploratory registration of two numeric point clouds; it does not authenticate the same physical specimen or any particle correspondence.",
    "The rigid models assume one common numeric distance scale. Legacy X_ABS/Y_ABS are labelled mm; S2 contains no coordinate units row. No scale, affine, or nonlinear model is searched.",
    "Both orientation-preserving and orientation-reversing orthogonal models are allowed. Reflection can represent differing coordinate conventions; it does not establish sample orientation.",
    "Target 675F PART#4160 and all 61 selected S2 identifiers are excluded from fitting and ordinary validation reference subsets. They are within-file labels only.",
    "The spatial holdout, displacement controls, and morphology permutations address specified chance-alignment explanations, not chain of custody or instrument calibration.",
    "Coordinate-distance tolerances are declared numerical sensitivity settings, not measured localization uncertainties.",
    "ASPECT is used as a numeric cohort filter, but the two releases use different underlying aspect-ratio conventions; descriptive ratio checks are reported and ASPECT agreement is secondary.",
    "Recovered public-file byte identities have separate archive corroboration documented in research/source-recovery-004.json; this does not authenticate physical particle identity or calibration.",
]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def column(a, fields, key):
    return a[:, list(fields).index(key)]


def coordinates(a, fields):
    return a[:, [list(fields).index("X_ABS"), list(fields).index("Y_ABS")]]


def spatial_training_mask(xy, width=0.75):
    """A coordinate-only split, fixed before registration and target queries."""
    cells = np.floor(xy / width).astype(np.int64)
    return (cells[:, 0] + cells[:, 1]) % 2 == 0


def validate_array(a, fields, rows):
    if a.ndim != 2 or a.shape[1] != len(fields) or len(set(fields)) != len(fields):
        raise AuditError("Invalid extracted array shape or field names")
    if len(a) != len(rows) or not np.isfinite(a).all():
        raise AuditError("Missing, nonfinite, or inconsistent extracted records")
    ids = column(a, fields, "PART#")
    if (np.any(ids != np.floor(ids)) or np.any(ids < 1) or np.any(ids > 2**53-1) or
            len(np.unique(ids)) != len(ids)):
        raise AuditError("Invalid within-file particle identifiers")
    if (np.any(rows != np.floor(rows)) or np.any(rows < 1) or
            len(np.unique(rows)) != len(rows)):
        raise AuditError("Invalid source row identifiers")


def load_verified(cache_dir, legacy_dir, s2_dir):
    lock_paths = [ROOT / "data/legacy/source_lock.json", ROOT / "source_lock.json"]
    locks = [json.loads(p.read_text()) for p in lock_paths]
    specs = [next(x for x in locks[0]["sources"] if x["name"] == "ma-16-550-summary02.xlsx"),
             next(x for x in locks[1]["sources"] if x.get("table") == "S2")]
    paths = [legacy_dir / specs[0]["name"], s2_dir / specs[1]["name"]]
    for path, spec in zip(paths, specs):
        verify_file(path, spec)
    manifest_path = cache_dir / "extraction_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    checks = {"legacy_sha256": specs[0]["sha256"], "s2_sha256": specs[1]["sha256"],
              "legacy_source_lock_sha256": digest(lock_paths[0]),
              "s2_source_lock_sha256": digest(lock_paths[1])}
    if any(manifest.get(k) != v for k, v in checks.items()):
        raise AuditError("Extraction source identities differ from locked raw files")
    array_path = cache_dir / "extracted_arrays.npz"
    if digest(array_path) != manifest["npz_sha256"]:
        raise AuditError("Extracted numeric array hash failed before parsing")
    with np.load(array_path, allow_pickle=False) as z:
        expected = {"legacy", "legacy_fields", "legacy_rows", "s2", "s2_fields", "s2_rows"}
        if set(z.files) != expected:
            raise AuditError("Unexpected numeric extraction members")
        arrays = {k: z[k] for k in z.files}
    for name, count in [("legacy", 24581), ("s2", 179977)]:
        validate_array(arrays[name], list(arrays[name + "_fields"]), arrays[name + "_rows"])
        if len(arrays[name]) != count:
            raise AuditError("Unexpected extracted record count")
    parent = ROOT / "results/audit-002/run"
    parent_manifest = json.loads((parent / "manifest.json").read_text())
    selected_path = parent / "selected61.json"
    selected_spec = parent_manifest["outputs"]["selected61.json"]
    if (selected_path.stat().st_size != selected_spec["bytes"] or
            digest(selected_path) != selected_spec["sha256"]):
        raise AuditError("Selected61 exclusion input failed its parent manifest")
    selected = json.loads(selected_path.read_text())["records"]
    excluded_s2 = sorted(x["particle_id"] for x in selected)
    if len(excluded_s2) != 61 or len(set(excluded_s2)) != 61:
        raise AuditError("Invalid selected61 exclusion set")
    source_state = {"raw_sources": [{"name": s["name"], "sha256": s["sha256"], "bytes": s["bytes"]} for s in specs],
                    "source_locks": {str(p.relative_to(ROOT)): digest(p) for p in lock_paths},
                    "extraction_manifest_sha256": digest(manifest_path),
                    "extracted_arrays_sha256": digest(array_path),
                    "selected61_sha256": digest(selected_path),
                    "selected61_parent_manifest_sha256": digest(parent / "manifest.json")}
    return arrays, excluded_s2, source_state


def rigid_fit(source, target, determinant=None):
    """Least-squares row-vector mapping x @ Q + t, with fixed unit scale."""
    if source.shape != target.shape or source.shape[1] != 2 or len(source) < 3:
        raise AuditError("A rigid fit needs at least three paired 2-D points")
    sx, tx = source.mean(axis=0), target.mean(axis=0)
    u, _, vt = np.linalg.svd((source - sx).T @ (target - tx))
    q = u @ vt
    if determinant is not None and np.linalg.det(q) * determinant < 0:
        u[:, -1] *= -1
        q = u @ vt
    return q, tx - sx @ q


def canonical_triangles(points, neighbors=6):
    if len(points) < neighbors + 1:
        raise AuditError("Insufficient fitting points for triangle descriptors")
    _, near = cKDTree(points).query(points, k=neighbors + 1)
    tri = []
    seen = set()
    for i, nn in enumerate(near):
        for j, k in itertools.combinations(nn[1:], 2):
            indices = tuple(sorted((i, int(j), int(k))))
            if indices in seen:
                continue
            seen.add(indices)
            p = points[list(indices)]
            sides = np.array([np.linalg.norm(p[1]-p[2]), np.linalg.norm(p[0]-p[2]), np.linalg.norm(p[0]-p[1])])
            cross = abs(float(np.linalg.det(np.stack([p[1]-p[0], p[2]-p[0]]))))
            if sides.min() < CONFIG["triangle_min_side"] or cross / sides.max()**2 < CONFIG["triangle_min_normalized_area"]:
                continue
            order = np.argsort(sides, kind="stable")
            tri.append((np.array(indices)[order], sides[order]))
    return np.array([x[0] for x in tri], dtype=np.int64), np.array([x[1] for x in tri])


def unique_nearest(source_transformed, target, radius):
    d, j = cKDTree(target).query(source_transformed)
    order = np.argsort(d, kind="stable")
    used = set()
    keep = []
    for i in order:
        if d[i] <= radius and int(j[i]) not in used:
            keep.append(int(i))
            used.add(int(j[i]))
    keep = np.array(keep, dtype=np.int64)
    return keep, j[keep], d[keep]


def search_registration(source, target):
    sti, sd = canonical_triangles(source, CONFIG["triangle_neighbors"])
    tti, td = canonical_triangles(target, CONFIG["triangle_neighbors"])
    if len(sd) == 0 or len(td) == 0:
        raise AuditError("No nondegenerate triangle descriptors")
    distance, index = cKDTree(td).query(sd, k=CONFIG["triangle_descriptor_neighbors"])
    candidates = [(float(distance[i,k]), i, int(index[i,k])) for i in range(len(sd)) for k in range(distance.shape[1])
                  if np.max(np.abs(sd[i] - td[index[i,k]])) <= CONFIG["maximum_triangle_edge_difference"]]
    candidates.sort()
    candidates = candidates[:CONFIG["maximum_hypotheses"]]
    target_tree = cKDTree(target)
    models = []
    for descriptor_error, i, j in candidates:
        q, t = rigid_fit(source[sti[i]], target[tti[j]])
        dist, nearest = target_tree.query(source @ q + t)
        close = dist <= CONFIG["training_distance_threshold"]
        score = len(np.unique(nearest[close]))
        median = float(np.median(dist[close])) if np.any(close) else 1e100
        models.append((score, -median, q, t, descriptor_error))
    models.sort(key=lambda x: (-x[0], -x[1]))
    if not models:
        raise AuditError("No permitted rigid hypotheses")
    refined = []
    for initial in models[:CONFIG["refine_best_hypotheses"]]:
        q, t = initial[2].copy(), initial[3].copy()
        parity = float(np.sign(np.linalg.det(q)))
        for _ in range(CONFIG["refine_iterations"]):
            i, j, _ = unique_nearest(source @ q + t, target, CONFIG["refine_distance_threshold"])
            if len(i) < 3:
                break
            q, t = rigid_fit(source[i], target[j], parity)
        i, j, d = unique_nearest(source @ q + t, target, CONFIG["training_distance_threshold"])
        refined.append((len(i), float(np.median(d)) if len(d) else 1e100, q, t))
    refined.sort(key=lambda x: (-x[0], x[1]))
    best = refined[0]
    return best[2], best[3], {"source_triangles": len(sti), "reference_triangles": len(tti),
        "hypotheses_scored": len(candidates), "initial_best_unique_matches": models[0][0],
        "refined_unique_training_matches": best[0], "training_match_median_distance": best[1],
        "orthogonal_matrix_row_vector": best[2].tolist(), "translation": best[3].tolist(),
        "determinant": float(np.linalg.det(best[2])), "scale_fixed_at": 1.0,
        "top_refined_supports": [x[0] for x in refined]}


def select_cohorts(arrays, excluded_s2):
    a, b = arrays["legacy"], arrays["s2"]
    af, bf = list(arrays["legacy_fields"]), list(arrays["s2_fields"])
    x, y = coordinates(a, af), coordinates(b, bf)
    spatial = spatial_training_mask(x, CONFIG["spatial_checkerboard_cell_width"])
    eligible_a = (column(a, af, "ASPECT") <= CONFIG["fit_max_ASPECT"]) & (column(a, af, "PART#") != 4160)
    eligible_b = (column(b, bf, "ASPECT") <= CONFIG["fit_max_ASPECT"]) & ~np.isin(column(b, bf, "PART#"), excluded_s2)
    fit_a = eligible_a & spatial & (column(a, af, "DAVE") >= CONFIG["fit_min_DAVE"])
    fit_b = eligible_b & (column(b, bf, "DAVE") >= CONFIG["fit_min_DAVE"])
    held_a = eligible_a & ~spatial & (column(a, af, "DAVE") >= CONFIG["holdout_min_DAVE"])
    held_b = eligible_b & (column(b, bf, "DAVE") >= CONFIG["holdout_min_DAVE"])
    return {"fit_a": np.flatnonzero(fit_a), "fit_b": np.flatnonzero(fit_b),
            "held_a": np.flatnonzero(held_a), "held_b": np.flatnonzero(held_b)}


def reciprocal_pairs(source, target, radius):
    d, j = cKDTree(target).query(source)
    _, back = cKDTree(source).query(target)
    good = (d <= radius) & (back[j] == np.arange(len(source)))
    i = np.flatnonzero(good)
    return i, j[i], d[i]


def scalar_summary(v):
    return {"minimum": float(np.min(v)), "p01": float(np.quantile(v, .01)),
            "median": float(np.median(v)), "p99": float(np.quantile(v, .99)),
            "maximum": float(np.max(v)), "unique_values": int(len(np.unique(v)))}


def point_cloud_summary(a, fields, local_fields, group_name, units):
    xy = coordinates(a, fields)
    groups, inverse = np.unique(column(a, fields, group_name), return_inverse=True)
    n = np.bincount(inverse)
    local = a[:, [fields.index(k) for k in local_fields]]
    xy_means = np.stack([np.bincount(inverse, weights=xy[:,i]) / n for i in range(2)], axis=1)
    local_means = np.stack([np.bincount(inverse, weights=local[:,i]) / n for i in range(2)], axis=1)
    centered_local, centered_xy = local-local_means[inverse], xy-xy_means[inverse]
    matrix = np.linalg.lstsq(centered_local, centered_xy, rcond=None)[0]
    residual = np.linalg.norm(centered_xy-centered_local@matrix, axis=1)
    area = column(a, fields, "AREA")
    positive = np.isfinite(area) & (area > 0)
    ecd = 2 * np.sqrt(area[positive] / np.pi)
    bounded = ecd[(ecd > 0) & (ecd <= 15)]
    aspect_checks = {}
    aspect, dmax = column(a, fields, "ASPECT"), column(a, fields, "DMAX")
    for denominator in ["DMIN", "DPERP"]:
        values = column(a, fields, denominator)
        good = values > 0
        error = np.abs(aspect[good] - dmax[good]/values[good])
        aspect_checks["DMAX/" + denominator] = {
            "positive_denominator_records": int(good.sum()), "zero_denominator_records": int(np.sum(values == 0)),
            "negative_denominator_records": int(np.sum(values < 0)),
            "absolute_error": scalar_summary(error) if len(error) else None,
            "records_with_absolute_error_at_most_1e-4": int(np.sum(error <= 1e-4)),
            "records_with_absolute_error_at_most_1e-6": int(np.sum(error <= 1e-6))}
    return {"records": len(a), "coordinate_pairs_unique": len(np.unique(xy, axis=0)),
            "declared_units": units, "fields": {k: scalar_summary(column(a, fields, k)) for k in fields if k != "PART#"},
            "coordinate_bounding_box": {"minimum": xy.min(axis=0).tolist(), "maximum": xy.max(axis=0).tolist(),
                                        "span": np.ptp(xy, axis=0).tolist(),
                                        "note": "Extrema of observed points, not an authenticated acquisition footprint."},
            "within_field_local_to_absolute": {"grouping_field": group_name, "groups": len(groups),
                "local_coordinate_fields": local_fields, "matrix_row_vector": matrix.tolist(),
                "residual_norm": scalar_summary(residual),
                "note": "Pooled least squares after subtracting each field mean. Describes local numeric axes; it does not register the two releases."},
            "ASPECT_numeric_convention_checks": {"ratios": aspect_checks,
                "note": "Descriptive comparisons only. The model's ASPECT<=5 selection remains unchanged; equality of the column name does not imply equality of its mathematical definition."},
            "bounded_ECD_figure_input_check": {"formula": "2*sqrt(AREA/pi)", "finite_positive_AREA_rows": int(positive.sum()),
                "all_positive_ECD_count": len(ecd), "all_positive_ECD_median": float(np.median(ecd)),
                "ECD_in_0_to_15_inclusive_count": len(bounded), "ECD_in_0_to_15_inclusive_median": float(np.median(bounded)),
                "note": "Two exploratory input selections only; neither is asserted to be the paper's figure filter. ECD units follow AREA and are not independently calibrated."}}


def heldout_checks(arrays, cohorts, q, t, excluded_s2):
    a, b = arrays["legacy"], arrays["s2"]
    af, bf = list(arrays["legacy_fields"]), list(arrays["s2_fields"])
    source_indices, target_indices = cohorts["held_a"], cohorts["held_b"]
    x = coordinates(a, af)[source_indices] @ q + t
    y = coordinates(b, bf)[target_indices]
    coverage_eligible = ~np.isin(column(b, bf, "PART#"), excluded_s2)
    tree, coverage = cKDTree(y), cKDTree(coordinates(b, bf)[coverage_eligible])
    d, nearest = tree.query(x)
    cover_d, _ = coverage.query(x)
    base_coverage = cover_d <= CONFIG["coverage_nearest_any_point_threshold"]
    shifted = []
    for radius in CONFIG["null_displacement_radii"]:
        for k in range(CONFIG["null_angles_per_radius"]):
            theta = 2 * np.pi * k / CONFIG["null_angles_per_radius"]
            delta = radius * np.array([np.cos(theta), np.sin(theta)])
            changed = x + delta
            nd, _ = tree.query(changed)
            cd, _ = coverage.query(changed)
            common = base_coverage & (cd <= CONFIG["coverage_nearest_any_point_threshold"])
            denominator = int(common.sum())
            comparisons = {}
            for threshold in CONFIG["distance_thresholds"]:
                observed = int(np.sum(d[common] <= threshold))
                null = int(np.sum(nd[common] <= threshold))
                comparisons[str(threshold)] = {"observed_count": observed, "displaced_count": null,
                    "observed_fraction": observed/denominator if denominator else None,
                    "displaced_fraction": null/denominator if denominator else None,
                    "difference": (observed-null)/denominator if denominator else None}
            shifted.append({"radius": radius, "angle_degrees": k*360/CONFIG["null_angles_per_radius"],
                            "common_covered_records": denominator, "thresholds": comparisons})
    distance_tests = {}
    for threshold in CONFIG["distance_thresholds"]:
        comparisons = [v["thresholds"][str(threshold)] for v in shifted if v["common_covered_records"] > 0]
        distance_tests[str(threshold)] = {"all_holdout_nearest_count": int(np.sum(d <= threshold)),
            "all_holdout_nearest_fraction": float(np.mean(d <= threshold)),
            "common_coverage_observed_fraction_range": [min(v["observed_fraction"] for v in comparisons), max(v["observed_fraction"] for v in comparisons)] if comparisons else None,
            "common_coverage_displaced_fraction_range": [min(v["displaced_fraction"] for v in comparisons), max(v["displaced_fraction"] for v in comparisons)] if comparisons else None,
            "displaced_at_least_observed_controls": sum(v["difference"] <= 0 for v in comparisons),
            "controls_count": len(comparisons), "unavailable_zero_common_coverage_controls": len(shifted)-len(comparisons)}
    i, j, residual = reciprocal_pairs(x, y, CONFIG["training_distance_threshold"])
    ai, bi = source_indices[i], target_indices[j]
    shapes = {}
    rng = np.random.default_rng(CONFIG["random_seed"])
    cells = np.floor(y[j] / CONFIG["morphology_permutation_cell_width"]).astype(np.int64)
    _, inverse = np.unique(cells, axis=0, return_inverse=True)
    blocks = [np.flatnonzero(inverse == k) for k in np.unique(inverse)]
    for field in ["AREA", "DMAX", "DAVE", "ASPECT"]:
        sx, sy = column(a, af, field)[ai], column(b, bf, field)[bi]
        if len(sx) < 3 or len(np.unique(sx)) < 2 or len(np.unique(sy)) < 2:
            shapes[field] = {"status": "insufficient_variation_or_pairs"}
            continue
        observed = float(spearmanr(sx, sy).statistic)
        nulls = []
        for _ in range(CONFIG["morphology_permutations"]):
            permuted = sy.copy()
            for block in blocks:
                permuted[block] = sy[rng.permutation(block)]
            nulls.append(float(spearmanr(sx, permuted).statistic))
        shapes[field] = {"status": "computed", "spearman_rho": observed,
            "permutation_null_min": min(nulls), "permutation_null_median": float(np.median(nulls)),
            "permutation_null_max": max(nulls), "null_at_least_observed": sum(v >= observed for v in nulls),
            "permutations": len(nulls), "conditional_plus_one_fraction": (1+sum(v >= observed for v in nulls))/(1+len(nulls)),
            "null_correlations": nulls}
    pairs = [{"legacy_within_file_id": int(column(a, af, "PART#")[ii]),
              "legacy_source_row": int(arrays["legacy_rows"][ii]),
              "s2_within_file_id": int(column(b, bf, "PART#")[jj]),
              "s2_source_row": int(arrays["s2_rows"][jj]), "distance_source_units": float(dd),
              "status": "Numerical reciprocal nearest neighbors only; physical identity not authenticated."}
             for ii, jj, dd in zip(ai, bi, residual)]
    return {"holdout_records": len(x), "reference_records": len(y),
        "holdout_scope": "Spatial holdout is on the legacy/source side only. S2 reference records may overlap the S2 fitting pool; neither source holdout records nor target records fit the transform.",
        "holdout_covered_records": int(base_coverage.sum()),
        "coverage_definition": "Within 0.030 source coordinate units of an S2 point, excluding all 61 selected records. Every displaced comparison uses the same records covered at both original and displaced positions. A control with no common coverage is unavailable.",
        "local_displacement_definition": "64 fixed whole-cloud translations: 32 equally spaced angles at radii 0.10 and 0.25. These preserve relative point geometry and compare locally overlapping regions; they are sensitivity controls, not a calibrated randomization p-value.",
        "distance_tests": distance_tests, "local_displacement_controls": shifted,
        "reciprocal_pairs_at_0.020": len(pairs),
        "reciprocal_residuals": scalar_summary(residual) if len(residual) else None,
        "morphology_validation": {"primary_field": "AREA", "fields": shapes,
            "pair_selection": "Reciprocal nearest neighbors at the fixed 0.020 threshold, using only held-out legacy points and the declared S2 validation subset.",
            "permutation_definition": "Permute reference morphology among matched reference positions within fixed 1.5-unit spatial cells; positions and geometry pairs stay fixed.",
            "spatial_blocks": len(blocks), "records_in_permutable_blocks": sum(len(v) for v in blocks if len(v) > 1),
            "note": "AREA and DMAX did not fit the transform. DAVE and ASPECT were cohort filters. Conditional permutation fractions are exploratory and do not establish physical identity."},
        "pairs": pairs}


def target_candidates(arrays, q, t, excluded_s2):
    a, b = arrays["legacy"], arrays["s2"]
    af, bf = list(arrays["legacy_fields"]), list(arrays["s2_fields"])
    found = np.flatnonzero(column(a, af, "PART#") == 4160)
    if len(found) != 1:
        raise AuditError("Target record must occur once within legacy675F")
    i = int(found[0])
    xy = coordinates(a, af)[i]
    projected = xy @ q + t
    y = coordinates(b, bf)
    tree = cKDTree(y)
    distance, nearest = tree.query(projected, k=CONFIG["target_nearest_ranks"])
    all_near = tree.query_ball_point(projected, CONFIG["target_query_radius"])
    indices = sorted(set(all_near) | set(nearest.tolist()), key=lambda j: (np.linalg.norm(y[j]-projected), j))
    records = []
    for rank, j in enumerate(indices, 1):
        d = float(np.linalg.norm(y[j]-projected))
        records.append({"nearest_rank": rank, "s2_within_file_id": int(column(b, bf, "PART#")[j]),
                        "s2_source_row": int(arrays["s2_rows"][j]), "distance_source_units": d,
                        "inside_fixed_0.040_radius": d <= CONFIG["target_query_radius"],
                        "is_in_excluded_S1_selected61": int(column(b, bf, "PART#")[j]) in excluded_s2,
                        "s2_values": {k: float(column(b, bf, k)[j]) for k in ["X_ABS", "Y_ABS", "DAVE", "DMAX", "AREA", "ASPECT", "FIELD#"]}})
    return {"legacy_within_file_id": 4160, "legacy_source_row": int(arrays["legacy_rows"][i]),
            "legacy_values": {k: float(column(a, af, k)[i]) for k in ["X_ABS", "Y_ABS", "DAVE", "DMAX", "AREA", "ASPECT", "FIELD#", "MAGFIELD#"]},
            "projected_s2_numeric_coordinates": projected.tolist(),
            "fixed_query_radius": CONFIG["target_query_radius"], "count_inside_radius": len(all_near),
            "nearest_ranks_requested": CONFIG["target_nearest_ranks"],
            "query_protocol": "After freezing the transform and holdout tests, query all 179,977 S2 points. Retain every point within 0.040 source units plus the nearest 10 ranks, without filtering by chemistry or selected61 membership.",
            "radius_interpretation": "Chosen before target query as twice the fixed 0.020 validation threshold. This is a sensitivity radius, not a confidence interval; thresholded holdout residuals do not measure all prediction errors.",
            "identity_status": "Candidate neighborhood only. No individual particle identity is authenticated or assigned.",
            "candidates": records}


SHARED_FIELDS = ["PART#", "FIELD#", "MAGFIELD#", "X_ABS", "Y_ABS", "X_FERET", "Y_FERET", "DAVE", "DMAX", "DMIN", "DPERP", "ASPECT", "AREA", "PERIMETER", "ORIENTATION", "MAG", "VIDEO", "LIVE_TIME"]


def extract(legacy_dir: Path, s2_dir: Path, output: Path):
    """Regenerate the numeric extraction from pinned raw files; no cache input."""
    import openpyxl
    from cooper_tie.workbooks import read_s2
    if output.exists() or output.is_symlink():
        raise AuditError("Extraction directory exists; choose a fresh path")
    code_paths = [Path(__file__).resolve(), ROOT / "src/cooper_tie/workbooks.py",
                  ROOT / "src/cooper_tie/sources.py", ROOT / "src/cooper_tie/pipeline.py"]
    code_hashes = {str(p.relative_to(ROOT)): digest(p) for p in code_paths}
    legacy_lock_path, s2_lock_path = ROOT / "data/legacy/source_lock.json", ROOT / "source_lock.json"
    legacy_lock, s2_lock = json.loads(legacy_lock_path.read_text()), json.loads(s2_lock_path.read_text())
    ls = next(s for s in legacy_lock["sources"] if s["name"] == "ma-16-550-summary02.xlsx")
    ss = next(s for s in s2_lock["sources"] if s.get("table") == "S2")
    schema = next(s for s in ls["particle_sheets"] if s["name"] == "MA-16-550-675F")
    legacy_path, s2_path = legacy_dir / ls["name"], s2_dir / ss["name"]
    before = {"legacy_sha256": ls["sha256"], "s2_sha256": ss["sha256"],
              "legacy_source_lock_sha256": digest(legacy_lock_path), "s2_source_lock_sha256": digest(s2_lock_path)}
    for path, spec in [(legacy_path, ls), (s2_path, ss)]:
        verify_file(path, spec)
    legacy_fields = SHARED_FIELDS + ["X_CG", "Y_CG", "MAG_INDEX"]
    book = openpyxl.load_workbook(legacy_path, read_only=True, data_only=False, keep_links=False)
    try:
        sheet = book[schema["name"]]
        headers = list(next(sheet.iter_rows(min_row=3, max_row=3, values_only=True)))
        if (headers != schema["headers"] or
                [str(v) for v in next(sheet.iter_rows(min_row=4, max_row=4, values_only=True))] != schema["units"] or
                list(next(sheet.iter_rows(min_row=5, max_row=5, values_only=True))) != schema["types"]):
            raise AuditError("Legacy geometry metadata differs from locked schema")
        ix = {h:i for i,h in enumerate(headers)}
        values, rows = [], []
        for row_number, row in enumerate(sheet.iter_rows(min_row=6, values_only=True), 6):
            if not any(v is not None for v in row):
                continue
            values.append([row[ix[k]] for k in legacy_fields])
            rows.append(row_number)
    finally:
        book.close()
    legacy_values, legacy_rows = np.asarray(values, dtype=float), np.asarray(rows, dtype=np.int64)
    validate_array(legacy_values, legacy_fields, legacy_rows)
    if len(legacy_values) != 24581:
        raise AuditError("Legacy675F observed record count changed")
    s2 = read_s2(s2_path, ss)
    s2_fields = SHARED_FIELDS + ["X_DAC", "Y_DAC"]
    s2_values = s2.values[:, [s2.headers.index(k) for k in s2_fields]]
    for path, spec in [(legacy_path, ls), (s2_path, ss)]:
        verify_file(path, spec)
    if digest(legacy_lock_path) != before["legacy_source_lock_sha256"] or digest(s2_lock_path) != before["s2_source_lock_sha256"]:
        raise AuditError("Source lock changed during extraction")
    if {str(p.relative_to(ROOT)): digest(p) for p in code_paths} != code_hashes:
        raise AuditError("Code changed during extraction")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".geometry004-extract-", dir=output.parent))
    try:
        np.savez(stage / "extracted_arrays.npz", legacy=legacy_values, legacy_fields=legacy_fields,
                 legacy_rows=legacy_rows, s2=s2_values, s2_fields=s2_fields, s2_rows=s2.source_rows)
        manifest = {**before, "array_file": "extracted_arrays.npz", "npz_sha256": digest(stage / "extracted_arrays.npz"),
            "legacy_file": ls["name"], "legacy_worksheet": schema["name"], "s2_file": ss["name"],
            "extraction_code_sha256": code_hashes,
            "note": "Fresh extraction from pinned raw files; schema checks precede data conversion. No cross-year identifier join.",
            "status": "complete", "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
        write_json(stage / "extraction_manifest.json", manifest)
        publish_noreplace(stage, output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {"output": str(output), "legacy_records": len(legacy_values), "s2_records": len(s2_values)}


def run(cache_dir: Path, legacy_dir: Path, s2_dir: Path, output: Path):
    if output.exists() or output.is_symlink():
        raise AuditError("Geometry output exists; choose a fresh run directory")
    code_paths = [Path(__file__).resolve(), ROOT / "tests/test_geometry004.py", ROOT / "src/cooper_tie/pipeline.py",
                  ROOT / "src/cooper_tie/sources.py", ROOT / "src/cooper_tie/workbooks.py", ROOT / "research/requirements-audit004.txt"]
    code_hashes = {str(p.relative_to(ROOT)): digest(p) for p in code_paths}
    provenance_path = ROOT / "research/source-recovery-004.json"
    provenance_hash = digest(provenance_path)
    arrays, excluded_s2, source_state = load_verified(cache_dir, legacy_dir, s2_dir)
    cohorts = select_cohorts(arrays, excluded_s2)
    a, b = arrays["legacy"], arrays["s2"]
    af, bf = list(arrays["legacy_fields"]), list(arrays["s2_fields"])
    q, t, fit = search_registration(coordinates(a, af)[cohorts["fit_a"]], coordinates(b, bf)[cohorts["fit_b"]])
    heldout = heldout_checks(arrays, cohorts, q, t, excluded_s2)
    pairs = heldout.pop("pairs")
    report = {"audit": "004-geometry", "status": "exploratory_numeric_registration", "limitations": LIMITATIONS,
        "protocol": CONFIG, "protocol_sha256": hashlib.sha256(json.dumps(CONFIG, sort_keys=True).encode()).hexdigest(),
        "model_selection": "Candidate rigid transforms use training anchors only. The best model maximizes unique training neighbors at 0.020, breaking ties by median residual. All downstream controls and the target query use the frozen best model.",
        "cohort_definition": "Legacy training occupies even checkerboard cells floor(X_ABS/0.75)+floor(Y_ABS/0.75); source-side spatial holdout occupies odd cells. Fit DAVE>=8 and ASPECT<=5; validation DAVE>=4 and ASPECT<=5. All 61 selected S2 IDs and legacy675F ID4160 are excluded from these subsets and the coverage tree. S2 validation reference records may overlap its fitting pool. S2 reference positions need no cross-year ID equality.",
        "cohort_counts": {k:len(v) for k,v in cohorts.items()}, "excluded_legacy_within_file_ids": [4160],
        "excluded_s2_within_file_ids": excluded_s2,
        "point_clouds": {
            "legacy675F": point_cloud_summary(a, af, ["X_CG", "Y_CG"], "MAGFIELD#", {"absolute_coordinates": "mm", "linear_shape": "µm", "AREA": "µm²", "ORIENTATION": "degrees"}),
            "S2": point_cloud_summary(b, bf, ["X_DAC", "Y_DAC"], "FIELD#", {"absolute_coordinates": None, "linear_shape": None, "AREA": None, "ORIENTATION": None, "note": "No units row in this locked release; names do not authenticate unit equivalence."})},
        "fit": fit, "heldout_validation": heldout,
        "target_neighborhood": target_candidates(arrays, q, t, excluded_s2)}
    _, _, final_sources = load_verified(cache_dir, legacy_dir, s2_dir)
    if (final_sources != source_state or digest(provenance_path) != provenance_hash or
            {str(p.relative_to(ROOT)): digest(p) for p in code_paths} != code_hashes):
        raise AuditError("Sources, corroboration record, or code changed during execution")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".geometry004-", dir=output.parent))
    try:
        write_json(stage / "geometry.json", report)
        write_json(stage / "holdout_pairs.json", {"identity_status": "Numerical reciprocal nearest-neighbor pairs only; physical identities not authenticated.", "records": pairs})
        outputs = {p.name:{"bytes":p.stat().st_size,"sha256":digest(p)} for p in stage.iterdir()}
        manifest = {"status": "complete", "audit": "004-geometry", "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "sources": source_state, "archive_corroboration_record_sha256": provenance_hash,
            "code_sha256": code_hashes, "outputs": outputs,
            "runtime": {"python": sys.version.split()[0], **{name:importlib.metadata.version(name) for name in ["numpy", "scipy", "openpyxl", "lxml"]}},
            "command": sys.argv, "manifest_note": "Written last before atomic no-replace publication. Does not hash itself."}
        write_json(stage / "manifest.json", manifest)
        publish_noreplace(stage, output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {"output":str(output), "training_matches":fit["refined_unique_training_matches"],
            "reciprocal_holdout_pairs":len(pairs), "target_candidates_inside_radius":report["target_neighborhood"]["count_inside_radius"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["extract", "run"])
    parser.add_argument("--legacy-sources", type=Path, default=ROOT / "runs/recovery-003")
    parser.add_argument("--s2-sources", type=Path, default=ROOT.parent / "cooper_tie_audit/sources")
    parser.add_argument("--cache", type=Path, default=ROOT / "runs/geometry-004")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = extract(args.legacy_sources, args.s2_sources, args.output) if args.operation == "extract" else run(args.cache, args.legacy_sources, args.s2_sources, args.output)
        print(json.dumps(result, indent=2))
        return 0
    except (AuditError, OSError, ValueError, KeyError) as exc:
        print(f"Geometry audit failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
