"""One-process analysis and atomic, non-replacing result publication."""
from __future__ import annotations

import ctypes
import datetime as dt
import errno
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import tempfile

from . import __version__
from .analysis import LIMITATIONS, analyze_s2, analyze_selected
from .sources import ROOT, AuditError, sha256_file, verify_sources
from .workbooks import read_s1, read_s2


def write_json(path: Path, value: dict) -> None:
    payload = json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())


def publish_noreplace(staging: Path, destination: Path) -> None:
    """Atomic directory publication. Existing paths, even empty ones, survive."""
    if destination.exists() or destination.is_symlink():
        raise AuditError(f"Output already exists; choose a new run directory: {destination}")
    if sys.platform.startswith("linux"):
        libc = ctypes.CDLL(None, use_errno=True)
        rename = getattr(libc, "renameat2", None)
        if rename is None:
            raise AuditError("Atomic no-replace publication needs Linux renameat2")
        rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        rename.restype = ctypes.c_int
        if rename(-100, os.fsencode(staging), -100, os.fsencode(destination), 1) != 0:
            code = ctypes.get_errno()
            if code in {errno.EEXIST, errno.ENOTEMPTY}:
                raise AuditError("Output appeared during execution; refusing replacement")
            raise OSError(code, os.strerror(code))
    elif os.name == "nt":
        os.rename(staging, destination)  # Windows rename refuses existing targets.
    else:
        raise AuditError("Atomic no-replace publication is supported on Linux and Windows")


def code_hashes(lock_path: Path) -> dict:
    paths = sorted((ROOT / "src" / "cooper_tie").glob("*.py"))
    paths += [ROOT / "requirements.txt"]
    result = {str(p.relative_to(ROOT)): sha256_file(p) for p in paths}
    result["source_lock"] = sha256_file(lock_path)
    return result


def run(source_dir: Path, destination: Path, lock: dict, lock_path: Path) -> dict:
    source_dir, destination = source_dir.resolve(), destination.absolute()
    if destination.exists() or destination.is_symlink():
        raise AuditError(f"Output already exists; choose a new run directory: {destination}")
    sources = verify_sources(source_dir, lock)
    initial_code = code_hashes(lock_path)
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    specs = {s.get("table"): s for s in lock["sources"] if s.get("table")}
    table = read_s2(source_dir / specs["S2"]["name"], specs["S2"])
    title, selected_records = read_s1(source_dir / specs["S1"]["name"], specs["S1"])
    s2_summary = analyze_s2(table)
    s1_summary, selected, hg = analyze_selected(title, selected_records, table)
    summary = {"audit_version": __version__, "limitations": LIMITATIONS, "s2": s2_summary, "s1": s1_summary}
    # A run is complete only if input bytes and analysis code stayed unchanged.
    if verify_sources(source_dir, lock) != sources or code_hashes(lock_path) != initial_code:
        raise AuditError("Inputs or analysis code changed during execution")
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".cooper-run-", dir=destination.parent))
    try:
        for name, value in [("summary.json", summary), ("selected61.json", selected), ("hg_ag.json", hg)]:
            write_json(staging / name, value)
        outputs = {p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)} for p in sorted(staging.iterdir())}
        manifest = {
            "status": "complete", "audit_version": __version__, "started_utc": started,
            "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "doi": lock["doi"], "source_lock_sha256": sha256_file(lock_path),
            "sources": sources, "code_sha256": initial_code, "outputs": outputs,
            "runtime": {"python": platform.python_version(), "platform": platform.platform(),
                        "dependencies": {name: importlib.metadata.version(name) for name in ["numpy", "lxml", "openpyxl"]}},
            "command": sys.argv, "cache_used": False,
            "join_basis": "PART# only; no independent proof of physical specimen identity",
            "manifest_note": "This completion manifest is written last and is not included in its own output hash list.",
        }
        write_json(staging / "manifest.json", manifest)  # Final file before publication.
        publish_noreplace(staging, destination)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return {"output": str(destination), "s2_records": len(table.values), "selected_records": len(selected_records),
            "hg_ag_records": hg["records_count"], "manifest_sha256": sha256_file(destination / "manifest.json")}

