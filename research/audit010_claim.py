"""Locate Patterson's civil case and McCoy's criminal filing in locked court records."""

import argparse
import csv
import hashlib
import io
import json
import re
import tempfile
from pathlib import Path
from zipfile import ZipFile

from audit007_records import cache_volume, reading_copy
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


REGISTER = ROOT / "results/audit-010/sources.json"
CIVIL_FIELDS = (
    "CIRCUIT DISTRICT OFFICE DOCKET FILEDATE JURIS NOS ORIGIN DEMANDED "
    "CASENAME TERMDATE DISP PROCPROG NOJ AMTREC JUDGMENT TAPEYEAR"
).split()


def only(rows, description):
    if len(rows) != 1:
        raise AuditError(f"Expected one {description}, found {len(rows)}")
    return rows[0]


def civil_index(path):
    surnames = []
    reported_date = []
    utah_1973 = 0
    with ZipFile(path) as archive, archive.open("Civil 1970 to 1987.txt") as raw:
        with io.TextIOWrapper(raw, encoding="latin-1", newline="") as stream:
            reader = csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
            header = next(reader)
            district = header.index("DISTRICT")
            for row in reader:
                if row[district] != "88":
                    continue
                case = dict(zip(header, row, strict=True))
                if not case["FILEDATE"].endswith("/1973"):
                    continue
                utah_1973 += 1
                if case["FILEDATE"] == "05/21/1973":
                    reported_date.append(case["DOCKET"])
                if re.search(r"\bPAT{1,2}ERSON\b", case["CASENAME"]):
                    surnames.append({"line": reader.line_num, **{k: case[k] for k in CIVIL_FIELDS}})
            count = reader.line_num - 1
    candidate = only([r for r in surnames if r["CASENAME"] == "PATTERSON V USA"], "Utah caption match")
    return candidate, {
        "data_rows": count, "utah_rows_filed_1973": utah_1973,
        "utah_1973_paterson_or_patterson": surnames,
        "utah_dockets_filed_on_reported_may_21": sorted(reported_date),
    }


def civil_tape(path, key, termination):
    # The filing and pending layouts place the caption two bytes later than the closing layout.
    start = 37 if termination else 39
    matches = []
    number = 0
    with path.open("rb") as stream:
        for number, row in enumerate(stream, 1):
            if len(row) != 107 or not row.endswith(b"\r\n"):
                raise AuditError(f"Wrong record width or delimiter at {path.name}:{number}")
            if not row.startswith(key):
                continue
            data = row[:-2].decode("ascii")
            fields = {
                "line": number, "raw_record": data, "key": data[:12],
                "filing_date_mmddyy": data[12:18], "jurisdiction": data[18],
                "nature_of_suit_raw": data[19:22], "caption": data[start:start + 40].strip(),
                "amount_demanded_raw": data[start - 4:start],
            }
            if termination:
                fields.update({
                    "closed_mmddyy": data[77:83], "procedural_progress": data[83],
                    "disposition": data[84], "nature_of_judgment": data[85],
                    "party_favored": data[86],
                })
            matches.append(fields)
    return {"data_rows": number, "record": only(matches, f"full key in {path.name}")}


def criminal_filing(path):
    key = {
        "Control Key District": "1088", "Control Key Office": "2",
        "Control Key Docket Number Year": "72", "Control Key Docket Number Number": "00033",
        "Defendant Number": "01",
    }
    selected = []
    with path.open(encoding="ascii", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="|")
        for row in reader:
            if all(row[field] == value for field, value in key.items()):
                selected.append({
                    "line": reader.line_num, **key, "Defendant Name": row["Defendant Name"].strip(),
                    "Date Case Filed": row["Date Case Filed"], "Major Offense Code": row["Major Offense Code"],
                })
        return {"data_rows": reader.line_num - 1, "record": only(selected, "criminal defendant")}


def court_records(paths):
    candidate, index = civil_index(paths["civil"])
    year = candidate["DOCKET"][:2]
    sequence = int(candidate["DOCKET"][2:])
    if sequence > 9999:
        raise AuditError("Case sequence exceeds the historical six-character docket field")
    court = candidate["CIRCUIT"] + candidate["DISTRICT"] + candidate["OFFICE"]
    key = f"{court}1{year}{sequence:04d}".encode("ascii")
    tapes = {
        name: civil_tape(paths[name], key, termination=(name == "terminations"))
        for name in ("filings", "pending", "terminations")
    }
    if any(t["record"]["caption"] != candidate["CASENAME"] for t in tapes.values()):
        raise AuditError("The caption differs between the FJC index and the court records")
    return {
        "fjc_civil": index, "selected_civil_tsv_line": candidate["line"],
        "nara_civil": tapes, "nara_criminal_filing": criminal_filing(paths["criminal"]),
    }


def run(cache, output):
    if output.exists() or output.is_symlink():
        raise AuditError(f"Output already exists: {output}")
    raw = REGISTER.read_bytes()
    spec = json.loads(raw)
    cache.mkdir(parents=True, exist_ok=True)
    paths = {name: cache_volume(cache, item) for name, item in spec["inputs"].items()}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".audit010-") as tmp:
        staging = Path(tmp) / "record-run"
        staging.mkdir()
        records = staging / "court-records.json"
        write_json(records, court_records(paths))
        pages = reading_copy(staging / "source-pages.pdf", spec["reading_pages"], paths)
        for name, path in paths.items():
            verify_file(path, spec["inputs"][name])
        write_json(staging / "manifest.json", {
            "status": "complete", "source_register_sha256": hashlib.sha256(raw).hexdigest(),
            "court_records_sha256": sha256_file(records), "reading_copy": pages,
        })
        publish_noreplace(staging, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        run(args.cache, args.output)
    except (AuditError, OSError) as error:
        parser.exit(1, f"{error}\n")
