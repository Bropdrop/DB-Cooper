"""Rebuild the Utah parachute case locators and court reading copy from locked public records."""

import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import tempfile
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

from audit007_records import cache_volume, reading_copy
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


REGISTER = ROOT / "results" / "audit-009" / "sources.json"
APPEAL_FIELDS = "CIRCUIT DOCKET DKTDATE APPELLAN APPELLEE DCIRC DDIST DOFFICE DDOCKET DDKTDATE APPDATE HEARDATE JUDGDATE OFFENSE".split()
DISTRICT_FIELDS = "CIRCUIT DISTRICT OFFICE DOCKET DEFNO filedate termdate FOFFCODE TOFFCODE SENTTYPE PRISONMO NAME".split()


def cache_input(cache, spec):
    path = cache / spec["name"]
    chunk_size = spec.get("range_bytes")
    if chunk_size and not path.exists() and not path.is_symlink():
        # Some full-file responses for the criminal archive terminate after 8 MiB.
        with tempfile.NamedTemporaryFile(dir=cache) as tmp:
            size = spec["bytes"]
            for start in range(0, size, chunk_size):
                end = min(start + chunk_size, size) - 1
                request = Request(spec["url"], headers={
                    "Range": f"bytes={start}-{end}", "User-Agent": "DB-Cooper public archive research",
                })
                with urlopen(request, timeout=90) as response:
                    if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{size}":
                        raise AuditError(f"Wrong HTTP byte range for {path.name} at {start}")
                    block = response.read(end - start + 2)
                    if len(block) != end - start + 1:
                        raise AuditError(f"Wrong range length for {path.name} at {start}")
                    tmp.write(block)
            tmp.flush()
            verify_file(Path(tmp.name), spec)
            try:
                os.link(tmp.name, path)
            except FileExistsError:
                pass
    return cache_volume(cache, spec)


def find_docket(path, member, docket, fields, filters):
    matches = []
    with ZipFile(path) as archive, archive.open(member) as binary, io.TextIOWrapper(binary, encoding="latin-1", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
        header = next(reader)
        docket_col = header.index("DOCKET")
        selections = [(field, header.index(field)) for field in fields]
        criteria = [(header.index(key), value) for key, value in filters.items()]
        for row in reader:
            if row[docket_col] == docket and all(row[i] == value for i, value in criteria):
                matches.append({"tsv_line": reader.line_num, **{field: row[i] for field, i in selections}})
        return reader.line_num - 1, matches


def court_records(paths):
    # First use the appeal number printed on the opinion. Follow its district fields.
    appeal_count, appeals = find_docket(paths["appeals"], "ap71to07.txt", "7201646", APPEAL_FIELDS, {})
    matches = [row for row in appeals if row["CIRCUIT"] == "10"]
    if len(matches) != 1:
        raise AuditError(f"Expected one Tenth Circuit appeal for 72-1646, found {len(matches)}")
    appeal = matches[0]
    district_count, districts = find_docket(
        paths["criminal"], "cr70to95.txt", appeal["DDOCKET"], DISTRICT_FIELDS,
        {"CIRCUIT": appeal["DCIRC"], "DISTRICT": appeal["DDIST"]},
    )
    selected = [row for row in districts if row["OFFICE"] == appeal["DOFFICE"]]
    if len(selected) != 1:
        raise AuditError(f"Expected one district defendant under the full key, found {len(selected)}")
    return {
        "appeal_data_rows_scanned": appeal_count,
        "appeal_docket_matches_by_circuit": dict(sorted(Counter(row["CIRCUIT"] for row in appeals).items())),
        "appeal": appeal,
        "criminal_data_rows_scanned": district_count,
        "utah_matches_by_office": sorted(districts, key=lambda row: row["OFFICE"]),
        "linked_defendant_tsv_line": selected[0]["tsv_line"],
    }


def run(cache, output):
    if output.exists() or output.is_symlink():
        raise AuditError(f"Output already exists: {output}")
    register_bytes = REGISTER.read_bytes()
    spec = json.loads(register_bytes)
    cache.mkdir(parents=True, exist_ok=True)
    paths = {key: cache_input(cache, entry) for key, entry in spec["inputs"].items()}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".audit009-") as tmp:
        staging = Path(tmp) / "record-run"
        staging.mkdir()
        write_json(staging / "court-records.json", court_records(paths))
        shutil.copyfile(paths["docket_card"], staging / "supreme-court-docket.jpg")
        reading = reading_copy(staging / "court-pages.pdf", spec["reading_pages"], paths)
        for key, path in paths.items():
            verify_file(path, spec["inputs"][key])
        write_json(staging / "manifest.json", {
            "status": "complete", "source_register_sha256": hashlib.sha256(register_bytes).hexdigest(),
            "court_pages": reading, "output_sha256": {
                path.name: sha256_file(path) for path in sorted(staging.iterdir())
            },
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
