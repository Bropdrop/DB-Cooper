"""Verify the Utah newspaper inventory, period reference pages and published photographs."""

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

from lxml import etree, html

from audit007_records import cache_volume, reading_copy
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file


REGISTER = ROOT / "results/audit-011/sources.json"


def extract_ocr(raw, spec):
    try:
        page = html.fromstring(raw, parser=html.HTMLParser(encoding="utf-8"))
    except etree.ParserError as error:
        raise AuditError(f"Unreadable newspaper page for {spec['name']}") from error
    spans = page.xpath('//*[@id="collapseOcr"]//span')
    if page.xpath("//title/text()") != [spec["title"]] or len(spans) != 1:
        raise AuditError(f"Newspaper title or OCR field differs for {spec['name']}")
    return " ".join(spans[0].text_content().split()).encode("utf-8")


def cache_text(cache, spec, extract):
    path = cache / spec["name"]
    if not path.exists() and not path.is_symlink():
        request = Request(spec["url"], headers={"User-Agent": "DB-Cooper public archive research"})
        with urlopen(request, timeout=60) as response:
            limit = 2 * 1024 * 1024
            raw = response.read(limit + 1)
        if len(raw) > limit:
            raise AuditError(f"Text response exceeded size limit for {path.name}")
        data = extract(raw, spec)
        with tempfile.NamedTemporaryFile(dir=cache) as temporary:
            temporary.write(data)
            temporary.flush()
            verify_file(Path(temporary.name), spec)
            try:
                os.link(temporary.name, path)
            except FileExistsError:
                pass
    verify_file(path, spec)
    return path


def cache_ocr(cache, spec):
    return cache_text(cache, spec, extract_ocr)


def inventory_passages(path, passages):
    text = path.read_text(encoding="utf-8")
    records = []
    for item in passages:
        start_text = item["starts_with"]
        if text.count(start_text) != 1:
            raise AuditError(f"Expected one {item['item']} passage in {path.name}")
        start = text.index(start_text)
        end = text.find(item["ends_before"], start + len(start_text))
        if end < 0:
            raise AuditError(f"Missing passage boundary for {item['item']}")
        quoted = text[start:end].rstrip()
        records.append({"item": item["item"], "start_character": start,
                        "end_character_exclusive": start + len(quoted), "text": quoted})
    return records


def run(cache, output):
    if output.exists() or output.is_symlink():
        raise AuditError(f"Output already exists: {output}")
    raw = REGISTER.read_bytes()
    register = json.loads(raw)
    cache.mkdir(parents=True, exist_ok=True)
    files = {key: cache_volume(cache, spec) for key, spec in register["files"].items()}
    newspaper_paths = {key: cache_ocr(cache, spec) for key, spec in register["public_ocr"].items()}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".audit011-") as temporary:
        staging = Path(temporary) / "record-run"
        staging.mkdir()
        inventory = {
            key: inventory_passages(newspaper_paths[key], spec["passages"])
            for key, spec in register["public_ocr"].items()
        }
        passages = staging / "press-inventory.json"
        write_json(passages, inventory)
        pages = reading_copy(staging / "faa-loft.pdf", register["reading_pages"], files)
        for key, path in files.items():
            verify_file(path, register["files"][key])
        for key, path in newspaper_paths.items():
            verify_file(path, register["public_ocr"][key])
        write_json(staging / "manifest.json", {
            "status": "complete", "source_register_sha256": hashlib.sha256(raw).hexdigest(),
            "press_inventory_sha256": sha256_file(passages), "faa_reading_copy": pages,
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
