"""Cross-check Audit 008 reading copies with Poppler and recount the fingerprint table."""

import argparse
import csv
import json
import subprocess
from pathlib import Path

from pypdf import PdfReader

from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


RESULTS = ROOT / "results" / "audit-008"


def render(path, page):
    process = subprocess.run(
        ["pdftoppm", "-f", str(page), "-l", str(page), "-r", "96", "-gray", "-singlefile", str(path)],
        check=True,
        stdout=subprocess.PIPE,
    )
    if not process.stdout.startswith(b"P5"):
        raise AuditError(f"Expected a grayscale image for {path} page {page}")
    return process.stdout


def check(cache, run):
    register = RESULTS / "sources.json"
    source = json.loads(register.read_bytes())
    manifest = json.loads((run / "manifest.json").read_bytes())
    if manifest["sources_sha256"] != sha256_file(register) or manifest["status"] != "complete":
        raise AuditError("Source register or run status differs from the completed run")
    if set(manifest["outputs"]) != set(source["reading_copies"]):
        raise AuditError("Reading copy names differ from the source register")

    paths = {}
    for volume in source["volumes"]:
        path = cache / volume["name"]
        verify_file(path, volume)
        paths[volume["part"]] = path

    distinct = set()
    count = 0
    for name, pages in source["reading_copies"].items():
        path = run / name
        entry = manifest["outputs"][name]
        if path.stat().st_size != entry["bytes"] or sha256_file(path) != entry["sha256"]:
            raise AuditError(f"{name} differs from its run manifest")
        if len(PdfReader(path).pages) != len(pages):
            raise AuditError(f"{name} page count differs from the source register")
        for index, row in enumerate(pages, 1):
            part, page = row["part"], row["page"]
            if render(path, index) != render(paths[part], page):
                raise AuditError(f"{name} page {index} differs from Vault Part {part} page {page}")
            count += 1
            distinct.add((part, page))
    print(f"Poppler matched {count} page placements from {len(distinct)} distinct source pages.")

    with (RESULTS / "fingerprint-ledger.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if [int(row["source_row"]) for row in rows] != list(range(1, 17)):
        raise AuditError("Expected the 16 numbered rows of DB Cooper-48294 in source order")
    counts = [int(row["prints"]) for row in rows]
    if (counts[0], sum(counts[1:]), sum(counts)) != (24, 60, 84):
        raise AuditError("Fingerprint totals differ from the manually checked source table")
    print(f"{len(rows)} populated rows. First row {counts[0]}, other rows {sum(counts[1:])}, total {sum(counts)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--run", required=True, type=Path)
    args = parser.parse_args()
    try:
        check(args.cache, args.run)
    except (AuditError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
