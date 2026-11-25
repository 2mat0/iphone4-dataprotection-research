"""Inventory a quiescent local copy and compare a prior manifest."""

import os
import stat
from pathlib import Path

from .integrity import hash_file


def raise_walk_error(error):
    raise error


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("backup root must be a directory")
    entries, skipped, groups = {}, [], {}
    for parent, dirs, files in os.walk(root, onerror=raise_walk_error):
        for name in sorted(dirs + files):
            path = Path(parent) / name
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                continue
            if not stat.S_ISREG(info.st_mode):
                skipped.append(relative)
                if name in dirs:
                    dirs.remove(name)
                continue
            digest = hash_file(path, info)
            entries[relative] = {"size": info.st_size, "sha256": digest}
            groups.setdefault(digest, []).append(relative)
    return {"schema": 1, "files": entries, "skipped": sorted(skipped),
            "duplicates": sorted(sorted(paths) for paths in groups.values() if len(paths) > 1)}


def compare(current, expected):
    if not isinstance(expected, dict) or expected.get("schema") != 1:
        raise ValueError("unsupported manifest schema")
    before, after = expected.get("files"), current["files"]
    if not isinstance(before, dict) or not isinstance(expected.get("skipped"), list):
        raise ValueError("invalid manifest")
    return {"missing": sorted(before.keys() - after.keys()),
            "added": sorted(after.keys() - before.keys()),
            "changed": sorted(path for path in before.keys() & after.keys()
                              if before[path] != after[path]),
            "skipped_changed": expected["skipped"] != current["skipped"]}
