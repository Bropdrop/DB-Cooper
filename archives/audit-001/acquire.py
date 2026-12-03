"""Retrieve the Cooper tie supplements using NLM's public, documented service.

This never executes workbook content. Original bytes are kept intact.
Source: https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/
"""
from __future__ import annotations

import concurrent.futures
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "sources"
META_URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13534876.1/PMC13534876.1.json"
EXPECTED = {
    "JFO-71-2439-s001.xlsx": {"table": "S2", "bytes": 120088676},
    "JFO-71-2439-s002.xlsx": {"table": "S1", "bytes": 20727},
}


def retrieve(url: str) -> dict:
    parsed = urllib.parse.urlsplit(url)
    source_url = url
    if parsed.scheme == "s3" and parsed.netloc == "pmc-oa-opendata":
        url = urllib.parse.urlunsplit(("https", "pmc-oa-opendata.s3.amazonaws.com", parsed.path, parsed.query, ""))
        parsed = urllib.parse.urlsplit(url)
    name = Path(parsed.path).name
    if parsed.hostname != "pmc-oa-opendata.s3.amazonaws.com" or name not in EXPECTED:
        raise ValueError("Unexpected source object")
    dest = SOURCE / name
    part = SOURCE / (name + ".part")
    md5 = hashlib.md5()
    sha = hashlib.sha256()
    count = 0
    with urllib.request.urlopen(url, timeout=45) as response, part.open("wb") as out:
        content_type = response.headers.get("Content-Type")
        while chunk := response.read(1024 * 1024):
            out.write(chunk)
            md5.update(chunk)
            sha.update(chunk)
            count += len(chunk)
    expected_md5 = urllib.parse.parse_qs(parsed.query).get("md5", [None])[0]
    if not expected_md5 or md5.hexdigest() != expected_md5:
        raise ValueError(f"MD5 verification failed for {name}")
    if count != EXPECTED[name]["bytes"] or not zipfile.is_zipfile(part):
        raise ValueError(f"Size or workbook container verification failed for {name}")
    with zipfile.ZipFile(part) as archive:
        if "xl/workbook.xml" not in archive.namelist():
            raise ValueError("Not an Excel workbook")
    part.replace(dest)
    result = {
        "name": name, "table": EXPECTED[name]["table"], "url": url, "metadata_source_url": source_url,
        "bytes": count, "md5": md5.hexdigest(), "sha256": sha.hexdigest(),
        "metadata_md5_matches": True, "content_type": content_type,
    }
    print(json.dumps(result), flush=True)
    return result


def main() -> None:
    with urllib.request.urlopen(META_URL, timeout=30) as response:
        metadata_bytes = response.read()
    metadata = json.loads(metadata_bytes)
    if str(metadata.get("doi", "")).lower() != "10.1111/1556-4029.70372":
        raise ValueError("Article DOI does not match")
    SOURCE.mkdir(parents=True, exist_ok=True)
    (SOURCE / "PMC13534876.1.json").write_bytes(metadata_bytes)
    urls = [u for u in metadata["media_urls"] if Path(urllib.parse.urlsplit(u).path).name in EXPECTED]
    if len(urls) != 2:
        raise ValueError("Expected both supplementary workbooks")
    print(json.dumps({"article": metadata.get("title"), "license": metadata.get("license_code"), "download_count": len(urls)}), flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        files = list(executor.map(retrieve, urls))
    manifest = {
        "retrieved_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "metadata_url": META_URL,
        "attribution": "Kaye TG, Rhodes KL. Automated particle analysis of D.B. Cooper's tie. J Forensic Sci. 2026;71:2439-2447. DOI:10.1111/1556-4029.70372. Files supplied by NIH NLM NCBI PubMed Central Article Datasets on AWS; https://registry.opendata.aws/ncbi-pmc/.",
        "files": files,
    }
    (ROOT / "source_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
