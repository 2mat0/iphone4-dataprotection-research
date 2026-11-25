# Host preservation record

On 2026-11-25 UTC, the existing Windows recovery directory was inventoried
through WSL's 9p mount. The private manifest contains the relative path,
byte size and SHA-256 digest of each of 5,653 regular files. Their total
size was 3,193,133,734 bytes. It recorded 435 duplicate-content groups and
no skipped special entries. The scan took 123.21 seconds. A separate read
of one sampled file matched its manifest digest. The sampled file's access
time was unchanged across the inventory. The manifest and acquisition record
are kept outside this repository with directory mode 0700 and file mode 0600.
Their paths and file-level hashes are disclosed only to the device owner.

Local shell history records creation of the host recovery directory, an
`rsync -a` copy from a previously mounted USB backup directory, and an
`rsync -rnc` checksum comparison. It then records a `sync` command and
later SFTP acquisition into an `AdditionalData` directory. The history has
no timestamps in this region and does not contain the copy or comparison
results. The original source mount is absent now. A previous owner report
described approximately 1.9 GB of checksum-verified camera media, but the
underlying verification log is unavailable in this session. The current
host directory includes more than that media acquisition. This inventory
does not establish that it is a complete backup.

Earlier ramdisk `mount` output showed `/mnt1` and `/mnt2` as journaled HFS
without a read-only flag. They were therefore mounted writable at the
observed time. The data volume also reported `protect` and `noatime`.
No prior mount-state log or device write audit was found, so earlier mount
states and actual writes cannot be reconstructed. No mount state was changed
during this project phase.

An independent second pass used `scripts/verify_private_manifest.py`, which
streams file bytes through a separate SHA-256 loop without importing the
toolkit inventory code. It rehashed all 5,653 current regular files and
matched every path, size and digest in the private manifest. It found zero
missing, added, changed, unreadable or special entries. The complete second
set of per-file digests and a preservation addendum are stored beside the
original private record, with file mode 0600. The addendum records hashes
of the prior record, original manifest and second-pass results so the chain
can be checked later. The source acquisition remains incomplete to verify
because the original source mount and comparison output are unavailable.
The second pass took 97.58 seconds.

On 2026-11-25, a separate controlled live diagnostic began with the data
volume mounted writable. Two read-only remount syntaxes failed with
`mount_hfs: Invalid argument`. A small ARMv7 helper then called the normal,
non-forced `unmount("/mnt2", 0)` and returned success. Every subsequent
mount check omitted `/mnt2`. Diagnostic executables were copied only to
`/var/tmp` on the `/dev/md0` ramdisk, as verified by `df` and resolved path
inspection. No keybag or personal file was read during the diagnostic, no
passcode was submitted, and no kernel patch or disk-image operation was
performed. Unmounting can flush prior journal state; no device write audit
was available to establish whether that occurred or whether background
system activity wrote elsewhere. The phone was left in the SSH ramdisk
with its data volume unmounted. Probe sources, binaries and their hashes
are retained privately outside this repository.

To repeat the comparison, run `python3 scripts/verify_private_manifest.py`
with the current host directory, the private manifest path and a new output
path outside the host directory. The command returns a nonzero exit code
when any entry differs or cannot be read. A synthetic changed-file test
confirmed that path and exit code.
