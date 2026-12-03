"""Draw an exact-data Audit 004 figure from a verified completed geometry run."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import AuditError


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(input_dir, output, preview=None):
    if output.exists() or output.is_symlink():
        raise AuditError("Figure output exists; choose a fresh directory")
    manifest_path = input_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    source = input_dir / "geometry.json"
    spec = manifest["outputs"][source.name]
    if manifest["status"] != "complete" or source.stat().st_size != spec["bytes"] or digest(source) != spec["sha256"]:
        raise AuditError("Geometry completion/hash check failed before parsing")
    source_hash, parent_hash = digest(source), digest(manifest_path)
    code_hash = digest(Path(__file__))
    data = json.loads(source.read_text())
    controls = data["heldout_validation"]["local_displacement_controls"]
    selected = [v["thresholds"]["0.02"] for v in controls if v["common_covered_records"] > 0]
    if not selected:
        raise AuditError("No available local displacement comparisons")
    observed = 100 * np.array([v["observed_fraction"] for v in selected])
    displaced = 100 * np.array([v["displaced_fraction"] for v in selected])
    target = data["target_neighborhood"]
    center = np.array(target["projected_s2_numeric_coordinates"])
    radius = target["fixed_query_radius"]
    candidates = [r for r in target["candidates"] if r["inside_fixed_0.040_radius"]]
    if len(candidates) != target["count_inside_radius"]:
        raise AuditError("Target candidate count is inconsistent")

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "svg.hashsalt": "db-cooper-audit004"})
    fig, (left, right) = plt.subplots(1, 2, figsize=(13.2, 6.4), gridspec_kw={"width_ratios": [1, 1.12]})
    fig.subplots_adjust(left=.07, right=.97, top=.80, bottom=.25, wspace=.30)
    fig.suptitle("A candidate link between the two particle scans", x=.07, y=.97, ha="left", fontsize=19, weight="bold")
    fig.text(.07, .905, "A fixed geometric model predicts a neighborhood; it does not establish physical identity.", fontsize=11, color="#475569")

    med = [np.median(observed), np.median(displaced)]
    lo = [observed.min(), displaced.min()]
    hi = [observed.max(), displaced.max()]
    left.bar([0, 1], med, color=["#176a88", "#94a3b8"], width=.55, zorder=3)
    left.errorbar([0, 1], med, yerr=[np.array(med)-lo, np.array(hi)-med], fmt="none", color="#172b4d", capsize=7, zorder=4)
    for i, value in enumerate(med):
        left.text(i, hi[i]+2, f"{value:.1f}%", ha="center", fontsize=14, weight="bold")
    left.set_xticks([0, 1], ["Fixed alignment", "Displaced controls"])
    left.set_ylim(0, 60)
    left.set_ylabel("Legacy records with a nearby reference (%)")
    left.set_title("Legacy spatial holdout", loc="left", fontsize=13, weight="bold", pad=15)
    left.grid(axis="y", color="#e2e8f0", zorder=0)
    left.text(0, -.24, f"{len(selected)} comparisons, with the same covered records in each pair.\nBars: median rate. Whiskers: full range, not confidence intervals.\nDistance threshold: 0.020 source coordinate units.", transform=left.transAxes, fontsize=9, va="top", color="#475569")

    right.add_patch(Circle((0, 0), 1000*radius, fill=False, linestyle="--", linewidth=1.2, edgecolor="#94a3b8"))
    right.scatter([0], [0], marker="x", s=85, color="#0f172a", linewidth=2, zorder=5)
    offsets = [(12, 7), (12, -14), (14, 30), (-35, 30)]
    for i, row in enumerate(candidates):
        xy = 1000 * (np.array([row["s2_values"]["X_ABS"], row["s2_values"]["Y_ABS"]])-center)
        color = "#176a88" if row["nearest_rank"] == 1 else "#b16a31"
        right.scatter([xy[0]], [xy[1]], s=70, color=color, edgecolors="white", linewidth=.7, zorder=6)
        label = f"{row['s2_within_file_id']}\nd = {row['distance_source_units']:.6f}"
        loc = offsets[i] if len(candidates) == 4 else tuple(xy + [4, 4])
        right.annotate(label, xy=xy, xytext=loc, fontsize=9, color=color,
                       arrowprops={"arrowstyle": "-", "color": color, "linewidth": .8},
                       bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5}, zorder=7)
    right.set_xlim(-45, 45)
    right.set_ylim(-45, 45)
    right.set_aspect("equal")
    right.set_xlabel("X offset (10⁻³ source coordinate units)")
    right.set_ylabel("Y offset (10⁻³ source coordinate units)")
    right.set_title(f"4160: all {len(candidates)} candidates within 0.040", loc="left", fontsize=13, weight="bold", pad=15)
    right.grid(color="#edf1f5", linewidth=.7)
    right.text(0, -.24, "Cross: predicted position. Blue: nearest record.\nDashed circle: fixed search radius, not an uncertainty bound.\nThe plot does not assume authenticated millimetre units for S2.", transform=right.transAxes, fontsize=9, va="top", color="#475569")

    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".audit004-figure-", dir=output.parent))
    try:
        svg = stage / "registration-and-target.svg"
        fig.savefig(svg, format="svg", metadata={"Date": None, "Creator": "Bropdrop/DB-Cooper Audit 004"})
        if digest(source) != source_hash or digest(manifest_path) != parent_hash or digest(Path(__file__)) != code_hash:
            raise AuditError("Plot input or code changed during rendering")
        write_json(stage / "manifest.json", {"status": "complete", "audit": "004-figure",
            "geometry_sha256": source_hash, "geometry_manifest_sha256": parent_hash,
            "code_sha256": {"research/plot_audit004.py": code_hash},
            "outputs": {svg.name: {"bytes": svg.stat().st_size, "sha256": digest(svg)}},
            "plotted_statistics": {"threshold": .020, "comparisons": len(selected),
                "observed_percent_median_range": [float(np.median(observed)), float(observed.min()), float(observed.max())],
                "displaced_percent_median_range": [float(np.median(displaced)), float(displaced.min()), float(displaced.max())],
                "target_candidates_inside_radius": len(candidates)},
            "runtime": {"matplotlib": importlib.metadata.version("matplotlib"), "numpy": importlib.metadata.version("numpy")}})
        publish_noreplace(stage, output)
        if preview is not None:
            preview.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(preview, dpi=160)
    finally:
        plt.close(fig)
        if stage.exists():
            shutil.rmtree(stage)
    return {"output": str(output), "candidates": len(candidates)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-run", type=Path, default=ROOT / "results/audit-004/geometry-run")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.input_run, args.output, args.preview), indent=2))
