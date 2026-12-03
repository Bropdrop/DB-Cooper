"""Independent full-data check of Audit 005 anchors, target ranks and landmark placements.

Uses exhaustive pairwise distances, complex similarity regression and a homogeneous
affine fit. Reads the pinned extraction; imports no project registration functions.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose, assert_equal
from scipy.spatial.distance import cdist

ROOT = Path(__file__).resolve().parents[1]


def load_json(path):
    return json.loads(path.read_bytes())


def check(cache, output):
    geometry_dir = ROOT / "results/audit-004/geometry-run"
    parent_file = geometry_dir / "manifest.json"
    assert_equal(sha256(parent_file.read_bytes()).hexdigest(),
                 "a22e498c6790b5a97a509e356ebf1830d7ad5b8fb16913124113e84c46ba1cdc")
    parent = load_json(parent_file)
    assert_equal(sha256((geometry_dir / "geometry.json").read_bytes()).hexdigest(),
                 parent["outputs"]["geometry.json"]["sha256"])
    geometry = load_json(geometry_dir / "geometry.json")
    path = cache / "extracted_arrays.npz"
    assert_equal(sha256(path.read_bytes()).hexdigest(), parent["sources"]["extracted_arrays_sha256"])
    manifest = load_json(output / "manifest.json")
    assert_equal(manifest["status"], "complete")
    for name, spec in manifest["outputs"].items():
        payload = (output / name).read_bytes()
        assert_equal((len(payload), sha256(payload).hexdigest()), (spec["bytes"], spec["sha256"]))
    result, landmarks = (load_json(output / name) for name in ("sensitivity.json", "landmarks.json"))
    with np.load(path, allow_pickle=False) as data:
        old, later = ({field: values for field, values in zip(data[name + "_fields"], data[name].T)}
                      for name in ("legacy", "s2"))
        old_rows, later_rows = data["legacy_rows"], data["s2_rows"]
    x = np.column_stack((old["X_ABS"], old["Y_ABS"]))
    y = np.column_stack((later["X_ABS"], later["Y_ABS"]))
    target = np.where(old["PART#"] == 4160)[0].item()
    ids = [169932, 169931, 169938, 169939]
    js = [np.where(later["PART#"] == v)[0].item() for v in ids]
    blocked = set(geometry["excluded_s2_within_file_ids"]) | set(ids)
    a_ok = (old["ASPECT"] <= 5) & (old["PART#"] != 4160)
    b_ok = (later["ASPECT"] <= 5) & ~np.isin(later["PART#"], list(blocked))
    even = np.mod(np.floor(x / .75).sum(axis=1), 2) == 0
    q = np.array(geometry["fit"]["orthogonal_matrix_row_vector"])
    t = np.array(geometry["fit"]["translation"])
    prediction = x @ q + t

    def anchors(diameter):
        a = np.flatnonzero(even & a_ok & (old["DAVE"] >= diameter))
        b = np.flatnonzero(b_ok & (later["DAVE"] >= diameter))
        distances = cdist(prediction[a], y[b])
        nearest, back = distances.argmin(axis=1), distances.argmin(axis=0)
        keep = (back[nearest] == np.arange(len(a))) & (distances.min(axis=1) <= .020)
        return a[keep], b[nearest[keep]]

    a, b = anchors(8)
    assert_equal(np.column_stack((old_rows[a], later_rows[b])), result["global_training_pairs_legacy_s2_rows"])
    # Multiplication of centered complex coordinates fits the similarity with one real scale.
    z = x[a, 0] + 1j * x[a, 1]
    w = y[b, 0] + 1j * y[b, 1]
    parity = np.sign(np.linalg.det(q))
    if parity < 0:
        z = z.conjugate()
    z0, w0 = z.mean(), w.mean()
    alpha = np.vdot(z - z0, w - w0) / np.vdot(z - z0, z - z0)
    beta = w0 - alpha * z0
    similarity = np.array([[alpha.real, alpha.imag], [-parity * alpha.imag, parity * alpha.real]])
    affine, *_ = np.linalg.lstsq(np.column_stack((x[a], np.ones(len(a)))), y[b], rcond=None)
    maps = {"frozen": (q, t), "similarity": (similarity, [beta.real, beta.imag]),
            "affine": (affine[:2], affine[2])}
    a, b = anchors(4)
    assert_equal(len(a), result["local_training_pair_count"])
    distance_to_center = cdist(x[target:target + 1], x[a]).ravel()
    for radius in (.75, 1.50):
        key = f"local_{radius:.2f}"
        keep = (distance_to_center > .040) & (distance_to_center <= radius)
        found_rows = [[v["legacy"]["row"], v["s2"]["row"]] for v in result["local_fits_at_target"][key]["anchors"]]
        assert_equal(np.column_stack((old_rows[a[keep]], later_rows[b[keep]])), found_rows)
        shift = np.median(y[b[keep]] - prediction[a[keep]], axis=0)
        assert_allclose(shift, result["local_fits_at_target"][key]["median_offset"], atol=1e-12)
        maps[key] = q, t + shift
    for key, (matrix, shift) in maps.items():
        reported = result["target_checks"][key]
        center = x[target] @ matrix + shift
        assert_allclose(center, reported["projected_s2_xy"], atol=1e-11, rtol=0)
        distance = cdist(center[None], y).ravel()
        order = np.lexsort((later_rows, distance))
        assert_equal(later["PART#"][order[distance[order] <= .040]],
                     [v["id"] for v in reported["inside_0.040"]])
        for j, record in zip(js, reported["original_candidates"], strict=True):
            assert_equal(later["PART#"][j], record["forward"]["id"])
            assert_equal(np.where(order == j)[0].item() + 1, record["forward"]["rank"])
            assert_allclose(distance[j], record["forward"]["distance"], atol=1e-11)
            inverse = np.linalg.solve(matrix.T, y[j] - shift)
            rd = cdist(inverse[None], x).ravel()
            ri = np.lexsort((old_rows, rd))
            assert_equal(old_rows[ri[:2]], [v["row"] for v in record["reverse_nearest_two"]])
            assert_equal(np.where(ri == target)[0].item() + 1, record["reverse_4160"]["rank"])
            assert_equal(bool(order[0] == j and ri[0] == target), record["mutual_first"])

    a = np.flatnonzero(a_ok & (old["DAVE"] >= 4))
    b = np.flatnonzero(b_ok & (later["DAVE"] >= 4))
    radii = cdist(x[target:target + 1], x[a]).ravel()
    annulus = np.flatnonzero((radii > .040) & (radii <= .25))
    assert_equal(old_rows[a[annulus]], [v["row"] for v in landmarks["legacy_annulus"]])
    for j, record in zip(js, landmarks["placements"], strict=True):
        assert_equal(later_rows[j], record["candidate"]["row"])
        patch = (x[a] - x[target]) @ q + y[j]
        distances = cdist(patch[annulus], y[b])
        near = b[distances.argmin(axis=1)]
        back = cdist(y[near], patch).argmin(axis=1)
        residual = distances.min(axis=1)
        reciprocal = back == annulus
        for tol in (.005, .010):
            assert_equal(np.count_nonzero(reciprocal & (residual <= tol)), record["hits"][str(tol)])
        retained = reciprocal & (residual <= .010)
        assert_equal(list(zip(old_rows[a[annulus[retained]]], later_rows[near[retained]])),
                     [(v["legacy"]["row"], v["s2"]["row"]) for v in record["pairs_within_0.010"]])
    print("Checked frozen inputs, fit pairs, five projections, all four reverse ranks per model and all four landmark placements.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--run", type=Path, default=ROOT / "results/audit-005/neighborhood-run")
    args = parser.parse_args()
    check(args.cache, args.run)
