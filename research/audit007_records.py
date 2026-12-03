"""Rebuild historical reading copies from the selected audit's locked source PDFs."""

import argparse
import hashlib
import json
import os
import shutil
import tempfile
from contextlib import ExitStack
from pathlib import Path
from urllib.request import Request, urlopen

import pymupdf
import pypdf

from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


SOURCE_RECORD = ROOT / "results/audit-007/sources.json"


def cache_volume(cache, spec):
    path = cache / spec["name"]
    if not path.exists() and not path.is_symlink():
        request = Request(spec["url"], headers={"User-Agent": "DB-Cooper public archive research"})
        with tempfile.NamedTemporaryFile(dir=cache) as temporary:
            with urlopen(request, timeout=90) as response:
                remaining = spec["bytes"]
                while chunk := response.read(min(1024 * 1024, remaining + 1)):
                    remaining -= len(chunk)
                    if remaining < 0:
                        raise AuditError(f"Download exceeds locked size for {path.name}")
                    temporary.write(chunk)
            temporary.flush()
            verify_file(Path(temporary.name), spec)
            try:
                os.link(temporary.name, path)
            except FileExistsError:
                pass  # A concurrent download is verified below.
    verify_file(path, spec)
    return path


def pixels(page):
    pixmap = page.get_pixmap(dpi=144, colorspace=pymupdf.csGRAY, alpha=False)
    return {
        "width": pixmap.width,
        "height": pixmap.height,
        "sha256": hashlib.sha256(pixmap.samples_mv).hexdigest(),
    }


def reading_copy(path, pages, paths):
    with ExitStack() as stack:
        readers = {}
        originals = {}
        expected = []
        writer = pypdf.PdfWriter()
        for row in pages:
            part, page = row["part"], row["page"]
            if part not in readers:
                readers[part] = pypdf.PdfReader(stack.enter_context(paths[part].open("rb")))
                originals[part] = stack.enter_context(pymupdf.open(paths[part]))
            if not 1 <= page <= len(readers[part].pages):
                raise AuditError(f"Page {page} outside source {part}")
            writer.add_page(readers[part].pages[page - 1])
            expected.append(pixels(originals[part][page - 1]))
        with path.open("xb") as output:
            writer.write(output)

    with pymupdf.open(path) as result:
        if len(result) != len(pages) or any(pixels(page) != original for page, original in zip(result, expected)):
            raise AuditError(f"Reading copy differs from source rendering: {path.name}")
    return {
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "pages": [
            {"extract_page": i, "part": row["part"], "source_page": row["page"], "grayscale_144dpi": render}
            for i, (row, render) in enumerate(zip(pages, expected), 1)
        ],
    }


def run(cache, output, source_record=SOURCE_RECORD):
    if output.exists() or output.is_symlink():
        raise AuditError(f"Output already exists: {output}")
    source_bytes = source_record.read_bytes()
    source = json.loads(source_bytes)
    cache.mkdir(parents=True, exist_ok=True)
    paths = {spec["part"]: cache_volume(cache, spec) for spec in source["volumes"]}
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".audit007-", dir=output.parent))
    try:
        files = {name: reading_copy(staging / name, pages, paths) for name, pages in source["reading_copies"].items()}
        for spec in source["volumes"]:
            verify_file(paths[spec["part"]], spec)
        write_json(staging / "manifest.json", {
            "status": "complete",
            "sources_sha256": hashlib.sha256(source_bytes).hexdigest(),
            "pypdf": pypdf.__version__,
            "pymupdf": pymupdf.__version__,
            "outputs": files,
        })
        publish_noreplace(staging, output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", choices=("007", "008", "012", "015"), default="007")
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        run(args.cache, args.output, ROOT / "results" / f"audit-{args.audit}" / "sources.json")
    except (AuditError, OSError) as error:
        parser.exit(1, f"{error}\n")
