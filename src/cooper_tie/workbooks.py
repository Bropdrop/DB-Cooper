"""Value-only workbook readers with explicit schema and numerical checks."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import posixpath
import zipfile

from lxml import etree
import numpy as np
import openpyxl

from .sources import AuditError, verify_file

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
DOC_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
ELEMENT_Z = {"F":9,"Na":11,"Mg":12,"Al":13,"Si":14,"P":15,"S":16,"Cl":17,"K":19,"Ca":20,"Ti":22,"V":23,"Cr":24,"Mn":25,"Fe":26,"Co":27,"Ni":28,"Cu":29,"Zn":30,"Sr":38,"Zr":40,"Ag":47,"Cd":48,"Sn":50,"Sb":51,"Ba":56,"Ce":58,"W":74,"Au":79,"Pb":82,"Bi":83,"Th":90,"U":92}


@dataclass
class S2Data:
    headers: list[str]
    values: np.ndarray
    source_rows: np.ndarray
    title: str


def xml_root(data: bytes):
    return etree.fromstring(data, parser=etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False))


def validate_headers(actual: list, expected: list) -> None:
    if actual != expected or len(set(actual)) != len(actual):
        raise AuditError("Workbook header sequence does not match the locked schema")


def column_index(address: str) -> int:
    letters = "".join(c for c in address if "A" <= c <= "Z")
    digits = address[len(letters):]
    if not letters or not digits.isdigit() or int(digits) < 1:
        raise AuditError("Invalid worksheet cell address")
    value = 0
    for c in letters:
        value = value * 26 + ord(c) - 64
    return value - 1


def validate_s2(a: np.ndarray, headers: list[str], expected_rows: int) -> None:
    if a.shape != (expected_rows, len(headers)) or not np.isfinite(a).all():
        raise AuditError("Unexpected row count, shape, or nonfinite numeric value")
    ix = {name: i for i, name in enumerate(headers)}
    integer_fields = ["PART#", "FIELD#", "MAGFIELD#", "PSEM_CLASS", "FIRST_ELEM", "SECOND_ELEM", "THIRD_ELEM", "FOURTH_ELEM", "COUNTS", "TYPE(4ET)#"]
    for name in integer_fields:
        v = a[:, ix[name]]
        if np.any(v != np.floor(v)) or np.any(np.abs(v) > 2**53 - 1):
            raise AuditError(f"Nonintegral or unsafe integer field: {name}")
    ids = a[:, ix["PART#"]].astype(np.int64)
    if not np.array_equal(ids, np.arange(1, expected_rows + 1, dtype=np.int64)):
        raise AuditError("Particle IDs must be unique and ordered exactly 1 through the locked row count")
    elem = headers[31:]
    if elem != list(ELEMENT_Z):
        raise AuditError("Unexpected elemental column sequence")
    e = a[:, 31:]
    if np.any(e < 0) or not np.allclose(e.sum(axis=1), 100, rtol=0, atol=1e-8):
        raise AuditError("Element rows must be nonnegative and sum to 100 on the source scale")
    top = a[:, 20:24].astype(np.int64)
    values = a[:, 24:28]
    if not np.allclose(values, np.sort(e, axis=1)[:, -4:][:, ::-1], rtol=0, atol=1e-8):
        raise AuditError("Reported top-four values do not match the four largest elemental values")
    z_to_column = {z: ix[element] for element, z in ELEMENT_Z.items()}
    if not np.isin(top, list(z_to_column)).all():
        raise AuditError("Unknown atomic number in top-four metadata")
    if np.any(np.diff(np.sort(top, axis=1), axis=1) == 0):
        raise AuditError("Repeated element in a top-four record")
    for k in range(4):
        selected = np.array([z_to_column[int(z)] for z in top[:, k]])
        if not np.allclose(a[np.arange(len(a)), selected], values[:, k], rtol=0, atol=1e-8):
            raise AuditError("Top-four element identities disagree with their values")
    if not np.all(a[:, ix["LIVE_TIME"]] == 0.4):
        raise AuditError("Unexpected acquisition time in locked export")


def read_s2(path: Path, spec: dict) -> S2Data:
    verify_file(path, spec)  # Must succeed before archive/XML parsing.
    expected = spec["schema"]
    headers = [None] * len(expected["headers"])
    a = np.full((expected["records"], len(headers)), np.nan)
    source_rows = np.zeros(expected["records"], dtype=np.int64)
    title = None
    n = 0
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if (len(entries) > 100 or len({x.filename for x in entries}) != len(entries) or
                sum(x.file_size for x in entries) > spec["max_uncompressed_bytes"]):
            raise AuditError("Unexpected or oversized workbook container")
        workbook = xml_root(archive.read("xl/workbook.xml"))
        sheets = workbook.find(NS + "sheets")
        if sheets is None or len(sheets) != 1 or sheets[0].get("name") != expected["worksheet"]:
            raise AuditError("Unexpected workbook worksheet")
        relation = sheets[0].get(DOC_REL + "id")
        relationships = xml_root(archive.read("xl/_rels/workbook.xml.rels"))
        targets = [x for x in relationships if x.get("Id") == relation]
        if len(targets) != 1 or targets[0].get("TargetMode") == "External":
            raise AuditError("Invalid worksheet relationship")
        target = targets[0].get("Target", "")
        member = posixpath.normpath(target.lstrip("/") if target.startswith("/") else "xl/" + target)
        if not member.startswith("xl/worksheets/") or ".." in PurePosixPath(member).parts:
            raise AuditError("Unexpected worksheet archive path")
        if archive.getinfo("xl/sharedStrings.xml").file_size > 8 * 1024 * 1024:
            raise AuditError("Oversized shared-string table")
        strings = ["".join(x.itertext()) for x in xml_root(archive.read("xl/sharedStrings.xml"))]
        with archive.open(member) as stream:
            for _, row in etree.iterparse(stream, events=("end",), tag=NS + "row", resolve_entities=False, no_network=True, load_dtd=False):
                row_number = int(row.get("r"))
                values = {}
                for cell in row:
                    if cell.tag != NS + "c":
                        continue
                    col = column_index(cell.get("r", ""))
                    if col >= len(headers) or col in values:
                        raise AuditError("Duplicate cell or unexpected column")
                    if cell.find(NS + "f") is not None:
                        raise AuditError("Formula encountered in value-only source")
                    v = cell.find(NS + "v")
                    if v is None or v.text is None:
                        continue
                    cell_type = cell.get("t", "n")
                    if cell_type not in {"s", "n"}:
                        raise AuditError("Unsupported source cell type")
                    values[col] = strings[int(v.text)] if cell_type == "s" else float(v.text)
                if row_number == 1:
                    title = values.get(0)
                elif row_number == expected["header_row"]:
                    for col, value in values.items():
                        headers[col] = value
                    validate_headers(headers, expected["headers"])
                elif row_number > expected["header_row"] and values:
                    if n >= len(a) or row_number != expected["header_row"] + 1 + n:
                        raise AuditError("Unexpected worksheet row sequence")
                    if any(not isinstance(v, float) for v in values.values()):
                        raise AuditError("Nonnumeric data in numeric table")
                    for col, value in values.items():
                        a[n, col] = value
                    source_rows[n] = row_number
                    n += 1
                row.clear()
                while row.getprevious() is not None:
                    del row.getparent()[0]
    if title != expected["title"] or n != expected["records"]:
        raise AuditError("Source title or record count differs from locked schema")
    validate_headers(headers, expected["headers"])
    validate_s2(a, headers, expected["records"])
    verify_file(path, spec)  # Detect an input changing during the read.
    return S2Data(headers, a, source_rows, title)


def read_s1(path: Path, spec: dict) -> tuple[str, list[dict]]:
    verify_file(path, spec)
    expected = spec["schema"]
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=False, keep_links=False)
    try:
        if workbook.sheetnames != [expected["worksheet"]]:
            raise AuditError("Unexpected S1 worksheet")
        sheet = workbook[expected["worksheet"]]
        title = sheet["A1"].value
        header = list(next(sheet.iter_rows(min_row=3, max_row=3, values_only=True)))
        validate_headers(header, expected["headers"])
        if title != expected["title"]:
            raise AuditError("S1 title or unit statement changed")
        records = []
        for row in sheet.iter_rows(min_row=4):
            if not any(c.value is not None for c in row):
                continue
            if any(c.data_type == "f" for c in row):
                raise AuditError("Formula encountered in S1")
            values = dict(zip(header, [c.value for c in row]))
            numeric_names = ["PART#"] + header[3:]
            numbers = np.array([values[x] for x in numeric_names], dtype=float)
            if not np.isfinite(numbers).all() or np.any(numbers < 0):
                raise AuditError("Invalid S1 numeric value")
            pid = values["PART#"]
            if isinstance(pid, bool) or pid != int(pid) or not 1 <= pid <= 2**53 - 1:
                raise AuditError("Invalid S1 particle ID")
            if not all(isinstance(values[x], str) and values[x] for x in header[1:3]):
                raise AuditError("Invalid S1 class label")
            if abs(sum(values[x] for x in header[4:]) - 100) > 1e-8:
                raise AuditError("S1 nonoxygen values do not sum to 100")
            records.append({"source_row": row[0].row, "values": values})
        if len(records) != expected["records"] or len({r["values"]["PART#"] for r in records}) != len(records):
            raise AuditError("S1 record count or ID uniqueness failed")
        if [r["source_row"] for r in records] != list(range(4, 4 + expected["records"])):
            raise AuditError("Unexpected S1 row locations")
    finally:
        workbook.close()
    verify_file(path, spec)
    return title, records
