"""Locked inputs and bounded retrieval from the public NLM archive."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile
import urllib.error
import urllib.parse
import urllib.request


class AuditError(RuntimeError):
    """A failed provenance, format, or publication requirement."""


ROOT = Path(__file__).resolve().parents[2]
HOST = "pmc-oa-opendata.s3.amazonaws.com"
OBJECT_PREFIX = "/PMC13534876.1/"
NAMES = {"PMC13534876.1.json", "JFO-71-2439-s001.xlsx", "JFO-71-2439-s002.xlsx"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def validate_url(spec: dict) -> None:
    p = urllib.parse.urlsplit(spec["url"])
    expected_query = "" if spec["name"].endswith(".json") else "md5=" + spec["metadata_md5"]
    if (p.scheme != "https" or p.netloc != HOST or
            p.path != OBJECT_PREFIX + spec["name"] or
            p.query != expected_query or p.fragment):
        raise AuditError("Source URL does not match the exact locked NLM object")


def load_lock(path: Path) -> dict:
    lock = json.loads(path.read_text(encoding="utf-8"))
    if lock.get("lock_version") != 1 or lock.get("doi") != "10.1111/1556-4029.70372":
        raise AuditError("Unsupported source lock or article DOI")
    specs = lock.get("sources", [])
    names = [s.get("name") for s in specs]
    if len(names) != len(NAMES) or set(names) != NAMES:
        raise AuditError("Source lock must contain each expected object exactly once")
    for spec in specs:
        if not isinstance(spec.get("bytes"), int) or not 0 < spec["bytes"] <= 128 * 1024 * 1024:
            raise AuditError("Invalid locked source size")
        sha = spec.get("sha256", "")
        if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            raise AuditError("Invalid locked SHA-256")
        validate_url(spec)
    return lock


def verify_file(path: Path, spec: dict) -> dict:
    if path.is_symlink() or not path.is_file():
        raise AuditError(f"Source must be a regular, nonsymlink file: {path}")
    if path.stat().st_size != spec["bytes"]:
        raise AuditError(f"Locked byte count mismatch: {path.name}")
    actual = sha256_file(path)
    if actual != spec["sha256"]:
        raise AuditError(f"Locked SHA-256 mismatch: {path.name}")
    return {"name": spec["name"], "bytes": spec["bytes"], "sha256": actual,
            "table": spec.get("table"), "url": spec["url"]}


def verify_sources(source_dir: Path, lock: dict) -> list[dict]:
    verified = [verify_file(source_dir / spec["name"], spec) for spec in lock["sources"]]
    metadata = json.loads((source_dir / "PMC13534876.1.json").read_text(encoding="utf-8"))
    if (metadata.get("doi") != lock["doi"] or metadata.get("pmcid") != "PMC13534876" or
            metadata.get("version") != 1):
        raise AuditError("Locked metadata identifies a different article or version")
    media = metadata.get("media_urls", [])
    for spec in lock["sources"]:
        if spec.get("table"):
            expected = "s3://pmc-oa-opendata" + OBJECT_PREFIX + spec["name"] + "?md5=" + spec["metadata_md5"]
            if media.count(expected) != 1:
                raise AuditError(f"Metadata mapping is not unique: {spec['name']}")
    return verified


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise AuditError("Redirects are forbidden for locked source downloads")


def acquire(source_dir: Path, lock: dict) -> list[dict]:
    """Acquire the exact snapshot; never replace an existing object."""
    source_dir.mkdir(parents=True, exist_ok=True)
    opener = urllib.request.build_opener(NoRedirect())
    for spec in lock["sources"]:
        validate_url(spec)
        destination = source_dir / spec["name"]
        if destination.exists() or destination.is_symlink():
            verify_file(destination, spec)
            continue
        fd, temporary_name = tempfile.mkstemp(prefix=".download-", dir=source_dir)
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as out, opener.open(spec["url"], timeout=45) as response:
                if response.geturl() != spec["url"]:
                    raise AuditError("Download URL changed")
                count = 0
                while chunk := response.read(min(1024 * 1024, spec["bytes"] - count + 1)):
                    count += len(chunk)
                    if count > spec["bytes"]:
                        raise AuditError("Download exceeded locked byte count")
                    out.write(chunk)
                out.flush()
                os.fsync(out.fileno())
            verify_file(temporary, spec)
            try:
                os.link(temporary, destination)  # Atomic creation, never replacement.
            except FileExistsError:
                verify_file(destination, spec)
        finally:
            temporary.unlink(missing_ok=True)
    return verify_sources(source_dir, lock)

