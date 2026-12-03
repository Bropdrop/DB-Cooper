"""Audit the recovered 2016 summary exports, without cross-year particle joins.

Only the two summary workbooks contribute observations. The two rearranged
series workbooks contribute byte identities and worksheet inventories only.
"""
from __future__ import annotations

import argparse
from collections import Counter
import ctypes
import datetime as dt
import errno
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path, PureWindowsPath
import posixpath
import re
import shutil
import sys
import tempfile
import zipfile

from lxml import etree
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
META = ["PART#", "FIELD#", "MAGFIELD#", "X_ABS", "Y_ABS", "X_CG", "Y_CG",
        "X_FERET", "Y_FERET", "DAVE", "DMAX", "DMIN", "DPERP", "ASPECT",
        "AREA", "PERIMETER", "ORIENTATION", "MAG", "MAG_INDEX", "ACTION",
        "VIDEO", "LIVE_TIME", "DENSITY", "PSEM_CLASS", "FIRST_ELEM",
        "SECOND_ELEM", "THIRD_ELEM", "FOURTH_ELEM", "FIRST_PCT", "SECOND_PCT",
        "THIRD_PCT", "FOURTH_PCT", "FIT_QUAL", "COUNTS"]
ELEMENTS = set("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split())
LIMITATIONS = [
    "Recovered public mirror bytes; original-host byte identity is not authenticated.",
    "Legacy 2016 exports only. No identifiers are joined to the 2024 tables.",
    "Counts describe exported rows and selection criteria, not confirmed elemental detections or physical identifications.",
    "An absent elemental column is unavailable, not a zero concentration or a negative detection.",
    "Class labels and unit strings are retained from the exports; they do not supply the 2024 numeric class codebook.",
    "The derivative 500/600 series workbooks are inventoried, not added to particle counts.",
    "No channel spectra or original HDZ/PXZ files were recovered in these workbooks.",
]


class AuditError(RuntimeError):
    pass


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def verify_file(path: Path, spec: dict) -> dict:
    if path.is_symlink() or not path.is_file():
        raise AuditError(f"Input must be a regular nonsymlink file: {path.name}")
    if path.stat().st_size != spec["bytes"] or digest(path) != spec["sha256"]:
        raise AuditError(f"Pinned byte identity failed: {path.name}")
    return {k: spec[k] for k in ["name", "url", "bytes", "sha256", "role", "analyze"]}


def load_lock(path: Path) -> dict:
    lock = json.loads(path.read_text(encoding="utf-8"))
    sources = lock.get("sources", [])
    expected = {"ma-16-550-summary01.xlsx", "ma-16-550-summary02.xlsx",
                "mccrone500-series.xlsx", "mccrone-600-series.xlsx"}
    if (lock.get("lock_version") != 1 or len(sources) != 4 or
            {s["name"] for s in sources} != expected):
        raise AuditError("Unexpected legacy source lock")
    for spec in sources:
        if (not isinstance(spec["bytes"], int) or spec["bytes"] <= 0 or
                not re.fullmatch(r"[0-9a-f]{64}", spec["sha256"])):
            raise AuditError("Invalid source byte pin")
        should_analyze = spec["name"].startswith("ma-16-550-summary")
        if spec["analyze"] is not should_analyze:
            raise AuditError("Derivative workbooks cannot contribute particle counts")
        for sheet in spec.get("particle_sheets", []):
            h = sheet["headers"]
            if h[:len(META)] != META or len(set(h)) != len(h):
                raise AuditError("Foreign legacy metadata header")
            if not len(h) == len(sheet["units"]) == len(sheet["types"]):
                raise AuditError("Incomplete locked metadata rows")
            canonical = [x.capitalize() for x in h[len(META):] if x != "COMP_HASH"]
            if not set(canonical) <= ELEMENTS or len(set(canonical)) != len(canonical):
                raise AuditError("Foreign or duplicated elemental header")
            if [sheet[k] for k in ["header_row", "units_row", "types_row", "first_data_row"]] != [3, 4, 5, 6]:
                raise AuditError("Unsupported legacy row layout")
            if PureWindowsPath(sheet["hdz_basename"]).name != sheet["hdz_basename"]:
                raise AuditError("Only an HDZ basename may appear in the lock")
    return lock


def xml(data: bytes):
    return etree.fromstring(data, parser=etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False))


