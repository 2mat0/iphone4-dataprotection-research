"""Stream file hashes and reject files that change during collection."""

import hashlib
import os
import stat


def fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def hash_file(path, listed):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        before = os.fstat(handle.fileno())
        if not stat.S_ISREG(before.st_mode) or fingerprint(before) != fingerprint(listed):
            raise ValueError(f"file changed before hashing: {path}")
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
        if fingerprint(before) != fingerprint(os.fstat(handle.fileno())):
            raise ValueError(f"file changed during hashing: {path}")
    return digest
