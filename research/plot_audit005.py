"""Plot the complete Audit 005 model and landmark comparisons from a checked run."""
import argparse
from io import StringIO
from pathlib import Path
import shutil
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from audit004_candidate_dossier import checked_json, completed_manifest, fingerprint
from audit004_geometry import AuditError, publish_noreplace, write_json


def run(source, output):
    if output.exists() or output.is_symlink():
        raise AuditError("Choose a fresh figure directory")
    manifest = completed_manifest(source / "manifest.json", "005-neighborhood")
    scores, landmarks = (checked_json(source / name, manifest["outputs"][name])
                         for name in ("sensitivity.json", "landmarks.json"))
    plt.rcParams.update({"font.size": 11, "svg.hashsalt": "db-cooper-005", "svg.fonttype": "none",
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 4.8))
    fig.subplots_adjust(left=.13, right=.98, wspace=.46, bottom=.18, top=.75)
    fig.suptitle("Which later particle is closer to legacy 4160?", x=.04, y=.97, ha="left",
                 fontsize=18, fontweight="bold")
    names = {"frozen": "Frozen rigid", "similarity": "Similarity", "affine": "Affine",
             "local_0.75": "Local 0.75", "local_1.50": "Local 1.50"}
    left.set_title("Difference in distance to the two leaders", loc="left", fontsize=12, pad=13)
    left.axvline(0, color="#485564", lw=1)
    for i, name in enumerate(names):
        target = scores["target_checks"][name]
        if target is None:
            left.text(0, i, " unavailable", va="center")
            continue
        gap = target["forward_distance_169931_minus_169932"] * 1000
        color = "#196780" if gap > 0 else "#a44e21"
        left.plot([0, gap], [i, i], lw=2.5, color=color)
        left.scatter(gap, i, color=color, s=46, zorder=3)
        left.annotate(f"{gap:+.2f}", (gap, i), xytext=(0, 8), textcoords="offset points",
                      ha="center", fontsize=9, color=color)
    left.set_yticks(range(5), names.values())
    left.set_ylim(4.55, -.65)
    left.set_xlim(-1.7, 4.7)
    left.set_xlabel("d(169931) − d(169932)   [10⁻³ source units]")
    left.grid(axis="x", alpha=.17)

    right.set_title("Reciprocal pairs among the nine local landmarks", loc="left", fontsize=12, pad=13)
    x = np.arange(len(landmarks["placements"]))
    for tol, offset, color in [("0.005", -.19, "#356679"), ("0.01", .19, "#a5c8cf")]:
        vals = [place["hits"][tol] for place in landmarks["placements"]]
        bars = right.bar(x + offset, vals, width=.36, color=color, label=f"≤ {float(tol):.3f}")
        right.bar_label(bars, padding=3, fontsize=10)
    right.set_xticks(x, [str(v["candidate"]["id"]) for v in landmarks["placements"]], fontsize=10)
    right.set_ylim(0, 6.4)
    right.set_yticks(range(0, 7, 2))
    right.set_xlabel("S2 candidate at the center of the neighborhood")
    right.set_ylabel("Number of reciprocal pairs")
    right.legend(ncol=2, fontsize=9, loc="upper right", frameon=False)
    right.set_axisbelow(True)
    right.grid(axis="y", alpha=.17)

    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(dir=output.parent, prefix=".figure005-"))
    try:
        path = stage / "candidate-sensitivity.svg"
        svg = StringIO()
        fig.savefig(svg, format="svg", metadata={"Date": None, "Title": "Audit 005 geometric sensitivity and local landmarks"})
        # Matplotlib pads SVG path lines. The newline itself separates those coordinates.
        path.write_text("\n".join(line.rstrip() for line in svg.getvalue().splitlines()) + "\n", encoding="utf-8")
        write_json(stage / "manifest.json", {"status": "complete", "audit": "005-figure",
                   "run_manifest": fingerprint(source / "manifest.json"), "run_outputs": manifest["outputs"],
                   "rendering_code": fingerprint(Path(__file__)), "output": {path.name: fingerprint(path)},
                   "matplotlib": matplotlib.__version__})
        publish_noreplace(stage, output)
    finally:
        plt.close(fig)
        if stage.exists():
            shutil.rmtree(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.input_run, args.output)
