"""Independently rehash a host copy against an existing private manifest.

This deliberately uses a streaming hashlib loop and does not import the
toolkit inventory or integrity modules. It never writes beneath the source.
"""

import argparse
import datetime
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path


def fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def digest_file(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as handle:
        before = os.fstat(handle.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("entry is not a regular file")
        digest = hashlib.sha256()
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
        after = os.fstat(handle.fileno())
        if fingerprint(before) != fingerprint(after):
            raise ValueError("file changed during rehash")
    return before.st_size, digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    if args.root.is_symlink() or not args.root.is_dir():
        parser.error("root must be a directory")
    if args.output.is_relative_to(args.root):
        parser.error("output must be outside the source directory")

    raw_manifest = args.manifest.read_bytes()
    manifest = json.loads(raw_manifest)
    expected = manifest.get("files")
    if manifest.get("schema") != 1 or not isinstance(expected, dict):
        parser.error("unsupported manifest schema")

    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    actual = {}
    errors = {}
    special = []
    walk_errors = []
    for parent, dirs, files in os.walk(args.root, onerror=walk_errors.append):
        for name in sorted(dirs + files):
            path = Path(parent) / name
            relative = path.relative_to(args.root).as_posix()
            try:
                info = path.lstat()
                if stat.S_ISDIR(info.st_mode):
                    continue
                if not stat.S_ISREG(info.st_mode):
                    special.append(relative)
                    if name in dirs:
                        dirs.remove(name)
                    continue
                size, sha256 = digest_file(path)
                actual[relative] = {"size": size, "sha256": sha256}
            except (OSError, ValueError) as error:
                errors[relative] = str(error)

    missing = sorted(expected.keys() - actual.keys() - errors.keys())
    added = sorted(actual.keys() - expected.keys())
    changed = sorted(path for path in expected.keys() & actual.keys()
                     if expected[path] != actual[path])
    result = {
        "schema": 1,
        "scope": "current host copy relative to prior manifest",
        "source_completeness": "unverified",
        "started_utc": started,
        "finished_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "manifest_sha256": hashlib.sha256(raw_manifest).hexdigest(),
        "expected_files": len(expected),
        "rehash_files": len(actual),
        "matched_files": len(expected.keys() & actual.keys()) - len(changed),
        "actual": actual,
        "missing": missing,
        "added": added,
        "changed": changed,
        "errors": errors,
        "walk_errors": [str(error) for error in walk_errors],
        "special": sorted(special),
    }
    result["all_manifest_files_match"] = (
        len(actual) == len(expected) and not any(
            (missing, added, changed, errors, special, walk_errors)
        )
    )
    args.output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=args.output.parent,
        prefix=".rehash-", delete=False,
    ) as handle:
        os.fchmod(handle.fileno(), 0o600)
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
        temporary = Path(handle.name)
    try:
        os.link(temporary, args.output)
    finally:
        temporary.unlink()

    print(json.dumps({
        "output": str(args.output),
        "expected_files": result["expected_files"],
        "rehash_files": result["rehash_files"],
        "matched_files": result["matched_files"],
        "missing": len(missing),
        "added": len(added),
        "changed": len(changed),
        "errors": len(errors),
        "walk_errors": len(walk_errors),
        "special": len(special),
        "all_manifest_files_match": result["all_manifest_files_match"],
        "source_completeness": result["source_completeness"],
    }, indent=2))
    return 0 if result["all_manifest_files_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