def workbook_members(archive: zipfile.ZipFile, spec: dict) -> list[dict]:
    entries = archive.infolist()
    if (len(entries) > 100 or len({x.filename for x in entries}) != len(entries) or
            sum(x.file_size for x in entries) > spec["max_uncompressed_bytes"]):
        raise AuditError("Unexpected legacy workbook container")
    relations = {r.get("Id"): r for r in xml(archive.read("xl/_rels/workbook.xml.rels"))}
    sheets = xml(archive.read("xl/workbook.xml")).find(NS + "sheets")
    if sheets is None or [s.get("name") for s in sheets] != spec["worksheet_names"]:
        raise AuditError("Unexpected worksheet inventory")
    result = []
    for sheet in sheets:
        relation = relations[sheet.get(REL + "id")]
        if relation.get("TargetMode") == "External":
            raise AuditError("External worksheet relationship")
        target = relation.get("Target", "")
        member = posixpath.normpath(target.lstrip("/") if target.startswith("/") else "xl/" + target)
        if not member.startswith("xl/worksheets/") or ".." in member.split("/"):
            raise AuditError("Unexpected worksheet member")
        dimension = None
        with archive.open(member) as stream:
            for _, node in etree.iterparse(stream, events=("end",), tag=(NS + "dimension", NS + "sheetData"), resolve_entities=False, no_network=True, load_dtd=False):
                if node.tag == NS + "dimension":
                    dimension = node.get("ref")
                break
        result.append({"name": sheet.get("name"), "member": member,
                       "state": sheet.get("state", "visible"), "declared_dimension": dimension})
    return result


def iter_rows(archive: zipfile.ZipFile, member: str, strings: list[str]):
    """Yield decoded cell text, never execute formulas or infer missing cells."""
    with archive.open(member) as stream:
        for _, row in etree.iterparse(stream, events=("end",), tag=NS + "row", resolve_entities=False, no_network=True, load_dtd=False):
            row_number = int(row.get("r"))
            cells = {}
            for cell in row:
                if cell.tag != NS + "c":
                    continue
                address = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", cell.get("r", ""))
                if address is None or int(address[2]) != row_number:
                    raise AuditError("Invalid cell address or row reference")
                col = 0
                for letter in address[1]:
                    col = col * 26 + ord(letter) - 64
                col -= 1
                if col in cells or cell.find(NS + "f") is not None:
                    raise AuditError("Duplicate cell or formula in particle sheet")
                kind = cell.get("t", "n")
                value = cell.find(NS + "v")
                raw = value.text if value is not None else None
                if kind == "s" and raw is not None:
                    raw = strings[int(raw)]
                elif kind == "inlineStr":
                    inline = cell.find(NS + "is")
                    raw = "".join(inline.itertext()) if inline is not None else None
                elif kind not in {"n", "s"}:
                    raise AuditError("Unsupported particle cell type")
                if raw is not None:
                    cells[col] = raw
            yield row_number, cells
            row.clear()
            while row.getprevious() is not None:
                del row.getparent()[0]


