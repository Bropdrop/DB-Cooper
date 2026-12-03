"""Extract a chemistry dossier after geometry has fixed a candidate neighborhood.

No chemistry fits, selects, reorders or removes a geometric candidate. Inputs
are checked against source locks and completed parent manifests before parsing.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import zipfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import AuditError, load_lock, sha256_file, verify_file, verify_sources
from cooper_tie.workbooks import ELEMENT_Z, read_s1, read_s2
import audit003_legacy as legacy

LIMITATIONS = [
    "Candidate identifiers and order come only from the completed geometry result, before this chemical comparison.",
    "Geometry distances use source coordinate units and a hypothetical common scale; they are not authenticated localization errors.",
    "S1 is linked to S2 by within-release PART# only. This does not establish which spectrum or acquisition supplied the S1 composition.",
    "Missing elemental columns are unavailable, not zero. S2 supplies no Hg, Pd or O elemental column.",
    "Reported zero values have no element-specific upper detection bound in these tables.",
    "S1 reports normalized nonoxygen %k-ratio, with oxygen separate. Legacy elemental columns say %(k). Neither is converted to mass or atomic fractions.",
    "S2 has no units row. Its numeric composition is retained without assigning a mass, atomic or k-ratio basis.",
    "Exported element assignments and class labels are not independently verified elemental detections. No raw spectra were fitted.",
    "The dossier neither authenticates an individual particle correspondence nor identifies a material source, occupation or person.",
]


def fingerprint(path: Path) -> dict:
    if path.is_symlink() or not path.is_file():
        raise AuditError(f"Expected regular nonsymlink file: {path}")
    return {"bytes": path.stat().st_size, "sha256": sha256_file(path)}


def checked_json(path: Path, spec: dict) -> dict:
    if fingerprint(path) != {k: spec[k] for k in ("bytes", "sha256")}:
        raise AuditError(f"Parent output hash mismatch before parsing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def completed_manifest(path: Path, audit: str | None = None) -> dict:
    fingerprint(path)
    value = json.loads(path.read_text(encoding="utf-8"))
    if value.get("status") != "complete" or (audit and value.get("audit") != audit):
        raise AuditError(f"Expected completed parent manifest: {path}")
    return value


def code_state() -> dict:
    paths = [Path(__file__), ROOT / "research/audit003_legacy.py",
             ROOT / "src/cooper_tie/pipeline.py", ROOT / "src/cooper_tie/sources.py",
             ROOT / "src/cooper_tie/workbooks.py", ROOT / "requirements.txt"]
    return {str(p.resolve().relative_to(ROOT)): sha256_file(p) for p in paths}


def source_and_parent_checks(sources: Path, legacy_sources: Path, geometry_run: Path) -> tuple:
    lock_path, legacy_lock_path = ROOT / "source_lock.json", ROOT / "data/legacy/source_lock.json"
    lock, old_lock = load_lock(lock_path), legacy.load_lock(legacy_lock_path)
    verified = verify_sources(sources, lock)
    specs = {s.get("table"): s for s in lock["sources"] if s.get("table")}
    old_spec = next(s for s in old_lock["sources"] if s["name"] == "ma-16-550-summary02.xlsx")
    old_verified = legacy.verify_file(legacy_sources / old_spec["name"], old_spec)
    old_run, later_run = ROOT / "results/audit-003/legacy-run", ROOT / "results/audit-002/run"
    old_manifest = completed_manifest(old_run / "manifest.json", "003-legacy-recovery")
    later_manifest = completed_manifest(later_run / "manifest.json")
    for path, manifest in [(lock_path, later_manifest), (legacy_lock_path, old_manifest)]:
        if sha256_file(path) != manifest["source_lock_sha256"]:
            raise AuditError("Source lock differs from its completed parent audit")
    if old_spec["sha256"] != next(s["sha256"] for s in old_manifest["sources"] if s["name"] == old_spec["name"]):
        raise AuditError("Legacy source differs from Audit 003")
    old_records = checked_json(old_run / "hg_ag_top4.json", old_manifest["outputs"]["hg_ag_top4.json"])
    selected = checked_json(later_run / "selected61.json", later_manifest["outputs"]["selected61.json"])
    geometry_manifest_path = geometry_run / "manifest.json"
    gm = completed_manifest(geometry_manifest_path, "004-geometry")
    required_locks = {"source_lock.json": sha256_file(lock_path),
                      "data/legacy/source_lock.json": sha256_file(legacy_lock_path)}
    if gm["sources"]["source_locks"] != required_locks:
        raise AuditError("Geometry used different source locks")
    expected_raw = {s["name"]: (s["bytes"], s["sha256"]) for s in (old_spec, specs["S2"])}
    got_raw = {s["name"]: (s["bytes"], s["sha256"]) for s in gm["sources"]["raw_sources"]}
    if expected_raw != got_raw:
        raise AuditError("Geometry raw-source pins differ")
    if (gm["sources"]["selected61_sha256"] != sha256_file(later_run / "selected61.json") or
            gm["sources"]["selected61_parent_manifest_sha256"] != sha256_file(later_run / "manifest.json")):
        raise AuditError("Geometry exclusion-source hashes differ")
    for relative, expected in gm["code_sha256"].items():
        path = ROOT / relative
        if path.resolve().is_relative_to(ROOT) is False or fingerprint(path)["sha256"] != expected:
            raise AuditError(f"Geometry code differs from completed run: {relative}")
    corroboration = ROOT / "research/source-recovery-004.json"
    if sha256_file(corroboration) != gm["archive_corroboration_record_sha256"]:
        raise AuditError("Geometry archive-corroboration input changed")
    geometry = checked_json(geometry_run / "geometry.json", gm["outputs"]["geometry.json"])
    if geometry.get("audit") != "004-geometry":
        raise AuditError("Unexpected geometry result")
    parent_paths = [old_run / "manifest.json", old_run / "hg_ag_top4.json",
                    later_run / "manifest.json", later_run / "selected61.json",
                    geometry_manifest_path, geometry_run / "geometry.json", corroboration]
    state = {"source_locks": required_locks, "official_sources": verified,
             "legacy_source": old_verified,
             "parent_files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): fingerprint(p)
                              for p in parent_paths}}
    return lock, specs, old_spec, old_records, selected, geometry, state


def read_legacy_target(path: Path, spec: dict, target: dict, prior: dict) -> tuple[dict, dict]:
    """Read full decoded source cell text and compare it with Audit 003."""
    legacy.verify_file(path, spec)
    pid, source_row = target["legacy_within_file_id"], target["legacy_source_row"]
    matches = [r for r in prior["records"] if r["file"] == spec["name"] and
               r["worksheet"] == "MA-16-550-675F" and r["particle_id"] == pid and r["source_row"] == source_row]
    if len(matches) != 1:
        raise AuditError("Geometry target lacks a unique Audit 003 record")
    schema = next(s for s in spec["particle_sheets"] if s["name"] == matches[0]["worksheet"])
    found = []
    with zipfile.ZipFile(path) as archive:
        members = legacy.workbook_members(archive, spec)
        member = next(s["member"] for s in members if s["name"] == schema["name"])
        strings = ["".join(x.itertext()) for x in legacy.xml(archive.read("xl/sharedStrings.xml"))]
        headers = schema["headers"]
        for row_number, cells in legacy.iter_rows(archive, member, strings):
            for key in ("header_row", "units_row", "types_row"):
                if row_number == schema[key]:
                    expected = schema[{"header_row": "headers", "units_row": "units", "types_row": "types"}[key]]
                    if [cells.get(i) for i in range(len(headers))] != expected:
                        raise AuditError(f"Legacy metadata changed at row {row_number}")
            if row_number < schema["first_data_row"] or not cells:
                continue
            if int(float(cells[0])) == pid:
                found.append({"source_row": row_number,
                              "source_values": {header: cells.get(i) for i, header in enumerate(headers)}})
    if len(found) != 1 or found[0]["source_row"] != source_row or found[0]["source_values"] != matches[0]["source_values"]:
        raise AuditError("Raw legacy target disagrees with manifest-verified Audit 003")
    legacy.verify_file(path, spec)
    return {"file": spec["name"], "worksheet": schema["name"], "particle_id": pid,
            **found[0], "source_value_encoding": "Decoded source cell text; numeric lexemes retained.",
            "units_by_column": dict(zip(headers, schema["units"])),
            "hdz_basename": schema["hdz_basename"], "audit003_full_row_exact_match": True}, schema


def positive_elements(values: dict, elements: list[str]) -> list[str]:
    return [e for e in elements if values.get(e) is not None and float(values[e]) > 0]


def top_four(values: dict, atomic_numbers: bool) -> list[dict]:
    z_to_element = {z: e for e, z in ELEMENT_Z.items()}
    result = []
    for slot in ("FIRST", "SECOND", "THIRD", "FOURTH"):
        symbol = values[slot + "_ELEM"]
        if atomic_numbers:
            symbol = z_to_element[int(symbol)]
        result.append({"element": symbol, "source_value": values[slot + "_PCT"],
                       "positive_export_value": float(values[slot + "_PCT"]) > 0,
                       "independently_confirmed_detection": False})
    return result


def comparison_values(values: dict) -> dict:
    result = {}
    for element in ("Hg", "Pd", "O", "Ag", "S", "Cl", "Sn", "Cu", "Cd", "Ni"):
        value = values.get(element)
        state = "unavailable_column" if element not in values else (
            "missing_cell" if value is None else ("reported_zero" if float(value) == 0 else "reported_positive"))
        result[element] = {"value": value, "state": state}
    return result


def build_dossier(table, s1_title, selected_rows, geometry, old_row, schema):
    target = geometry["target_neighborhood"]
    all_candidates = target["candidates"]
    radius = target["fixed_query_radius"]
    if not math.isfinite(radius) or radius <= 0:
        raise AuditError("Invalid locked geometry radius")
    ids = [c["s2_within_file_id"] for c in all_candidates]
    if len(ids) != len(set(ids)):
        raise AuditError("Duplicate geometry candidate")
    for c in all_candidates:
        if c["inside_fixed_0.040_radius"] != (c["distance_source_units"] <= radius):
            raise AuditError("Inconsistent geometry inclusion flag")
    chosen = [c for c in all_candidates if c["inside_fixed_0.040_radius"]]
    if len(chosen) != target["count_inside_radius"]:
        raise AuditError("Incomplete fixed-radius candidate list")
    selected_by_id = {int(r["values"]["PART#"]): r for r in selected_rows}
    if sorted(selected_by_id) != geometry["excluded_s2_within_file_ids"]:
        raise AuditError("Raw S1 IDs differ from geometry exclusions")
    if target["legacy_within_file_id"] not in geometry["excluded_legacy_within_file_ids"]:
        raise AuditError("Geometry target was not excluded")
    legacy_elements = [h for h in schema["headers"] if h in legacy.ELEMENTS]
    s1_elements = [h for h in selected_rows[0]["values"] if h in legacy.ELEMENTS]
    s2_elements = [h for h in table.headers if h in legacy.ELEMENTS]
    universe = sorted(set(legacy_elements + s1_elements + s2_elements))
    availability = {name: {"available_element_columns": elements,
                           "unavailable_in_comparison_universe": [e for e in universe if e not in elements]}
                    for name, elements in [("legacy675F", legacy_elements), ("S1", s1_elements), ("S2", s2_elements)]}
    old = old_row["source_values"]
    old_row["top_four"] = top_four(old, False)
    old_row["positive_exported_elements"] = positive_elements(old, legacy_elements)
    old_row["comparison_elements"] = comparison_values(old)
    q = np.asarray(geometry["fit"]["orthogonal_matrix_row_vector"], dtype=float)
    t = np.asarray(geometry["fit"]["translation"], dtype=float)
    projected = np.array([float(old["X_ABS"]), float(old["Y_ABS"])]) @ q + t
    if not np.allclose(projected, target["projected_s2_numeric_coordinates"], rtol=0, atol=1e-12):
        raise AuditError("Raw legacy coordinates do not reproduce target projection")
    xy = table.values[:, [table.headers.index("X_ABS"), table.headers.index("Y_ABS")]]
    distances = np.linalg.norm(xy - projected, axis=1)
    actual_indices = np.flatnonzero(distances <= radius)
    actual_ids = [int(table.values[i, table.headers.index("PART#")]) for i in actual_indices]
    if set(actual_ids) != {c["s2_within_file_id"] for c in chosen}:
        raise AuditError("Raw S2 coordinates do not reproduce the complete fixed-radius set")
    records = []
    for c in chosen:
        pid = c["s2_within_file_id"]
        hits = np.flatnonzero(table.values[:, table.headers.index("PART#")] == pid)
        if len(hits) != 1:
            raise AuditError("Candidate lacks a unique raw S2 row")
        i = int(hits[0])
        values = dict(zip(table.headers, table.values[i].tolist()))
        if int(table.source_rows[i]) != c["s2_source_row"] or not math.isclose(float(distances[i]), c["distance_source_units"], rel_tol=0, abs_tol=1e-12):
            raise AuditError("Candidate source row or geometric distance disagrees")
        if any(values[k] != v for k, v in c["s2_values"].items()):
            raise AuditError("Candidate geometric metadata differs from raw S2")
        s1 = selected_by_id.get(pid)
        positives = positive_elements(values, s2_elements)
        records.append({"geometry": c, "S2": {"source_row": int(table.source_rows[i]),
            "source_values": values, "source_value_encoding": "Numeric values from the preserved locked-schema raw reader.",
            "top_four": top_four(values, True), "positive_exported_elements": positives,
            "comparison_elements": comparison_values(values)},
            "S1_by_within_release_id": s1,
            "S1_comparison_elements": comparison_values(s1["values"]) if s1 else None,
            "shared_positive_exported_elements_with_legacy_S2": sorted(set(positives) & set(old_row["positive_exported_elements"])),
            "legacy_positive_elements_unavailable_in_S2": sorted(set(old_row["positive_exported_elements"]) - set(s2_elements))})
    observations = {"S2_positive_export_candidate_ids": {
        element: [r["geometry"]["s2_within_file_id"] for r in records if float(r["S2"]["source_values"][element]) > 0]
        for element in ("Ag", "S", "Cl")},
        "S1_matching_candidate_ids": [r["geometry"]["s2_within_file_id"] for r in records if r["S1_by_within_release_id"]],
        "same_id_tabular_comparisons": [],
        "interpretation": "Descriptive exported-field consistency after the geometric query; no chemical selection, detection-probability estimate or confirmed particle identity."}
    for r in records:
        if r["S1_by_within_release_id"]:
            for element in ("Sn", "Cu", "Cd", "Ni"):
                observations["same_id_tabular_comparisons"].append({"particle_id": r["geometry"]["s2_within_file_id"],
                    "element": element, "S2_source_value": r["S2"]["source_values"][element],
                    "S1_source_value": r["S1_by_within_release_id"]["values"][element],
                    "common_acquisition_or_analytical_basis_confirmed": False})
    return {"audit": "004-candidate-dossier", "status": "conditional_candidate_comparison",
        "selection": {"basis": "Every candidate inside the completed geometry result's fixed radius, in its original geometry order.",
                      "candidate_count": len(records), "fixed_radius_source_units": radius,
                      "geometry_selected_ids": [r["geometry"]["s2_within_file_id"] for r in records],
                      "chemistry_used_in_selection_or_ordering": False,
                      "raw_coordinates_reproduce_complete_radius_set": True,
                      "raw_s1_ids_match_geometry_exclusion_set": True},
        "source_titles": {"S1": s1_title, "S2": table.title},
        "element_column_availability": {"comparison_universe": universe, **availability},
        "legacy_target": old_row, "candidates": records, "descriptive_comparison": observations,
        "limitations": LIMITATIONS}


def render_summary(dossier: dict) -> str:
    lines = ["# Audit 004: geometry-selected candidate dossier", "",
        "The fixed geometric neighborhood is reproduced from raw source coordinates. Chemical fields below were read after the candidate list was fixed; they do not select or reorder candidates.", "",
        "| Geometric rank | S2 ID | Distance, source units | Positive S2 top-four entries (export values) | Matching S1 label |",
        "|---:|---:|---:|---|---|"]
    for row in dossier["candidates"]:
        c, s1 = row["geometry"], row["S1_by_within_release_id"]
        top = "; ".join(f"{v['element']} {float(v['source_value']):.6g}" for v in row["S2"]["top_four"] if v["positive_export_value"])
        label = s1["values"]["VERIFIED_CLASS"] if s1 else "No S1 row"
        lines.append(f"| {c['nearest_rank']} | {c['s2_within_file_id']} | {c['distance_source_units']:.9g} | {top} | {label} |")
    old = dossier["legacy_target"]
    lines += ["", f"Legacy target: `{old['file']}` / `{old['worksheet']}` / ID {old['particle_id']} / Excel row {old['source_row']}. Its full decoded row exactly matches the manifest-verified Audit 003 extraction.", "",
        "Legacy positive top-four entries: " + "; ".join(f"{v['element']} {float(v['source_value']):.6g}" for v in old["top_four"] if v["positive_export_value"]) + ".",
        "", "These are exported element assignments with positive numeric values, not independently confirmed detections. Zero-tied top-four placeholders, if any, are omitted from this display and retained in JSON.", "",
        "## Descriptive comparison after the geometric query", ""]
    for element, ids in dossier["descriptive_comparison"]["S2_positive_export_candidate_ids"].items():
        lines.append(f"- Positive exported S2 {element}: " + (", ".join(map(str, ids)) if ids else "none") + ".")
    lines += ["", "The shared exported Ag/S pattern is conditional corroboration for a candidate if those element assignments are valid. It does not authenticate a physical correspondence or retroactively change the geometric neighborhood.", ""]
    for c in dossier["descriptive_comparison"]["same_id_tabular_comparisons"]:
        if c["S2_source_value"] != c["S1_source_value"]:
            lines.append(f"- ID {c['particle_id']}, {c['element']}: S2 source value {c['S2_source_value']:.9g}; S1 source value {c['S1_source_value']:.9g}.")
    lines += ["", "These same-ID numerical disagreements do not establish a common acquisition, analytical basis or true elemental absence. In particular, a positive S2 Sn entry cannot silently be replaced by an S1 zero.",
        "", "## Interpretation limits", "",
        "The tables provide a conditional compositional comparison. Shared exported elements can support consistency with a candidate, while similar neighboring records can preserve ambiguity. They cannot authenticate a physical match without acquisition images, spectra and registration provenance. S2 does not report Hg, Pd or O; its missing Hg field cannot confirm or exclude the Hg–Ag label in an S1 row.", "",
        "The S1 association is by within-release PART# only. The acquisition that supplied its composition remains unverified. No raw-spectrum fit, material-source attribution or identity claim is made.", "",
        "Full source rows, column availability, source titles and all limitations are in `dossier.json`. `manifest.json` records source, geometry, parent-result and code hashes. No workbook was modified.", "",
        "## Units and reproducibility", "",
        "Distances retain source coordinate units. Legacy coordinates are labelled mm; S2 coordinates have no released units row. S1 reports nonoxygen-normalized %k-ratio with oxygen separate. Legacy elemental columns are labelled %(k). S2 numerical compositions are preserved without assuming an identical analytical basis. Values above are rounded for display; JSON retains reader precision.", "",
        "Run from the repository root with a completed geometry directory and a fresh output directory:", "", "```sh",
        "python research/audit004_candidate_dossier.py --geometry-run results/audit-004/geometry-run --output runs/candidate-dossier-reproduction",
        "```", "", "Use the actual geometry directory recorded in the manifest if its location differs. Default source directories are shown by `--help`.", ""]
    return "\n".join(lines)


def run(sources: Path, legacy_sources: Path, geometry_run: Path, output: Path) -> dict:
    sources, legacy_sources, geometry_run = sources.resolve(), legacy_sources.resolve(), geometry_run.resolve()
    output = output.absolute()
    if output.exists() or output.is_symlink():
        raise AuditError("Output exists; choose a fresh dossier directory")
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    initial_code = code_state()
    lock, specs, old_spec, old_records, selected, geometry, source_state = source_and_parent_checks(sources, legacy_sources, geometry_run)
    title, s1 = read_s1(sources / specs["S1"]["name"], specs["S1"])
    if sorted(int(r["values"]["PART#"]) for r in s1) != sorted(r["particle_id"] for r in selected["records"]):
        raise AuditError("Fresh S1 read disagrees with parent selected61 identifiers")
    old, schema = read_legacy_target(legacy_sources / old_spec["name"], old_spec, geometry["target_neighborhood"], old_records)
    s2 = read_s2(sources / specs["S2"]["name"], specs["S2"])
    dossier = build_dossier(s2, title, s1, geometry, old, schema)
    if source_and_parent_checks(sources, legacy_sources, geometry_run)[-1] != source_state or code_state() != initial_code:
        raise AuditError("A source, parent result or code changed during the dossier run")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".candidate-dossier-004-", dir=output.parent))
    try:
        write_json(stage / "dossier.json", dossier)
        with (stage / "README.md").open("x", encoding="utf-8") as f:
            f.write(render_summary(dossier))
        outputs = {p.name: fingerprint(p) for p in stage.iterdir()}
        manifest = {"status": "complete", "audit": "004-candidate-dossier", "started_utc": started,
            "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "sources": source_state,
            "geometry_directory": str(geometry_run.relative_to(ROOT)) if geometry_run.is_relative_to(ROOT) else str(geometry_run),
            "code_sha256": initial_code, "outputs": outputs, "command": sys.argv,
            "runtime": {"python": platform.python_version(), **{n: importlib.metadata.version(n) for n in ("numpy", "lxml", "openpyxl")}},
            "cache_used_for_source_rows": False, "formulas_executed": False,
            "chemistry_used_in_geometry_selection": False,
            "manifest_note": "Written last before atomic no-replace publication; does not hash itself."}
        write_json(stage / "manifest.json", manifest)
        publish_noreplace(stage, output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {"output": str(output), "candidate_count": dossier["selection"]["candidate_count"],
            "candidate_ids_in_geometric_order": dossier["selection"]["geometry_selected_ids"],
            "manifest_sha256": sha256_file(output / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=ROOT.parent / "cooper_tie_audit/sources")
    parser.add_argument("--legacy-sources", type=Path, default=ROOT / "runs/recovery-003")
    parser.add_argument("--geometry-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.sources, args.legacy_sources, args.geometry_run, args.output), indent=2))
        return 0
    except (AuditError, legacy.AuditError, OSError, ValueError, KeyError) as exc:
        print(f"Candidate dossier failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
