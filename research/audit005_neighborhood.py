"""Sensitivity of the published 675F/4160 candidate to registration and local landmarks."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import platform
import shutil
import sys
import tempfile

import numpy as np
from scipy.spatial import cKDTree

import audit004_geometry as prior
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import AuditError

ROOT = prior.ROOT
PARENT = ROOT / "results/audit-004/geometry-run"
PROTOCOL = ROOT / "docs/protocol-005.md"
PARENT_SHA256 = "a22e498c6790b5a97a509e356ebf1830d7ad5b8fb16913124113e84c46ba1cdc"
PROTOCOL_SHA256 = "32ee7379bd6484cee983abcee64ce345143ed9bb27ff9c3bb2028650ef6ce9de"
TARGET = 4160
RADIUS = 0.040
ANCHOR_RADIUS = 0.020
LOCAL_RADII = (0.75, 1.50)


@dataclass
class Cloud:
    xy: np.ndarray
    ids: np.ndarray
    rows: np.ndarray
    dave: np.ndarray
    aspect: np.ndarray

    @classmethod
    def from_arrays(cls, arrays, name):
        data, fields = arrays[name], arrays[name + "_fields"]
        return cls(prior.coordinates(data, fields), prior.column(data, fields, "PART#").astype(int),
                   arrays[name + "_rows"], prior.column(data, fields, "DAVE"),
                   prior.column(data, fields, "ASPECT"))

    def eligible(self, excluded, diameter):
        return (~np.isin(self.ids, excluded) & (self.dave >= diameter) & (self.aspect <= 5))

    def record(self, i):
        return {"id": int(self.ids[i]), "row": int(self.rows[i])}


def anchored_pairs(legacy, s2, source_mask, reference_mask, matrix, shift):
    a, b = np.flatnonzero(source_mask), np.flatnonzero(reference_mask)
    i, j, _ = prior.reciprocal_pairs(legacy.xy[a] @ matrix + shift, s2.xy[b], ANCHOR_RADIUS)
    return a[i], b[j]


def fit_alternatives(source, reference, parity):
    x, y = source - source.mean(axis=0), reference - reference.mean(axis=0)
    if np.linalg.matrix_rank(x) < 2:
        raise AuditError("Training pairs do not span a plane")
    q, _ = prior.rigid_fit(source, reference, parity)
    scale = float(np.sum((x @ q) * y) / np.sum(x * x))
    affine, *_ = np.linalg.lstsq(x, y, rcond=None)
    if scale <= 0 or np.linalg.matrix_rank(affine) < 2:
        raise AuditError("Degenerate similarity or affine fit")
    return {name: (m, reference.mean(axis=0) - source.mean(axis=0) @ m)
            for name, m in (("similarity", scale * q), ("affine", affine))}


class LocalOffsets:
    def __init__(self, positions, residuals):
        self.positions = positions
        self.residuals = residuals
        self.tree = cKDTree(positions)

    def members(self, point, radius):
        indices = np.asarray(sorted(self.tree.query_ball_point(point, radius)), dtype=int)
        return indices[np.linalg.norm(self.positions[indices] - point, axis=1) > RADIUS]

    def at(self, point, radius):
        indices = self.members(point, radius)
        if len(indices) < 8:
            return np.full(2, np.nan)
        return np.median(self.residuals[indices], axis=0)


def paired_control(covered, shifted_covered, observed_hits, displaced_hits, angle):
    common = covered & shifted_covered
    n = int(common.sum())
    obs = int(np.count_nonzero(common & observed_hits))
    shifted = int(np.count_nonzero(common & displaced_hits))
    return {"degrees": angle, "common": n, "observed": obs, "displaced": shifted,
            "observed_fraction": obs / n if n else None,
            "displaced_fraction": shifted / n if n else None}


def controls(points, hits, score_shift, coverage_tree):
    covered = coverage_tree.query(points)[0] <= 0.030
    rows = []
    for angle in range(0, 360, 45):
        theta = np.deg2rad(angle)
        delta = 0.10 * np.array([np.cos(theta), np.sin(theta)])
        shifted_covered = coverage_tree.query(points + delta)[0] <= 0.030
        rows.append(paired_control(covered, shifted_covered, hits, score_shift(delta), angle))
    return rows


def validation(projection, baseline, references, coverage):
    keep = np.isfinite(projection).all(axis=1)
    points = projection[keep]
    d = references.query(points)[0]
    frozen = references.query(baseline[keep])[0]
    return {"cohort": len(keep), "evaluable": len(points),
            "hits": {str(r): int(np.count_nonzero(d <= r)) for r in (0.010, 0.020)},
            "frozen_hits_same_queries": {str(r): int(np.count_nonzero(frozen <= r)) for r in (0.010, 0.020)},
            "controls_at_0.020": controls(points, d <= 0.020,
                                         lambda delta: references.query(points + delta)[0] <= 0.020,
                                         coverage)}


def ranked(point, cloud):
    d = np.linalg.norm(cloud.xy - point, axis=1)
    order = np.lexsort((cloud.rows, d))
    ranks = np.empty(len(d), dtype=int)
    ranks[order] = np.arange(1, len(d) + 1)
    return d, order, ranks


def rank_row(cloud, i, distances, ranks):
    return {**cloud.record(i), "distance": float(distances[i]), "rank": int(ranks[i]),
            "distance_tied": bool(np.count_nonzero(distances == distances[i]) > 1)}


def target_query(legacy, s2, target, original, matrix, shift):
    p = legacy.xy[target] @ matrix + shift
    dist, order, ranks = ranked(p, s2)
    inverse = np.linalg.inv(matrix)
    checks = []
    for j in original:
        back = (s2.xy[j] - shift) @ inverse
        rd, ri, rr = ranked(back, legacy)
        checks.append({"forward": rank_row(s2, j, dist, ranks),
                       "inverse_legacy_xy": back.tolist(),
                       "reverse_nearest_two": [rank_row(legacy, i, rd, rr) for i in ri[:2]],
                       "reverse_4160": rank_row(legacy, target, rd, rr),
                       "mutual_first": bool(ranks[j] == 1 and rr[target] == 1)})
    return {"projected_s2_xy": p.tolist(), "nearest": rank_row(s2, order[0], dist, ranks),
            "inside_0.040": [rank_row(s2, j, dist, ranks) for j in order[dist[order] <= RADIUS]],
            "original_candidates": checks,
            "forward_distance_169931_minus_169932": float(dist[original[1]] - dist[original[0]])}


def landmark_challenge(legacy, s2, target, candidates, source_mask, ref_mask, matrix, coverage):
    a, b = np.flatnonzero(source_mask), np.flatnonzero(ref_mask)
    # All ordinary eligible sources take part in the reverse query, including those outside the annulus.
    ref_tree = cKDTree(s2.xy[b])
    origin = legacy.xy[target]
    relative = legacy.xy[a] - origin
    radius = np.linalg.norm(relative, axis=1)
    annulus = np.flatnonzero((radius > RADIUS) & (radius <= 0.25))
    rotated = relative @ matrix
    reverse_tree = cKDTree(rotated)

    def pairs_at(center):
        d, j = ref_tree.query(rotated[annulus] + center)
        back = reverse_tree.query(s2.xy[b[j]] - center)[1]
        return d, b[j], back == annulus

    records = []
    for candidate in candidates:
        center = s2.xy[candidate]
        d, matched, mutual = pairs_at(center)
        pairs = []
        for k in np.flatnonzero(mutual & (d <= 0.010)):
            i, j = a[annulus[k]], matched[k]
            pairs.append({"legacy": legacy.record(i), "s2": s2.record(j),
                          "legacy_offset_from_4160": (legacy.xy[i] - origin).tolist(),
                          "s2_offset_from_candidate": (s2.xy[j] - center).tolist(),
                          "distance": float(d[k])})

        def displaced(delta):
            dd, _, reciprocal = pairs_at(center + delta)
            return reciprocal & (dd <= 0.010)

        records.append({"candidate": s2.record(candidate), "annular_source_count": len(annulus),
                        "hits": {str(r): int(np.count_nonzero(mutual & (d <= r))) for r in (0.005, 0.010)},
                        "pairs_within_0.010": pairs,
                        "controls_at_0.010": controls(rotated[annulus] + center, mutual & (d <= 0.010),
                                                     displaced, coverage)})
    return {"legacy_annulus": [legacy.record(a[i]) for i in annulus], "placements": records}


def analyze(arrays, selected, geometry):
    legacy, s2 = (Cloud.from_arrays(arrays, name) for name in ("legacy", "s2"))
    candidate_ids = [r["s2_within_file_id"] for r in geometry["target_neighborhood"]["candidates"]
                     if r["inside_fixed_0.040_radius"]]
    if candidate_ids != [169932, 169931, 169938, 169939] or selected != geometry["excluded_s2_within_file_ids"]:
        raise AuditError("Frozen candidates or ordinary exclusions changed")
    excluded = sorted(set(selected) | set(candidate_ids))
    matrix = np.array(geometry["fit"]["orthogonal_matrix_row_vector"])
    shift = np.array(geometry["fit"]["translation"])
    even = prior.spatial_training_mask(legacy.xy)
    ordinary_a, ordinary_b = legacy.eligible([TARGET], 4), s2.eligible(excluded, 4)
    a, b = anchored_pairs(legacy, s2, even & legacy.eligible([TARGET], 8),
                          s2.eligible(excluded, 8), matrix, shift)
    models = {"frozen": (matrix, shift)}
    models.update(fit_alternatives(legacy.xy[a], s2.xy[b], np.sign(np.linalg.det(matrix))))
    la, lb = anchored_pairs(legacy, s2, even & ordinary_a, ordinary_b, matrix, shift)
    residuals = s2.xy[lb] - (legacy.xy[la] @ matrix + shift)
    offsets = LocalOffsets(legacy.xy[la], residuals)
    held = legacy.xy[~even & ordinary_a]
    baseline = held @ matrix + shift
    ref_tree = cKDTree(s2.xy[ordinary_b])
    coverage = cKDTree(s2.xy[~np.isin(s2.ids, excluded)])
    # Finish every non-target comparison before opening either full-cloud target query.
    assessments = {}
    for name, (m, t) in models.items():
        assessments[name] = validation(held @ m + t, baseline, ref_tree, coverage)
    for radius in LOCAL_RADII:
        corrections = np.array([offsets.at(point, radius) for point in held])
        assessments[f"local_{radius:.2f}"] = validation(baseline + corrections, baseline, ref_tree, coverage)

    target = np.flatnonzero(legacy.ids == TARGET).item()
    original = [np.flatnonzero(s2.ids == v).item() for v in candidate_ids]
    local_fits = {}
    for radius in LOCAL_RADII:
        name = f"local_{radius:.2f}"
        indices = offsets.members(legacy.xy[target], radius)
        correction = offsets.at(legacy.xy[target], radius)
        supported = bool(np.isfinite(correction).all())
        local_fits[name] = {"supported": supported, "count": len(indices),
                            "median_offset": correction.tolist() if supported else None,
                            "anchors": [{"legacy": legacy.record(la[k]), "s2": s2.record(lb[k]),
                                         "legacy_offset_from_4160": (legacy.xy[la[k]] - legacy.xy[target]).tolist(),
                                         "s2_minus_frozen": residuals[k].tolist()} for k in indices]}
        if supported:
            models[name] = matrix, shift + correction
    targets = {}
    for name in assessments:
        if name not in models:
            targets[name] = None
            continue
        m, t = models[name]
        targets[name] = {"matrix": m.tolist(), "translation_at_target": t.tolist(),
                         "determinant": float(np.linalg.det(m)),
                         "singular_values": np.linalg.svd(m, compute_uv=False).tolist(),
                         **target_query(legacy, s2, target, original, m, t)}
    return ({"protocol": "docs/protocol-005.md", "legacy_target": legacy.record(target),
             "full_cloud_counts": {"legacy": len(legacy.xy), "s2": len(s2.xy)},
             "excluded_s2": excluded, "global_training_pair_count": len(a),
             "local_training_pair_count": len(la), "eligible_validation_references": int(ordinary_b.sum()),
             "global_training_pairs_legacy_s2_rows": np.column_stack((legacy.rows[a], s2.rows[b])).tolist(),
             "local_fits_at_target": local_fits, "validation": assessments,
             "s2_separation_169932_169931": float(np.linalg.norm(s2.xy[original[0]] - s2.xy[original[1]])),
             "target_checks": targets},
            landmark_challenge(legacy, s2, target, original, ordinary_a, ordinary_b, matrix, coverage))


def run(args):
    if args.output.exists() or args.output.is_symlink():
        raise AuditError("Choose a fresh run directory")
    tracked = [Path(__file__).resolve(), Path(prior.__file__).resolve(), PROTOCOL,
               ROOT / "requirements.txt", ROOT / "research/requirements-audit004.txt",
               ROOT / "src/cooper_tie/pipeline.py", ROOT / "src/cooper_tie/sources.py",
               ROOT / "src/cooper_tie/workbooks.py", PARENT / "manifest.json", PARENT / "geometry.json"]

    def fingerprints():
        return {str(p.relative_to(ROOT)): prior.digest(p) for p in tracked}

    files = fingerprints()
    if files[str(PROTOCOL.relative_to(ROOT))] != PROTOCOL_SHA256:
        raise AuditError("Audit 005 protocol differs from its advance commit")
    if prior.digest(PARENT / "manifest.json") != PARENT_SHA256:
        raise AuditError("Audit 004 geometry manifest differs from its published digest")
    parent = json.loads((PARENT / "manifest.json").read_text())
    if parent["status"] != "complete" or prior.digest(PARENT / "geometry.json") != parent["outputs"]["geometry.json"]["sha256"]:
        raise AuditError("Frozen geometry verification failed")
    if prior.digest(args.cache / "extracted_arrays.npz") != parent["sources"]["extracted_arrays_sha256"]:
        raise AuditError("Numeric arrays differ from Audit 004")
    extraction = json.loads((args.cache / "extraction_manifest.json").read_text())
    if extraction["status"] != "complete":
        raise AuditError("Incomplete extraction")
    arrays, selected, state = prior.load_verified(args.cache, args.legacy_sources, args.s2_sources)
    for key in ("source_locks", "raw_sources", "selected61_sha256", "selected61_parent_manifest_sha256"):
        if state[key] != parent["sources"][key]:
            raise AuditError(f"Parent provenance mismatch: {key}")
    result, landmarks = analyze(arrays, selected, json.loads((PARENT / "geometry.json").read_text()))
    if fingerprints() != files or prior.load_verified(args.cache, args.legacy_sources, args.s2_sources)[2] != state:
        raise AuditError("Inputs or code changed during execution")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    stage = Path(tempfile.mkdtemp(prefix=".audit005-", dir=args.output.parent))
    try:
        for name, value in (("sensitivity.json", result), ("landmarks.json", landmarks)):
            write_json(stage / name, value)
        outputs = {p.name: {"bytes": p.stat().st_size, "sha256": prior.digest(p)} for p in stage.iterdir()}
        write_json(stage / "manifest.json",
                   {"audit": "005-neighborhood", "status": "complete", "sources": state,
                    "inputs_and_code_sha256": files, "outputs": outputs, "command": sys.argv,
                    "completed_utc": datetime.now(timezone.utc).isoformat(),
                    "runtime": {"python": platform.python_version(),
                                **{s: version(s) for s in ("numpy", "scipy", "openpyxl", "lxml")}}})
        publish_noreplace(stage, args.output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--legacy-sources", type=Path, default=Path("runs/legacy-sources"))
    parser.add_argument("--s2-sources", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())