def finite_number(value: str | None, context: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise AuditError(f"Missing or nonnumeric value: {context}") from exc
    if not math.isfinite(number):
        raise AuditError(f"Nonfinite value: {context}")
    return number


def quantiles(values: list[float]) -> dict:
    return dict(zip(["min", "p01", "p50", "p99", "max"],
                    np.quantile(values, [0, .01, .5, .99, 1]).tolist()))


def analyze_sheet(archive, member, strings, schema, filename):
    headers = schema["headers"]
    seen_metadata = set()
    ids, classes = Counter(), Counter()
    live, counts, sums, source_rows = [], [], [], []
    element_names = [h for h in headers[len(META):] if h != "COMP_HASH"]
    element_key = {h.capitalize(): h for h in element_names}
    pair_available = {"Hg", "Ag"} <= element_key.keys()
    both_positive = 0
    positive_by_element = Counter()
    missing_top_columns, unknown_top_symbols = Counter(), Counter()
    missing_cells = Counter()
    blank_class_rows = 0
    blank_top_slots = 0
    rows_with_missing_top_columns = 0
    selected = []
    negative_elements = 0
    zero_sums = 0
    empty_rows = []
    for row_number, cells in iter_rows(archive, member, strings):
        if row_number == 1:
            if cells.get(0) != "Exported" or PureWindowsPath(cells.get(1, "")).name != schema["hdz_basename"]:
                raise AuditError("Unexpected HDZ export basename")
            seen_metadata.add(1)
        elif row_number in {3, 4, 5}:
            key = {3: "headers", 4: "units", 5: "types"}[row_number]
            values = [cells.get(i) for i in range(len(headers))]
            if values != schema[key] or set(cells) != set(range(len(headers))):
                raise AuditError(f"Foreign or incomplete {key} row: {filename}/{schema['name']}")
            seen_metadata.add(row_number)
        elif row_number >= 6:
            if seen_metadata != {1, 3, 4, 5}:
                raise AuditError("Data encountered before complete export metadata")
            if not cells:
                empty_rows.append(row_number)
                continue
            if set(cells) - set(range(len(headers))):
                raise AuditError("Foreign data column")
            missing_cells.update(h for i, h in enumerate(headers) if i not in cells)
            v = dict(zip(headers, [cells.get(i) for i in range(len(headers))]))
            context = f"{filename}/{schema['name']}/{row_number}"
            pid_value = finite_number(v["PART#"], context + "/PART#")
            if not pid_value.is_integer() or not 1 <= pid_value <= 2**53 - 1:
                raise AuditError("Particle ID is fractional, nonpositive or unsafe")
            pid = int(pid_value)
            ids[pid] += 1
            if v["PSEM_CLASS"]:
                classes[v["PSEM_CLASS"]] += 1
            else:
                blank_class_rows += 1
            source_rows.append(row_number)
            live.append(finite_number(v["LIVE_TIME"], context + "/LIVE_TIME"))
            counts.append(finite_number(v["COUNTS"], context + "/COUNTS"))
            elements = {h.capitalize(): finite_number(v[h], context + "/" + h) for h in element_names}
            positive_by_element.update(e for e in ["Hg", "Ag", "Pd"] if e in elements and elements[e] > 0)
            negative_elements += sum(x < 0 for x in elements.values())
            nonoxygen = sum(x for h, x in elements.items() if h != "O")
            sums.append(nonoxygen)
            zero_sums += nonoxygen == 0
            positive = None
            if pair_available:
                positive = elements["Hg"] > 0 and elements["Ag"] > 0
                both_positive += positive
            # Empty third/fourth slots occur when fewer symbols were exported.
            # Preserve those blanks; do not invent an element or numeric zero.
            top_four = [v[h].strip().capitalize() for h in META[24:28] if v[h] and v[h].strip()]
            blank_top_slots += 4 - len(top_four)
            missing = [e for e in top_four if e in ELEMENTS and e not in element_key]
            missing_top_columns.update(missing)
            unknown_top_symbols.update(e for e in top_four if e not in ELEMENTS)
            rows_with_missing_top_columns += bool(missing)
            if {"Hg", "Ag"} <= set(top_four):
                selected.append({"file": filename, "worksheet": schema["name"],
                                 "particle_id": pid, "source_row": row_number,
                                 "both_exported_values_positive": positive,
                                 "pair_source_values": {e: elements.get(e) for e in ["Hg", "Ag"]},
                                 "source_values": v})
    if seen_metadata != {1, 3, 4, 5} or not source_rows:
        raise AuditError("Missing metadata or empty particle sheet")
    duplicate_ids = [{"particle_id": pid, "rows": n} for pid, n in sorted(ids.items()) if n > 1]
    missing_pair_columns = [e for e in ["Hg", "Ag"] if e not in element_key]
    summary = {
        "worksheet": schema["name"], "hdz_basename": schema["hdz_basename"],
        "header_row": 3, "units_row": 4, "types_row": 5, "first_data_row": 6,
        "observed_particle_rows": len(source_rows), "source_row_range": [min(source_rows), max(source_rows)],
        "empty_rows_after_metadata": empty_rows, "headers": headers,
        "missing_cells_by_column": dict(sorted(missing_cells.items())),
        "units": dict(zip(headers, schema["units"])), "declared_types": dict(zip(headers, schema["types"])),
        "ids": {"unique_count": len(ids), "all_unique": not duplicate_ids, "min": min(ids), "max": max(ids),
                "duplicates": duplicate_ids, "missing_within_min_max": max(ids) - min(ids) + 1 - len(ids)},
        "textual_class_counts": dict(sorted(classes.items())),
        "blank_class_label_rows": blank_class_rows,
        "live_time_source_seconds": {"quantiles": quantiles(live), "nonpositive_rows": sum(x <= 0 for x in live)},
        "COUNTS_source_values": {"quantiles": quantiles(counts), "fractional_rows": sum(not x.is_integer() for x in counts),
                                 "integer_rows": sum(x.is_integer() for x in counts), "negative_rows": sum(x < 0 for x in counts)},
        "element_column_presence": {e: e in element_key for e in ["O", "Hg", "Ag", "Pd"]},
        "element_positive_export_rows": {e: positive_by_element[e] if e in element_key else None for e in ["Hg", "Ag", "Pd"]},
        "top_four_column_consistency": {"rows_with_a_symbol_missing_its_element_column": rows_with_missing_top_columns,
                                        "blank_symbol_slots": blank_top_slots,
                                        "missing_element_column_occurrences": dict(sorted(missing_top_columns.items())),
                                        "unrecognized_symbol_occurrences": dict(sorted(unknown_top_symbols.items()))},
        "nonoxygen_sum_check": {"definition": "Arithmetic sum of exported elemental columns other than O; no renormalization performed.",
                                "tolerance": 1e-8, "quantiles": quantiles(sums),
                                "rows_not_within_tolerance_of_100": sum(abs(x - 100) > 1e-8 for x in sums),
                                "zero_sum_rows": zero_sums, "negative_element_cells": negative_elements},
        "Hg_Ag_export_criteria": {"both_positive_available": pair_available, "both_positive_missing_columns": missing_pair_columns,
                                  "both_positive_rows": both_positive if pair_available else None,
                                  "top_four_available": True, "both_in_top_four_rows": len(selected)},
    }
    return summary, selected


def inspect_workbook(path: Path, spec: dict):
    verify_file(path, spec)  # Required before any ZIP or XML parser is invoked.
    analyses, selected = [], []
    with zipfile.ZipFile(path) as archive:
        members = workbook_members(archive, spec)
        inventory = {"file": spec["name"], "role": spec["role"], "analyzed": spec["analyze"],
                     "worksheets": [{k: v for k, v in s.items() if k != "member"} for s in members]}
        if spec["analyze"]:
            if archive.getinfo("xl/sharedStrings.xml").file_size > 8 * 1024 * 1024:
                raise AuditError("Oversized shared-string table")
            strings = ["".join(s.itertext()) for s in xml(archive.read("xl/sharedStrings.xml"))]
            mapping = {s["name"]: s["member"] for s in members}
            if [s["name"] for s in members if s["name"] != "SUMMARY"] != [s["name"] for s in spec["particle_sheets"]]:
                raise AuditError("Incomplete locked particle-sheet set")
            for schema in spec["particle_sheets"]:
                result, rows = analyze_sheet(archive, mapping[schema["name"]], strings, schema, spec["name"])
                analyses.append(result)
                selected.extend(rows)
    verify_file(path, spec)
    return inventory, analyses, selected


def write_json(path: Path, value) -> None:
    payload = json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())


