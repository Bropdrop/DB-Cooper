"""Reproduce the Utah press locators and compare the Nevada canopy inscriptions on FBI forms."""

import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path

import pymupdf

from audit007_records import cache_volume, reading_copy
from audit011_harness import cache_ocr
from audit013_casefiles import press_locators
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


REGISTER = ROOT / "results/audit-014/sources.json"


def compare_markings(forms):
    """Compare the curated readings, ignoring case, punctuation and whitespace only."""
    names = list(forms)
    if len(names) < 2:
        raise AuditError("At least two form readings are required for comparison")
    first = forms[names[0]]["markings"]
    if any(set(form["markings"]) != set(first) for form in forms.values()):
        raise AuditError("Canopy forms must transcribe the same set of fields")
    rows = {}
    for field in first:
        readings = {name: forms[name]["markings"][field] for name in names}
        normalized = {re.sub(r"[^A-Z0-9]", "", value.upper()) for value in readings.values()}
        rows[field] = {"readings": readings, "agree_ignoring_format": len(normalized) == 1}
    return rows


def crop_block(output, path, source):
    with pymupdf.open(path) as pdf:
        if not 1 <= source["page"] <= len(pdf):
            raise AuditError(f"Markings page outside {path.name}")
        page = pdf[source["page"] - 1]
        clip = pymupdf.Rect(source["box_pdf_points"])
        if clip.is_empty or not page.rect.contains(clip):
            raise AuditError(f"Markings box outside page {source['page']} in {path.name}")
        pixmap = page.get_pixmap(dpi=200, clip=clip, colorspace=pymupdf.csGRAY, alpha=False)
        pixmap.save(output)
        return {"width": pixmap.width, "height": pixmap.height, "png_sha256": sha256_file(output)}


def run(cache, output):
    if output.exists() or output.is_symlink():
        raise AuditError(f"Output already exists: {output}")
    raw = REGISTER.read_bytes()
    spec = json.loads(raw)
    cache.mkdir(parents=True, exist_ok=True)
    files = {name: cache_volume(cache, item) for name, item in spec["files"].items()}
    press = {name: cache_ocr(cache, item) for name, item in spec["public_ocr"].items()}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".audit014-") as tmp:
        staging = Path(tmp) / "record-run"
        staging.mkdir()
        copies = {name: reading_copy(staging / name, pages, files)
                  for name, pages in spec["reading_copies"].items()}
        forms = spec["lemmon_valley_forms"]
        crops = {name: crop_block(staging / (name + ".png"), files[form["part"]], form)
                 for name, form in forms.items()}
        write_json(staging / "canopy-markings.json", compare_markings(forms))
        write_json(staging / "press-locators.json", {
            key: press_locators(path, spec["public_ocr"][key]["anchors"]) for key, path in press.items()
        })
        for paths, locks in ((files, spec["files"]), (press, spec["public_ocr"])):
            for key, path in paths.items():
                verify_file(path, locks[key])
        write_json(staging / "manifest.json", {
            "status": "complete", "source_register_sha256": hashlib.sha256(raw).hexdigest(),
            "reading_copies": copies, "marking_crops": crops,
            "canopy_markings_sha256": sha256_file(staging / "canopy-markings.json"),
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
