"""Rebuild the McCoy laboratory reading copy and locate the Rhodes FOIA case."""

import argparse
import csv
import hashlib
import io
import json
import re
import tempfile
from pathlib import Path
from zipfile import ZipFile

from lxml import html

from audit007_records import cache_volume, reading_copy
from audit010_claim import only
from audit011_harness import cache_ocr, cache_text
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


REGISTER = ROOT / "results/audit-013/sources.json"


def annual_paragraphs(raw, spec):
    page = html.fromstring(raw)
    if page.xpath("//title/text()") != [spec["title"]]:
        raise AuditError(f"Unexpected DOJ annual report title for {spec['name']}")
    entries = [[" ".join(s.split()) for s in p.itertext() if s.strip()] for p in page.xpath("//p")]
    return (json.dumps([e for e in entries if e], ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def rhodes_entry(path):
    entries = json.loads(path.read_bytes())
    return only([e for e in entries if e and e[0].startswith("RHODES, Bernie A. v.")],
                f"Rhodes paragraph in {path.name}")


def court_record(received, decided, civil):
    receipt = rhodes_entry(received)
    entry = rhodes_entry(decided)
    if receipt != entry[:2]:
        raise AuditError("The DOJ caption or docket differs between the two annual reports")
    docket = only([s for s in entry if s.startswith("No. ")], "DOJ docket")
    match = re.fullmatch(r"No\. (\d{2})-C-([O0-9]+)[A-Z] \(D\. Utah\)", docket)
    if not match:
        raise AuditError(f"Unrecognized DOJ docket in {docket!r}")
    # The printed sequence uses capital O for zero. Keep the literal DOJ entry as well.
    number = match[1] + match[2].replace("O", "0").zfill(5)
    matches = []
    with ZipFile(civil) as archive, archive.open("Civil 1970 to 1987.txt") as raw:
        with io.TextIOWrapper(raw, encoding="latin-1", newline="") as stream:
            reader = csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
            header = next(reader)
            district, index = header.index("DISTRICT"), header.index("DOCKET")
            for row in reader:
                if row[district] != "88" or row[index] != number:
                    continue
                case = dict(zip(header, row, strict=True))
                if " ".join(case["CASENAME"].upper().split()) != "RHODES V. DEPT OF JUSTICE":
                    continue
                fields = ("CIRCUIT", "DISTRICT", "OFFICE", "DOCKET", "CASENAME", "FILEDATE",
                          "TERMDATE", "NOS", "DISP", "JUDGMENT")
                matches.append({"tsv_line_with_header": reader.line_num, **{k: case[k] for k in fields}})
            count = reader.line_num - 1
    return {"doj_1986_received": receipt, "doj_1987_decided": entry, "fjc_data_rows_scanned": count,
            "fjc_record": only(matches, "Utah docket and caption in the FJC file")}


def press_locators(path, anchors):
    text = path.read_text(encoding="utf-8")
    positions = []
    for item in anchors:
        phrase = item["phrase"]
        if text.count(phrase) != 1:
            raise AuditError(f"Expected exactly one press anchor for {item['subject']}")
        start = text.index(phrase)
        positions.append({"subject": item["subject"], "start_character": start,
                          "end_character_exclusive": start + len(phrase)})
    return positions


def run(cache, output):
    if output.exists() or output.is_symlink():
        raise AuditError(f"Output already exists: {output}")
    raw = REGISTER.read_bytes()
    spec = json.loads(raw)
    cache.mkdir(parents=True, exist_ok=True)
    files = {key: cache_volume(cache, item) for key, item in spec["files"].items()}
    annual = {key: cache_text(cache, item, annual_paragraphs) for key, item in spec["annual_reports"].items()}
    press = {key: cache_ocr(cache, item) for key, item in spec["public_ocr"].items()}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".audit013-") as tmp:
        staging = Path(tmp) / "record-run"
        staging.mkdir()
        write_json(staging / "rhodes.json", court_record(annual["received"], annual["decided"], files["civil"]))
        write_json(staging / "press-locators.json", {
            key: press_locators(path, spec["public_ocr"][key]["anchors"]) for key, path in press.items()
        })
        copies = {name: reading_copy(staging / name, pages, files)
                  for name, pages in spec["reading_copies"].items()}
        for paths, locks in ((files, spec["files"]), (annual, spec["annual_reports"]), (press, spec["public_ocr"])):
            for key, path in paths.items():
                verify_file(path, locks[key])
        write_json(staging / "manifest.json", {
            "status": "complete", "source_register_sha256": hashlib.sha256(raw).hexdigest(),
            "reading_copies": copies, "rhodes_sha256": sha256_file(staging / "rhodes.json"),
            "press_locators_sha256": sha256_file(staging / "press-locators.json"),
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