def publish_new(staging: Path, target: Path) -> None:
    if target.exists() or target.is_symlink():
        raise AuditError("Output already exists; refusing replacement")
    if not sys.platform.startswith("linux"):
        raise AuditError("Atomic no-replace publication requires Linux renameat2")
    libc = ctypes.CDLL(None, use_errno=True)
    rename = getattr(libc, "renameat2", None)
    if rename is None:
        raise AuditError("Linux renameat2 is unavailable")
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    if rename(-100, os.fsencode(staging), -100, os.fsencode(target), 1):
        code = ctypes.get_errno()
        if code in {errno.EEXIST, errno.ENOTEMPTY}:
            raise AuditError("Output appeared during execution; refusing replacement")
        raise OSError(code, os.strerror(code))


def run(source_dir: Path, output: Path, lock_path: Path) -> dict:
    lock = load_lock(lock_path)
    if output.exists() or output.is_symlink():
        raise AuditError("Output already exists; choose a new run directory")
    code_paths = [Path(__file__).resolve(), ROOT / "tests/test_legacy003.py"]
    before_code = {str(p.relative_to(ROOT)): digest(p) for p in code_paths}
    before_lock = digest(lock_path)
    sources = [verify_file(source_dir / s["name"], s) for s in lock["sources"]]
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    files, inventory, selected = [], [], []
    for spec in lock["sources"]:
        entry, sheets, rows = inspect_workbook(source_dir / spec["name"], spec)
        inventory.append(entry)
        if spec["analyze"]:
            files.append({"file": spec["name"], "observed_particle_rows": sum(s["observed_particle_rows"] for s in sheets),
                          "particle_sheets": sheets})
            selected.extend(rows)
    if ([verify_file(source_dir / s["name"], s) for s in lock["sources"]] != sources or
            digest(lock_path) != before_lock or {str(p.relative_to(ROOT)): digest(p) for p in code_paths} != before_code):
        raise AuditError("Source, lock or analysis code changed during execution")
    all_sheets = [s for f in files for s in f["particle_sheets"]]
    coverage = {e: {"sheets_with_column": sum(s["element_column_presence"][e] for s in all_sheets),
                    "rows_on_sheets_with_column": sum(s["observed_particle_rows"] for s in all_sheets if s["element_column_presence"][e])}
                for e in ["O", "Hg", "Ag", "Pd"]}
    summary = {"audit": "003-legacy-recovery", "limitations": LIMITATIONS,
               "analyzed_files": len(files), "analyzed_particle_sheets": sum(len(f["particle_sheets"]) for f in files),
               "observed_particle_rows": sum(f["observed_particle_rows"] for f in files),
               "element_column_coverage": coverage, "files": files}
    extracted = {"limitations": LIMITATIONS, "selection_rule": "Both Hg and Ag occur in FIRST_ELEM through FOURTH_ELEM; this criterion is computed independently of whether their elemental columns exist.",
                 "source_value_encoding": "Decoded source cell text; numerical lexemes remain strings.",
                 "identity": "file + worksheet + particle_id + source_row; no cross-year join",
                 "records_count": len(selected), "records": selected}
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".legacy-003-", dir=output.parent))
    try:
        write_json(staging / "summary.json", summary)
        write_json(staging / "hg_ag_top4.json", extracted)
        write_json(staging / "inventory.json", {"limitations": LIMITATIONS, "files": inventory})
        outputs = {p.name: {"bytes": p.stat().st_size, "sha256": digest(p)} for p in sorted(staging.iterdir())}
        manifest = {"status": "complete", "audit": "003-legacy-recovery", "started_utc": started,
                    "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "sources": sources,
                    "source_lock_sha256": before_lock, "code_sha256": before_code, "outputs": outputs,
                    "provenance_status": lock["provenance_status"], "cross_year_join_performed": False,
                    "formulas_executed": False, "cache_used": False,
                    "runtime": {"python": sys.version.split()[0], "numpy": importlib.metadata.version("numpy"),
                                "lxml": importlib.metadata.version("lxml")},
                    "manifest_note": "Written last before atomic publication; not included in its own output hash list."}
        write_json(staging / "manifest.json", manifest)
        publish_new(staging, output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return {"observed_particle_rows": summary["observed_particle_rows"], "particle_sheets": summary["analyzed_particle_sheets"],
            "Hg_Ag_top_four_rows": len(selected), "manifest_sha256": digest(output / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lock", type=Path, default=ROOT / "data/legacy/source_lock.json")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.sources, args.output, args.lock), indent=2))
        return 0
    except (AuditError, OSError, ValueError, KeyError) as exc:
        print(f"Legacy audit failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
