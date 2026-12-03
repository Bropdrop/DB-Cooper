"""Screen both public FBI McCoy volumes for source relationships and inducements."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pymupdf

from audit007_records import cache_volume
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


REGISTER = ROOT / "results/audit-015/sources.json"
PATTERNS = {
    "source": r"\b(?:informants?|informers?|confidential\s+(?:human\s+)?sources?|paid\s+(?:sources?|informants?)|source\s+symbol)\b",
    "cooperation": r"\bco[\s-]?operat(?:e[ds]?|ing|ion|ive)\b",
    "possible_benefit": r"\b(?:immunity|lenien(?:cy|t)|benefit(?:s|ted|ting)?|promis(?:e[ds]?|ing)|plea\s+(?:agreement|bargain)|reduc(?:ed|tion\s+in)\s+sentence)\b",
}
# These matches locate pages for review. Each word can also describe someone else.
COMPILED = {label: re.compile(pattern, re.I) for label, pattern in PATTERNS.items()}


def page_result(raw):
    visible = " ".join(raw.decode("utf-8").split())
    return {
        "ocr_sha256": hashlib.sha256(raw).hexdigest(),
        "has_text": bool(visible),
        "terms": [label for label, pattern in COMPILED.items() if pattern.search(visible)],
    }


def recognize(pgm, tessdata):
    cmd = ["tesseract", "stdin", "stdout", "--tessdata-dir", str(tessdata),
           "-l", "eng", "--dpi", "120", "--psm", "3"]
    result = subprocess.run(cmd, input=pgm, capture_output=True, check=True,
                            env=dict(os.environ, OMP_THREAD_LIMIT="1"))
    return page_result(result.stdout)


def screen_volume(path, tessdata, workers):
    rows = []
    pending = deque()
    with pymupdf.open(path) as pdf, ThreadPoolExecutor(workers) as pool:
        for page in pdf:
            pix = page.get_pixmap(dpi=120, colorspace=pymupdf.csGRAY, alpha=False)
            pending.append(pool.submit(recognize, pix.tobytes("pgm"), tessdata))
            if len(pending) >= workers * 2:
                rows.append(pending.popleft().result())
        rows.extend(job.result() for job in pending)
    return rows


def summarize(rows):
    return {
        "pages": len(rows),
        "pages_with_ocr_text": sum(row["has_text"] for row in rows),
        "page_text_hashes": [row["ocr_sha256"] for row in rows],
        "matching_pages": {label: [i for i, row in enumerate(rows, 1) if label in row["terms"]]
                           for label in COMPILED},
    }


def run(cache, output, tessdata, workers):
    if output.exists() or output.is_symlink():
        raise AuditError(f"Output already exists: {output}")
    if workers < 1:
        raise AuditError("At least one OCR worker is required")
    register_bytes = REGISTER.read_bytes()
    spec = json.loads(register_bytes)
    language = tessdata / "eng.traineddata"
    verify_file(language, spec["ocr_language"])
    engine = subprocess.check_output(["tesseract", "--version"], text=True).splitlines()[0]
    cache.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        staging = Path(tmp) / "screen-run"
        staging.mkdir()
        volumes = {}
        for volume in spec["volumes"]:
            if volume["part"] not in spec["ocr_volumes"]:
                continue
            path = cache_volume(cache, volume)
            rows = screen_volume(path, tessdata, workers)
            verify_file(path, volume)
            volumes[volume["part"]] = summarize(rows)
        if set(volumes) != set(spec["ocr_volumes"]):
            raise AuditError("OCR source missing from the volume register")
        write_json(staging / "page-screen.json", {
            "source_register_sha256": hashlib.sha256(register_bytes).hexdigest(), "engine": engine,
            "pymupdf": pymupdf.__version__, "eng_traineddata_sha256": sha256_file(language),
            "patterns": PATTERNS, "volumes": volumes,
        })
        publish_noreplace(staging, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--tessdata", type=Path, default=Path("/usr/share/tesseract-ocr/5/tessdata"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    try:
        run(args.cache, args.output, args.tessdata, args.workers)
    except (AuditError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")
