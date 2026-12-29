#!/usr/bin/env python3
"""Directory backup with full / incremental modes.

Copies a source directory to a destination (local path, mounted drive or
synced cloud folder). Incremental mode only copies files that are new or
changed since the last run, tracked in a JSON manifest in the destination.
Every run prints a success/failure report and exits non-zero on failure.

Usage:
    python3 backup.py SOURCE DEST [--mode full|incremental]
"""
import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

MANIFEST = ".backup_manifest.json"


def file_hash(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def backup(source, dest, mode):
    source, dest = Path(source), Path(dest)
    if not source.is_dir():
        print(f"FAILURE: source {source} is not a directory")
        return 1
    dest.mkdir(parents=True, exist_ok=True)
    manifest_path = dest / MANIFEST
    old = {}
    if mode == "incremental" and manifest_path.exists():
        old = json.loads(manifest_path.read_text())

    copied, skipped, failed, new_manifest = 0, 0, [], {}
    for path in sorted(p for p in source.rglob("*") if p.is_file()):
        rel = str(path.relative_to(source))
        try:
            digest = file_hash(path)
            new_manifest[rel] = digest
            if old.get(rel) == digest:
                skipped += 1
                continue
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            copied += 1
        except OSError as exc:
            failed.append(f"{rel}: {exc}")

    manifest_path.write_text(json.dumps(new_manifest, indent=2))
    stamp = datetime.now().isoformat(timespec="seconds")
    print(f"[{stamp}] mode={mode} copied={copied} skipped={skipped} "
          f"failed={len(failed)}")
    for item in failed:
        print(f"  FAILED {item}")
    print("SUCCESS" if not failed else "FAILURE")
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("dest")
    parser.add_argument("--mode", choices=["full", "incremental"],
                        default="incremental")
    args = parser.parse_args()
    return backup(args.source, args.dest, args.mode)


if __name__ == "__main__":
    sys.exit(main())
