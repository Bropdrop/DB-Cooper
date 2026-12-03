from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .sources import ROOT, AuditError, acquire, load_lock, verify_sources


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Read-only, source-locked Cooper tie table audit")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ["verify", "acquire", "run"]:
        command = sub.add_parser(name)
        command.add_argument("--sources", type=Path, required=True)
        command.add_argument("--lock", type=Path, default=ROOT / "source_lock.json")
        if name == "run":
            command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        lock = load_lock(args.lock)
        if args.command == "verify":
            result = {"verified": verify_sources(args.sources, lock)}
        elif args.command == "acquire":
            result = {"verified": acquire(args.sources, lock)}
        else:
            from .pipeline import run
            result = run(args.sources, args.output, lock, args.lock)
        print(json.dumps(result, indent=2, allow_nan=False))
        return 0
    except (AuditError, OSError, ValueError, KeyError) as exc:
        print(f"Audit failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

